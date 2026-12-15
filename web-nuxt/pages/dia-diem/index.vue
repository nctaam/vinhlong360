<template>
  <section class="page dd-page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Địa điểm' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>Danh bạ địa điểm</h1>
      <p>Tổng hợp điểm tham quan, đặc sản, làng nghề, lưu trú và di tích trên địa bàn tỉnh Vĩnh Long.</p>
    </header>

    <section ref="gridAnchor" class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc địa điểm">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="qInput"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm địa điểm, đặc sản, làng nghề…"
            aria-label="Tìm địa điểm"
            @keyup.enter="applyQuery"
          />
        </div>
        <div class="catalog-filter-controls">
          <select v-model="typeFilter" class="catalog-select" aria-label="Lọc theo loại hình" @change="syncUrlAndRefresh">
            <option value="all">Tất cả loại hình</option>
            <option v-for="t in typeChips" :key="t.value" :value="t.value">{{ t.label }}</option>
          </select>
          <select v-if="Object.keys(CURRENT_AREA_META).length > 1" v-model="areaFilter" class="catalog-select" aria-label="Lọc theo khu vực" @change="syncUrlAndRefresh">
            <option value="all">Tất cả khu vực</option>
            <option v-for="(meta, key) in CURRENT_AREA_META" :key="key" :value="key">{{ meta.name }}</option>
          </select>
        </div>
        <div class="catalog-sticky-trailing">
          <p v-if="!pending" class="catalog-result-count" aria-live="polite">{{ total }} địa điểm</p>
          <button v-if="hasActiveFilters" type="button" class="catalog-reset-btn" @click="resetAll">
            <IconLine name="x" aria-hidden="true" /> Đặt lại
          </button>
        </div>
      </div>
    </section>

    <SkeletonGrid v-if="pending && !items.length" :count="9" />

    <EmptyState
      v-else-if="listError && !items.length"
      icon-name="alert-triangle" title="Không thể tải danh sách"
      message="Đã có lỗi khi tải dữ liệu. Vui lòng thử lại."
      tone="error"
    >
      <template #actions>
        <button type="button" class="btn btn-primary btn-sm" @click="refresh()">Thử lại</button>
      </template>
    </EmptyState>

    <EmptyState
      v-else-if="!items.length"
      icon-name="search" :title="emptyTitle"
      :message="emptyMessage"
    >
      <template #actions>
        <div v-if="emptyRecovery.length" class="dd-empty-recovery">
          <button v-for="r in emptyRecovery" :key="r.label" type="button" class="chip" @click="r.apply">{{ r.label }}</button>
        </div>
        <button type="button" class="btn btn-outline btn-sm" @click="resetAll">Xóa bộ lọc</button>
      </template>
    </EmptyState>

    <template v-else>
      <div class="grid dd-grid" aria-label="Danh sách địa điểm">
        <EntityCard v-for="e in items" :key="e.id" :entity="e" />
      </div>
      <p v-if="loadMoreError" class="dd-load-error" role="alert">Không tải thêm được. <button type="button" class="btn-text" @click="loadMore">Thử lại</button></p>
      <button v-if="hasMore" type="button" class="btn btn-ghost dd-more" :disabled="loadingMore" @click="loadMore">
        {{ loadingMore ? 'Đang tải…' : loadMoreLabel }}
        <IconLine v-if="!loadingMore" name="arrow-down" class="dd-more-icon" aria-hidden="true" />
      </button>
    </template>
  </section>
</template>

<script setup lang="ts">
import { TYPE_META, CARD_TYPES, AREA_META, CURRENT_AREA_META } from '~/composables/useConstants'
useReveal()

// Province-stamp tint per area — reuses existing brand RGB tokens (no new colours).
const STAMP_RGB: Record<string, string> = {
  'vinh-long': 'var(--color-brand-rgb)',
  'ben-tre': 'var(--color-success-rgb)',
  'tra-vinh': 'var(--color-action-rgb)',
  'lien-vung': 'var(--color-warning-rgb)',
}

const route = useRoute()
const router = useRouter()
const PAGE = 24
const gridAnchor = ref<HTMLElement | null>(null)

