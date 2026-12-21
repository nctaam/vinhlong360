<template>
  <CatalogPageShell
    page-key="du-lich"
    root-tag="div"
    root-class="page"
    :breadcrumbs="[{ label: 'Trang chủ', to: '/' }, { label: 'Du lịch' }]"
    :title="pc('hero_title', 'Du lịch Vĩnh Long')"
    :subtitle="pc('hero_subtitle', 'Điểm tham quan, di tích lịch sử, thiên nhiên sông nước, làng nghề và trải nghiệm tại Vĩnh Long.')"
    bar-aria-label="Tìm kiếm và lọc điểm du lịch"
    :search-value="qInput"
    search-placeholder="Tìm điểm tham quan, di tích, làng nghề…"
    search-aria-label="Tìm kiếm du lịch"
    :sort-by="sortBy"
    :season-options="seasonFilterOptions"
    :season-filter="seasonFilter"
    season-aria-label="Lọc theo thời điểm"
    :result-count-text="`${total} kết quả`"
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
    results-aria-label="Danh sách điểm đến"
    results-heading="Danh sách điểm đến du lịch"
    results-section-key="results"
    :entities="entities"
    :total="total"
    :page="page"
    :per-page="perPage"
    :status="status"
    :fetch-error="fetchError"
    :build-page-to="buildPageTo"
    @update:search-value="qInput = $event"
    @apply-query="applyQueryNow"
    @update:sort-by="setSort"
    @update:season-filter="setSeason"
    @update:view-mode="viewMode = $event"
    @select-primary="setType"
    @select-sub="setSubBucket"
    @clear-filters="clearFilters"
    @refresh="refreshCatalog"
    @update:page="setPage"
    @update:per-page="setPerPage"
    @results-el="gridSection = $event"
  >
    <template #results>
      <SkeletonGrid v-if="status === 'pending' && !allEntities.length" :count="6" />
      <EmptyState v-else-if="fetchError && !allEntities.length" icon-name="alert-triangle" tone="error" title="Không thể tải dữ liệu" message="Kết nối đang chậm. Vui lòng thử tải lại.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refreshCatalog"><IconLine name="repeat" aria-hidden="true" /> Thử lại</button>
        </template>
      </EmptyState>
      <PageState
        v-else-if="catalogContinuityState"
        :state="catalogContinuityState"
        :retry="refreshCatalog"
      >
        <div :class="['catalog-result-surface', viewMode === 'list' ? 'list-view' : 'grid']">
          <div
            v-for="e in allEntities"
            :key="e.id"
            class="catalog-result-item"
            :data-entity-contract="catalogEntityContract(e)"
            data-catalog-result
          >
            <EntityCard :entity="e" :season-filter="seasonFilter" />
          </div>
        </div>
      </PageState>
      <div v-else-if="entities.length" :class="['catalog-result-surface', viewMode === 'list' ? 'list-view' : 'grid']">
        <div
          v-for="e in entities"
          :key="e.id"
          class="catalog-result-item"
          :data-entity-contract="catalogEntityContract(e)"
          data-catalog-result
        >
          <EntityCard :entity="e" :season-filter="seasonFilter" />
          <FreshnessLine
            v-if="e.source_freshness?.freshness_status === 'stale'"
            status="stale"
            :updated-label="String(e.source_freshness?.updated_at || '').slice(0, 10)"
          />
        </div>
      </div>
      <EmptyState v-else icon-name="search" title="Không tìm thấy kết quả" message="Thử thay đổi bộ lọc hoặc từ khóa tìm kiếm.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/dia-diem" class="btn btn-outline"><IconLine name="compass" aria-hidden="true" /> Toàn bộ địa điểm</NuxtLink>
          <NuxtLink to="/am-thuc" class="btn btn-outline"><IconLine name="bowl" aria-hidden="true" /> Ẩm thực</NuxtLink>
        </template>
      </EmptyState>
    </template>
  </CatalogPageShell>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { TYPE_META, TOURISM_TYPES } from '~/composables/useConstants'
