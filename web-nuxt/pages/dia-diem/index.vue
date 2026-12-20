<template>
  <section class="page dd-page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Địa điểm' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>Danh bạ địa điểm</h1>
      <p>Toàn bộ danh mục địa điểm tại Vĩnh Long: tham quan, di tích, ẩm thực, quán ăn, cà phê, lưu trú, đặc sản OCOP và làng nghề.</p>
    </header>

    <section ref="gridAnchor" class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc địa điểm">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="qInput"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm địa điểm, quán ăn, đặc sản, làng nghề…"
            aria-label="Tìm địa điểm"
            @keyup.enter="applyQueryNow"
          />
        </div>
        <button
          type="button"
          class="catalog-mobile-filter-toggle"
          :aria-expanded="mobileFiltersOpen"
          aria-controls="dia-diem-secondary-filters"
          @click="mobileFiltersOpen = !mobileFiltersOpen"
        >
          <IconLine name="sliders" aria-hidden="true" />
          <span>Lọc</span>
          <span v-if="activeFilterCount > 0" class="catalog-filter-badge">{{ activeFilterCount }}</span>
        </button>
        <div id="dia-diem-secondary-filters" :class="['catalog-sticky-secondary', { 'is-open': mobileFiltersOpen }]">
          <div class="catalog-filter-controls">
            <select
              :value="sortBy"
              class="catalog-select"
              aria-label="Sắp xếp"
              @change="setSort(($event.target as HTMLSelectElement).value as CatalogSortOption)"
            >
              <option value="relevant">Mặc định</option>
              <option value="popular">Phổ biến</option>
              <option value="newest">Mới nhất</option>
              <option value="name">Tên A-Z</option>
            </select>
          </div>
          <div class="catalog-sticky-trailing">
            <p v-if="status !== 'pending' || entities.length" class="catalog-result-count" aria-live="polite">{{ total }} địa điểm</p>
            <button v-if="activeFilterCount > 0" type="button" class="catalog-reset-btn" @click="clearFilters">
              <IconLine name="x" aria-hidden="true" /> Đặt lại
            </button>
            <NuxtLink :to="mapHref" class="catalog-map-link">
              <IconLine name="map" aria-hidden="true" />
              <span>Bản đồ</span>
            </NuxtLink>
            <div class="view-toggle" role="group" aria-label="Chế độ hiển thị">
              <button type="button" :class="['vt-btn', { active: viewMode === 'grid' }]" :aria-pressed="viewMode === 'grid'" title="Dạng lưới" aria-label="Dạng lưới" @click="viewMode = 'grid'"><IconLine name="layout-dashboard" aria-hidden="true" /></button>
              <button type="button" :class="['vt-btn', { active: viewMode === 'list' }]" :aria-pressed="viewMode === 'list'" title="Dạng danh sách" aria-label="Dạng danh sách" @click="viewMode = 'list'"><IconLine name="list" aria-hidden="true" /></button>
            </div>
          </div>
        </div>
      </div>

      <div ref="pillRailsRef" class="catalog-pill-rails">
        <div class="pill-rail-wrap">
          <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn loại hình sang trái" @click="scrollRail($event, -240)">
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div class="horizontal-pill-scroller" role="group" aria-label="Lọc theo loại hình" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
            <button
              type="button"
              :class="['catalog-cat-pill', { active: typeFilter === 'all' }]"
              :aria-pressed="typeFilter === 'all'"
              @click="setType('all')"
            >
              <span>Tất cả</span>
              <span v-if="facets" class="catalog-pill-count">({{ facets.total }})</span>
            </button>
            <button
              v-for="t in typeChips"
              :key="t.value"
              type="button"
              :class="['catalog-cat-pill', { active: typeFilter === t.value }]"
              :aria-pressed="typeFilter === t.value"
              @click="setType(typeFilter === t.value ? 'all' : t.value)"
            >
              <span>{{ t.label }}</span>
              <span v-if="t.count !== null" class="catalog-pill-count">({{ t.count }})</span>
            </button>
          </div>
          <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn loại hình sang phải" @click="scrollRail($event, 240)">
            <IconLine name="chevron-right" aria-hidden="true" />
          </button>
        </div>

        <div v-if="subBucketOptions.length" :class="['pill-rail-wrap', 'catalog-rail-secondary', { 'is-open': mobileFiltersOpen }]">
          <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn nhóm chi tiết sang trái" @click="scrollRail($event, -240)">
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div class="horizontal-pill-scroller catalog-sub-pills" role="group" aria-label="Lọc theo nhóm chi tiết" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
            <button
              type="button"
              :class="['catalog-sub-pill', { active: subBucket === 'all' }]"
              :aria-pressed="subBucket === 'all'"
              @click="setSubBucket('all')"
            >
              Tất cả nhóm
            </button>
            <button
              v-for="b in subBucketOptions"
              :key="b.key"
              type="button"
              :class="['catalog-sub-pill', { active: subBucket === b.key }]"
              :aria-pressed="subBucket === b.key"
              @click="setSubBucket(subBucket === b.key ? 'all' : b.key)"
            >
              <span>{{ b.label }}</span>
              <span class="catalog-pill-count">({{ b.count }})</span>
            </button>
          </div>
          <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn nhóm chi tiết sang phải" @click="scrollRail($event, 240)">
            <IconLine name="chevron-right" aria-hidden="true" />
          </button>
        </div>
      </div>

      <div v-if="activeFilterCount > 0" :class="['active-filter-ledger', 'catalog-rail-secondary', { 'is-open': mobileFiltersOpen }]" role="region" aria-label="Bộ lọc đang áp dụng">
        <span class="afl-heading">Đang lọc:</span>
        <div class="afl-chips">
          <span v-if="debouncedQ" class="afl-chip">
            <span class="afl-text">Tìm: “{{ debouncedQ }}”</span>
            <button type="button" class="afl-remove" aria-label="Xóa từ khóa" @click="clearSearchQuery"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="typeFilter !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeTypeLabel || typeFilter }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc loại hình" @click="setType('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="subBucket !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeSubLabel }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc nhóm chi tiết" @click="setSubBucket('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <button type="button" class="afl-clear-all" @click="clearFilters">Xóa tất cả</button>
        </div>
      </div>
    </section>

    <section class="catalog-results block" aria-label="Danh sách địa điểm">
      <h2 class="sr-only">Danh sách địa điểm</h2>
      <SkeletonGrid v-if="status === 'pending' && !entities.length" :count="9" />

      <EmptyState
        v-else-if="fetchError && !entities.length"
        icon-name="alert-triangle"
        title="Không thể tải danh sách"
        message="Đã có lỗi khi tải dữ liệu. Vui lòng thử lại."
        tone="error"
      >
        <template #actions>
          <button type="button" class="btn btn-primary btn-sm" @click="refresh()">Thử lại</button>
        </template>
      </EmptyState>

      <EmptyState
        v-else-if="!entities.length"
        icon-name="search"
        title="Chưa có trong danh bạ"
        :message="emptyMessage"
      >
        <template #actions>
          <button type="button" class="btn btn-outline btn-sm" @click="clearFilters">Xóa bộ lọc</button>
          <NuxtLink to="/du-lich" class="btn btn-outline btn-sm">Xem mục Du lịch</NuxtLink>
        </template>
      </EmptyState>

      <template v-else>
        <div :class="[viewMode === 'list' ? 'list-view' : 'grid', 'dd-grid']" aria-label="Danh sách địa điểm">
          <EntityCard v-for="e in entities" :key="e.id" :entity="e" />
        </div>

        <CatalogPagination
          :total="total"
          :current-page="page"
          :per-page="perPage"
          :build-page-to="buildPageTo"
          @update:page="setPage"
          @update:per-page="setPerPage"
        />
      </template>
    </section>
  </section>
</template>

<script setup lang="ts">
import { TYPE_META, CARD_TYPES } from '~/composables/useConstants'
import type { CatalogSortOption } from '~/composables/useCategoryCatalogPagination'

useReveal()
const gridAnchor = ref<HTMLElement | null>(null)
const DIRECTORY_TYPES = CARD_TYPES as readonly string[]

const {
  qInput,
  debouncedQ,
  typeFilter,
  subBucket,
  sortBy,
  page,
  perPage,
  viewMode,
  entities,
  total,
  facets,
  status,
  fetchError,
  refresh,
  subBucketOptions,
  activeFilterCount,
  applyQueryNow,
  buildPageTo,
  setType,
  setSubBucket,
  setSort,
  setPage,
  setPerPage,
  clearFilters,
} = await useCategoryCatalogPagination({
  key: 'dia-diem',
  allowedTypes: DIRECTORY_TYPES,
  allowSeasonQuery: false,
  scrollTargetRef: gridAnchor,
})

const typeChips = computed(() =>
  DIRECTORY_TYPES.map((t) => {
    const count = facets.value?.by_type ? Number(facets.value.by_type[t] || 0) : null
    return {
      value: t,
      label: TYPE_META[t]?.label || t,
      count,
    }
  }).filter(item => item.count === null || item.count > 0 || typeFilter.value === item.value),
)

const mapHref = computed(() =>
  typeFilter.value !== 'all' ? `/ban-do?type=${encodeURIComponent(typeFilter.value)}` : '/ban-do',
)

const activeTypeLabel = computed(() => (typeFilter.value === 'all' ? '' : (TYPE_META[typeFilter.value]?.label || '')))
const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)
const mobileFiltersOpen = ref(false)
const pillRailsRef = ref<HTMLElement | null>(null)
function clearSearchQuery() {
  qInput.value = ''
  applyQueryNow()
}
function syncRailWrap(scroller: HTMLElement | null) {
  const wrap = scroller?.parentElement
  if (!scroller || !wrap) return
  if (scroller.scrollLeft > 4) wrap.setAttribute('data-scroll-left', 'true')
  else wrap.removeAttribute('data-scroll-left')
  if (scroller.scrollWidth - scroller.clientWidth - scroller.scrollLeft > 4) wrap.setAttribute('data-scroll-right', 'true')
  else wrap.removeAttribute('data-scroll-right')
}
function syncAllRails() {
  pillRailsRef.value?.querySelectorAll<HTMLElement>('.horizontal-pill-scroller').forEach(syncRailWrap)
}
function scrollRail(e: MouseEvent, delta: number) {
  const btn = e.currentTarget as HTMLElement | null
  const scroller = btn?.parentElement?.querySelector<HTMLElement>('.horizontal-pill-scroller')
  if (!scroller) return
  scroller.scrollBy({ left: delta, behavior: 'smooth' })
  setTimeout(() => syncRailWrap(scroller), 180)
}
onMounted(() => {
  syncAllRails()
  window.addEventListener('resize', syncAllRails, { passive: true })
})
onBeforeUnmount(() => {
  window.removeEventListener('resize', syncAllRails)
})
watch([subBucketOptions, facets, mobileFiltersOpen], () => { nextTick(syncAllRails) })
const emptyMessage = computed(() => {
  if (debouncedQ.value) return `Không tìm thấy kết quả cho “${debouncedQ.value}”.`
  return 'Thử bỏ bớt bộ lọc hoặc đổi từ khóa tìm kiếm.'
})