function scrollToGrid() {
  gridAnchor.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

const typeFilter = ref<string>(typeof route.query.type === 'string' ? route.query.type : 'all')
const areaFilter = ref<string>(typeof route.query.area === 'string' ? route.query.area : 'all')
const qApplied = ref<string>(typeof route.query.q === 'string' ? route.query.q : '')
const qInput = ref<string>(qApplied.value)

const typeChips = CARD_TYPES.map(t => ({
  value: t,
  icon: TYPE_META[t]?.icon || 'pin',
  label: TYPE_META[t]?.label || t,
}))

function buildUrl(offset: number) {
  const p = new URLSearchParams({ limit: String(PAGE), offset: String(offset) })
  if (typeFilter.value !== 'all') p.set('type', typeFilter.value)
  if (areaFilter.value !== 'all') p.set('area', areaFilter.value)
  if (qApplied.value) p.set('q', qApplied.value)
  return `/api/entities?${p}`
}

// Trang đầu (SSR-friendly cho SEO); load-more nối client-side.
const { data, pending, refresh, error: listError } = await useAsyncData(
  'dia-diem-list',
  () => apiFetch<{ total: number; entities: any[] }>(buildUrl(0)),
  { watch: [] },
)
const firstPage = computed(() => data.value?.entities || [])
const total = computed(() => data.value?.total || 0)

const extra = ref<any[]>([])
const items = computed(() => [...firstPage.value, ...extra.value])
const hasMore = computed(() => items.value.length < total.value)
const loadingMore = ref(false)
const loadMoreError = ref(false)

async function loadMore() {
  if (loadingMore.value) return
  loadingMore.value = true
  loadMoreError.value = false
  try {
    const res = await $fetch<{ entities: any[] }>(buildUrl(items.value.length))
    extra.value.push(...(res.entities || []))
  } catch {
    loadMoreError.value = true
  }
  loadingMore.value = false
}

// Đổi bộ lọc → reset trang nối + đồng bộ URL + refetch trang đầu
function syncUrlAndRefresh() {
  extra.value = []
  const query: Record<string, string> = {}
  if (typeFilter.value !== 'all') query.type = typeFilter.value
  if (areaFilter.value !== 'all') query.area = areaFilter.value
  if (qApplied.value) query.q = qApplied.value
  router.replace({ query })
  refresh()
}
function pickArea(key: string) { areaFilter.value = areaFilter.value === key ? 'all' : key; syncUrlAndRefresh(); scrollToGrid() }
function pickType(value: string) { typeFilter.value = typeFilter.value === value ? 'all' : value; syncUrlAndRefresh(); scrollToGrid() }
let _qTimer: ReturnType<typeof setTimeout> | undefined
function cancelQDebounce() { clearTimeout(_qTimer) }
function applyQuery() { cancelQDebounce(); qApplied.value = qInput.value.trim(); syncUrlAndRefresh() }
function clearQuery() { cancelQDebounce(); qInput.value = ''; qApplied.value = ''; syncUrlAndRefresh() }
function resetAll() { cancelQDebounce(); typeFilter.value = 'all'; areaFilter.value = 'all'; qInput.value = ''; qApplied.value = ''; syncUrlAndRefresh() }
watch(qInput, (val) => {
  cancelQDebounce()
  const trimmed = val.trim()
  if (trimmed === qApplied.value) return
  _qTimer = setTimeout(() => { qApplied.value = trimmed; syncUrlAndRefresh() }, 350)
})

// Curiosity copy — warm empty state instead of a bare "not found." Presents the
// active filter combo in words + 1-2 real recovery chips (only what the current
// data proves exists: other areas when a type+area combo is empty).
const activeTypeLabel = computed(() => typeFilter.value === 'all' ? '' : (TYPE_META[typeFilter.value]?.label || ''))
const activeAreaName = computed(() => areaFilter.value === 'all' ? '' : (AREA_META[areaFilter.value]?.name || ''))
const hasActiveFilters = computed(() => typeFilter.value !== 'all' || areaFilter.value !== 'all' || !!qApplied.value)
const emptyTitle = 'Chưa có trong danh bạ'
const emptyMessage = computed(() => {
  if (activeTypeLabel.value && activeAreaName.value) {
    return `Chưa có “${activeTypeLabel.value.toLocaleLowerCase('vi-VN')}” ở ${activeAreaName.value} trong danh bạ.`
  }
  if (qApplied.value) return `Không tìm thấy kết quả cho “${qApplied.value}”.`
  return 'Thử bỏ bớt bộ lọc hoặc đổi từ khóa tìm kiếm.'
})
const emptyRecovery = computed(() => {
  if (!activeTypeLabel.value || !activeAreaName.value) return []
  const otherAreas = Object.entries(CURRENT_AREA_META).filter(([k]) => k !== areaFilter.value).slice(0, 2)
  return otherAreas.map(([key, meta]) => ({
    label: `Thử ${meta.name}?`,
    apply: () => { areaFilter.value = key; syncUrlAndRefresh() },
  }))
})

// Grid divider — every 9 cards, a typographic interruption (real place-name,
// no invented facts) so a long grid reads as an almanac, not an infinite dump.
function dividerFact(index: number): string {
  const seen = items.value.slice(0, index)
  const areasSeen = new Set(seen.map(e => e.placeName || e.place_name).filter(Boolean))
  const nth = Math.floor(index / 9)
  const pool = Array.from(areasSeen)
  if (pool.length) return pool[nth % pool.length] as string
  return `${index} nơi đã lật qua`
}

// Load-more teaser — a real name instead of a bare count. We don't have the
// true next-hidden item client-side without prefetching page N+1 (out of scope:
// would touch pagination logic), so the honest MVP teases with the last-loaded
// card's own place — still a real, non-fabricated name (concept doc §6 MVP).
const loadMoreLabel = computed(() => {
  const remaining = total.value - items.value.length
  if (remaining <= 0) return ''
  const last = items.value[items.value.length - 1]
  const teaseName = last?.placeName || last?.place_name || last?.name
  if (teaseName) return `Xem thêm — còn ${remaining} nơi nữa, kể cả gần ${teaseName}`
  return `Xem thêm (còn ${remaining})`
})

useSeoMeta({
  title: () => activeTypeLabel.value
    ? `${activeTypeLabel.value} — Danh bạ địa điểm — vinhlong360`
    : 'Danh bạ địa điểm — Tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025) — vinhlong360',
  description: () => 'Khám phá toàn bộ điểm đến, đặc sản OCOP, làng nghề, lưu trú và di tích của tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025). Lọc theo loại hình và khu vực.',
  ogTitle: 'Danh bạ địa điểm — vinhlong360',
  ogDescription: 'Điểm đến, đặc sản, làng nghề, lưu trú và di tích tỉnh Vĩnh Long hợp nhất — tìm theo loại và khu vực.',
  ogUrl: canonicalUrl('/dia-diem'),
  twitterCard: 'summary_large_image',
})

// Schema.org unified @graph: buildCatalogDirectorySchemaGraph
const directorySchema = computed(() => omitGraphBreadcrumb(buildCatalogDirectorySchemaGraph({
  total: total.value,
  items: firstPage.value,
  activeType: typeFilter.value,
  activeArea: areaFilter.value,
})))

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/dia-diem') }],
  script: [
    {
      key: 'site-website-jsonld',
      type: 'application/ld+json',
      innerHTML: safeJsonLd({
        ...directorySchema.value,
      }),
    },
  ],
}))
</script>

