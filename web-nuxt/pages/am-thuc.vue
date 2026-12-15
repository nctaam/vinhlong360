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
            v-model="q"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm bún nước lèo, bánh xèo, cá linh, đặc sản…"
            aria-label="Tìm kiếm món ăn"
          />
        </div>
        <div class="catalog-filter-controls">
          <select v-model="typeFilter" class="catalog-select" aria-label="Lọc theo phân loại">
            <option value="all">Tất cả món</option>
            <option value="dish">Món ăn địa phương</option>
            <option value="product">Đặc sản làm quà</option>
            <option v-if="restaurantCount" value="restaurant">Quán ăn tiêu biểu</option>
          </select>
        </div>
        <div class="catalog-sticky-trailing">
          <p class="catalog-result-count" aria-live="polite">{{ filtered.length }} món &amp; đặc sản</p>
          <button v-if="activeFilterCount > 0" type="button" class="catalog-reset-btn" @click="clearFilters">
            <IconLine name="x" aria-hidden="true" /> Đặt lại
          </button>
          <div class="view-toggle" role="group" aria-label="Chế độ hiển thị">
            <button type="button" :class="['vt-btn', { active: viewMode === 'grid' }]" :aria-pressed="viewMode === 'grid'" @click="viewMode = 'grid'" title="Dạng lưới" aria-label="Dạng lưới"><IconLine name="layout-dashboard" aria-hidden="true" /></button>
            <button type="button" :class="['vt-btn', { active: viewMode === 'list' }]" :aria-pressed="viewMode === 'list'" @click="viewMode = 'list'" title="Dạng danh sách" aria-label="Dạng danh sách"><IconLine name="list" aria-hidden="true" /></button>
          </div>
        </div>
      </div>
    </section>

    <section ref="gridSection" class="catalog-results block" data-catalog-section="results" aria-label="Danh sách món ngon và đặc sản">
      <EmptyState v-if="fetchError" tone="error" icon-name="alert-triangle" title="Không thể tải dữ liệu ẩm thực" message="Kết nối đang chậm. Vui lòng thử tải lại trang.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refreshNuxtData('catalog-cuisine')">Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="!data" :count="6" />
      <div
        v-else-if="filtered.length"
        :class="viewMode === 'list' ? 'list-view' : 'grid'"
      >
        <EntityCard v-for="e in visible" :key="e.id" :entity="e" />
      </div>
      <EmptyState v-else icon-name="search" title="Không tìm thấy món ăn phù hợp" message="Thử đổi từ khóa hoặc chọn phân loại khác.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="gift" /> Đặc sản &amp; OCOP</NuxtLink>
          <NuxtLink to="/theo-mua" class="btn btn-outline"><IconLine name="calendar" /> Xem theo mùa</NuxtLink>
        </template>
      </EmptyState>

      <button
        v-if="filtered.length && visibleCount < filtered.length"
        type="button"
        class="btn btn-ghost catalog-more"
        @click="visibleCount += PAGE_SIZE"
      >
        {{ loadMoreLabel }}
        <IconLine name="arrow-down" class="cuisine-more-icon" />
      </button>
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

useReveal()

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

const signatureHighlights = PROVINCE_CONFIG.home.culinaryTrail.dishes.slice(0, 3)

const cuisineCrossLinks = computed(() => [
  {
    to: '/san-pham',
    label: 'Đặc sản & OCOP',
    desc: 'Nông sản địa phương, bánh mứt làm quà',
    icon: 'gift',
  },
  {
    to: '/du-lich',
    label: 'Du lịch miệt vườn',
    desc: 'Khám phá cù lao xanh và vườn cây ăn trái',
    icon: 'leaf',
  },
  {
    to: '/theo-mua',
    label: 'Mùa nước nổi',
    desc: 'Đặc sản và con nước mùa lũ sông Cửu Long',
    icon: 'calendar',
  },
  {
    to: '/ban-do',
    label: 'Bản đồ ẩm thực',
    desc: 'Tìm quán ngon và địa điểm ẩm thực gần bạn',
    icon: 'compass',
    noPrefetch: true,
  },
])

const typeFilter = ref('all')
const q = ref('')
const viewMode = ref<'grid' | 'list'>('grid')

const activeFilterCount = computed(() => (typeFilter.value !== 'all' ? 1 : 0) + (q.value.trim() ? 1 : 0))

function clearFilters() {
  typeFilter.value = 'all'
  q.value = ''
}

const { data, error: fetchError } = await useAsyncData('catalog-cuisine', () =>
  apiFetch<{ entities: Entity[]; total?: number }>('/api/entities?type=dish,product,restaurant&limit=500')
)

const allEntities = computed<Entity[]>(() => {
  if (Array.isArray(data.value)) return data.value
  return data.value?.entities || []
})

const dishCount = computed(() => allEntities.value.filter((e: Entity) => e.type === 'dish').length)
const productCount = computed(() => allEntities.value.filter((e: Entity) => e.type === 'product').length)
const restaurantCount = computed(() => allEntities.value.filter((e: Entity) => e.type === 'restaurant').length)

const activeTypeLabel = computed(() => {
  if (typeFilter.value === 'dish') return 'Món ăn địa phương'
  if (typeFilter.value === 'restaurant') return 'Quán ăn tiêu biểu'
  return 'Đặc sản làm quà'
})

const schemaGraph = computed(() => buildCuisineCatalogSchemaGraph({
  items: allEntities.value.map(e => ({ id: e.id, name: e.name, summary: e.summary, type: e.type })),
  totalCount: allEntities.value.length,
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

const filtered = computed(() => {
  let list = allEntities.value
  if (typeFilter.value !== 'all') {
    list = list.filter((e: Entity) => e.type === typeFilter.value)
  }
  if (q.value.trim()) {
    const keyword = q.value.trim().toLowerCase()
    list = list.filter((e: Entity) => {
      const name = (e.name || '').toLowerCase()
      const summary = (e.summary || '').toLowerCase()
      const description = (e.description || '').toLowerCase()
      return name.includes(keyword) || summary.includes(keyword) || description.includes(keyword)
    })
  }
  return list
})

const PAGE_SIZE = 24
const visibleCount = ref(PAGE_SIZE)
const visible = computed(() => filtered.value.slice(0, visibleCount.value))

const loadMoreLabel = computed(() => {
  const remaining = filtered.value.length - visibleCount.value
  if (remaining <= 0) return ''
  return `Xem thêm (${remaining} món còn lại)`
})

const gridSection = ref<HTMLElement | null>(null)
watch([typeFilter, q], () => {
  visibleCount.value = PAGE_SIZE
})
</script>

<style scoped>
.tactile-pill {
  min-height: 44px;
  min-width: 44px;
}

@media (prefers-reduced-motion: reduce) {
  .cuisine-more-icon {
    transition: none;
  }
}

.cuisine-more-icon {
  display: inline-block;
  margin-left: var(--space-1);
  transition: transform var(--duration-fast) var(--ease-out-expo);
}

.catalog-more:hover .cuisine-more-icon {
  transform: translateY(2px);
}
</style>
