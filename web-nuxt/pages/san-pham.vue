<template>
  <div class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Sản phẩm' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title') }}</h1>
      <p>{{ marketSubtitle }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc đặc sản">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="q"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm đặc sản, trái cây, quà quê…"
            aria-label="Tìm sản phẩm"
          />
        </div>
        <div class="catalog-filter-controls">
          <select v-model="seasonFilter" class="catalog-select" aria-label="Lọc theo tháng">
            <option v-for="opt in seasonFilterOptions" :key="opt.key" :value="opt.key">
              {{ opt.key === 'all' ? 'Mọi thời điểm' : opt.label }}
            </option>
          </select>
          <button
            type="button"
            :class="['catalog-reset-btn', { active: ocopOnly }]"
            :aria-pressed="ocopOnly"
            @click="ocopOnly = !ocopOnly"
          >
            <IconLine name="star" aria-hidden="true" /> Chỉ OCOP
          </button>
          <select v-model="sortBy" class="catalog-select" aria-label="Sắp xếp">
            <option value="relevant">Phù hợp nhất</option>
            <option value="popular">Phổ biến</option>
            <option value="newest">Mới nhất</option>
            <option value="name">Tên A-Z</option>
          </select>
        </div>
        <div class="catalog-sticky-trailing">
          <p class="catalog-result-count" aria-live="polite">{{ filtered.length }} sản phẩm</p>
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

    <section class="catalog-results block" aria-label="Danh sách đặc sản">
      <EmptyState v-if="fetchError" icon-name="alert-triangle" title="Không thể tải dữ liệu" message="Không thể kết nối máy chủ. Vui lòng thử tải lại.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refreshNuxtData('catalog-products')"><IconLine name="repeat" aria-hidden="true" /> Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="!data" :count="6" />
      <div v-else-if="filtered.length" :class="viewMode === 'list' ? 'list-view' : 'grid'">
        <EntityCard v-for="e in visible" :key="e.id" :entity="e" :season-filter="seasonFilter" />
      </div>
      <EmptyState v-else icon-name="fruit" title="Không tìm thấy sản phẩm" message="Thử chọn tháng khác hoặc bỏ bộ lọc OCOP.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/ocop" class="btn btn-outline"><IconLine name="star" /> OCOP</NuxtLink>
          <NuxtLink to="/du-lich" class="btn btn-outline"><IconLine name="leaf" /> Du lịch</NuxtLink>
          <NuxtLink to="/theo-mua" class="btn btn-outline"><IconLine name="calendar" /> Theo mùa</NuxtLink>
        </template>
      </EmptyState>
      <button
        v-if="filtered.length && visibleCount < filtered.length"
        type="button"
        class="btn btn-ghost catalog-more"
        @click="visibleCount += PAGE_SIZE"
      >
        Xem thêm ({{ filtered.length - visibleCount }} còn lại)
      </button>
    </section>

    <CatalogFaqAccordion
      :items="PRODUCT_CATALOG_FAQS"
      title="Câu hỏi thường gặp về đặc sản Vĩnh Long"
      kicker="Hỏi đáp"
    />
  </div>
</template>

<script setup lang="ts">
import { isOcopCertified } from '~/utils/ocop'
import type { Entity } from '~/types'
import { inSeason, relevanceScore } from '~/composables/useSeason'
import { PRODUCT_CATALOG_FAQS } from '~/composables/useSeoHelpers'

const VI_COLLATOR = new Intl.Collator('vi')

useReveal()
const { f: pc } = usePageContent('san_pham')
const marketSubtitle = computed(() => String(pc('hero_subtitle') || '').replace(/\s*[—–]\s*/g, ', '))
const currentMonth = new Date().getMonth() + 1

const q = ref('')
const seasonFilter = ref(String(currentMonth))
const ocopOnly = ref(false)

const seasonFilterOptions = [
  { key: 'all', label: 'Tất cả' },
  ...Array.from({ length: 12 }, (_, i) => ({ key: String(i + 1), label: `T${i + 1}` })),
  { key: 'flood', label: 'Mùa nước nổi', iconName: 'droplet' },
]
const sortBy = ref('relevant')
const sortLabels: Record<string, string> = { popular: 'Phổ biến', newest: 'Mới nhất', name: 'Tên A-Z' }
const viewMode = ref('grid')

useFilterUrl({ q, mua: seasonFilter, sort: sortBy }, { q: '', mua: String(currentMonth), sort: 'relevant' })
const { sortByRegion } = useRegionPref()

onMounted(() => {
  const h = (e: KeyboardEvent) => {
    if (e.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes((e.target as Element)?.tagName)) {
      e.preventDefault()
      document.querySelector<HTMLInputElement>('.search-row input[type="search"]')?.focus()
    }
  }
  document.addEventListener('keydown', h)
  onUnmounted(() => document.removeEventListener('keydown', h))
})

const { data, error: fetchError } = await useAsyncData('catalog-products', () =>
  apiFetch<{ entities: Entity[] }>('/api/entities?type=product&limit=200')
)

const allEntities = computed(() => {
  const raw = data.value
  if (!raw) return []
  return raw.entities || []
})

// Lọc bằng `attributes.ocop` truthy bỏ sót 73 sản phẩm chỉ mang `ocop_star`
// (đo 2026-08-27: 26 lọt / 99 thật) — cùng lỗi đã vá ở /ocop.
const ocopCount = computed(() => allEntities.value.filter((e: Entity) => isOcopCertified(e as any)).length)

const inSeasonCount = computed(() => allEntities.value.filter((e: Entity) => inSeason(e, String(currentMonth))).length)

const seasonalHighlights = computed(() => {
  return allEntities.value
    .filter((e: Entity) => inSeason(e, String(currentMonth)))
    .sort((a: Entity, b: Entity) => (relevanceScore(b, String(currentMonth)) || 0) - (relevanceScore(a, String(currentMonth)) || 0))
    .slice(0, 4)
})

// (Xoá hàm scrollToGrid mồ côi)

const activeFilterCount = computed(() => {
  let n = 0
  if (seasonFilter.value !== 'all' && seasonFilter.value !== String(currentMonth)) n++
  if (ocopOnly.value) n++
  if (q.value.trim()) n++
  return n
})

function clearFilters() {
  seasonFilter.value = String(currentMonth)
  ocopOnly.value = false
  q.value = ''
  sortBy.value = 'relevant'
}

const filtered = computed(() => {
  let list = allEntities.value

  if (seasonFilter.value !== 'all') {
    list = list.filter((e: Entity) => inSeason(e, seasonFilter.value))
  }

  if (ocopOnly.value) {
    list = list.filter((e: Entity) => isOcopCertified(e as any))
  }

  if (q.value.trim()) {
    const query = q.value.toLowerCase()
    list = list.filter((e: Entity) =>
      (e.name || '').toLowerCase().includes(query) ||
      (e.summary || '').toLowerCase().includes(query)
    )
  }

  list = [...list]
  switch (sortBy.value) {
    case 'popular':
      list.sort((a: Entity, b: Entity) => (b.relationship_total || 0) - (a.relationship_total || 0))
      break
    case 'newest':
      list.sort((a: Entity, b: Entity) => (b.updatedAt || '').localeCompare(a.updatedAt || ''))
      break
    case 'name':
      list.sort((a: Entity, b: Entity) => VI_COLLATOR.compare(a.name || '', b.name || ''))
      break
    default:
      if (seasonFilter.value !== 'all') {
        list.sort((a: Entity, b: Entity) => (relevanceScore(b, seasonFilter.value) || 0) - (relevanceScore(a, seasonFilter.value) || 0))
      }
      break
  }
  return sortByRegion(list)
})

// Client-side pagination: bound hydration cost on the full filtered grid
// (perf audit P2). First PAGE_SIZE render on the server for SEO/first-paint;
// "Xem thêm" reveals more without a refetch. Resets whenever a filter/search/
// sort input changes so the visible window always starts from the top.
const PAGE_SIZE = 24
const visibleCount = ref(PAGE_SIZE)
const visible = computed(() => filtered.value.slice(0, visibleCount.value))
watch([q, seasonFilter, ocopOnly, sortBy], () => { visibleCount.value = PAGE_SIZE })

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
    items: filtered.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      category: e.attributes?.category,
      ocop_stars: (e.attributes as any)?.ocop_stars,
    })),
    totalCount: allEntities.value.length,
    inSeasonCount: inSeasonCount.value,
    currentMonth: currentMonth,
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
/* Seasonal "đang vào mùa" banner — gentle live-pulse + month context label.
   Scoped to .seasonal-banner-live so other pages' banners are unaffected. */