import CatalogPageShell, { type CatalogActiveFilter } from '~/components/CatalogPageShell.vue'
import PageState from '~/components/public/PageState.vue'

useReveal()
const { f: pc } = usePageContent('du_lich')
const TYPES = TOURISM_TYPES as readonly string[]
const gridSection = ref<HTMLElement | null>(null)
const currentMonthNumber = new Date().getMonth() + 1

const {
  qInput,
  debouncedQ,
  typeFilter,
  subBucket,
  seasonFilter,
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
  setSeason,
  setSort,
  setPage,
  setPerPage,
  clearFilters,
} = await useCategoryCatalogPagination({
  key: 'du-lich',
  asyncDataKey: 'catalog-tourism',
  allowedTypes: TYPES,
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
  if (typeFilter.value !== 'all') {
    chips.push({ key: 'type', label: TYPE_META[typeFilter.value]?.label || typeFilter.value, ariaLabel: 'Bỏ lọc loại hình', onRemove: () => setType('all') })
  }
  if (subBucket.value !== 'all') {
    chips.push({ key: 'sub', label: activeSubLabel.value, ariaLabel: 'Bỏ lọc nhóm chi tiết', onRemove: () => setSubBucket('all') })
  }
  if (seasonFilter.value !== 'all') {
    chips.push({ key: 'season', label: activeSeasonLabel.value, ariaLabel: 'Bỏ lọc thời điểm', onRemove: () => setSeason('all') })
  }
  return chips
})

const catalogOnline = ref(true)
const lastSuccessfulCatalog = ref<Entity[]>([])
watch(entities, (value) => {
  if (value.length) lastSuccessfulCatalog.value = value
}, { immediate: true })

const allEntities = computed(() => {
  if (entities.value.length) return entities.value
  return fetchError.value ? lastSuccessfulCatalog.value : []
})

const catalogContinuityState = computed(() => {
  if (!allEntities.value.length) return null
  if (!catalogOnline.value) return { kind: 'offline' as const, cached: allEntities.value }
  if (fetchError.value) return { kind: 'partial' as const, data: allEntities.value, failedPanels: ['catalog'] }
  return null
})

const refreshCatalog = () => refresh()

function updateCatalogConnectivity() {
  if (!import.meta.client) return
  catalogOnline.value = navigator.onLine
}

onMounted(() => {
  updateCatalogConnectivity()
  window.addEventListener('online', updateCatalogConnectivity)
  window.addEventListener('offline', updateCatalogConnectivity)
})

onBeforeUnmount(() => {
  window.removeEventListener('online', updateCatalogConnectivity)
  window.removeEventListener('offline', updateCatalogConnectivity)
})

const typeChips = computed(() =>
  TYPES.map((t) => {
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

function hasCatalogMedia(entity: Entity): boolean {
  return Boolean(
    entity.image_descriptor?.url
    || entity.image_descriptors?.some(descriptor => descriptor.url)
    || entity.images?.some(Boolean)
    || entity.image_urls?.some(Boolean)
    || entity.image,
  )
}

function catalogEntityContract(entity: Entity): 'entity-row' | 'entity-tile' {
  return viewMode.value === 'grid' && hasCatalogMedia(entity) ? 'entity-tile' : 'entity-row'
}

useSeoMeta({
  title: () => pc('seo_title'),
  description: () => pc('seo_description'),
  ogTitle: () => pc('og_title'),
  ogDescription: () => pc('og_description'),
  ogUrl: canonicalUrl('/du-lich'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/du-lich')
  const schemaGraph = omitGraphFaq(omitGraphBreadcrumb(buildTourismCatalogSchemaGraph({
    items: entities.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      type: e.type,
    })),
    totalCount: total.value || entities.value.length,
    currentMonth: currentMonthNumber,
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