useSeoMeta({
  title: () => activeTypeLabel.value
    ? `${activeTypeLabel.value} | Danh bạ địa điểm | vinhlong360`
    : 'Danh bạ địa điểm Vĩnh Long | vinhlong360',
  description: () => 'Khám phá toàn bộ điểm đến, ẩm thực, quán ăn, cà phê, đặc sản OCOP, làng nghề, lưu trú và di tích của tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025).',
  ogTitle: 'Danh bạ địa điểm Vĩnh Long | vinhlong360',
  ogDescription: 'Toàn bộ điểm đến, ẩm thực, đặc sản, làng nghề, lưu trú và di tích tỉnh Vĩnh Long hợp nhất.',
  ogUrl: canonicalUrl('/dia-diem'),
  twitterCard: 'summary_large_image',
})

const directorySchema = computed(() => omitGraphFaq(omitGraphBreadcrumb(buildCatalogDirectorySchemaGraph({
  total: total.value,
  items: entities.value,
  activeType: typeFilter.value,
  activeArea: 'all',
}))))

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/dia-diem') }],
  script: [
    {
      key: 'site-website-jsonld',
      type: 'application/ld+json',
      innerHTML: safeJsonLd({
        ...directorySchema.value,
      }),
    },
  ],
}))
</script>

<style scoped>
.dd-page { max-width: 1280px; margin: 0 auto; }
</style>
