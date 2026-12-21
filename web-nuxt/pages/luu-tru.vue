<template>
  <CatalogPageShell
    page-key="luu-tru"
    :breadcrumbs="[{ label: 'Trang chủ', to: '/' }, { label: 'Lưu trú' }]"
    :title="pc('hero_title', 'Lưu trú Vĩnh Long')"
    :subtitle="pc('hero_subtitle', 'Homestay nhà vườn, khu nghỉ dưỡng ven sông và khách sạn tại Vĩnh Long.')"
    bar-aria-label="Tìm kiếm và lọc nơi lưu trú"
    :search-value="qInput"
    search-placeholder="Tìm nơi lưu trú, homestay, khách sạn…"
    search-aria-label="Tìm nơi lưu trú"
    :sort-by="sortBy"
    :result-count-text="`${total} nơi lưu trú`"
    map-href="/ban-do?type=accommodation"
    :view-mode="viewMode"
    :sub-pills="subBucketOptions"
    :sub-active-key="subBucket"
    sub-all-label="Tất cả"
    :sub-all-count="facets ? facets.total : null"
    sub-aria-label="Lọc theo loại hình lưu trú"
    sub-scroll-prev-label="Cuộn loại hình lưu trú sang trái"
    sub-scroll-next-label="Cuộn loại hình lưu trú sang phải"
    :sub-is-secondary="false"
    :active-filters="activeFilters"
    :active-filter-count="activeFilterCount"
    results-aria-label="Danh sách lưu trú"
    results-heading="Danh sách cơ sở lưu trú"
    :entities="orderedEntities"
    :total="total"
    :page="page"
    :per-page="perPage"
    :status="status"
    :fetch-error="fetchError"
    error-message="Kết nối đang chậm. Vui lòng thử tải lại trang."
    error-hint="Nếu vẫn chưa tải được, vui lòng thử lại sau ít phút."
    empty-icon="home"
    empty-title="Chưa thấy nơi ở phù hợp"
    empty-message="Thử đổi từ khóa tìm kiếm hoặc chọn loại lưu trú khác."
    :build-page-to="buildPageTo"
    @update:search-value="qInput = $event"
    @apply-query="applyQueryNow"
    @update:sort-by="setSort"
    @update:view-mode="viewMode = $event"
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
      <button type="button" class="btn btn-outline" @click="clearFilters()"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
      <NuxtLink to="/du-lich" class="btn btn-outline">Khám phá du lịch</NuxtLink>
    </template>
  </CatalogPageShell>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { describeEntityImages } from '~/utils/imageDescriptors'
import CatalogPageShell, { type CatalogActiveFilter } from '~/components/CatalogPageShell.vue'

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

const orderedEntities = computed<Entity[]>(() => {
  if (sortBy.value !== 'relevant' || entities.value.length < 2) return entities.value
  const withPhoto: Entity[] = []
  const withoutPhoto: Entity[] = []
  for (const item of entities.value) {
    if (describeEntityImages(item).some(descriptor => Boolean(descriptor.url))) {
      withPhoto.push(item)
    } else {
      withoutPhoto.push(item)
    }
  }
  return withPhoto.length ? [...withPhoto, ...withoutPhoto] : entities.value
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
  if (subBucket.value !== 'all') {
    chips.push({ key: 'sub', label: activeSubLabel.value, ariaLabel: 'Bỏ lọc loại hình lưu trú', onRemove: () => setSubBucket('all') })
  }
  return chips
})

useSeoMeta({
  ogType: 'website',
  title: () => pc('seo_title') || 'Lưu trú Vĩnh Long | Vĩnh Long 360',
  description: () => pc('seo_description') || 'Homestay, nhà vườn, khách sạn và nơi nghỉ ở Vĩnh Long.',
  ogTitle: () => pc('og_title') || 'Lưu trú Vĩnh Long | Vĩnh Long 360',
  ogDescription: () => pc('og_description') || 'Tìm chỗ ở phù hợp cho chuyến đi Vĩnh Long.',
  ogUrl: () => canonicalUrl('/luu-tru'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/luu-tru')
  const schemaGraph = omitGraphFaq(omitGraphBreadcrumb(buildStayCatalogSchemaGraph({
    items: orderedEntities.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      place_name: e.place_name,
      type: e.type,
    })),
    totalCount: total.value || orderedEntities.value.length,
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
