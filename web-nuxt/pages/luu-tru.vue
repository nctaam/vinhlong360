<template>
  <section class="page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Lưu trú' }]" :json-ld="true" />

    <!-- Hero — Lưu trú Vĩnh Long -->
    <section class="wake-hero cat-accommodation" aria-label="Lưu trú Vĩnh Long">
      <div class="wake-hero-inner">
        <p class="wake-hero-eyebrow">TỈNH VĨNH LONG · LƯU TRÚ</p>
        <h1 class="wake-hero-title">{{ pc('hero_title', 'Nơi lưu trú & Homestay ven sông') }}</h1>
        <p class="wake-hero-sub">{{ pc('hero_subtitle', 'Danh bạ homestay nhà vườn, khu nghỉ dưỡng sinh thái ven sông và khách sạn tại Vĩnh Long.') }}</p>
      </div>
      <div v-if="allEntities.length" class="wake-hero-stats">
        <div class="stat-item">
          <CountUp :value="allEntities.length" class="stat-num" />
          <span class="stat-label">nơi lưu trú</span>
        </div>
        <div v-for="a in areaCounts" :key="a.key" class="stat-item">
          <CountUp :value="a.count" class="stat-num" />
          <span class="stat-label">{{ a.name }}</span>
        </div>
      </div>
    </section>

    <!-- Catalog-First: Search, filter & full grid directly under Hero -->
    <section ref="gridSection" class="block reveal">
      <div class="controls">
        <div class="search-row">
          <input v-model="q" type="search" enterkeyhint="search" placeholder="Tìm nơi lưu trú…" aria-label="Tìm nơi lưu trú" />
        </div>
        <p class="control-label">Khu vực</p>
        <FilterChips
          :filters="areaFilterOptions"
          :model-value="[areaFilter]"
          single-select
          aria-label="Lọc theo khu vực"
          @update:model-value="v => areaFilter = v[0] || 'all'"
        />
        <div v-if="activeFilterCount > 0" class="active-filter-ledger" role="region" aria-label="Bộ lọc đang áp dụng">
          <span class="afl-heading">Đang lọc:</span>
          <div class="afl-chips">
            <span v-if="q.trim()" class="afl-chip">
              <span class="afl-text">Tìm: “{{ q.trim() }}”</span>
              <button type="button" class="afl-remove" aria-label="Xóa từ khóa tìm kiếm" @click="q = ''"><IconLine name="x" aria-hidden="true" /></button>
            </span>
            <span v-if="areaFilter !== 'all'" class="afl-chip">
              <span class="afl-text">{{ AREA_META[areaFilter]?.name || areaFilter }}</span>
              <button type="button" class="afl-remove" aria-label="Bỏ lọc khu vực" @click="areaFilter = 'all'"><IconLine name="x" aria-hidden="true" /></button>
            </span>
            <button type="button" class="afl-clear-all" @click="clearFilters">Xóa tất cả</button>
          </div>
        </div>
      </div>

      <p class="result-meta" aria-live="polite">{{ filtered.length }} nơi lưu trú</p>
      <EmptyState v-if="fetchError" tone="error" icon-name="alert-triangle" title="Không thể tải dữ liệu" message="Kết nối đang chậm. Vui lòng thử tải lại trang." hint="Nếu vẫn chưa tải được, vui lòng thử lại sau ít phút.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refreshNuxtData('catalog-accommodation')">Thử lại</button>
        </template>
      </EmptyState>
      <SkeletonGrid v-else-if="!data" :count="6" />
      <div v-else-if="filtered.length" class="grid grid--asymmetric stay-grid">
        <EntityCard v-for="e in filtered" :key="e.id" :entity="e" color-recipe="tri-region-v1" />
      </div>
      <EmptyState v-else icon-name="home" title="Chưa thấy nơi ở phù hợp" message="Thử chọn khu vực hoặc từ khóa khác." hint="Bỏ bộ lọc khu vực để xem nơi ở khắp tỉnh — từ cù lao ven sông Tiền tới các xã ven biển.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters()"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/du-lich" class="btn btn-outline">Khám phá du lịch</NuxtLink>
        </template>
      </EmptyState>
    </section>

    <!-- Các loại hình lưu trú — editorial triad below grid -->
    <section class="block band reveal">
      <div class="sediment-head">
        <h2>Các loại hình lưu trú</h2>
      </div>
      <p class="section-desc">Chọn nơi nghỉ phù hợp theo không gian và nhu cầu chuyến đi.</p>
      <div class="stay-triad">
        <article v-for="s in stayTypes" :key="s.key" class="stay-tile" :class="`stay-${s.key}`">
          <div class="stay-tile-media">
            <img :src="s.coverSrc" :alt="s.title" loading="lazy" decoding="async" width="360" height="225" />
          </div>
          <span class="stay-tile-motif" aria-hidden="true" v-html="s.motif"></span>
          <p class="stay-tile-kicker">{{ s.kicker }}</p>
          <h3 class="stay-tile-title">{{ s.title }}</h3>
          <p class="stay-tile-body">{{ s.body }}</p>
          <p class="stay-tile-persona">Phù hợp nếu bạn muốn {{ s.persona }}</p>
          <p class="stay-tile-price">{{ s.price }}</p>
        </article>
      </div>
    </section>

    <!-- Featured -->
    <section v-if="featured.length" class="block band reveal">
      <div class="sediment-head">
        <h2>Nơi ở được yêu thích</h2>
      </div>
      <div class="scroll-row" role="region" tabindex="0" aria-label="Nơi ở được yêu thích">
        <EntityCard v-for="e in featured" :key="e.id" :entity="e" color-recipe="tri-region-v1" />
      </div>
    </section>

    <!-- Editorial context -->
    <section v-once class="page-article reveal">
      <div class="sediment-head"><h2>Ở đâu khi đi Vĩnh Long?</h2></div>
      <div class="editorial-body">
        <p>Lưu trú ở tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025) có nét sinh hoạt khác hẳn khách sạn thành phố. Đây là vùng homestay nhà vườn — khách nghỉ trong nhà gỗ giữa vườn trái cây, nghe tiếng chim buổi sáng bên rặng cây ăn trái. Nhiều cơ sở nằm trên cù lao, cần đi đò hoặc xuồng qua sông nên giữ được sự yên tĩnh riêng.</p>
        <p><strong>Tết Nguyên đán, lễ 30/4–1/5 và hè (tháng 6–8) là mùa cao điểm — nên đặt trước 1–2 tuần;</strong> ngày thường hầu như luôn còn phòng. Liên hệ thẳng điện thoại hoặc Zalo của chủ nhà thường được giá tốt hơn qua trung gian; đi nhóm đông, nhiều homestay nhận nấu ăn và dẫn tham quan vườn.</p>
      </div>
    </section>

    <CatalogFaqAccordion
      :items="STAY_CATALOG_FAQS"
      title="Hỏi đáp lưu trú & homestay Vĩnh Long"
      kicker="Hỏi đáp · Cẩm nang chỗ nghỉ"
    />

    <!-- Cross-links -->
    <CatalogCrossLinks />
  </section>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { AREA_META, CURRENT_AREA_META } from '~/composables/useConstants'
