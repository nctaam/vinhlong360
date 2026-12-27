<template>
  <CatalogPageShell
    page-key="san-pham"
    root-tag="div"
    root-class="page"
    :breadcrumbs="[{ label: 'Trang chủ', to: '/' }, { label: 'Sản phẩm' }]"
    title="Đặc sản"
    :subtitle="marketSubtitle"
    bar-aria-label="Tìm kiếm và lọc đặc sản"
    :search-value="qInput"
    search-placeholder="Tìm đặc sản, quà quê…"
    search-aria-label="Tìm sản phẩm"
    :sort-by="sortBy"
    :season-options="seasonFilterOptions"
    :season-filter="seasonFilter"
    season-aria-label="Lọc theo tháng"
    :result-count-text="`${total} kết quả`"
    map-href="/ban-do?type=product"
    :view-mode="viewMode"
    :sub-pills="subBucketOptions"
    :sub-active-key="subBucket"
    sub-all-label="Tất cả sản phẩm"
    :sub-all-count="facets ? facets.total : null"
    sub-aria-label="Lọc theo nhóm sản phẩm"
    sub-scroll-prev-label="Cuộn nhóm sản phẩm sang trái"
    sub-scroll-next-label="Cuộn nhóm sản phẩm sang phải"
    :sub-is-secondary="false"
    :active-filters="activeFilters"
    :active-filter-count="activeFilterCount"
    results-aria-label="Danh sách đặc sản"
    results-heading="Danh sách sản phẩm"
    :entities="entities"
    :total="total"
    :page="page"
    :per-page="perPage"
    :status="status"
    :fetch-error="fetchError"
    error-message="Không thể kết nối máy chủ. Vui lòng thử tải lại."
    error-btn-icon="repeat"
    empty-icon="fruit"
    empty-title="Không tìm thấy sản phẩm"
    empty-message="Thử chọn tháng khác hoặc bỏ bộ lọc OCOP."
    :build-page-to="buildPageTo"
    @update:search-value="qInput = $event"
    @apply-query="applyQueryNow"
    @update:sort-by="setSort"
    @update:season-filter="setSeason"
    @update:view-mode="viewMode = $event"
    @select-sub="setSubBucket"
    @clear-filters="clearFilters"
    @refresh="refresh()"
    @update:page="setPage"
    @update:per-page="setPerPage"
    @results-el="gridSection = $event"
  >
    <template #extra-controls>
      <button
        type="button"
        :class="['catalog-reset-btn', { active: ocopOnlyFlag }]"
        :aria-pressed="ocopOnlyFlag"
        @click="setOcopOnly(!ocopOnlyFlag)"
      >
        <IconLine name="star" aria-hidden="true" /> Chỉ OCOP
      </button>
    </template>
    <template #item="{ entity }">
      <EntityCard :entity="entity" :season-filter="seasonFilter" />
    </template>
    <template #empty-actions>
      <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
      <NuxtLink to="/ocop" class="btn btn-outline"><IconLine name="star" aria-hidden="true" /> OCOP</NuxtLink>
      <NuxtLink to="/du-lich" class="btn btn-outline"><IconLine name="leaf" aria-hidden="true" /> Du lịch</NuxtLink>
      <NuxtLink to="/theo-mua" class="btn btn-outline"><IconLine name="calendar" aria-hidden="true" /> Theo mùa</NuxtLink>
    </template>
  </CatalogPageShell>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { inSeason } from '~/composables/useSeason'
import { todayInVietnam } from '~/composables/useLunar'
import CatalogPageShell, { type CatalogActiveFilter } from '~/components/CatalogPageShell.vue'

useReveal()
const { f: pc } = usePageContent('san_pham')
const marketSubtitle = computed(() =>
  String(pc('hero_subtitle') || 'Trái cây miệt vườn, quà quê và sản phẩm chế biến đặc trưng địa phương.')
    .replace(/\s*[—–]\s*/g, ', ')
    .replace(/\s*(tại|của)?\s*(tỉnh\s+)?Vĩnh Long\.?$/i, '.')
)
const currentMonth = todayInVietnam().month
const gridSection = ref<HTMLElement | null>(null)

const {
  qInput,
  debouncedQ,
  subBucket,
  seasonFilter,
  sortBy,
  ocopOnlyFlag,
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
  setOcopOnly,
  setPage,
  setPerPage,
  clearFilters,
} = await useCategoryCatalogPagination({
  key: 'san-pham',
  fixedType: 'product',
  scrollTargetRef: gridSection,
})

const seasonFilterOptions = [
  { key: 'all', label: 'Tất cả' },
  ...Array.from({ length: 12 }, (_, i) => ({ key: String(i + 1), label: `Tháng ${i + 1}` })),
  { key: 'flood', label: 'Mùa nước nổi' },
]

const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)
const activeSeasonLabel = computed(() => seasonFilterOptions.find(o => o.key === seasonFilter.value)?.label || seasonFilter.value)

function clearSearchQuery() {
  qInput.value = ''
  applyQueryNow()
}

const activeFilters = computed<CatalogActiveFilter[]>(() => {
  const chips: CatalogActiveFilter[] = []
  if (debouncedQ.value) {
    chips.push({ key: 'q', label: `Tìm: “${debouncedQ.value}”`, ariaLabel: 'Xóa từ khóa', onRemove: clearSearchQuery })
  }
  if (subBucket.value !== 'all') {
    chips.push({ key: 'sub', label: activeSubLabel.value, ariaLabel: 'Bỏ lọc nhóm sản phẩm', onRemove: () => setSubBucket('all') })
  }
  if (seasonFilter.value !== 'all') {
    chips.push({ key: 'season', label: activeSeasonLabel.value, ariaLabel: 'Bỏ lọc tháng', onRemove: () => setSeason('all') })
  }
  if (ocopOnlyFlag.value) {
    chips.push({ key: 'ocop', label: 'Chỉ OCOP', ariaLabel: 'Bỏ lọc Chỉ OCOP', onRemove: () => setOcopOnly(false) })
  }
  return chips
})

const inSeasonCount = computed(() =>
  entities.value.filter((e: Entity) => inSeason(e, String(currentMonth))).length,
)

useSeoMeta({
  title: () => pc('seo_title'),
  description: () => pc('seo_description'),
  ogTitle: () => pc('og_title'),
  ogDescription: () => pc('og_description'),
  ogUrl: canonicalUrl('/san-pham'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/san-pham')
  const schemaGraph = omitGraphFaq(omitGraphBreadcrumb(buildProductCatalogSchemaGraph({
    items: entities.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      category: e.attributes?.category,
      ocop_stars: e.ocop_stars || (e.attributes as any)?.ocop_stars,
    })),
    totalCount: total.value || entities.value.length,
    inSeasonCount: inSeasonCount.value,
    currentMonth,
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
