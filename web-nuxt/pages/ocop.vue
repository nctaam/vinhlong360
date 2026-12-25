<template>
  <CatalogPageShell
    page-key="ocop"
    root-tag="div"
    root-class="page"
    :breadcrumbs="[{ label: 'Trang chủ', to: '/' }, { label: 'Sản phẩm', to: '/san-pham' }, { label: 'OCOP' }]"
    title="Sản phẩm OCOP"
    :subtitle="ocopSubtitle"
    bar-aria-label="Tìm kiếm và lọc sản phẩm OCOP"
    :search-value="qInput"
    search-placeholder="Tìm sản phẩm OCOP…"
    search-aria-label="Tìm sản phẩm OCOP"
    :sort-by="sortBy"
    :season-options="seasonFilterOptions"
    :season-filter="seasonFilter"
    season-aria-label="Lọc theo tháng"
    :result-count-text="`${total} kết quả`"
    map-href="/ban-do?type=product"
    :view-mode="viewMode"
    :primary-pills="starFilterOptions"
    :primary-active-key="String(ocopMinStar ?? 0)"
    :primary-toggle-reset="false"
    primary-aria-label="Lọc theo hạng sao OCOP"
    primary-scroll-prev-label="Cuộn hạng sao sang trái"
    primary-scroll-next-label="Cuộn hạng sao sang phải"
    :sub-pills="subBucketOptions"
    :sub-active-key="subBucket"
    sub-aria-label="Lọc theo nhóm sản phẩm OCOP"
    sub-scroll-prev-label="Cuộn nhóm sản phẩm sang trái"
    sub-scroll-next-label="Cuộn nhóm sản phẩm sang phải"
    :active-filters="activeFilters"
    :active-filter-count="activeFilterCount"
    results-aria-label="Danh sách sản phẩm OCOP"
    results-heading="Danh sách sản phẩm OCOP"
    :entities="entities"
    :total="total"
    :page="page"
    :per-page="perPage"
    :status="status"
    :fetch-error="fetchError"
    error-title="Không thể tải sản phẩm OCOP"
    error-btn-icon="repeat"
    empty-icon="star"
    empty-title="Không tìm thấy sản phẩm OCOP"
    empty-message="Thử thay đổi hạng sao hoặc tháng mùa vụ."
    :build-page-to="buildPageTo"
    @update:search-value="qInput = $event"
    @apply-query="applyQueryNow"
    @update:sort-by="setSort"
    @update:season-filter="setSeason"
    @update:view-mode="viewMode = $event"
    @select-primary="onSelectStar"
    @select-sub="setSubBucket"
    @clear-filters="clearFilters"
    @refresh="refresh()"
    @update:page="setPage"
    @update:per-page="setPerPage"
    @results-el="gridSection = $event"
  >
    <template #item="{ entity }">
      <EntityCard :entity="entity" :season-filter="seasonFilter" />
    </template>
    <template #empty-actions>
      <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
      <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="fruit" aria-hidden="true" /> Tất cả sản phẩm</NuxtLink>
      <NuxtLink to="/du-lich" class="btn btn-outline"><IconLine name="leaf" aria-hidden="true" /> Du lịch</NuxtLink>
    </template>
  </CatalogPageShell>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { ocopStars } from '~/utils/ocop'
import { sanitizeDisplayProse } from '~/composables/useEntityStory'
import CatalogPageShell, { type CatalogActiveFilter } from '~/components/CatalogPageShell.vue'

useReveal()
const { f: pc } = usePageContent('ocop')
const gridSection = ref<HTMLElement | null>(null)
const ocopSubtitle = computed(() =>
  sanitizeDisplayProse(pc('hero_subtitle') || 'Danh mục sản phẩm đạt chứng nhận OCOP 3–5 sao.')
    .replace(/\s*(tại|của)?\s*(tỉnh\s+)?Vĩnh Long\.?$/i, '.'),
)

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

const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)
const activeSeasonLabel = computed(() => seasonFilterOptions.find(o => o.key === seasonFilter.value)?.label || seasonFilter.value)

function clearSearchQuery() {
  qInput.value = ''
  applyQueryNow()
}

function onSelectStar(key: string) {
  const star = Number(key)
  setOcopMinStar(star === 0 ? null : star)
}

const activeFilters = computed<CatalogActiveFilter[]>(() => {
  const chips: CatalogActiveFilter[] = []
  if (debouncedQ.value) {
    chips.push({ key: 'q', label: `Tìm: “${debouncedQ.value}”`, ariaLabel: 'Xóa từ khóa', onRemove: clearSearchQuery })
  }
  if (ocopMinStar.value !== null) {
    chips.push({ key: 'star', label: `OCOP ${ocopMinStar.value} sao trở lên`, ariaLabel: 'Bỏ lọc hạng sao', onRemove: () => setOcopMinStar(null) })
  }
  if (subBucket.value !== 'all') {
    chips.push({ key: 'sub', label: activeSubLabel.value, ariaLabel: 'Bỏ lọc nhóm sản phẩm', onRemove: () => setSubBucket('all') })
  }
  if (seasonFilter.value !== 'all') {
    chips.push({ key: 'season', label: activeSeasonLabel.value, ariaLabel: 'Bỏ lọc tháng', onRemove: () => setSeason('all') })
  }
  return chips
})

const starFilterOptions = computed(() => {
  const starCounts = facets.value?.by_ocop_star
  return [
    { key: '0', label: 'Tất cả OCOP', count: facets.value ? facets.value.total : null },
    { key: '5', label: '5 sao', count: starCounts ? Number(starCounts['5'] || 0) : null },
    { key: '4', label: '4 sao trở lên', count: starCounts ? Number(starCounts['4'] || 0) : null },
    { key: '3', label: '3 sao trở lên', count: starCounts ? Number(starCounts['3'] || 0) : null },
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
  const schemaGraph = import.meta.server
    ? omitGraphFaq(omitGraphBreadcrumb(buildOcopLedgerSchemaGraph({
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
    : null

  return {
    link: [{ rel: 'canonical', href: pageUrl }],
    script: schemaGraph
      ? [{
          key: 'site-website-jsonld',
          type: 'application/ld+json',
          innerHTML: safeJsonLd(schemaGraph),
        }]
      : [],
  }
})
</script>
