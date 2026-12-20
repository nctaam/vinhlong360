<template>
  <div class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Sản phẩm', to: '/san-pham' }, { label: 'OCOP' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title', 'Sản phẩm OCOP Vĩnh Long') }}</h1>
      <p>{{ (pc('hero_subtitle') || 'Danh mục sản phẩm đạt chứng nhận OCOP 3–5 sao tại Vĩnh Long.').replace(/\s*[—–]\s*/g, ': ') }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc sản phẩm OCOP">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="qInput"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm sản phẩm OCOP…"
            aria-label="Tìm sản phẩm OCOP"
            @keyup.enter="applyQueryNow"
          />
        </div>
        <button
          type="button"
          class="catalog-mobile-filter-toggle"
          :aria-expanded="mobileFiltersOpen"
          aria-controls="ocop-secondary-filters"
          @click="mobileFiltersOpen = !mobileFiltersOpen"
        >
          <IconLine name="sliders" aria-hidden="true" />
          <span>Lọc</span>
          <span v-if="activeFilterCount > 0" class="catalog-filter-badge">{{ activeFilterCount }}</span>
        </button>
        <div id="ocop-secondary-filters" :class="['catalog-sticky-secondary', { 'is-open': mobileFiltersOpen }]">
          <div class="catalog-filter-controls">
            <select
              :value="seasonFilter"
              class="catalog-select"
              aria-label="Lọc theo tháng"
              @change="setSeason(($event.target as HTMLSelectElement).value)"
            >
              <option v-for="opt in seasonFilterOptions" :key="opt.key" :value="opt.key">
                {{ opt.key === 'all' ? 'Mọi thời điểm' : opt.label }}
              </option>
            </select>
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
            <p class="catalog-result-count" aria-live="polite">{{ total }} sản phẩm OCOP</p>
            <button v-if="activeFilterCount > 0" type="button" class="catalog-reset-btn" @click="clearFilters">
              <IconLine name="x" aria-hidden="true" /> Đặt lại
            </button>
            <div class="view-toggle" role="group" aria-label="Chế độ hiển thị">
              <button type="button" :class="['vt-btn', { active: viewMode === 'grid' }]" :aria-pressed="viewMode === 'grid'" title="Dạng lưới" aria-label="Dạng lưới" @click="viewMode = 'grid'"><IconLine name="layout-dashboard" aria-hidden="true" /></button>
              <button type="button" :class="['vt-btn', { active: viewMode === 'list' }]" :aria-pressed="viewMode === 'list'" title="Dạng danh sách" aria-label="Dạng danh sách" @click="viewMode = 'list'"><IconLine name="list" aria-hidden="true" /></button>
            </div>
          </div>
        </div>
      </div>

      <div ref="pillRailsRef" class="catalog-pill-rails">
        <div class="pill-rail-wrap">
          <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn hạng sao sang trái" @click="scrollRail($event, -240)">
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div class="horizontal-pill-scroller" role="group" aria-label="Lọc theo hạng sao OCOP" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
            <button
              v-for="opt in starFilterOptions"
              :key="String(opt.star)"
              type="button"
              :class="['catalog-cat-pill', { active: (ocopMinStar ?? 0) === opt.star }]"
              :aria-pressed="(ocopMinStar ?? 0) === opt.star"
              @click="setOcopMinStar(opt.star === 0 ? null : opt.star)"
            >
              <span>{{ opt.label }}</span>
              <span v-if="opt.count !== null" class="catalog-pill-count">({{ opt.count }})</span>
            </button>
          </div>
          <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn hạng sao sang phải" @click="scrollRail($event, 240)">
            <IconLine name="chevron-right" aria-hidden="true" />
          </button>
        </div>

        <div v-if="subBucketOptions.length" :class="['pill-rail-wrap', 'catalog-rail-secondary', { 'is-open': mobileFiltersOpen }]">
          <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn nhóm sản phẩm sang trái" @click="scrollRail($event, -240)">
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div class="horizontal-pill-scroller catalog-sub-pills" role="group" aria-label="Lọc theo nhóm sản phẩm OCOP" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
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
          <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn nhóm sản phẩm sang phải" @click="scrollRail($event, 240)">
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
          <span v-if="ocopMinStar !== null" class="afl-chip">
            <span class="afl-text">OCOP {{ ocopMinStar }} sao trở lên</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc hạng sao" @click="setOcopMinStar(null)"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="subBucket !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeSubLabel }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc nhóm sản phẩm" @click="setSubBucket('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="seasonFilter !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeSeasonLabel }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc tháng" @click="setSeason('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <button type="button" class="afl-clear-all" @click="clearFilters">Xóa tất cả</button>
        </div>
      </div>
    </section>

    <section ref="gridSection" class="catalog-results block" aria-label="Danh sách sản phẩm OCOP">
      <h2 class="sr-only">Danh sách sản phẩm OCOP</h2>
      <EmptyState v-if="fetchError && !entities.length" icon-name="alert-triangle" title="Không thể tải sản phẩm OCOP" message="Kết nối đang chậm. Vui lòng thử tải lại.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refresh()"><IconLine name="repeat" aria-hidden="true" /> Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="status === 'pending' && !entities.length" :count="6" />
      <div v-else-if="entities.length" :class="viewMode === 'list' ? 'list-view' : 'grid'">
        <EntityCard v-for="e in entities" :key="e.id" :entity="e" :season-filter="seasonFilter" />
      </div>
      <EmptyState v-else icon-name="star" title="Không tìm thấy sản phẩm OCOP" message="Thử thay đổi hạng sao hoặc tháng mùa vụ.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="fruit" /> Tất cả sản phẩm</NuxtLink>
          <NuxtLink to="/du-lich" class="btn btn-outline"><IconLine name="leaf" /> Du lịch</NuxtLink>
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
  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { ocopStars } from '~/utils/ocop'
import type { CatalogSortOption } from '~/composables/useCategoryCatalogPagination'

useReveal()
const { f: pc } = usePageContent('ocop')
const gridSection = ref<HTMLElement | null>(null)

const {
  qInput,
  debouncedQ,
  subBucket,
  seasonFilter,
  sortBy,
  ocopMinStar,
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
  setSeason,
  setSort,
  setOcopMinStar,
  setPage,
  setPerPage,
  clearFilters,
} = await useCategoryCatalogPagination({
  key: 'ocop',
  fixedType: 'product',
  ocopOnly: true,
  scrollTargetRef: gridSection,
})

const seasonFilterOptions = [
  { key: 'all', label: 'Tất cả' },
  ...Array.from({ length: 12 }, (_, i) => ({ key: String(i + 1), label: `Tháng ${i + 1}` })),
  { key: 'flood', label: 'Mùa nước nổi' },
]

const mobileFiltersOpen = ref(false)
const pillRailsRef = ref<HTMLElement | null>(null)
const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)
const activeSeasonLabel = computed(() => seasonFilterOptions.find(o => o.key === seasonFilter.value)?.label || seasonFilter.value)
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

