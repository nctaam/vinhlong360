<template>
  <section class="page">
    <Breadcrumb :items="breadcrumbItems" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ interestMeta.label }}</h1>
      <p>{{ interestMeta.description }}</p>
    </header>

    <div ref="interestNavRef" class="pill-rail-wrap interest-nav-wrap">
      <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn chủ đề sang trái" @click="scrollRail($event, -240)">
        <IconLine name="chevron-left" aria-hidden="true" />
      </button>
      <div class="interest-nav horizontal-pill-scroller" role="navigation" aria-label="Các chủ đề khám phá" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
        <NuxtLink
          v-for="(meta, key) in INTEREST_META"
          :key="key"
          :to="key === 'am-thuc' ? '/am-thuc' : `/kham-pha/${key}`"
          :class="['catalog-cat-pill', { active: key === interest }]"
          :aria-current="key === interest ? 'page' : undefined"
        >
          <IconLine :name="meta.icon" aria-hidden="true" />
          <span>{{ meta.label }}</span>
        </NuxtLink>
      </div>
      <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn chủ đề sang phải" @click="scrollRail($event, 240)">
        <IconLine name="chevron-right" aria-hidden="true" />
      </button>
    </div>

    <section ref="gridEl" class="catalog-results block" aria-label="Danh sách địa điểm">
      <h2 class="sr-only">Duyệt tất cả {{ interestMeta.label.toLowerCase() }}</h2>

      <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc trong chủ đề">
        <div class="catalog-sticky-inner">
          <div class="catalog-search-field">
            <IconLine name="search" aria-hidden="true" />
            <input
              v-model="qInput"
              type="search"
              enterkeyhint="search"
              class="catalog-search-input"
              :placeholder="`Tìm trong ${interestMeta.label.toLowerCase()}…`"
              :aria-label="`Tìm trong ${interestMeta.label.toLowerCase()}`"
              @keyup.enter="applyQueryNow"
            />
          </div>
          <button
            type="button"
            class="catalog-mobile-filter-toggle"
            :aria-expanded="mobileFiltersOpen"
            aria-controls="kham-pha-secondary-filters"
            @click="mobileFiltersOpen = !mobileFiltersOpen"
          >
            <IconLine name="sliders" aria-hidden="true" />
            <span>Lọc</span>
            <span v-if="activeFilterCount > 0" class="catalog-filter-badge">{{ activeFilterCount }}</span>
          </button>
          <div id="kham-pha-secondary-filters" :class="['catalog-sticky-secondary', { 'is-open': mobileFiltersOpen }]">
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
              <p class="catalog-result-count" aria-live="polite">{{ total }} kết quả</p>
              <button v-if="activeFilterCount > 0" type="button" class="catalog-reset-btn" @click="clearFilters">
                <IconLine name="x" aria-hidden="true" /> Đặt lại
              </button>
            </div>
          </div>
        </div>

        <div v-if="typeBreakdown.length > 1 || subBucketOptions.length" ref="pillRailsRef" class="catalog-pill-rails">
          <div v-if="typeBreakdown.length > 1" class="pill-rail-wrap">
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
                v-for="t in typeBreakdown"
                :key="t.type"
                type="button"
                :class="['catalog-cat-pill', { active: typeFilter === t.type }]"
                :aria-pressed="typeFilter === t.type"
                @click="setType(typeFilter === t.type ? 'all' : t.type)"
              >
                <span>{{ t.label }}</span>
                <span v-if="t.count !== null" class="catalog-pill-count">({{ t.count }})</span>
              </button>
            </div>
            <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn loại hình sang phải" @click="scrollRail($event, 240)">
              <IconLine name="chevron-right" aria-hidden="true" />
            </button>
          </div>

          <div
            v-if="subBucketOptions.length"
            :class="['pill-rail-wrap', typeBreakdown.length > 1 ? ['catalog-rail-secondary', { 'is-open': mobileFiltersOpen }] : '']"
          >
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
              <span class="afl-text">{{ TYPE_META[typeFilter]?.label || typeFilter }}</span>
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

      <EmptyState v-if="fetchError && !entities.length" tone="error" icon-name="alert-triangle" title="Không thể tải dữ liệu" message="Lỗi kết nối. Vui lòng thử lại.">
        <template #actions>
          <button type="button" class="btn btn-outline btn-sm" @click="refresh()">Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="status === 'pending' && !entities.length" :count="6" />
      <div v-else-if="entities.length" class="grid int-grid">
        <EntityCard v-for="e in entities" :key="e.id" :entity="e" />
      </div>
      <EmptyState
        v-else
        icon-name="search"
        title="Chưa tìm thấy mục phù hợp"
        :message="emptyMessage"
      >
        <template #actions>
          <button
            v-if="activeFilterCount > 0"
            type="button"
            class="btn btn-outline"
            @click="clearFilters"
          >
            <IconLine name="repeat" aria-hidden="true" /> Xóa bộ lọc
          </button>
          <NuxtLink to="/du-lich" class="btn btn-outline">
            <IconLine name="leaf" aria-hidden="true" /> Khám phá du lịch
          </NuxtLink>
          <NuxtLink to="/san-pham" class="btn btn-outline">
            <IconLine name="gift" aria-hidden="true" /> Đặc sản &amp; OCOP
          </NuxtLink>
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

    <CatalogCrossLinks
      title="Đi tiếp"
      subtitle="Khám phá theo hình thức khác"
      :links="interestCrossLinks"
    />
  </section>
