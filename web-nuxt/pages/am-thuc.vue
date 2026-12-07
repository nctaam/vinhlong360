<template>
  <section class="page" data-color-system="tri-region-v1" data-page-recipe="culinary" data-material-accent="amber">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Ẩm thực' }]" :json-ld="true" />

    <!-- Hero — Culinary Editorial -->
    <section class="wake-hero cat-dish" :aria-label="`Ẩm thực ${PROVINCE_CONFIG.identity.provinceName}`">
      <div class="wake-hero-inner">
        <p class="wake-hero-eyebrow">{{ PROVINCE_CONFIG.identity.provinceFullName.toUpperCase() }} · ẨM THỰC ĐỊA PHƯƠNG &amp; ĐẶC SẢN MIỆT VƯỜN</p>
        <h1 class="wake-hero-title">Ẩm thực sông nước {{ PROVINCE_CONFIG.identity.provinceName }}</h1>
        <p class="wake-hero-sub">{{ PROVINCE_CONFIG.home.culinaryTrail.subtitle }}</p>
      </div>
      <div v-if="allEntities.length" class="wake-hero-stats">
        <div class="stat-item">
          <CountUp :value="allEntities.length" class="stat-num" />
          <span class="stat-label">món &amp; đặc sản</span>
        </div>
        <div v-if="dishCount" class="stat-item">
          <CountUp :value="dishCount" class="stat-num" />
          <span class="stat-label">món ăn địa phương</span>
        </div>
        <div v-if="productCount" class="stat-item">
          <CountUp :value="productCount" class="stat-num" />
          <span class="stat-label">đặc sản làm quà</span>
        </div>
        <div v-if="restaurantCount" class="stat-item">
          <CountUp :value="restaurantCount" class="stat-num" />
          <span class="stat-label">quán ăn tiêu biểu</span>
        </div>
      </div>
    </section>

    <!-- Catalog Results Block (Visual-first discovery directly under Hero) -->
    <section ref="gridSection" class="catalog-results block reveal" data-catalog-section="results" aria-label="Duyệt danh bạ ẩm thực">
      <div class="controls">
        <!-- Search row -->
        <div class="search-row">
          <input
            v-model="q"
            type="search"
            class="search-input"
            placeholder="Tìm bún nước lèo, bánh xèo, cá linh, đặc sản…"
            aria-label="Tìm kiếm món ăn"
          />
          <button
            v-if="q"
            type="button"
            class="btn-clear tactile-pill"
            aria-label="Xóa từ khóa"
            @click="q = ''"
          >
            <IconLine name="x" aria-hidden="true" />
          </button>
        </div>

        <!-- Type filter pills (tactile pills >= 44x44px) -->
        <div class="chip-row wrap-mobile" role="group" aria-label="Lọc theo phân loại">
          <button
            type="button"
            :class="['chip tactile-pill', { active: typeFilter === 'all' }]"
            :aria-pressed="typeFilter === 'all'"
            @click="typeFilter = 'all'"
          >
            Tất cả món
          </button>
          <button
            type="button"
            :class="['chip tactile-pill', { active: typeFilter === 'dish' }]"
            :aria-pressed="typeFilter === 'dish'"
            @click="typeFilter = 'dish'"
          >
            <IconLine name="bowl" /> Món ăn địa phương
          </button>
          <button
            type="button"
            :class="['chip tactile-pill', { active: typeFilter === 'product' }]"
            :aria-pressed="typeFilter === 'product'"
            @click="typeFilter = 'product'"
          >
            <IconLine name="gift" /> Đặc sản làm quà
          </button>
          <button
            v-if="restaurantCount"
            type="button"
            :class="['chip tactile-pill', { active: typeFilter === 'restaurant' }]"
            :aria-pressed="typeFilter === 'restaurant'"
            @click="typeFilter = 'restaurant'"
          >
            <IconLine name="coffee" /> Quán ăn tiêu biểu
          </button>
        </div>

        <!-- Active filter ledger -->
        <div v-if="activeFilterCount > 0" class="active-filter-ledger" role="region" aria-label="Bộ lọc đang áp dụng">
          <span class="afl-heading">Đang lọc:</span>
          <div class="afl-chips">
            <span v-if="q.trim()" class="afl-chip">
              <span class="afl-text">Tìm: “{{ q.trim() }}”</span>
              <button type="button" class="afl-remove" aria-label="Xóa từ khóa" @click="q = ''"><IconLine name="x" aria-hidden="true" /></button>
            </span>
            <span v-if="typeFilter !== 'all'" class="afl-chip">
              <span class="afl-text">{{ activeTypeLabel }}</span>
              <button type="button" class="afl-remove" aria-label="Bỏ lọc loại" @click="typeFilter = 'all'"><IconLine name="x" aria-hidden="true" /></button>
            </span>
            <button type="button" class="afl-clear-all" @click="clearFilters">Xóa tất cả</button>
          </div>
        </div>
      </div>

      <!-- Result meta and view mode toggle -->
      <div class="result-bar">
        <p class="result-meta" aria-live="polite">{{ filtered.length }} món ngon & đặc sản</p>
        <div class="view-toggle" role="group" aria-label="Chế độ hiển thị">
          <button type="button" :class="['vt-btn tactile-pill', { active: viewMode === 'grid' }]" :aria-pressed="viewMode === 'grid'" @click="viewMode = 'grid'" title="Dạng lưới" aria-label="Dạng lưới"><IconLine name="layout-dashboard" aria-hidden="true" /></button>
          <button type="button" :class="['vt-btn tactile-pill', { active: viewMode === 'list' }]" :aria-pressed="viewMode === 'list'" @click="viewMode = 'list'" title="Dạng danh sách" aria-label="Dạng danh sách"><IconLine name="list" aria-hidden="true" /></button>
        </div>
      </div>

      <!-- Result States -->
      <EmptyState v-if="fetchError" tone="error" icon-name="alert-triangle" title="Không thể tải dữ liệu ẩm thực" message="Kết nối mạng đang chập chờn. Bạn thử tải lại một lần nữa nhé.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refreshNuxtData('catalog-cuisine')">Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="!data" :count="6" />
      <div
        v-else-if="filtered.length"
        :class="viewMode === 'list' ? 'list-view' : 'grid grid--asymmetric cuisine-grid'"
        role="list"
        aria-label="Danh sách món ẩm thực"
      >
        <template v-for="(e, i) in visible" :key="e.id">
          <div v-if="i > 0 && i % 9 === 0" class="cuisine-divider reveal" role="presentation" aria-hidden="true">
            <span class="cuisine-divider-label">Gợi ý thêm · {{ dividerFact(i) }}</span>
          </div>
          <EntityCard :entity="e" color-recipe="tri-region-v1" />
        </template>
      </div>
      <EmptyState v-else icon-name="search" title="Không tìm thấy món ăn phù hợp" message="Thử thay đổi từ khóa hoặc phân loại món xem sao nhé.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="gift" /> Đặc sản & OCOP</NuxtLink>
          <NuxtLink to="/theo-mua" class="btn btn-outline"><IconLine name="calendar" /> Xem theo mùa</NuxtLink>
        </template>
      </EmptyState>

      <!-- Load more button -->
      <button
        v-if="filtered.length && visibleCount < filtered.length"
        type="button"
        class="btn btn-ghost catalog-more tactile-pill"
        @click="visibleCount += PAGE_SIZE"
      >
        {{ loadMoreLabel }}
        <IconLine name="arrow-down" class="cuisine-more-icon" />
      </button>
    </section>

    <!-- Signature Dishes Triad (Editorial context below results) -->
    <section class="block band reveal">
      <div class="sediment-head">
        <h2>{{ PROVINCE_CONFIG.home.culinaryTrail.title }}</h2>
      </div>
      <div class="cuisine-triad">
        <NuxtLink v-for="dish in signatureHighlights" :key="dish.id" :to="dish.to" class="cuisine-tile">
          <div class="cuisine-tile-media">
            <img :src="dish.coverSrc" :alt="dish.name" loading="lazy" decoding="async" width="360" height="225" />
          </div>
          <p class="cuisine-tile-kicker">{{ dish.origin }}</p>
          <h3 class="cuisine-tile-title">{{ dish.name }}</h3>
          <p class="cuisine-tile-body">{{ dish.reputableVenue }}</p>
          <p class="cuisine-tile-tag">{{ dish.priceRange }}</p>
        </NuxtLink>
      </div>
    </section>

    <!-- Editorial Prose -->
    <section v-once class="page-article reveal">
      <div class="sediment-head"><h2>Nét riêng ẩm thực miệt vườn sông nước</h2></div>
      <div class="editorial-body drop-cap">
        <p>Ẩm thực tại tỉnh {{ PROVINCE_CONFIG.identity.provinceName }} thống nhất (với {{ PROVINCE_CONFIG.identity.wardCount }} xã, phường sau sáp nhập) gắn liền với nguồn nguyên liệu theo mùa vụ tại {{ PROVINCE_CONFIG.identity.terroirBasin }}.</p>
      </div>
      <CatalogInterstitial
        :fact="`Ẩm thực ${PROVINCE_CONFIG.identity.provinceName} quy tụ nhiều món ngon và đặc sản truyền thống được tổng hợp và cập nhật thường xuyên.`"
        icon-name="award"
        variant="warm"
        :links="[{ to: '/san-pham', label: 'Xem đặc sản OCOP' }, { to: '/theo-mua', label: 'Ẩm thực theo mùa' }]"
      />
    </section>

    <!-- Visible FAQ matching FAQPage JSON-LD (AEO parity) -->
    <CatalogFaqAccordion
      :items="CUISINE_CATALOG_FAQS"
      :title="`Câu hỏi thường gặp về ẩm thực ${PROVINCE_CONFIG.identity.provinceName}`"
    />

    <!-- Cross-links -->
    <CatalogCrossLinks
      title="Khám phá tiếp theo"
      :links="cuisineCrossLinks"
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