import { generateCategoryIcon } from '~/composables/useCategoryPlaceholder'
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
const nhaMotif = generateCategoryIcon('accommodation')
const natureMotif = generateCategoryIcon('nature')
const attractionMotif = generateCategoryIcon('attraction')

const stayTypes = [
  {
    key: 'homestay',
    kicker: 'HOMESTAY NHÀ VƯỜN',
    title: 'Ngủ giữa cây trái',
    body: 'Chủ nhà là nông dân, đưa bạn đi thăm vườn, chèo xuồng, nấu ăn cùng. Nhiều nơi phải đi thêm một đoạn đò hoặc xuồng mới tới.',
    persona: 'ngủ giữa vườn, ăn cơm chủ nhà nấu, không phiền đường xa',
    price: 'Thường 200.000–500.000đ/đêm, có bữa sáng',
    motif: nhaMotif,
    coverSrc: '/img/spread/cu-lao-an-binh-640.webp',
  },
  {
    key: 'resort',
    kicker: 'RESORT SINH THÁI',
    title: 'Sông nước, đủ tiện nghi',
    body: 'Hồ bơi, spa, nhà hàng — nhưng vẫn giữ bungalow trên cầu gỗ, mái lá, nhìn ra kênh rạch.',
    persona: 'nghỉ dưỡng thong thả mà vẫn thấy sông',
    price: 'Thường 800.000–2.000.000đ/đêm',
    motif: natureMotif,
    coverSrc: '/img/spread/song-nuoc-640.webp',
  },
  {
    key: 'hotel',
    kicker: 'KHÁCH SẠN PHỐ',
    title: 'Tiện di chuyển',
    body: 'Tập trung ở trung tâm các đô thị Vĩnh Long, Bến Tre, Trà Vinh (trước 7-2025) — gần chợ, gần bến xe, ít không gian miệt vườn hơn.',
    persona: 'đi công việc hoặc chỉ ghé qua một đêm',
    price: 'Thường 150.000–600.000đ/đêm',
    motif: attractionMotif,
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
/* .wake-hero* shared in assets/css/catalog.css */

/* ══════════════════════════════════════════════════════════════════════
   BA KIỂU QUA ĐÊM — editorial triad (decision tree made visible)
   ══════════════════════════════════════════════════════════════════════ */
.stay-triad {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0;
  counter-reset: stay-triad;
  border-block: 1px solid var(--line);
}
.stay-tile {
  counter-increment: stay-triad;
  position: relative;
  overflow: hidden;
  isolation: isolate;
  padding: var(--space-6) var(--space-5) var(--space-5);
  border-radius: 0;
  background: transparent;
  border: 0;
  border-inline-start: 1px solid var(--line);
  box-shadow: none;
  transition: background-color .25s var(--ease-out);
}
.stay-tile:first-child { border-inline-start: 0; padding-inline-start: 0; }
.stay-tile:last-child { padding-inline-end: 0; }
.stay-tile::before {
  content: counter(stay-triad, decimal-leading-zero);
  display: block;
  margin-bottom: var(--space-2);
  font-family: var(--font-editorial);
  font-style: italic;
  font-weight: 500;
  font-size: var(--text-2xl);
  line-height: 1;
  color: var(--color-brand);
}
.stay-tile:hover { background: color-mix(in srgb, var(--bg-warm) 55%, transparent); }
.stay-tile-media {
  position: relative;
  z-index: 1;
  width: 100%;
  aspect-ratio: 16 / 10;
  border-radius: var(--radius-surface);
  overflow: hidden;
  margin-bottom: var(--space-3);
  background: var(--bg-warm);
  border: 1px solid var(--line);
}
.stay-tile-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.stay-tile-motif {
  position: absolute; right: -10%; bottom: -12%; z-index: 0;
  width: 96px; height: 96px; opacity: .1; color: var(--color-brand);
  pointer-events: none;
}
.stay-tile.stay-resort .stay-tile-motif { color: var(--color-material-leaf); }
.stay-tile.stay-hotel .stay-tile-motif { color: var(--color-material-amber); }
.stay-tile-motif :deep(svg) { width: 100%; height: 100%; display: block; }
.stay-tile-kicker {
  position: relative; z-index: 1; margin: 0 0 var(--space-2);
  font-family: var(--font-sans); font-size: var(--text-2xs); font-weight: 700;
  letter-spacing: .1em; text-transform: uppercase; color: var(--muted);
}
.stay-tile-title {
  position: relative; z-index: 1; margin: 0 0 var(--space-3);
  font-family: var(--font-editorial); font-weight: 600;
  font-size: var(--text-xl); line-height: 1.24;
  color: var(--ink);
  overflow-wrap: break-word; text-wrap: pretty;
}
.stay-tile-body {
  position: relative; z-index: 1; margin: 0 0 var(--space-3);
  color: var(--ink); font-size: var(--text-sm); line-height: var(--leading-relaxed);
  overflow-wrap: break-word;
}
.stay-tile-persona {
  position: relative; z-index: 1; margin: 0 0 var(--space-3);
  padding-top: var(--space-3); border-top: .5px solid var(--line);
  color: var(--muted); font-size: var(--text-sm); font-style: italic;
  overflow-wrap: break-word;
}
.stay-tile-price {
  position: relative; z-index: 1; margin: 0;
  color: var(--muted); font-size: var(--text-xs); font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.dark .stay-tile:hover { background: rgba(var(--white-rgb), .02); }

@media (max-width: 900px) and (min-width: 601px) {
  .stay-triad { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 600px) {
  .stay-triad { grid-template-columns: 1fr; }
  .stay-tile { border-inline-start: 0; border-block-start: 1px solid var(--line); padding-inline: 0; }
  .stay-tile:first-child { border-block-start: 0; }
}
</style>
