<template>
  <div class="page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Theo mùa' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title', 'Tháng ' + month + ': đi đâu, ăn gì?') }}</h1>
      <p>{{ pc('hero_subtitle', heroSubtitle) }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Chọn tháng">
      <div class="season-picker-bar">
        <div ref="monthRailRef" class="season-timeline season-timeline--top" role="group" :aria-label="`Chọn tháng trong năm, hiện đang ở tháng ${month}`">
          <div class="stl-track">
            <button
              v-for="m in 12" :key="m" type="button"
              :data-month-btn="m"
              class="stl-cell"
              :class="{ 'is-now': m === month }"
              :aria-pressed="m === month"
              :aria-label="`Tháng ${m}, ${quarterOf(m).tag} (${countByMonth(m)} mục)`"
              :title="`Tháng ${m}: ${countByMonth(m)} mục`"
              @click="month = m"
            >
              <span class="stl-m">T{{ m }}</span>
            </button>
          </div>
        </div>
        <div class="season-picker-meta">
          <p class="catalog-result-count" aria-live="polite">
            Tháng {{ month }} · {{ seasonQuarter.tag }} · {{ inSeasonItems.length }} mục đang mùa
          </p>
          <span class="season-tide-cue">{{ seasonalTideCue }}</span>
        </div>
      </div>
    </section>

    <EmptyState v-if="fetchError" icon-name="alert-triangle" tone="error" title="Không thể tải dữ liệu" message="Kết nối đang chậm. Vui lòng thử tải lại.">
      <template #actions>
        <button type="button" class="btn btn-outline" @click="refreshNuxtData('season-entities')">Thử lại</button>
      </template>
    </EmptyState>
    <SkeletonGrid v-if="!data && !fetchError" :count="12" />

    <!-- Peak highlights (honor row) -->
    <section ref="resultsSection" v-if="peakItems.length" class="block season-band">
      <div class="seasonal-banner peak-banner">
        <div>
          <h2 class="seasonal-banner-title">Cao điểm tháng {{ month }}</h2>
          <p>Các địa điểm và đặc sản đang vào mùa chính trong tháng.</p>
        </div>
      </div>
      <div class="scroll-row season-shelf-row" role="region" aria-label="Cao điểm tháng này" tabindex="0">
        <div
          v-for="(e, i) in peakItems" :key="e.id"
          class="season-item is-peak"
          :style="{ animationDelay: `${i * 50}ms` }"
        >
          <EntityCard :entity="e" color-recipe="tri-region-v1" surface="home" />
        </div>
      </div>
    </section>

    <!-- Type sections -->
    <template v-for="(cat, ci) in typeSections" :key="cat.type">
      <div v-if="ci > 0" class="type-section-divider" aria-hidden="true" />
      <section class="block season-band">
        <div class="section-head">
          <h2>{{ cat.label }}</h2>
          <span class="see-all-count">{{ cat.items.length }} mục</span>
        </div>
        <p class="section-desc">{{ cat.desc }}</p>
        <div class="scroll-row season-shelf-row" role="region" :aria-label="cat.label + ' đang mùa'" tabindex="0">
          <div
            v-for="(e, i) in cat.items.slice(0, 4)" :key="e.id"
            class="season-item"
            :style="{ animationDelay: `${i * 50}ms` }"
          >
            <EntityCard :entity="e" color-recipe="tri-region-v1" surface="home" />
          </div>
        </div>
      </section>
    </template>

    <!-- B2B callout (§1.4: liên hệ/hỏi-giá only, no order form) -->
    <aside class="b2b-callout">
      <div class="b2b-callout-text">
        Cần <strong>mua sỉ nông sản theo mùa</strong> hoặc kết nối HTX, nhà vườn? Liên hệ trực tiếp cơ sở ở mỗi mục.
      </div>
      <NuxtLink to="/lien-he" class="b2b-callout-link">Gửi yêu cầu <IconLine name="arrow-right" class="b2b-arrow" aria-hidden="true" /></NuxtLink>
    </aside>

    <!-- Editorial -->
    <section v-once class="page-article">
      <h2>Khí hậu Vĩnh Long và du lịch theo mùa</h2>
      <p>Vùng đồng bằng sông Cửu Long có khí hậu nhiệt đới gió mùa với hai mùa rõ rệt. <strong>Mùa khô</strong> (tháng 12-4) trời nắng ấm, ít mưa, nhiệt độ 25-32°C, rất thuận tiện để đi lại, đạp xe xuyên vườn và tham quan làng nghề. <strong>Mùa mưa</strong> (tháng 5-11) có những cơn mưa rào buổi chiều nhưng sáng thường nắng đẹp, và đây là mùa trái cây rộ nhất.</p>

      <h2>Mùa nước nổi và đặc sản theo mùa</h2>
      <p>Từ tháng 8 đến tháng 11, nước từ thượng nguồn Mekong đổ về làm mực nước sông dâng cao, tràn vào đồng ruộng. Đây là quy luật tự nhiên mang phù sa màu mỡ cho vụ lúa kế tiếp. Mùa nước nổi đem về nhiều đặc sản mùa vụ riêng có: cá linh non kho mía, bông điên điển xào tỏi, lẩu mắm bông súng, chuột đồng quay lu.</p>
      <p>Đi xuồng giữa vùng đồng nước, hái bông điên điển nở vàng hay tát mương bắt cá là hoạt động chỉ có trong vài tháng ngắn ngủi mỗi năm tại vùng đồng bằng sông nước.</p>

      <h2>Lịch mùa vụ 12 tháng</h2>
      <p class="season-almanac-summary"><strong>Tháng 1–3:</strong> Dưa hấu, quýt, mùa khô đẹp trời. <strong>Tháng 4–5:</strong> Đầu mùa mưa, xoài, mít bắt đầu chín. <strong>Tháng 6–7:</strong> Cao điểm trái cây với sầu riêng, măng cụt, chôm chôm, vú sữa. <strong>Tháng 8–11:</strong> Mùa nước nổi, cá linh, bông điên điển. <strong>Tháng 12:</strong> Mùa khô trở lại, bưởi Năm Roi chín vàng, thời tiết mát mẻ nhất năm.</p>
    </section>

    <!-- Full grid -->
    <section v-if="remainingRanked.length" class="block">
      <h2>Tất cả đang mùa</h2>
      <div class="grid">
        <div
          v-for="(e, i) in visibleRanked" :key="e.id"
          class="season-item"
          :style="{ animationDelay: `${Math.min(i, 11) * 50}ms` }"
        >
          <EntityCard :entity="e" color-recipe="tri-region-v1" surface="home" />
        </div>
      </div>
      <button
        v-if="visibleCount < remainingRanked.length"
        type="button"
        class="btn btn-ghost catalog-more"
        @click="visibleCount += PAGE_SIZE"
      >
        Xem thêm ({{ remainingRanked.length - visibleCount }} còn lại)
      </button>
    </section>
    <EmptyState
      v-else-if="data"
      icon-name="calendar"
      :title="`Chưa có dữ liệu mùa tháng ${month}`"
      message="Dữ liệu mùa đang được bổ sung cho tháng này. Bạn có thể chọn các tháng khác có nhiều mục hơn."
      hint="Chọn một tháng khác ở trên, hoặc khám phá theo chủ đề bên dưới."
    >
      <template #actions>
        <NuxtLink to="/du-lich" class="btn btn-outline">Khám phá du lịch</NuxtLink>
        <NuxtLink to="/san-pham" class="btn btn-outline">Xem sản phẩm</NuxtLink>
      </template>
    </EmptyState>

    <!-- Cross-links -->
    <CatalogCrossLinks />
  </div>
</template>

<script lang="ts">
const WEDGE_TYPES = ['experience', 'product', 'dish']
const TYPE_DESC: Record<string, string> = {
  experience: 'Chèo xuồng, đạp xe, tát mương vào mùa thuận lợi nhất.',
  product: 'Trái cây, nông sản chính vụ tươi ngon, giá hợp lý.',
  dish: 'Món ăn theo mùa với nguyên liệu tươi ngon nhất trong năm.',
}
</script>

<script setup lang="ts">
import type { Entity } from '~/types'
import { TYPE_META } from '~/composables/useConstants'
import { todayInVietnam } from '~/composables/useLunar'
import { trimSeasonEntity } from '~/utils/ssrPayloadTrim'

useReveal()
const { f: pc } = usePageContent('theo_mua')
const { relevanceScore } = useSeason()
const route = useRoute()
const router = useRouter()

function monthFromQuery(value: unknown): number | null {
  const raw = Array.isArray(value) ? value[0] : value
  const n = Number.parseInt(String(raw || ''), 10)
  return n >= 1 && n <= 12 ? n : null
}

const month = ref(monthFromQuery(route.query.mua) || todayInVietnam().month)
const resultsSection = ref<HTMLElement | null>(null)
const monthRailRef = ref<HTMLElement | null>(null)

function centerActiveMonthInRail(m: number) {
  const rail = monthRailRef.value
  if (!rail || rail.scrollWidth <= rail.clientWidth) return
  const btn = rail.querySelector<HTMLElement>(`[data-month-btn="${m}"]`)
  if (!btn) return
  const targetLeft = btn.offsetLeft - (rail.clientWidth - btn.offsetWidth) / 2
  rail.scrollTo({ left: Math.max(0, targetLeft), behavior: 'smooth' })
}

watch(() => route.query.mua, (value) => {
  const nextMonth = monthFromQuery(value)
  if (nextMonth && nextMonth !== month.value) month.value = nextMonth
})

watch(month, (m) => {
  if (monthFromQuery(route.query.mua) !== m) {
    router.replace({ query: { ...route.query, mua: String(m) } })
  }
  visibleCount.value = PAGE_SIZE
  nextTick(() => centerActiveMonthInRail(m))
})

onMounted(() => {
  nextTick(() => centerActiveMonthInRail(month.value))
})

function quarterOf(m: number) {
  if (m === 12) return { key: 'spring', tag: 'mùa khô mát mẻ', note: 'Mùa khô trở lại, bưởi Năm Roi chín vàng và thời tiết mát mẻ nhất năm.' }
  if (m >= 1 && m <= 3) return { key: 'spring', tag: 'mùa xuân miệt vườn', note: 'Tiết trời mát mẻ, hợp đạp xe nhà vườn và chèo xuồng sông nước.' }
  if (m >= 4 && m <= 5) return { key: 'bloom', tag: 'đầu mùa nắng', note: 'Vườn cây rộn ràng vào vụ, thời điểm dạo chơi và ngắm cảnh dễ chịu.' }
  if (m >= 6 && m <= 8) return { key: 'summer', tag: 'cao điểm mùa hè', note: 'Nắng vàng rõ, nhiều đặc sản vào chính vụ nhất trong năm.' }
  if (m >= 9 && m <= 10) return { key: 'harvest', tag: 'mùa thu hoạch', note: 'Đồng quê vào mùa trái chín, hợp tham quan miệt vườn và ăn trái cây tại chỗ.' }
  return { key: 'flood', tag: 'mùa nước nổi', note: 'Sông nước dâng cao, mùa của bông điên điển, cá linh non và những chuyến xuồng đồng.' }
}
const seasonQuarter = computed(() => quarterOf(month.value))

const heroSubtitle = computed(() =>
  `Gợi ý trải nghiệm, đặc sản và món ăn đúng mùa trong tháng ${month.value} tại Vĩnh Long.`,
)

const { data, error: fetchError } = await useAsyncData('season-entities', () =>
  apiFetch<{ entities: Entity[]; total: number }>(`/api/entities?type=${WEDGE_TYPES.join(',')}&fields=card&limit=500`),
  {
    transform: (res) => ({
      total: Number(res?.total || 0),
      entities: Array.isArray(res?.entities)
        ? res.entities
            .filter(e => Array.isArray(e?.season?.months) && e.season.months.length > 0)
            .map(trimSeasonEntity)
        : [],
    }),
  },
)

const wedge = computed(() => data.value?.entities || [])

function score(e: Entity) { return relevanceScore(e, String(month.value)) }
function isInSeason(e: Entity) { return (e.season?.months || []).includes(month.value) }
function isPeak(e: Entity) { return (e.season?.peak || []).includes(month.value) }

function hasRealImage(e: Entity): boolean {
  return Boolean(
    e.image_descriptor?.url
    || (Array.isArray(e.image_descriptors) && e.image_descriptors.some(d => Boolean(d?.url) && d.source_class !== 'placeholder')),
  )
}

function compareByImageAndScore(a: Entity, b: Entity): number {
  const imgDiff = Number(hasRealImage(b)) - Number(hasRealImage(a))
  if (imgDiff !== 0) return imgDiff
  return (score(b) || 0) - (score(a) || 0)
}

const ranked = computed(() =>
  wedge.value
    .filter((e: Entity) => score(e) >= 2)
    .sort(compareByImageAndScore),
)

// Client-side pagination: bound hydration cost on the full "Tất cả đang mùa"
// grid (perf audit P2). First PAGE_SIZE render on the server for SEO/first-
// paint; "Xem thêm" reveals more without a refetch. Reset happens in the
// existing watch(month, ...) above, since month is the only filter here.
const PAGE_SIZE = 12
const visibleCount = ref(PAGE_SIZE)
const inSeasonItems = computed(() => wedge.value.filter((e: Entity) => isInSeason(e)))
const peakItems = computed(() => wedge.value.filter((e: Entity) => isPeak(e)).sort(compareByImageAndScore).slice(0, 4))
const peakIds = computed(() => new Set(peakItems.value.map((e: Entity) => e.id)))

const typeSections = computed(() =>
  WEDGE_TYPES
    .map(t => ({
      type: t,
      label: TYPE_META[t]?.label || t,
      desc: TYPE_DESC[t] || '',
      items: ranked.value.filter((e: Entity) => e.type === t && !peakIds.value.has(e.id)),
    }))
    .filter(c => c.items.length > 0)
)

const featuredSeasonIds = computed(() => {
  const ids = new Set(peakIds.value)
  for (const cat of typeSections.value) {
    for (const item of cat.items.slice(0, 4)) ids.add(item.id)
  }
  return ids
})
const remainingRanked = computed(() => ranked.value.filter((e: Entity) => !featuredSeasonIds.value.has(e.id)))
const visibleRanked = computed(() => remainingRanked.value.slice(0, visibleCount.value))

const monthCountMap = computed(() => {
  const counts = new Map<number, number>()
  for (const e of wedge.value) {
    for (const m of (e.season?.months || [])) {
      counts.set(m, (counts.get(m) || 0) + 1)
    }
  }
  return counts
})

function countByMonth(m: number) {
  return monthCountMap.value.get(m) || 0
}

const seasonalTideCue = computed(() => {
  const m = month.value
  if (m >= 1 && m <= 3) return 'Mùa nước trong, gió chướng nhẹ, thuận tiện xuồng ghe cù lao'
  if (m >= 4 && m <= 5) return 'Giao mùa nắng ấm, con nước ròng buổi sáng, nước lớn chiều tà'
  if (m >= 6 && m <= 8) return 'Mùa mưa Nam Bộ, nước dâng đều, vườn cây ăn trái vào vụ chính'
  if (m >= 9 && m <= 11) return 'Đỉnh lũ Mekong (nước nổi), cá linh và điên điển tràn bờ sông'
  return 'Nước giật rút chậm, gió bấc se lạnh, chuẩn bị làng hoa Tết'
})

useSeoMeta({
  title: () => pc('seo_title', `Tháng ${month.value}: đi đâu, ăn gì ở Vĩnh Long | Vĩnh Long 360`),
  description: () => pc('seo_description'),
  ogTitle: () => pc('og_title'),
  ogDescription: () => pc('og_description'),
  ogUrl: canonicalUrl('/theo-mua'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/theo-mua')
  const schemaGraph = omitGraphFaq(omitGraphBreadcrumb(buildSeasonalitySchemaGraph({
    month: month.value,
    quarterTag: seasonQuarter.value.tag,
    quarterNote: seasonQuarter.value.note,
    totalInSeason: inSeasonItems.value.length,
    items: inSeasonItems.value.slice(0, 24).map((e: Entity) => ({
      id: e.id,
      name: e.name,
      type: e.type,
      summary: (e as Record<string, any>).card_teaser || e.summary || '',
    })),
    canonicalUrl: pageUrl,
  })))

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
/* DESIGN.md v8.0 Editorial Seasonal Almanac — single accent (--color-action), open hairlines */
.season-tide-cue {
  display: inline-flex; align-items: center; gap: var(--space-1);
  padding: 2px var(--space-2); border-radius: var(--radius-pill, 999px);
  background: color-mix(in srgb, var(--color-material-river) 10%, transparent);
  color: var(--color-text-muted); font-size: var(--text-xs); font-weight: var(--weight-medium);
}

.season-picker-bar { display: flex; flex-direction: column; gap: var(--space-2); }
.season-picker-meta { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--space-2) var(--space-4); }
.season-timeline--top { margin: 0; overflow-x: auto; scrollbar-width: thin; }
.stl-track { display: grid; grid-template-columns: repeat(12, minmax(44px, 1fr)); gap: var(--space-1); }
.stl-cell {
  position: relative; height: 44px; min-height: 44px; min-width: 44px;
  border: 1px solid var(--color-border); border-radius: var(--radius-control);
  background: var(--color-surface); color: var(--color-text); cursor: pointer;
  display: flex; align-items: center; justify-content: center; padding: 0;
  font-size: var(--text-xs); font-weight: var(--weight-medium); font-variant-numeric: tabular-nums;
  transition: border-color .2s var(--ease-out), background-color .2s var(--ease-out), color .2s var(--ease-out);
}
.stl-cell::before { content: ""; position: absolute; top: 50%; left: 50%; min-width: 44px; min-height: 44px; transform: translate(-50%, -50%); }
.stl-cell:hover { border-color: var(--color-action); color: var(--color-action); }
.stl-cell:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.stl-cell.is-now { background: var(--color-action); border-color: var(--color-action); color: var(--color-on-action); font-weight: var(--weight-bold); }
.stl-m { color: inherit; }

.type-section-divider { height: 1px; margin: var(--space-6) 0; background: var(--color-border); }
.season-band { padding-block: var(--space-4); margin-block: var(--space-2); background: transparent; border: 0; }
.peak-banner {
  background: transparent; border: 0; border-bottom: 1px solid var(--color-border);
  border-radius: 0; padding: 0 0 var(--space-3); margin: 0 0 var(--space-4); box-shadow: none;
}
.peak-banner h2 { margin: 0 0 var(--space-1); font-family: var(--font-editorial); font-weight: 500; }
.peak-banner p { margin: 0; color: var(--color-text-muted); font-size: var(--text-sm); }

@media (min-width: 769px) {
  .season-shelf-row {
    display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: var(--space-4);
    overflow: visible; padding-inline: 0; mask-image: none; -webkit-mask-image: none;
  }
  .season-shelf-row > * { flex: initial; }
}
.season-item { position: relative; display: flex; flex-direction: column; gap: var(--space-1); min-width: 0; }
.see-all-count { font-size: var(--text-sm); color: var(--color-text-muted); font-variant-numeric: tabular-nums; }
.season-almanac-summary { margin-top: var(--space-4); }

/* Per-type empty states — Open Architectural Hairline Ledger */

/* B2B callout (§1.4: contact only, no order form — open 1px hairline row) */
.b2b-callout {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--space-4);
  background: transparent; border: 0; border-block: 1px solid var(--color-border); border-radius: 0;
  padding: var(--space-4) 0; margin: var(--space-6) 0; box-shadow: none;
}
.b2b-callout-text { font-size: var(--text-sm); line-height: var(--leading-relaxed); color: var(--color-text); flex: 1 1 280px; }
.b2b-callout-text strong { font-family: var(--font-editorial); color: var(--color-text); }
.b2b-callout-link {
  display: inline-flex; align-items: center; gap: var(--space-1); min-height: 44px;
  padding: var(--space-2) var(--space-4); border-radius: var(--radius-control);
  background: var(--color-action); color: var(--color-on-action);
  font-weight: var(--weight-semibold); font-size: var(--text-sm); white-space: nowrap;
  transition: background-color .2s var(--ease-out);
}
.b2b-callout-link:hover { background: var(--color-action-hover); }
.b2b-callout-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 3px; }
.b2b-arrow { display: inline-block; margin-left: var(--space-1); font-size: .95rem; }

@media (max-width: 640px) {
  .b2b-callout-link { width: 100%; justify-content: center; }
  .stl-track { gap: 2px; }
}
@media (prefers-reduced-motion: reduce) {
  .stl-cell, .b2b-callout-link { transition: none; }
}
</style>
