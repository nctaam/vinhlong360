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
          <p class="catalog-result-count" aria-live="polite">{{ total }} món &amp; quán</p>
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

      <div class="catalog-pill-rails">
        <div class="horizontal-pill-scroller" role="group" aria-label="Lọc theo phân loại">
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

        <div v-if="subBucketOptions.length" class="horizontal-pill-scroller catalog-sub-pills" role="group" aria-label="Lọc theo nhóm chi tiết">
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
      </div>
    </section>

    <section ref="gridSection" class="catalog-results block" data-catalog-section="results" aria-label="Danh sách món ngon và đặc sản">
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
          <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="gift" /> Đặc sản &amp; OCOP</NuxtLink>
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

    <CatalogFaqAccordion
      :items="CUISINE_CATALOG_FAQS"
      :title="`Câu hỏi thường gặp về ẩm thực ${PROVINCE_CONFIG.identity.provinceName}`"
    />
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

const culinaryTitle = `Ẩm thực ${PROVINCE_CONFIG.identity.provinceName} — Đặc sản và món ngon địa phương`
const culinaryDesc = PROVINCE_CONFIG.home.culinaryTrail.subtitle

useSeoMeta({
  title: culinaryTitle,
  description: culinaryDesc,
  ogTitle: culinaryTitle,
  ogDescription: culinaryDesc,
  ogType: 'website',
  ogUrl: () => canonicalUrl('/am-thuc'),
  ogImage: PROVINCE_DEFAULT_OG,
  ogImageAlt: culinaryTitle,
  twitterCard: 'summary_large_image',
  twitterTitle: culinaryTitle,
  twitterDescription: culinaryDesc,
  twitterImage: PROVINCE_DEFAULT_OG,
  twitterImageAlt: culinaryTitle,
})

const schemaGraph = computed(() => buildCuisineCatalogSchemaGraph({
  items: entities.value.map(e => ({ id: e.id, name: e.name, summary: e.summary, type: e.type })),
  totalCount: total.value || entities.value.length,
  canonicalUrl: canonicalUrl('/am-thuc'),
  faqs: CUISINE_CATALOG_FAQS,
}))

useHead({
  link: [{ rel: 'canonical', href: canonicalUrl('/am-thuc') }],
  script: computed(() => [{
    key: 'site-website-jsonld',
    type: 'application/ld+json',
    innerHTML: safeJsonLd(schemaGraph.value),
  }]),
})
</script>