</template>

<script setup lang="ts">
import { INTEREST_META, TYPE_META } from '~/composables/useConstants'
import type { CatalogSortOption } from '~/composables/useCategoryCatalogPagination'

useReveal()
const route = useRoute()
const interest = route.params.interest as string

const resolvedInterestMeta = INTEREST_META[interest]
if (!resolvedInterestMeta) {
  throw createError({ statusCode: 404, statusMessage: 'Chủ đề không tồn tại' })
}

const interestMeta = computed(() => resolvedInterestMeta)
const gridEl = ref<HTMLElement | null>(null)
const interestTypes = resolvedInterestMeta.types

const {
  qInput,
  debouncedQ,
  typeFilter,
  subBucket,
  sortBy,
  page,
  perPage,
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
  key: `kham-pha-${interest}`,
  fixedType: interestTypes.length === 1 ? interestTypes[0] : null,
  allowedTypes: interestTypes,
  allowSeasonQuery: false,
  scrollTargetRef: gridEl,
})

const mobileFiltersOpen = ref(false)
const interestNavRef = ref<HTMLElement | null>(null)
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
  interestNavRef.value?.querySelectorAll<HTMLElement>('.horizontal-pill-scroller').forEach(syncRailWrap)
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

const breadcrumbItems = computed(() => [
  { label: 'Trang chủ', to: '/' },
  { label: interestMeta.value.label },
])

const typeBreakdown = computed(() => {
  const byType = facets.value?.by_type
  return interestTypes
    .map((t) => {
      const count = byType ? Number(byType[t] || 0) : null
      return {
        type: t,
        count,
        label: TYPE_META[t]?.label || t,
      }
    })
    .filter(item => item.count === null || item.count > 0 || typeFilter.value === item.type)
})

const emptyMessage = computed(() => {
  const typeName = typeFilter.value !== 'all' ? (TYPE_META[typeFilter.value]?.label || '') : ''
  if (typeName) return `Chưa có “${typeName.toLowerCase()}” trong chuyên mục ${interestMeta.value.label.toLowerCase()} của tỉnh Vĩnh Long.`
  return 'Không tìm thấy kết quả phù hợp.'
})

const interestCrossLinks = computed(() => [
  ...(interestMeta.value.relatedRoutes?.length ? [{
    to: '/tuyen-duong',
    label: 'Tuyến đường',
    desc: `Vòng ${interestMeta.value.label.toLowerCase()} gợi ý sẵn`,
    icon: 'map',
  }] : []),
  {
    to: '/ban-do',
    label: 'Bản đồ',
    desc: 'Vị trí thật của từng nơi trong chuyên mục này',
    icon: 'compass',
    noPrefetch: true,
  },
  {
    to: '/lich-trinh',
    label: 'Lịch trình',
    desc: `Ghép ${interestMeta.value.label.toLowerCase()} vào một tuyến đi`,
    icon: 'calendar',
  },
  {
    to: '/ocop',
    label: 'OCOP',
    desc: 'Sản phẩm đã qua kiểm định sao',
    icon: 'star',
  },
])

useSeoMeta({
  title: `${interestMeta.value.label} | Khám phá Vĩnh Long | Vĩnh Long 360`,
  description: interestMeta.value.description,
  ogTitle: `${interestMeta.value.label} | Vĩnh Long 360`,
  ogDescription: interestMeta.value.description,
  ogUrl: () => canonicalUrl(`/kham-pha/${interest}`),
  twitterCard: 'summary_large_image',
})

const interestSchema = computed(() =>
  omitGraphFaq(buildInterestCategorySchemaGraph({
    interestKey: interest,
    title: `${interestMeta.value.label} | Khám phá Vĩnh Long`,
    description: interestMeta.value.description,
    totalCount: total.value || entities.value.length,
    items: entities.value,
  })),
)

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl(`/kham-pha/${interest}`) }],
  script: [{
    key: 'site-website-jsonld',
    type: 'application/ld+json',
    innerHTML: safeJsonLd(interestSchema.value),
  }],
}))
</script>

<style scoped>
.interest-nav-wrap {
  margin-block: var(--space-4) var(--space-2);
}

.interest-nav {
  margin-bottom: 0;
}

.interest-nav a {
  text-decoration: none;
}
</style>