<style scoped>
.dd-page { max-width: 1100px; margin: 0 auto; }

/* Wave 7: Open Architectural Indexed Filmstrip — unboxed from 8 rounded cards */
.scroll-row {
  counter-reset: type-filmstrip;
  border-block: 1px solid var(--line);
  gap: 0;
}
.dd-type-card {
  position: relative; overflow: hidden;
  display: flex; flex-direction: column; align-items: flex-start; gap: var(--space-1h, 0.375rem);
  padding: var(--space-3h, 0.875rem) var(--space-4);
  background: transparent; border: 0; border-inline-end: 1px solid var(--line); border-radius: 0;
  cursor: pointer; transition: background-color .2s var(--ease-out), color .2s var(--ease-out);
  min-width: 112px; flex-shrink: 0;
  counter-increment: type-filmstrip;
}
.dd-type-card::before {
  content: counter(type-filmstrip, decimal-leading-zero);
  font-family: var(--font-sans);
  font-style: normal;
  font-weight: var(--weight-semibold);
  font-size: var(--text-2xs);
  color: var(--color-text-muted);
  font-variant-numeric: tabular-nums;
  line-height: 1.25;
}
.dd-type-card:hover { background: color-mix(in srgb, var(--bg-alt) 55%, transparent); }
.dd-type-card:active { transform: scale(.97); transition-duration: .08s; }
.dd-type-card:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; }
.dd-type-card.active { background: rgba(var(--color-action-rgb), .06); }
.dd-type-icon { font-size: 1.35rem; color: var(--color-brand); }
.dd-type-label { font-size: var(--text-sm); font-weight: var(--weight-semibold); color: var(--ink); white-space: nowrap; }