.seasonal-banner-live .seasonal-banner-icon {
  display: inline-block;
}
.seasonal-banner-month {
  margin-left: auto;
  flex-shrink: 0;
  align-self: center;
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--color-brand);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-pill, 999px);
  background: rgba(var(--color-brand-rgb), .12);
  white-space: nowrap;
}

.dark .seasonal-banner-month { background: rgba(var(--color-brand-rgb), .18); }

@media (max-width: 640px) {
  /* Keep the month chip from crowding the copy on small screens */
  .seasonal-banner-month { display: none; }
}

.controls {
  position: sticky;
  top: 0;
  z-index: 10;
}
/* .filter-status/.result-bar/.view-toggle/.vt-btn/.list-view moved to
   assets/css/catalog.css (was identical across du-lich/ocop/san-pham). */

/* ══════════════════════════════════════════════════════════════════════
   Seasonal product catalog layout — month-aware hero + calm surface register.
   ══════════════════════════════════════════════════════════════════════ */

.market-hero { position: relative; }

/* Kicker / subtitle */
.catalog-hero-inner p.market-kicker {
  font-family: var(--font-sans);
  font-size: var(--text-2xs);
  font-weight: var(--weight-bold);
  text-transform: uppercase;
  letter-spacing: var(--tracking-caps);
  color: var(--color-brand);
  margin: 0 0 var(--space-2);
}
.catalog-hero-inner p.market-subtitle { color: var(--muted); margin-top: var(--space-1); }

