<template>
  <section class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Lưu trú' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title', 'Lưu trú Vĩnh Long') }}</h1>
      <p>{{ pc('hero_subtitle', 'Homestay nhà vườn, khu nghỉ dưỡng ven sông và khách sạn tại Vĩnh Long.') }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc nơi lưu trú">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="qInput"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm nơi lưu trú, homestay, khách sạn…"
            aria-label="Tìm nơi lưu trú"
            @keyup.enter="applyQueryNow"
          />
        </div>
        <button
          type="button"
          class="catalog-mobile-filter-toggle"
          :aria-expanded="mobileFiltersOpen"
          aria-controls="luu-tru-secondary-filters"
          @click="mobileFiltersOpen = !mobileFiltersOpen"
        >
          <IconLine name="sliders" aria-hidden="true" />
          <span>Lọc</span>
          <span v-if="activeFilterCount > 0" class="catalog-filter-badge">{{ activeFilterCount }}</span>
        </button>
        <div id="luu-tru-secondary-filters" :class="['catalog-sticky-secondary', { 'is-open': mobileFiltersOpen }]">
          <div class="catalog-filter-controls">
            <select
              :value="sortBy"
              class="catalog-select"
              aria-label="Sắp xếp"
              @change="setSort(($event.target as HTMLSelectElement).value as CatalogSortOption)"
            >
              <option value="relevant">Phù hợp nhất</option>
              <option value="popular">Phổ biến</option>
              <option value="newest">Mới nhất</option>
              <option value="name">Tên A-Z</option>
            </select>
          </div>
          <div class="catalog-sticky-trailing">
            <p class="catalog-result-count" aria-live="polite">{{ total }} nơi lưu trú</p>
            <button v-if="activeFilterCount > 0" type="button" class="catalog-reset-btn" @click="clearFilters">
              <IconLine name="x" aria-hidden="true" /> Đặt lại
            </button>
            <NuxtLink to="/ban-do?type=accommodation" class="catalog-map-link">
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

      <div v-if="subBucketOptions.length" ref="pillRailsRef" class="catalog-pill-rails">
        <div class="pill-rail-wrap">
          <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn loại hình lưu trú sang trái" @click="scrollRail($event, -240)">
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div class="horizontal-pill-scroller catalog-sub-pills" role="group" aria-label="Lọc theo loại hình lưu trú" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
            <button
              type="button"
              :class="['catalog-sub-pill', { active: subBucket === 'all' }]"
              :aria-pressed="subBucket === 'all'"
              @click="setSubBucket('all')"
            >
              <span>Tất cả</span>
              <span v-if="facets" class="catalog-pill-count">({{ facets.total }})</span>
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
          <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn loại hình lưu trú sang phải" @click="scrollRail($event, 240)">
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
          <span v-if="subBucket !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeSubLabel }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc loại hình lưu trú" @click="setSubBucket('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <button type="button" class="afl-clear-all" @click="clearFilters">Xóa tất cả</button>
        </div>
      </div>
    </section>

    <section ref="gridSection" class="catalog-results block" aria-label="Danh sách lưu trú">
      <EmptyState v-if="fetchError && !entities.length" tone="error" icon-name="alert-triangle" title="Không thể tải dữ liệu" message="Kết nối đang chậm. Vui lòng thử tải lại trang." hint="Nếu vẫn chưa tải được, vui lòng thử lại sau ít phút.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refresh()">Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="status === 'pending' && !entities.length" :count="6" />
      <div v-else-if="entities.length" :class="viewMode === 'list' ? 'list-view' : 'grid'">
        <EntityCard v-for="e in entities" :key="e.id" :entity="e" />
      </div>
      <EmptyState v-else icon-name="home" title="Chưa thấy nơi ở phù hợp" message="Thử đổi từ khóa tìm kiếm hoặc chọn loại lưu trú khác.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters()"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/du-lich" class="btn btn-outline">Khám phá du lịch</NuxtLink>
        </template>
      </EmptyState>

      <CatalogPagination
        :total="total"
        :current-page="page"
        :per-page="perPage"
        :build-page-to="buildPageTo"
        @update:page="setPage"
        @update:per-page="setPerPage"
      />
    </section>

    <CatalogFaqAccordion
      :items="STAY_CATALOG_FAQS"
      title="Hỏi đáp lưu trú &amp; homestay Vĩnh Long"
      kicker="Hỏi đáp"
    />
  </section>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { STAY_CATALOG_FAQS } from '~/composables/useSeoHelpers'
import type { CatalogSortOption } from '~/composables/useCategoryCatalogPagination'

useReveal()
const { f: pc } = usePageContent('luu_tru')
const gridSection = ref<HTMLElement | null>(null)

const {
  qInput,
  debouncedQ,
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
  setSubBucket,
  setSort,
  setPage,
  setPerPage,
  clearFilters,
} = await useCategoryCatalogPagination({
  key: 'luu-tru',
  fixedType: 'accommodation',
  allowSeasonQuery: false,
  scrollTargetRef: gridSection,
})

const mobileFiltersOpen = ref(false)
const pillRailsRef = ref<HTMLElement | null>(null)
const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)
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

useSeoMeta({
  ogType: 'website',
  title: () => pc('seo_title') || 'Lưu trú Tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025) — vinhlong360',
  description: () => pc('seo_description') || 'Homestay, nhà vườn, khách sạn và nơi nghỉ ở Vĩnh Long.',
  ogTitle: () => pc('og_title') || 'Lưu trú — vinhlong360',
  ogDescription: () => pc('og_description') || 'Tìm chỗ ở phù hợp cho chuyến đi Vĩnh Long.',
  ogUrl: () => canonicalUrl('/luu-tru'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/luu-tru')
  const schemaGraph = omitGraphBreadcrumb(buildStayCatalogSchemaGraph({
    items: entities.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      place_name: e.place_name,
      type: e.type,
    })),
    totalCount: total.value || entities.value.length,
    canonicalUrl: pageUrl,
  }))

  return {
    link: [{ rel: 'canonical', href: pageUrl }],
    script: [
      {
        key: 'site-website-jsonld',
        type: 'application/ld+json',
        innerHTML: safeJsonLd(schemaGraph),
      },
    ],
  }
})
</script>