.dd-search { display: flex; align-items: center; gap: var(--space-2); padding: .35rem .5rem .35rem .75rem; background: var(--card); border: 1px solid var(--border); border-radius: var(--radius-pill, 999px); margin-bottom: var(--space-3); }
.dd-search:focus-within { border-color: var(--color-action); }
.dd-search-ic { color: var(--muted); flex-shrink: 0; }
.dd-search-input { flex: 1; min-width: 0; border: none; background: none; outline: none; color: var(--ink); font-size: var(--text-sm); padding: .4rem 0; }
.dd-search-input:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.dd-search-input::placeholder { color: var(--muted); }
.dd-search-clear { border: none; background: none; color: var(--muted); font-size: 1rem; line-height: 1; cursor: pointer; padding: 0 .25rem; min-width: 44px; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; }
.dd-search-clear:hover { color: var(--ink); }

.dd-count { font-size: var(--text-sm); color: var(--muted); margin: 0 0 var(--space-4); }
.dd-count strong { color: var(--ink); }

.dd-more { display: inline-flex; align-items: center; justify-content: center; margin: var(--space-5) auto 0; gap: var(--space-1); }
.dd-more-icon { width: 16px; height: 16px; transition: transform .2s var(--ease-out-expo); }
.dd-more:hover .dd-more-icon { transform: translateY(2px); }
@media (prefers-reduced-motion: reduce) {
  .dd-more:hover .dd-more-icon { transform: none; }
}
.dd-load-error { text-align: center; color: var(--danger); font-size: var(--text-sm); margin: var(--space-3) 0; }
.dd-load-error .btn-text { color: var(--color-action); font-weight: var(--weight-semibold); background: none; border: none; cursor: pointer; text-decoration: underline; }

.almanac-hero { isolation: isolate; }
.almanac-stat { position: relative; }

/* ============================================================
   PROVINCE STAMPS — signature moment. Postage-stamp shaped cards
   (serrated top edge via clip-path), serif name, corner emoji mark,
   AREA_META blurb as caption. Replaces plain quick-pick buttons.
   ============================================================ */
.province-stamps {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: var(--space-4); margin-bottom: var(--space-2);
}
.province-stamp {
  --stamp-rgb: var(--color-brand-rgb);
  position: relative; text-align: left; cursor: pointer;
  display: flex; flex-direction: column; gap: var(--space-2);
  padding: var(--space-5) var(--space-4) var(--space-4);
  background: linear-gradient(160deg, rgba(var(--stamp-rgb), .08) 0%, var(--card) 55%);
  border: .5px solid var(--line);
  /* serrated/torn top edge — decorative zigzag, CSS-only */
  clip-path: polygon(
    0% 6px, 3% 0%, 6% 6px, 9% 0%, 12% 6px, 15% 0%, 18% 6px, 21% 0%, 24% 6px, 27% 0%,
    30% 6px, 33% 0%, 36% 6px, 39% 0%, 42% 6px, 45% 0%, 48% 6px, 51% 0%, 54% 6px, 57% 0%,
    60% 6px, 63% 0%, 66% 6px, 69% 0%, 72% 6px, 75% 0%, 78% 6px, 81% 0%, 84% 6px, 87% 0%,
    90% 6px, 93% 0%, 96% 6px, 99% 0%, 100% 6px,
    100% 100%, 0% 100%
  );
  border-radius: 0 0 var(--radius-sheet) var(--radius-sheet);
  transition: transform .35s var(--ease-out-expo), box-shadow .3s var(--ease-out-expo), border-color .2s var(--ease-out);
  transform: rotate(-1deg);
}
.province-stamp:nth-child(2n) { transform: rotate(.6deg); }
.province-stamp:nth-child(3n) { transform: rotate(-.4deg); }
.province-stamp:hover, .province-stamp:focus-visible {
  transform: rotate(0deg) translateY(-3px);
  box-shadow: var(--shadow-md), 0 0 0 1px rgba(var(--stamp-rgb), .3);
  border-color: rgba(var(--stamp-rgb), .4);
}
.province-stamp:active { transform: rotate(0deg) scale(.98); transition-duration: .08s; }
.province-stamp:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 3px; }
.province-stamp.active {
  border-color: rgba(var(--stamp-rgb), .5);
  background: linear-gradient(160deg, rgba(var(--stamp-rgb), .14) 0%, var(--card) 55%);
  box-shadow: 0 0 0 1px rgba(var(--stamp-rgb), .35);
}
.stamp-mark {
  position: absolute; top: var(--space-3); right: var(--space-3);
  font-size: 1.4rem; opacity: .9;
}
/* IconLine là SVG 1em nên kế thừa đúng 1.4rem ở trên. */
.stamp-title-row {
  display: flex;
  align-items: baseline;
  gap: var(--space-2);
  padding-right: 2rem;
  flex-wrap: wrap;
}
.stamp-name {
  font-family: var(--font-editorial); font-weight: 600; font-size: var(--text-lg); line-height: 1.3;
  color: var(--ink); letter-spacing: var(--tracking-tight);
  text-wrap: balance; overflow-wrap: break-word;
}
.stamp-distance {
  font-family: var(--font-sans);
  font-size: var(--text-2xs, 10px);
  font-weight: var(--weight-bold);
  line-height: 1.3;
  padding: 1px 6px;
  border-radius: var(--radius-pill, 999px);
  background: rgba(var(--stamp-rgb), 0.14);
  color: var(--ink);
  letter-spacing: .02em;
}
.stamp-caption {
  font-size: var(--text-xs); color: var(--muted); line-height: var(--leading-relaxed);
  font-style: normal;
}
@media (prefers-reduced-motion: reduce) {
  .province-stamp, .province-stamp:nth-child(2n), .province-stamp:nth-child(3n) { transform: none; }
  .province-stamp:hover, .province-stamp:focus-visible { transform: none; }
  .province-stamp:active { transform: none; }
  .dd-type-card:active { transform: none; }
  .dd-af-chip:active, .dd-af-clear:active { transform: none; }
}
@media (max-width: 640px) {
  .province-stamps { grid-template-columns: repeat(2, 1fr); }
}