function dividerFact(index: number): string {
  const seen = visible.value.slice(0, index)
  const areasSeen = new Set(seen.map((e: any) => e.placeName || e.place_name).filter(Boolean))
  const pool = Array.from(areasSeen)
  const nth = Math.floor(index / 9)
  if (pool.length) return pool[nth % pool.length] as string
  return `${index} món đã lật qua`
}

const gridSection = ref<HTMLElement | null>(null)
watch([typeFilter, q], () => {
  visibleCount.value = PAGE_SIZE
})
</script>

<style scoped>
/* .wake-hero* shared in assets/css/catalog.css */
.tactile-pill {
  min-height: 44px;
  min-width: 44px;
}

.cuisine-triad {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-6);
  margin-top: var(--space-4);
  padding-block: var(--space-5);
  border-block: 1px solid var(--color-border);
  counter-reset: cuisine-triad;
}

.cuisine-tile {
  position: relative;
  background: transparent;
  border: 0;
  border-inline-start: 1px solid color-mix(in srgb, var(--color-action) 38%, var(--color-border));
  border-radius: 0;
  padding: var(--space-1) 0 var(--space-1) var(--space-5);
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  box-shadow: none;
  color: inherit;
  text-decoration: none;
  counter-increment: cuisine-triad;
  transition: transform .3s var(--ease-out-expo), border-color .3s var(--ease-out);
}

