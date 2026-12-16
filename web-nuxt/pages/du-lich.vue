<template>
  <div class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Du lịch' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title', 'Du lịch Vĩnh Long') }}</h1>
      <p>{{ pc('hero_subtitle', 'Điểm tham quan, di tích lịch sử, thiên nhiên sông nước, làng nghề và trải nghiệm tại Vĩnh Long.') }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc điểm du lịch">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="qInput"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm điểm tham quan, di tích, làng nghề…"
            aria-label="Tìm kiếm du lịch"
            @keyup.enter="applyQueryNow"
          />
        </div>
        <button
          type="button"
          class="catalog-mobile-filter-toggle"
          :aria-expanded="mobileFiltersOpen"
          aria-controls="du-lich-secondary-filters"
          @click="mobileFiltersOpen = !mobileFiltersOpen"
        >
          <IconLine name="sliders" aria-hidden="true" />
          <span>Lọc</span>
          <span v-if="activeFilterCount > 0" class="catalog-filter-badge">{{ activeFilterCount }}</span>
        </button>
        <div id="du-lich-secondary-filters" :class="['catalog-sticky-secondary', { 'is-open': mobileFiltersOpen }]">
          <div class="catalog-filter-controls">
            <select
              :value="seasonFilter"
              class="catalog-select"
              aria-label="Lọc theo thời điểm"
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
            <p class="catalog-result-count" aria-live="polite">{{ total }} kết quả</p>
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
              :key="t.key"
              type="button"
              :class="['catalog-cat-pill', { active: typeFilter === t.key }]"
              :aria-pressed="typeFilter === t.key"
              @click="setType(typeFilter === t.key ? 'all' : t.key)"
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
            <span class="afl-text">{{ TYPE_META[typeFilter]?.label || typeFilter }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc loại hình" @click="setType('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="subBucket !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeSubLabel }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc nhóm chi tiết" @click="setSubBucket('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="seasonFilter !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeSeasonLabel }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc thời điểm" @click="setSeason('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <button type="button" class="afl-clear-all" @click="clearFilters">Xóa tất cả</button>
        </div>
      </div>
    </section>

    <section ref="gridSection" class="catalog-results block" data-catalog-section="results" aria-label="Danh sách điểm đến">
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
      :items="TOURISM_CATALOG_FAQS"
      title="Câu hỏi thường gặp về du lịch Vĩnh Long"
      kicker="Hỏi đáp"
    />
  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { TYPE_META, TOURISM_TYPES } from '~/composables/useConstants'
import { TOURISM_CATALOG_FAQS } from '~/composables/useSeoHelpers'
import type { CatalogSortOption } from '~/composables/useCategoryCatalogPagination'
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
  syncAllRails()
  window.addEventListener('online', updateCatalogConnectivity)
  window.addEventListener('offline', updateCatalogConnectivity)
  window.addEventListener('resize', syncAllRails, { passive: true })
})
watch([subBucketOptions, facets, mobileFiltersOpen], () => { nextTick(syncAllRails) })

onBeforeUnmount(() => {
  window.removeEventListener('online', updateCatalogConnectivity)
  window.removeEventListener('offline', updateCatalogConnectivity)
  window.removeEventListener('resize', syncAllRails)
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

const seasonFilterOptions = [
  { key: 'all', label: 'Tất cả' },
  ...Array.from({ length: 12 }, (_, i) => ({ key: String(i + 1), label: `Tháng ${i + 1}` })),
  { key: 'flood', label: 'Mùa nước nổi' },
]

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
  const schemaGraph = omitGraphBreadcrumb(buildTourismCatalogSchemaGraph({
    items: entities.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      type: e.type,
    })),
    totalCount: total.value || entities.value.length,
    currentMonth: currentMonthNumber,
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
