<template>
  <div class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Sản phẩm' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title', 'Đặc sản & Sản phẩm địa phương') }}</h1>
      <p>{{ marketSubtitle }}</p>
    </header>

    <section ref="gridSection" class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc đặc sản">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="qInput"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm đặc sản, trái cây, quà quê…"
            aria-label="Tìm sản phẩm"
            @keyup.enter="applyQueryNow"
          />
        </div>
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
          <button
            type="button"
            :class="['catalog-reset-btn', { active: ocopOnlyFlag }]"
            :aria-pressed="ocopOnlyFlag"
            @click="setOcopOnly(!ocopOnlyFlag)"
          >
            <IconLine name="star" aria-hidden="true" /> Chỉ OCOP
          </button>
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
          <p class="catalog-result-count" aria-live="polite">{{ total }} sản phẩm</p>
          <button v-if="activeFilterCount > 0" type="button" class="catalog-reset-btn" @click="clearFilters">
            <IconLine name="x" aria-hidden="true" /> Đặt lại
          </button>
          <NuxtLink to="/ban-do?type=product" class="catalog-map-link">
            <IconLine name="map" aria-hidden="true" />
            <span>Bản đồ</span>
          </NuxtLink>
          <div class="view-toggle" role="group" aria-label="Chế độ hiển thị">
            <button type="button" :class="['vt-btn', { active: viewMode === 'grid' }]" :aria-pressed="viewMode === 'grid'" title="Dạng lưới" aria-label="Dạng lưới" @click="viewMode = 'grid'"><IconLine name="layout-dashboard" aria-hidden="true" /></button>
            <button type="button" :class="['vt-btn', { active: viewMode === 'list' }]" :aria-pressed="viewMode === 'list'" title="Dạng danh sách" aria-label="Dạng danh sách" @click="viewMode = 'list'"><IconLine name="list" aria-hidden="true" /></button>
          </div>
        </div>
      </div>

      <div v-if="subBucketOptions.length" class="catalog-pill-rails">
        <div class="horizontal-pill-scroller catalog-sub-pills" role="group" aria-label="Lọc theo nhóm sản phẩm">
          <button
            type="button"
            :class="['catalog-sub-pill', { active: subBucket === 'all' }]"
            :aria-pressed="subBucket === 'all'"
            @click="setSubBucket('all')"
          >
            <span>Tất cả sản phẩm</span>
            <span v-if="facets" class="catalog-pill-count">({{ facets.total }})</span>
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

    <section class="catalog-results block" aria-label="Danh sách đặc sản">
      <EmptyState v-if="fetchError && !entities.length" icon-name="alert-triangle" title="Không thể tải dữ liệu" message="Không thể kết nối máy chủ. Vui lòng thử tải lại.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refresh()"><IconLine name="repeat" aria-hidden="true" /> Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="status === 'pending' && !entities.length" :count="6" />
      <div v-else-if="entities.length" :class="viewMode === 'list' ? 'list-view' : 'grid'">
        <EntityCard v-for="e in entities" :key="e.id" :entity="e" :season-filter="seasonFilter" />
      </div>
      <EmptyState v-else icon-name="fruit" title="Không tìm thấy sản phẩm" message="Thử chọn tháng khác hoặc bỏ bộ lọc OCOP.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/ocop" class="btn btn-outline"><IconLine name="star" /> OCOP</NuxtLink>
          <NuxtLink to="/du-lich" class="btn btn-outline"><IconLine name="leaf" /> Du lịch</NuxtLink>
          <NuxtLink to="/theo-mua" class="btn btn-outline"><IconLine name="calendar" /> Theo mùa</NuxtLink>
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
      :items="PRODUCT_CATALOG_FAQS"
      title="Câu hỏi thường gặp về đặc sản Vĩnh Long"
      kicker="Hỏi đáp"
    />
  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { inSeason } from '~/composables/useSeason'
import { PRODUCT_CATALOG_FAQS } from '~/composables/useSeoHelpers'
import type { CatalogSortOption } from '~/composables/useCategoryCatalogPagination'

useReveal()
const { f: pc } = usePageContent('san_pham')
const marketSubtitle = computed(() => String(pc('hero_subtitle') || '').replace(/\s*[—–]\s*/g, ', '))
const currentMonth = new Date().getMonth() + 1
const gridSection = ref<HTMLElement | null>(null)

const {
  qInput,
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
  const schemaGraph = omitGraphBreadcrumb(buildProductCatalogSchemaGraph({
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
