<template>
  <CatalogPageShell
    page-key="am-thuc"
    :breadcrumbs="[{ label: 'Trang chủ', to: '/' }, { label: 'Ẩm thực' }]"
    :title="`Ẩm thực ${PROVINCE_CONFIG.identity.provinceName}`"
    :subtitle="PROVINCE_CONFIG.home.culinaryTrail.subtitle"
    bar-aria-label="Tìm kiếm và lọc ẩm thực"
    :search-value="qInput"
    search-placeholder="Tìm bún nước lèo, bánh xèo, quán ăn, cà phê, đặc sản…"
    search-aria-label="Tìm kiếm món ăn"
    :sort-by="sortBy"
    :result-count-text="`${total} món và quán`"
    :map-href="mapHref"
    :view-mode="viewMode"
    :primary-pills="cuisineTabs"
    :primary-active-key="typeFilter"
    primary-all-label="Tất cả"
    :primary-all-count="facets ? facets.total : null"
    primary-aria-label="Lọc theo phân loại"
    primary-scroll-prev-label="Cuộn phân loại sang trái"
    primary-scroll-next-label="Cuộn phân loại sang phải"
    :sub-pills="subBucketOptions"
    :sub-active-key="subBucket"
    :active-filters="activeFilters"
    :active-filter-count="activeFilterCount"
    results-aria-label="Danh sách món ngon và đặc sản"
    results-heading="Danh sách ẩm thực và quán ăn"
    results-section-key="results"
    :entities="entities"
    :total="total"
    :page="page"
    :per-page="perPage"
    :status="status"
    :fetch-error="fetchError"
    error-title="Không thể tải dữ liệu ẩm thực"
    error-message="Kết nối đang chậm. Vui lòng thử tải lại trang."
    empty-title="Không tìm thấy món ăn phù hợp"
    empty-message="Thử đổi từ khóa hoặc chọn phân loại khác."
    :build-page-to="buildPageTo"
    @update:search-value="qInput = $event"
    @apply-query="applyQueryNow"
    @update:sort-by="setSort"
    @update:view-mode="viewMode = $event"
    @select-primary="setType"
    @select-sub="setSubBucket"
    @clear-filters="clearFilters"
    @refresh="refresh()"
    @update:page="setPage"
    @update:per-page="setPerPage"
    @results-el="gridSection = $event"
  >
    <template #item="{ entity }">
      <EntityCard :entity="entity" />
    </template>
    <template #empty-actions>
      <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
      <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="gift" aria-hidden="true" /> Đặc sản OCOP</NuxtLink>
      <NuxtLink to="/theo-mua" class="btn btn-outline"><IconLine name="calendar" aria-hidden="true" /> Xem theo mùa</NuxtLink>
    </template>
  </CatalogPageShell>
</template>

<script setup lang="ts">
import { PROVINCE_CONFIG, PROVINCE_DEFAULT_OG } from '~/utils/provinceConfig'
import CatalogPageShell, { type CatalogActiveFilter } from '~/components/CatalogPageShell.vue'

useReveal()
const CUISINE_TYPES = ['dish', 'restaurant', 'cafe', 'product'] as const
const CUISINE_LABELS: Record<string, string> = {
  dish: 'Món ăn địa phương',
  restaurant: 'Quán ăn tiêu biểu',
  cafe: 'Quán cà phê',
  product: 'Đặc sản làm quà',
}

const gridSection = ref<HTMLElement | null>(null)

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
  key: 'am-thuc',
  allowedTypes: CUISINE_TYPES,
  allowSeasonQuery: false,
  scrollTargetRef: gridSection,
})

const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)

function clearSearchQuery() {
  qInput.value = ''
  applyQueryNow()
}

const activeFilters = computed<CatalogActiveFilter[]>(() => {
  const chips: CatalogActiveFilter[] = []
  if (debouncedQ.value) {
    chips.push({ key: 'q', label: `Tìm: “${debouncedQ.value}”`, ariaLabel: 'Xóa từ khóa', onRemove: clearSearchQuery })
  }
  if (typeFilter.value !== 'all') {
    chips.push({ key: 'type', label: CUISINE_LABELS[typeFilter.value] || typeFilter.value, ariaLabel: 'Bỏ lọc phân loại', onRemove: () => setType('all') })
  }
  if (subBucket.value !== 'all') {
    chips.push({ key: 'sub', label: activeSubLabel.value, ariaLabel: 'Bỏ lọc nhóm chi tiết', onRemove: () => setSubBucket('all') })
  }
  return chips
})

const cuisineTabs = computed(() =>
  CUISINE_TYPES.map((t) => {
    const count = facets.value?.by_type ? Number(facets.value.by_type[t] || 0) : null
    return {
      key: t,
      label: CUISINE_LABELS[t] || t,
      count,
    }
  }).filter(item => item.count === null || item.count > 0 || typeFilter.value === item.key),
)

const mapHref = computed(() =>
  typeFilter.value !== 'all'
    ? `/ban-do?type=${encodeURIComponent(typeFilter.value)}`
    : '/ban-do?type=restaurant',
)

const culinaryTitle = `Ẩm thực ${PROVINCE_CONFIG.identity.provinceName}: Món ngon và đặc sản địa phương | ${PROVINCE_CONFIG.identity.brandName}`
const culinaryOgTitle = `Ẩm thực ${PROVINCE_CONFIG.identity.provinceName} | ${PROVINCE_CONFIG.identity.brandName}`
const culinaryDesc = PROVINCE_CONFIG.home.culinaryTrail.subtitle

useSeoMeta({
  title: culinaryTitle,
  description: culinaryDesc,
  ogTitle: culinaryOgTitle,
  ogDescription: culinaryDesc,
  ogType: 'website',
  ogUrl: () => canonicalUrl('/am-thuc'),
  ogImage: PROVINCE_DEFAULT_OG,
  ogImageAlt: culinaryTitle,
  twitterCard: 'summary_large_image',
  twitterTitle: culinaryOgTitle,
  twitterDescription: culinaryDesc,
  twitterImage: PROVINCE_DEFAULT_OG,
  twitterImageAlt: culinaryTitle,
})

const schemaGraph = computed(() => omitGraphFaq(omitGraphBreadcrumb(buildCuisineCatalogSchemaGraph({
  items: entities.value.map(e => ({ id: e.id, name: e.name, summary: e.summary, type: e.type })),
  totalCount: total.value || entities.value.length,
  canonicalUrl: canonicalUrl('/am-thuc'),
  faqs: CUISINE_CATALOG_FAQS,
}))))

useHead({
  link: [{ rel: 'canonical', href: canonicalUrl('/am-thuc') }],
  script: computed(() => [{
    key: 'site-website-jsonld',
    type: 'application/ld+json',
    innerHTML: safeJsonLd(schemaGraph.value),
  }]),
})
</script>