const starFilterOptions = computed(() => {
  const starCounts = facets.value?.by_ocop_star
  return [
    { star: 0, label: 'Tất cả OCOP', count: facets.value ? facets.value.total : null },
    { star: 5, label: '5 sao', count: starCounts ? Number(starCounts['5'] || 0) : null },
    { star: 4, label: '4 sao trở lên', count: starCounts ? Number(starCounts['4'] || 0) : null },
    { star: 3, label: '3 sao trở lên', count: starCounts ? Number(starCounts['3'] || 0) : null },
  ]
})

const topStarTier = computed(() => {
  const counts = facets.value?.by_ocop_star
  if (counts?.['5']) return 5
  if (counts?.['4']) return 4
  return 3
})

useSeoMeta({
  title: () => pc('seo_title'),
  description: () => pc('seo_description'),
  ogTitle: () => pc('og_title'),
  ogDescription: () => pc('og_description'),
  ogUrl: () => canonicalUrl('/ocop'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/ocop')
  const schemaGraph = omitGraphFaq(omitGraphBreadcrumb(buildOcopLedgerSchemaGraph({
    items: entities.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      stars: typeof e.ocop_stars === 'number' ? e.ocop_stars : ocopStars(e as any),
      category: e.attributes?.category,
    })),
    totalCount: total.value || entities.value.length,
    topStarTier: topStarTier.value,
    canonicalUrl: pageUrl,
  })))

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