.cuisine-tile:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 4px;
  border-radius: var(--radius-control);
}

.cuisine-tile-media {
  width: 100%;
  aspect-ratio: 16 / 10;
  border-radius: var(--radius-surface);
  overflow: hidden;
  margin-bottom: var(--space-2);
  background: var(--bg-warm);
  border: 1px solid var(--color-border);
}

.cuisine-tile-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transition: transform .45s var(--ease-out-expo);
}

@media (hover: hover) and (pointer: fine) {
  .cuisine-tile:hover .cuisine-tile-media img {
    transform: scale(1.04);
  }
}

.cuisine-tile::before {
  content: counter(cuisine-triad, decimal-leading-zero);
  font-family: var(--font-editorial-display, var(--font-editorial));
  font-style: italic;
  font-size: var(--text-xl);
  line-height: 1;
  color: var(--color-action);
  opacity: 0.72;
}

@media (hover: hover) and (pointer: fine) {
  .cuisine-tile:hover {
    transform: translateX(4px);
    border-inline-start-color: var(--color-action);
  }
}

@media (prefers-reduced-motion: reduce) {
  .cuisine-tile,
  .cuisine-more-icon {
    transition: none;
  }
}

.cuisine-tile-kicker {
  font-size: var(--text-2xs);
  font-weight: var(--weight-bold);
  text-transform: uppercase;
  letter-spacing: var(--tracking-caps);
  color: var(--color-action);
  margin: 0;
}

.cuisine-tile-title {
  font-family: var(--font-editorial);
  font-size: var(--text-lg);
  font-weight: 600;
  line-height: 1.32;
  color: var(--color-text);
  margin: 0;
  overflow-wrap: break-word;
  text-wrap: pretty;
}

.cuisine-tile-body {
  font-size: var(--text-sm);
  line-height: var(--leading-relaxed);
  color: var(--color-text-muted);
  margin: 0;
  flex: 1;
  overflow-wrap: break-word;
  text-wrap: pretty;
}

.cuisine-tile-tag {
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  color: var(--muted);
  margin-top: var(--space-2);
  padding-top: var(--space-2);
  border-top: 1px solid var(--color-border);
  overflow-wrap: break-word;
}

.cuisine-divider {
  grid-column: 1 / -1;
  display: flex;
  align-items: center;
  gap: var(--space-4);
  margin: var(--space-3) 0;
  padding: var(--space-2) 0;
}

.cuisine-divider::before,
.cuisine-divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--color-border);
}

.cuisine-divider-label {
  font-family: var(--font-editorial);
  font-style: italic;
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  white-space: nowrap;
  padding: 0 var(--space-2);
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
