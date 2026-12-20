<template>
  <section class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Ẩm thực' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>Ẩm thực {{ PROVINCE_CONFIG.identity.provinceName }}</h1>
      <p>{{ PROVINCE_CONFIG.home.culinaryTrail.subtitle }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc ẩm thực">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="qInput"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm bún nước lèo, bánh xèo, quán ăn, cà phê, đặc sản…"
            aria-label="Tìm kiếm món ăn"
            @keyup.enter="applyQueryNow"
          />
        </div>
        <button
          type="button"
          class="catalog-mobile-filter-toggle"
          :aria-expanded="mobileFiltersOpen"
          aria-controls="am-thuc-secondary-filters"
          @click="mobileFiltersOpen = !mobileFiltersOpen"
        >
          <IconLine name="sliders" aria-hidden="true" />
          <span>Lọc</span>
          <span v-if="activeFilterCount > 0" class="catalog-filter-badge">{{ activeFilterCount }}</span>
        </button>
        <div id="am-thuc-secondary-filters" :class="['catalog-sticky-secondary', { 'is-open': mobileFiltersOpen }]">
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
            <p class="catalog-result-count" aria-live="polite">{{ total }} món và quán</p>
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
          <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn phân loại sang trái" @click="scrollRail($event, -240)">
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div class="horizontal-pill-scroller" role="group" aria-label="Lọc theo phân loại" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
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
              v-for="t in cuisineTabs"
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
          <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn phân loại sang phải" @click="scrollRail($event, 240)">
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
            <span class="afl-text">{{ CUISINE_LABELS[typeFilter] || typeFilter }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc phân loại" @click="setType('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="subBucket !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeSubLabel }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc nhóm chi tiết" @click="setSubBucket('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <button type="button" class="afl-clear-all" @click="clearFilters">Xóa tất cả</button>
        </div>
      </div>
    </section>

    <section ref="gridSection" class="catalog-results block" data-catalog-section="results" aria-label="Danh sách món ngon và đặc sản">
      <h2 class="sr-only">Danh sách ẩm thực và quán ăn</h2>
      <EmptyState v-if="fetchError && !entities.length" tone="error" icon-name="alert-triangle" title="Không thể tải dữ liệu ẩm thực" message="Kết nối đang chậm. Vui lòng thử tải lại trang.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refresh()">Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="status === 'pending' && !entities.length" :count="6" />
      <div
        v-else-if="entities.length"
        :class="viewMode === 'list' ? 'list-view' : 'grid'"
      >
        <EntityCard v-for="e in entities" :key="e.id" :entity="e" />
      </div>
      <EmptyState v-else icon-name="search" title="Không tìm thấy món ăn phù hợp" message="Thử đổi từ khóa hoặc chọn phân loại khác.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="gift" /> Đặc sản OCOP</NuxtLink>
          <NuxtLink to="/theo-mua" class="btn btn-outline"><IconLine name="calendar" /> Xem theo mùa</NuxtLink>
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
  </section>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { PROVINCE_CONFIG, PROVINCE_DEFAULT_OG } from '~/utils/provinceConfig'
import type { CatalogSortOption } from '~/composables/useCategoryCatalogPagination'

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

const culinaryTitle = `Ẩm thực ${PROVINCE_CONFIG.identity.provinceName}: Món ngon và đặc sản địa phương | vinhlong360`
const culinaryOgTitle = `Ẩm thực ${PROVINCE_CONFIG.identity.provinceName} | vinhlong360`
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
