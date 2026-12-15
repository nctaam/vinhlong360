<template>
  <div class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Sản phẩm', to: '/san-pham' }, { label: 'OCOP' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title') }}</h1>
      <p>{{ (pc('hero_subtitle') || '').replace(/\s*[—–]\s*/g, ': ') }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc sản phẩm OCOP">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="q"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm sản phẩm OCOP…"
            aria-label="Tìm sản phẩm OCOP"
          />
        </div>
        <div class="catalog-filter-controls">
          <select v-model="starFilterStr" class="catalog-select" aria-label="Lọc theo hạng sao">
            <option v-for="opt in starFilterOptions" :key="opt.key" :value="opt.key">
              {{ opt.key === '0' ? 'Mọi hạng sao' : opt.label }}
            </option>
          </select>
          <select v-if="areaFilterOptions.length > 2" v-model="areaFilter" class="catalog-select" aria-label="Lọc theo khu vực">
            <option v-for="opt in areaFilterOptions" :key="opt.key" :value="opt.key">{{ opt.label }}</option>
          </select>
          <select v-model="seasonFilter" class="catalog-select" aria-label="Lọc theo tháng">
            <option v-for="opt in seasonFilterOptions" :key="opt.key" :value="opt.key">
              {{ opt.key === 'all' ? 'Mọi thời điểm' : opt.label }}
            </option>
          </select>
          <select v-model="sortBy" class="catalog-select" aria-label="Sắp xếp">
            <option value="relevant">Phù hợp nhất</option>
            <option value="popular">Phổ biến</option>
            <option value="newest">Mới nhất</option>
            <option value="name">Tên A-Z</option>
          </select>
        </div>
        <div class="catalog-sticky-trailing">
          <p class="catalog-result-count" aria-live="polite">{{ filtered.length }} sản phẩm OCOP</p>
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

    <section ref="gridSection" class="catalog-results block" aria-label="Danh sách sản phẩm OCOP">
      <EmptyState v-if="fetchError" icon-name="alert-triangle" title="Không thể tải sản phẩm OCOP" message="Kết nối đang chậm. Vui lòng thử tải lại.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refreshNuxtData('catalog-ocop')"><IconLine name="repeat" aria-hidden="true" /> Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="!data" :count="6" />
      <div v-else-if="filtered.length" :class="viewMode === 'list' ? 'list-view' : 'grid'">
        <EntityCard v-for="e in visible" :key="e.id" :entity="e" :season-filter="seasonFilter" />
      </div>
      <EmptyState v-else icon-name="star" title="Không tìm thấy sản phẩm OCOP" message="Thử thay đổi hạng sao hoặc tháng mùa vụ.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="fruit" /> Tất cả sản phẩm</NuxtLink>
          <NuxtLink to="/du-lich" class="btn btn-outline"><IconLine name="leaf" /> Du lịch</NuxtLink>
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
  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { AREA_META, CURRENT_AREA_META } from '~/composables/useConstants'
import { inSeason, relevanceScore } from '~/composables/useSeason'
import { isOcopCertified, ocopStars } from '~/utils/ocop'

useReveal()
const { f: pc } = usePageContent('ocop')

const q = ref('')
const starFilter = ref(0)
const areaFilter = ref('all')
const seasonFilter = ref('all')
const sortBy = ref('relevant')
const sortLabels: Record<string, string> = { popular: 'Phổ biến', newest: 'Mới nhất', name: 'Tên A-Z' }
const viewMode = ref('grid')
const gridSection = ref<HTMLElement | null>(null)

const starFilterStr = computed({
  get: () => String(starFilter.value),
  set: (v: string) => { starFilter.value = parseInt(v) || 0 },
})
useFilterUrl({ sao: starFilterStr, vung: areaFilter, mua: seasonFilter, sort: sortBy }, { sao: '0', vung: 'all', mua: 'all', sort: 'relevant' })

const starFilterOptions = [
  { key: '0', label: 'Tất cả' },
  { key: '5', label: '5 sao', iconName: 'star' },
  { key: '4', label: '4 sao', iconName: 'star' },
  { key: '3', label: '3 sao', iconName: 'star' },
]
const areaFilterOptions = computed(() => [
  { key: 'all', label: 'Tất cả' },
  ...Object.entries(CURRENT_AREA_META).map(([slug, m]) => ({ key: slug, label: m.name, iconName: m.icon })),
])
const seasonFilterOptions = computed(() => [
  { key: 'all', label: 'Tất cả' },
  ...Array.from({ length: 12 }, (_, i) => ({ key: String(i + 1), label: `T${i + 1}` })),
])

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

const ocopAsyncData = useAsyncData('catalog-ocop', () =>
  apiFetch<{ entities: Entity[] }>('/api/entities?type=product&limit=200')
)
const { data, error: fetchError } = ocopAsyncData

const allOcop = computed(() => {
  const raw = data.value
  if (!raw) return []
  // Trước đây lọc bằng `attributes.ocop` truthy — loại HẲN 73 sản phẩm chỉ có
  // khoá `ocop_star`. Đo trên dữ liệu đang chạy: 26 lọt / 99 thật.
  return (raw.entities || []).filter((e: Entity) => isOcopCertified(e))
})

// `parseInt(attributes.ocop)` cũ trả 0 cho gần như mọi sản phẩm: `ocop` là văn
// xuôi ("OCOP 3 sao"), không phải số. Hậu quả đo được trên trang đang chạy: sổ
// vinh danh 3 sản phẩm thay vì 77, dải "Bậc 5 sao" không render, triện son khai
// hạng 4 dù dữ liệu có 5 sản phẩm 5 sao. Luật đầy đủ + bộ lọc §1.7:
// ~/utils/ocop.ts
function getStars(e: Entity): number {
  return ocopStars(e)
}

const starStats = computed(() => {
  const counts: Record<number, number> = {}
  for (const e of allOcop.value) {
    const s = getStars(e)
    if (s >= 3) counts[s] = (counts[s] || 0) + 1
  }
  return [5, 4, 3].filter(s => counts[s]).map(s => ({ stars: s, count: counts[s] || 0 }))
})

const fiveStarHighlights = computed(() =>
  allOcop.value.filter(e => getStars(e) >= 5).slice(0, 8)
)
const fourStarHighlights = computed(() =>
  allOcop.value.filter(e => getStars(e) === 4).slice(0, 8)
)
const threeStarHighlights = computed(() =>
  allOcop.value.filter(e => getStars(e) === 3).slice(0, 8)
)

// Highest certified star tier present in the dataset — falls back to 5 if still loading.
const topStarTier = computed(() => starStats.value[0]?.stars || 5)

function scrollToGrid() {
  nextTick(() => gridSection.value?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
}

// Closes the loop between "I clicked 5-star" and "I see why the grid changed"
// (concept §5): briefly flash the grid's star-rank chip whenever the star
// filter changes via a band/jump click, guiding the eye to what moved.
const starJustJumped = ref(false)
let starFlashTimer: ReturnType<typeof setTimeout> | undefined
watch(starFilter, () => {
  starJustJumped.value = false
  nextTick(() => {
    starJustJumped.value = true
    clearTimeout(starFlashTimer)
    starFlashTimer = setTimeout(() => { starJustJumped.value = false }, 900)
  })
})
onUnmounted(() => clearTimeout(starFlashTimer))
await ocopAsyncData

const activeFilterCount = computed(() => {
  let n = 0
  if (starFilter.value > 0) n++
  if (areaFilter.value !== 'all') n++
  if (seasonFilter.value !== 'all') n++
  if (q.value.trim()) n++
  return n
})

function clearFilters() {
  starFilter.value = 0
  areaFilter.value = 'all'
  seasonFilter.value = 'all'
  q.value = ''
  sortBy.value = 'relevant'
}

const filtered = computed(() => {
  let list = allOcop.value

  if (starFilter.value > 0) {
    list = list.filter((e: Entity) => getStars(e) >= starFilter.value)
  }

  if (areaFilter.value !== 'all') {
    list = list.filter((e: Entity) => entityMatchesAreaScope(e, areaFilter.value))
  }

  if (seasonFilter.value !== 'all') {
    list = list.filter((e: Entity) => inSeason(e, seasonFilter.value))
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
      list.sort((a: Entity, b: Entity) => (a.name || '').localeCompare(b.name || '', 'vi'))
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
watch([q, starFilter, areaFilter, seasonFilter, sortBy], () => { visibleCount.value = PAGE_SIZE })

useSeoMeta({
  title: () => pc('seo_title'),
  description: () => pc('seo_description'),
  ogTitle: () => pc('og_title'),
  ogDescription: () => pc('og_description'),
  ogUrl: () => canonicalUrl('/ocop'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/ocop')
  const schemaGraph = omitGraphBreadcrumb(buildOcopLedgerSchemaGraph({
    items: filtered.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      stars: getStars(e),
      category: e.attributes?.category,
    })),
    totalCount: allOcop.value.length,
    topStarTier: topStarTier.value,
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
/* Curated-collection lift + glow for honor-roll cards */
.honor-roll :deep(.card:hover) {
  box-shadow: var(--shadow-lg), 0 0 0 1px rgba(var(--color-brand-rgb), .2);
  transform: translateY(-4px);
}

/* Filter panel labeled sections — clearer scannable groups (OCOP page only) */
.controls .control-label {
  position: relative;
  font-size: .8rem;
  padding-left: var(--space-3);
}
.controls .control-label::before {
  content: "";
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: .85em;
  border-radius: 2px;
  background: var(--color-brand);
}

@media (prefers-reduced-motion: reduce) {
  .honor-roll :deep(.card:hover) { transform: none; }
}

.controls {
  position: sticky;
  top: 0;
  z-index: 10;
}
/* .filter-status/.result-bar/.view-toggle/.vt-btn/.list-view moved to
   assets/css/catalog.css (was identical across du-lich/ocop/san-pham). */

/* Clean Utility OCOP catalog styles */

/* Descending star-ledger bands — Open Architectural Hairline Bands (Zero Card-in-Card):
   top rule weight + numeral size decrease 5→4→3 without 4-sided card wrappers around EntityCard. */
.ocop-band {
  border-radius: 0;
  padding: var(--space-6) 0 var(--space-2);
  margin-bottom: var(--space-6);
  background: transparent;
  border: 0;
  box-shadow: none;
}
.ocop-band--5 {
  border-block-start: 2px solid var(--color-material-amber);
}
.ocop-band--5 .section-head h2 {
  font-size: clamp(1.6rem, 1.3rem + 1vw, 2.1rem);
  line-height: 1.28;
  text-wrap: balance;
  overflow-wrap: break-word;
}
.ocop-band--4 {
  border-block-start: 1px solid color-mix(in srgb, var(--color-material-amber) 50%, var(--line));
  padding: var(--space-5) 0 var(--space-2);
}
.ocop-band--4 .section-head h2 { font-size: var(--text-xl); }
.ocop-band--3 {
  border-block-start: 1px solid var(--line);
  padding: var(--space-4) 0 var(--space-2);
}
.ocop-band--3 .section-head h2 { font-size: var(--text-lg); }

/* Explicit top-down stagger reinforcement (5 settles first, 3 last) — modest
   nudge on top of each band's own independent scroll-triggered reveal. */
.ocop-band[data-stagger="0"].reveal.revealed { animation-delay: 0s; }
.ocop-band[data-stagger="1"].reveal.revealed { animation-delay: .1s; }
.ocop-band[data-stagger="2"].reveal.revealed { animation-delay: .2s; }

/* Region quick-picks visually quieter/subordinate to the star ledger above */

/* Star-filter chip highlight-flash — closes the loop between "I clicked
   5-star" and "I see why the grid changed" (concept §5). */
.star-filter-wrap { border-radius: var(--radius-sheet); transition: box-shadow .3s var(--ease-out); }
.star-filter-flash { box-shadow: 0 0 0 3px rgba(var(--color-action-rgb), .35); animation: star-filter-glow .9s var(--ease-out) both; }
@keyframes star-filter-glow {
  0% { box-shadow: 0 0 0 3px rgba(var(--color-action-rgb), .5); }
  100% { box-shadow: 0 0 0 3px rgba(var(--color-action-rgb), 0); }
}
.dark .star-filter-flash { box-shadow: 0 0 0 3px rgba(var(--color-action-rgb), .4); }

@media (prefers-reduced-motion: reduce) {
  .ocop-band[data-stagger].reveal.revealed { animation-delay: 0s; }
  .star-filter-flash { animation: none; box-shadow: 0 0 0 3px rgba(var(--color-action-rgb), .3); }
}

@media (max-width: 640px) {
  .ocop-band { padding: var(--space-4) 0 var(--space-2); }
  .ocop-band--3 { padding: var(--space-3) 0 var(--space-2); }
}
</style>
