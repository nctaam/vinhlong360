<template>
  <CatalogPageShell
    page-key="dia-diem"
    root-class="page dd-page"
    :breadcrumbs="[{ label: 'Trang chủ', to: '/' }, { label: 'Địa điểm' }]"
    title="Danh bạ địa điểm"
    subtitle="Điểm tham quan, di tích, ẩm thực, lưu trú, đặc sản OCOP và làng nghề tại Vĩnh Long."
    bar-aria-label="Tìm kiếm và lọc địa điểm"
    :search-value="qInput"
    search-placeholder="Tìm địa điểm, quán ăn…"
    search-aria-label="Tìm địa điểm"
    :sort-by="sortBy"
    :sort-options="SORT_OPTIONS"
    :result-count-text="`${total} địa điểm`"
    :show-result-count="status !== 'pending' || entities.length > 0"
    :map-href="mapHref"
    :view-mode="viewMode"
    :primary-pills="typeChips"
    :primary-active-key="typeFilter"
    primary-all-label="Tất cả"
    :primary-all-count="facets ? facets.total : null"
    primary-aria-label="Lọc theo loại hình"
    :sub-pills="subBucketOptions"
    :sub-active-key="subBucket"
    :active-filters="activeFilters"
    :active-filter-count="activeFilterCount"
    results-aria-label="Danh sách địa điểm"
    results-heading="Danh sách địa điểm"
    grid-class="dd-grid"
    :entities="entities"
    :total="total"
    :page="page"
    :per-page="perPage"
    :status="status"
    :fetch-error="fetchError"
    :skeleton-count="9"
    error-title="Không thể tải danh sách"
    error-message="Đã có lỗi khi tải dữ liệu. Vui lòng thử lại."
    error-btn-class="btn btn-primary btn-sm"
    empty-title="Chưa có trong danh bạ"
    :empty-message="emptyMessage"
    :hide-pagination-when-empty="true"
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
    @results-el="gridAnchor = $event"
  >
    <template #item="{ entity }">
      <EntityCard :entity="entity" />
    </template>
    <template #empty-actions>
      <button type="button" class="btn btn-outline btn-sm" @click="clearFilters">Xóa bộ lọc</button>
      <NuxtLink to="/du-lich" class="btn btn-outline btn-sm">Xem mục Du lịch</NuxtLink>
    </template>
  </CatalogPageShell>
</template>

<script setup lang="ts">
import { TYPE_META, CARD_TYPES } from '~/composables/useConstants'
import CatalogPageShell, { type CatalogActiveFilter } from '~/components/CatalogPageShell.vue'

useReveal()
const gridAnchor = ref<HTMLElement | null>(null)
const DIRECTORY_TYPES = CARD_TYPES as readonly string[]
const SORT_OPTIONS = [
  { key: 'relevant', label: 'Mặc định' },
  { key: 'popular', label: 'Phổ biến' },
  { key: 'newest', label: 'Mới nhất' },
  { key: 'name', label: 'Tên A-Z' },
]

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
      key: t,
      label: TYPE_META[t]?.label || t,
      count,
    }
  }).filter(item => item.count === null || item.count > 0 || typeFilter.value === item.key),
)

const mapHref = computed(() =>
  typeFilter.value !== 'all' ? `/ban-do?type=${encodeURIComponent(typeFilter.value)}` : '/ban-do',
)

const activeTypeLabel = computed(() => (typeFilter.value === 'all' ? '' : (TYPE_META[typeFilter.value]?.label || '')))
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
    chips.push({ key: 'type', label: activeTypeLabel.value || typeFilter.value, ariaLabel: 'Bỏ lọc loại hình', onRemove: () => setType('all') })
  }
  if (subBucket.value !== 'all') {
    chips.push({ key: 'sub', label: activeSubLabel.value, ariaLabel: 'Bỏ lọc nhóm chi tiết', onRemove: () => setSubBucket('all') })
  }
  return chips
})

const emptyMessage = computed(() => {
  if (debouncedQ.value) return `Không tìm thấy kết quả cho “${debouncedQ.value}”.`
  return 'Thử bỏ bớt bộ lọc hoặc đổi từ khóa tìm kiếm.'
})

useSeoMeta({
  title: () => activeTypeLabel.value
    ? `${activeTypeLabel.value} | Danh bạ địa điểm | Vĩnh Long 360`
    : 'Danh bạ địa điểm Vĩnh Long | Vĩnh Long 360',
  description: () => 'Khám phá toàn bộ điểm đến, ẩm thực, quán ăn, cà phê, đặc sản OCOP, làng nghề, lưu trú và di tích của tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025).',
  ogTitle: 'Danh bạ địa điểm Vĩnh Long | Vĩnh Long 360',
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