/* ============================================================
   TYPE FILMSTRIP — thin category-color underline draws in on
   hover/focus, evoking flipping through indexed photo negatives.
   ============================================================ */
.dd-type-card::after {
  content: ""; position: absolute; left: var(--space-4); right: var(--space-4); bottom: 6px;
  height: 2px; border-radius: 2px;
  background: var(--color-action);
  transform: scaleX(0); transform-origin: left; transition: transform .3s var(--ease-out-expo);
}
.dd-type-card:hover::after, .dd-type-card:focus-visible::after, .dd-type-card.active::after { transform: scaleX(1); }
@media (prefers-reduced-motion: reduce) {
  .dd-type-card::after { transition: none; }
}

/* ============================================================
   REFINE BAR — sticky search-only control surface. Area/type filtering
   lives solely in the province-stamps + type-scroll-row above (the
   signature pickers); this bar no longer duplicates them with a second
   FilterChips pair, so it holds just the search field.
   ============================================================ */
.dd-refine {
  position: sticky; top: 78px; z-index: var(--z-sticky);
  background: var(--color-surface);
  border: 1px solid var(--color-border, var(--line));
  border-radius: var(--radius-surface); box-shadow: var(--shadow-sm);
  padding: var(--space-3) var(--space-4); margin-bottom: var(--space-6);
}
.dd-refine .dd-search { margin-bottom: 0; }
.dark .dd-refine { background: var(--color-surface); border-color: var(--color-border, var(--line)); }

.dd-active-filters {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-top: var(--space-2);
  padding-top: var(--space-2);
  border-top: .5px solid var(--color-border);
}
.dd-af-label {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  font-weight: var(--weight-medium);
}
.dd-af-chip {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  min-height: 44px;
  min-width: 44px;
  padding: var(--space-1) var(--space-2h);
  border-radius: var(--radius-pill, 999px);
  border: 1px solid var(--color-action-border);
  background: var(--color-action-surface);
  color: var(--color-action);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  cursor: pointer;
  transition: background .2s var(--ease-out), transform .2s var(--ease-out-expo);
}
.dd-af-chip::before {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  min-width: 44px;
  min-height: 44px;
}
.dd-af-chip:hover {
  background: var(--color-action-surface-hover);
}
.dd-af-chip:active { transform: scale(.95); transition-duration: .08s; }
.dd-af-chip:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.dd-af-clear {
  position: relative;
  margin-left: auto;
  min-height: 44px;
  min-width: 44px;
  background: none;
  border: none;
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  cursor: pointer;
  padding: 4px 8px;
  border-radius: var(--radius-control);
  text-decoration: underline;
  text-underline-offset: 2px;
  transition: color .2s var(--ease-out), transform .2s var(--ease-out-expo);
}
.dd-af-clear::before {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  min-width: 44px;
  min-height: 44px;
}
.dd-af-clear:hover {
  color: var(--color-action);
}
.dd-af-clear:active { transform: scale(.95); transition-duration: .08s; }
.dd-af-clear:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* ============================================================
   EMPTY-STATE RECOVERY — near-match chips before the generic reset.
   ============================================================ */
.dd-empty-recovery { display: flex; gap: var(--space-2); flex-wrap: wrap; justify-content: center; margin-bottom: var(--space-3); }
</style>
