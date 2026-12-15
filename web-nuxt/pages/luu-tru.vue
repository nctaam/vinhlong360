<template>
  <section class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Lưu trú' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title', 'Lưu trú Vĩnh Long') }}</h1>
      <p>{{ pc('hero_subtitle', 'Homestay nhà vườn, khu nghỉ dưỡng ven sông và khách sạn tại Vĩnh Long.') }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc nơi lưu trú">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="q"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm nơi lưu trú, homestay, khách sạn…"
            aria-label="Tìm nơi lưu trú"
          />
        </div>
        <div v-if="areaFilterOptions.length > 2" class="catalog-filter-controls">
          <select v-model="areaFilter" class="catalog-select" aria-label="Lọc theo khu vực">
            <option v-for="opt in areaFilterOptions" :key="opt.key" :value="opt.key">{{ opt.label }}</option>
          </select>
        </div>
        <div class="catalog-sticky-trailing">
          <p class="catalog-result-count" aria-live="polite">{{ filtered.length }} nơi lưu trú</p>
          <button v-if="activeFilterCount > 0" type="button" class="catalog-reset-btn" @click="clearFilters">
            <IconLine name="x" aria-hidden="true" /> Đặt lại
          </button>
        </div>
      </div>
    </section>

    <section ref="gridSection" class="catalog-results block" aria-label="Danh sách lưu trú">
      <EmptyState v-if="fetchError" tone="error" icon-name="alert-triangle" title="Không thể tải dữ liệu" message="Kết nối đang chậm. Vui lòng thử tải lại trang." hint="Nếu vẫn chưa tải được, vui lòng thử lại sau ít phút.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refreshNuxtData('catalog-accommodation')">Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="!data" :count="6" />
      <div v-else-if="filtered.length" class="grid">
        <EntityCard v-for="e in filtered" :key="e.id" :entity="e" />
      </div>
      <EmptyState v-else icon-name="home" title="Chưa thấy nơi ở phù hợp" message="Thử đổi từ khóa tìm kiếm.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters()"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/du-lich" class="btn btn-outline">Khám phá du lịch</NuxtLink>
        </template>
      </EmptyState>
    </section>

    <CatalogFaqAccordion
      :items="STAY_CATALOG_FAQS"
      title="Hỏi đáp lưu trú &amp; homestay Vĩnh Long"
      kicker="Hỏi đáp"
    />
  </section>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { AREA_META, CURRENT_AREA_META } from '~/composables/useConstants'
import { STAY_CATALOG_FAQS } from '~/composables/useSeoHelpers'

useReveal()
const { f: pc } = usePageContent('luu_tru')

const q = ref('')
const areaFilter = ref('all')
const gridSection = ref<HTMLElement | null>(null)
useFilterUrl({ vung: areaFilter }, { vung: 'all' })

// Các loại hình lưu trú — story tiles extracted from existing editorial guidance.
// made visible as story tiles instead of buried in prose (concept §3/§11).
// Copy extracted from the page's own existing editorial paragraphs — no new
// research, just re-formatted from paragraph to card, per concept feasibility note.
const stayTypes = [
  {
    key: 'homestay',
    kicker: 'HOMESTAY NHÀ VƯỜN',
    title: 'Ngủ giữa cây trái',
    body: 'Chủ nhà là nông dân, đưa bạn đi thăm vườn, chèo xuồng, nấu ăn cùng. Nhiều nơi phải đi thêm một đoạn đò hoặc xuồng mới tới.',
    persona: 'ngủ giữa vườn, ăn cơm chủ nhà nấu, không phiền đường xa',
    price: 'Thường 200.000-500.000đ/đêm, có bữa sáng',
    coverSrc: '/img/spread/cu-lao-an-binh-640.webp',
  },
  {
    key: 'resort',
    kicker: 'RESORT SINH THÁI',
    title: 'Nghỉ dưỡng ven sông',
    body: 'Hồ bơi, spa và nhà hàng cùng khu bungalow mái lá nhìn ra kênh rạch.',
    persona: 'nghỉ dưỡng thong thả mà vẫn thấy sông',
    price: 'Thường 800.000-2.000.000đ/đêm',
    coverSrc: '/img/spread/song-nuoc-640.webp',
  },
  {
    key: 'hotel',
    kicker: 'KHÁCH SẠN PHỐ',
    title: 'Tiện di chuyển',
    body: 'Tập trung ở trung tâm các đô thị Vĩnh Long, Bến Tre, Trà Vinh (trước 7-2025), gần chợ và bến xe.',
    persona: 'đi công việc hoặc chỉ ghé qua một đêm',
    price: 'Thường 150.000-600.000đ/đêm',
    coverSrc: '/img/cat-luu-tru.webp',
  },
]

const { data, error: fetchError } = await useAsyncData('catalog-accommodation', () =>
  apiFetch<{ entities: Entity[] }>('/api/entities?type=accommodation&limit=200')
)

const allEntities = computed(() => {
  const raw = data.value
  if (!raw) return []
  return raw.entities || []
})

const areaCounts = computed(() =>
  Object.entries(CURRENT_AREA_META)
    .map(([key, meta]) => ({
      key,
      name: meta.name,
      count: allEntities.value.filter((e: Entity) => entityMatchesAreaScope(e, key)).length,
    }))
    .filter(item => item.count > 0)
)

// FilterChips options for the grid's area filter (single-select, mirrors du-lich.vue's typeFilterOptions pattern)
const areaFilterOptions = computed(() => [
  { key: 'all', label: 'Tất cả khu vực' },
  ...Object.entries(CURRENT_AREA_META).map(([key, meta]) => ({ key, label: meta.name })),
])

const featured = computed(() => {
  return allEntities.value
    .filter((e: Entity) => e.images?.length)
    .slice(0, 6)
})

const activeFilterCount = computed(() => {
  let n = 0
  if (areaFilter.value !== 'all') n++
  if (q.value.trim()) n++
  return n
})

function clearFilters() {
  areaFilter.value = 'all'
  q.value = ''
}

const filtered = computed(() => {
  let list = allEntities.value

  if (areaFilter.value !== 'all') {
    list = list.filter((e: Entity) => entityMatchesAreaScope(e, areaFilter.value))
  }

  if (q.value.trim()) {
    const query = q.value.toLowerCase()
    list = list.filter((e: Entity) =>
      (e.name || '').toLowerCase().includes(query) ||
      (e.summary || '').toLowerCase().includes(query) ||
      (e.place_name || '').toLowerCase().includes(query)
    )
  }

  return list
})

useSeoMeta({
  ogType: 'website',
  title: () => pc('seo_title') || 'Lưu trú Tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025) — vinhlong360',
  description: () => pc('seo_description') || 'Homestay, nhà vườn, khách sạn và nơi nghỉ ở Vĩnh Long.',
  ogTitle: () => pc('og_title') || 'Lưu trú — vinhlong360',
  ogDescription: () => pc('og_description') || 'Tìm chỗ ở phù hợp cho chuyến đi Vĩnh Long.',
  ogUrl: () => canonicalUrl('/luu-tru'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/luu-tru')
  const schemaGraph = omitGraphBreadcrumb(buildStayCatalogSchemaGraph({
    items: allEntities.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      place_name: e.place_name,
      type: e.type,
    })),
    totalCount: allEntities.value.length,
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

<style scoped>
/* Clean Utility v4.0 styles shared via catalog.css */
</style>