/* Stats row */
.seasonal-banner-title {
  margin: 0;
  font-size: var(--text-base);
  font-weight: var(--weight-bold);
  line-height: var(--leading-snug, 1.3);
  color: inherit;
  text-wrap: balance;
  overflow-wrap: break-word;
}
.market-stats { position: relative; }

/* Seasonal highlight horizontal shelf — subtle warm backdrop band. */
.market-shelf {
  background-image:
    linear-gradient(180deg, rgba(var(--color-brand-rgb), .05) 0%, transparent 60%),
    var(--season-hero-gradient);
}

/* Droplet-shadow hover ripple on seasonal-rail cards only (scoped class, not
   global) — evokes sông nước without literal water GIFs. Colour-only under RM. */
.market-card :deep(.card) { transition: box-shadow .4s var(--ease-out-expo); }
.market-card:hover :deep(.card) {
  box-shadow: var(--shadow-md), 0 0 0 1px rgba(var(--color-brand-rgb), .18), 0 14px 28px -16px rgba(var(--color-brand-rgb), .3);
}

/* Month-filter quick-reset chip — turns the filter UI into a curiosity loop:
   explore other months, always one tap back to "what's fresh now". */
.control-label-row { display: flex; align-items: center; justify-content: space-between; gap: var(--space-2); }
.control-label-row .control-label { margin: var(--space-4) 0 var(--space-2); }
.season-reset-chip {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-2xs);
  font-weight: var(--weight-semibold);
  color: var(--color-brand);
  background: rgba(var(--color-brand-rgb), .1);
  border: 1px solid rgba(var(--color-brand-rgb), .35);
  border-radius: var(--radius-pill, 999px);
  padding: var(--space-1) var(--space-3);
  min-height: 44px;
  cursor: pointer;
  white-space: nowrap;
  line-height: var(--leading-normal);
  transition: background .25s var(--ease-out), transform .25s cubic-bezier(0.16, 1, 0.3, 1), box-shadow .25s var(--ease-out);
}
.season-reset-chip:hover { background: rgba(var(--color-brand-rgb), .18); box-shadow: var(--shadow-xs); transform: translateY(-1px); }
.season-reset-chip:active { transform: scale(.95); }
.season-reset-chip:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.dark .season-reset-chip { color: var(--color-brand); background: rgba(var(--color-brand-rgb), .14); border-color: rgba(var(--color-brand-rgb), .4); }

/* OCOP teaser strip — Open Architectural Hairline Signpost outward to /ocop */
.ocop-teaser-strip { padding-block: 0; }
.ocop-teaser-link {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-4) 0;
  border: 0;
  border-block: 1px solid var(--line);
  border-radius: 0;
  background: transparent;
  text-decoration: none;
  color: var(--ink);
  box-shadow: none;
  transition: border-color .25s var(--ease-out), transform .25s cubic-bezier(0.16, 1, 0.3, 1);
}
.ocop-teaser-link:hover {
  border-block-color: var(--color-brand);
  box-shadow: none;
  transform: translateX(3px);
}
.ocop-teaser-link:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 3px;
}
.ocop-teaser-icon { font-size: 1.3rem; flex-shrink: 0; }
.ocop-teaser-copy {
  flex: 1;
  font-size: var(--text-sm);
  color: var(--muted);
  overflow-wrap: break-word;
}
.ocop-teaser-copy strong { font-family: var(--font-editorial); color: var(--ink); font-weight: var(--weight-semibold); }
.ocop-teaser-arrow {
  color: var(--color-brand);
  flex-shrink: 0;
  width: 18px;
  height: 18px;
  transition: transform .2s var(--ease-out-expo);
}
.ocop-teaser-link:hover .ocop-teaser-arrow {
  transform: translateX(3px);
}

@media (prefers-reduced-motion: reduce) {
  .seasonal-banner-live .seasonal-banner-icon { animation: none; }
  .season-reset-chip:active { transform: none; }
  .ocop-teaser-link:hover { transform: none; }
  .ocop-teaser-link:hover .ocop-teaser-arrow { transform: none; }
}

@media (max-width: 640px) {
  .ocop-teaser-link { padding: var(--space-3) 0; }
}
</style>
