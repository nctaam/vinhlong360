<template>
  <section class="page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Tuyến đường gợi ý' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title') }}</h1>
      <p>{{ pc('hero_subtitle') }}</p>
    </header>

    <div v-if="Object.keys(CURRENT_AREA_META).length > 1" class="block">
      <div class="controls">
        <p class="control-label">Khu vực</p>
        <div class="chip-row" role="group" aria-label="Lọc theo khu vực">
          <button type="button" :class="['chip', { active: areaFilter === 'all' }]" :aria-pressed="areaFilter === 'all'" @click="areaFilter = 'all'">Tất cả</button>
          <button type="button"
            v-for="(meta, key) in CURRENT_AREA_META"
            :key="key"
            :class="['chip', { active: areaFilter === key }]"
            :aria-pressed="areaFilter === key"
            @click="areaFilter = key as string"
          ><IconLine :name="meta.icon || 'pin'" class="chip-area-icon" /> {{ meta.name }}</button>
        </div>
      </div>
    </div>

    <p v-if="areaFilter !== 'all' || Object.keys(CURRENT_AREA_META).length > 1" class="result-meta" aria-live="polite">{{ filtered.length }} tuyến đường</p>

    <div v-if="filtered.length" class="route-grid">
      <article v-for="r in filtered" :key="r.id" class="route-card" :aria-label="r.name + ' - ' + r.duration">
        <div class="route-header">
          <img :src="routeCover(r)" alt="" class="route-thumb" width="96" height="72" loading="lazy" decoding="async" />
          <div class="route-header-copy">
            <h2 class="route-name">{{ r.name }}</h2>
            <p class="route-meta-line">{{ r.stops.length }} điểm dừng · {{ r.duration }} · {{ r.distance }}</p>
          </div>
        </div>
        <div class="route-body">
          <p>{{ r.description }}</p>

          <!-- "Tuyến này hợp mùa nào?" — cross-link tying the road to the almanac. -->
          <NuxtLink v-if="routeSeasonTag(r)" :to="`/theo-mua?mua=${routeSeasonTag(r)!.month}`" class="route-season-tag">
            <span aria-hidden="true"><IconLine name="calendar" /></span> Hợp mùa: {{ routeSeasonTag(r)!.label }}
          </NuxtLink>

          <h3 class="route-stops-head">Điểm dừng chân</h3>
          <ol class="route-rail">
            <li v-for="(stop, i) in r.stops" :key="i" class="rail-stop">
              <span class="rail-dot" aria-hidden="true">{{ i + 1 }}</span>
              <span class="rail-text">
                <strong>{{ stop.name }}</strong>
                <span v-if="stop.note">: {{ stop.note }}</span>
              </span>
            </li>
          </ol>

          <div class="route-tips" v-if="r.tips">
            <span class="route-tips-eyebrow">Mẹo đi đường</span>
            {{ r.tips }}
          </div>
          <div class="route-links">
            <button type="button" class="btn btn-primary btn-sm route-preview-btn" @click="openRoutePreview(r)">
              <IconLine name="map" aria-hidden="true" /> Bản đồ lộ trình
            </button>
            <NuxtLink :to="{ path: '/tao-lich-trinh', query: { title: r.name } }" class="btn btn-outline btn-sm">
              <IconLine name="plus" aria-hidden="true" /> Lập lịch trình
            </NuxtLink>
          </div>
        </div>
      </article>
    </div>

    <!-- Designed empty state (e.g. filter to an area with 0 routes) -->
    <div v-else class="block">
      <EmptyState
        icon-name="route"
        title="Không tìm thấy tuyến"
        message="Chưa có tuyến đường gợi ý cho khu vực này. Vui lòng chọn khu vực khác."
      >
        <template #actions>
          <button type="button" class="btn btn-outline" @click="areaFilter = 'all'">Xem tất cả khu vực</button>
        </template>
      </EmptyState>
    </div>

    <!-- Editorial (placed below route cards so users scan visual routes first) -->
    <section v-once class="page-article">
      <h2>Tự khám phá Vĩnh Long bằng xe máy hoặc ô tô</h2>
      <p>Các tuyến đường dưới đây được xây dựng cho người muốn <strong>tự đi</strong> mà không cần tour hay hướng dẫn viên. Mỗi tuyến ghi rõ khoảng cách, thời gian di chuyển và các điểm dừng theo thứ tự hợp lý. Đường liên vùng kết nối giữa các xã, phường của tỉnh Vĩnh Long phần lớn là đường nhựa tốt, phù hợp cả xe máy lẫn ô tô 4-7 chỗ.</p>
      <p>Nếu đi xe máy, ưu tiên khởi hành sáng sớm (trước 7h) để tránh nắng và tận dụng ánh sáng đẹp. Nên mang theo áo mưa vì vùng này hay có mưa rào chiều, đặc biệt từ tháng 6 đến tháng 11. Đường vào các làng nghề đôi khi hẹp và dốc cầu, cần chạy chậm khi qua khu dân cư.</p>
    </section>

    <!-- Cross-links -->
    <CatalogCrossLinks subtitle="Xem thêm chuyên mục liên quan" />

    <!-- Interactive Route Preview Modal -->
    <Teleport to="body">
      <div
        v-if="previewRoute"
        class="route-modal-backdrop"
        role="presentation"
        @click.self="closeRoutePreview"
      >
        <div
          ref="routePreviewDialog"
          class="route-preview-dialog"
          role="dialog"
          aria-modal="true"
          :aria-labelledby="'route-preview-title-' + previewRoute.id"
        >
          <div class="route-preview-header">
            <div class="route-preview-header-copy">
              <span class="route-preview-kicker">
                {{ AREA_META[previewRoute.area]?.name || 'Lộ trình khám phá' }} · {{ previewRoute.duration }} · {{ previewRoute.distance }}
              </span>
              <h2 :id="'route-preview-title-' + previewRoute.id" class="route-preview-title">
                {{ previewRoute.name }}
              </h2>
            </div>
            <button
              type="button"
              class="route-preview-close"
              aria-label="Đóng bản đồ lộ trình"
              @click="closeRoutePreview"
            >
              <IconLine name="x" aria-hidden="true" />
            </button>
          </div>

          <div class="route-preview-body">
            <!-- Map Waypoint Canvas -->
            <div class="route-preview-map-pane">
              <div class="route-preview-map-canvas" role="region" aria-label="Sơ đồ trạm dừng">
                <svg
                  viewBox="0 0 600 320"
                  class="route-map-svg"
                  preserveAspectRatio="xMidYMid meet"
                  role="group"
                  aria-label="Sơ đồ không gian các điểm dừng"
                >
                  <defs>
                    <linearGradient id="routeWaterGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                      <stop offset="0%" stop-color="var(--color-material-river)" stop-opacity="0.1" />
                      <stop offset="100%" stop-color="var(--color-material-river, var(--color-action))" stop-opacity="0.22" />
                    </linearGradient>
                  </defs>
                  <rect width="100%" height="100%" fill="var(--bg-alt)" rx="12" />
                  <path
                    d="M 0 110 Q 150 70 300 130 T 600 120 L 600 200 Q 450 240 300 190 T 0 210 Z"
                    fill="url(#routeWaterGradient)"
                  />
                  <path
                    :d="routeSvgPath(previewRoute.stops)"
                    class="route-path-line"
                    fill="none"
                    stroke="var(--color-action)"
                    stroke-width="3"
                    stroke-dasharray="6 4"
                  />
                  <g
                    v-for="(stop, idx) in previewRoute.stops"
                    :key="idx"
                    class="route-waypoint-pin"
                    :class="{ 'is-active': selectedStopIndex === idx }"
                    tabindex="0"
                    role="button"
                    :aria-label="`Trạm ${idx + 1}: ${stop.name}`"
                    @click="selectedStopIndex = idx"
                    @keydown.enter="selectedStopIndex = idx"
                    @keydown.space.prevent="selectedStopIndex = idx"
                  >
                    <circle
                      :cx="stopCoords(idx, previewRoute.stops.length)[0]"
                      :cy="stopCoords(idx, previewRoute.stops.length)[1]"
                      r="16"
                      class="waypoint-circle"
                    />
                    <text
                      :x="stopCoords(idx, previewRoute.stops.length)[0]"
                      :y="stopCoords(idx, previewRoute.stops.length)[1] + 5"
                      text-anchor="middle"
                      class="waypoint-num"
                    >{{ idx + 1 }}</text>
                    <text
                      :x="stopCoords(idx, previewRoute.stops.length)[0]"
                      :y="stopCoords(idx, previewRoute.stops.length)[1] + (idx % 2 === 0 ? -22 : 28)"
                      text-anchor="middle"
                      class="waypoint-name-label"
                    >{{ stop.name }}</text>
                  </g>
                </svg>
              </div>

              <!-- Selected Waypoint Card -->
              <div v-if="currentPreviewStop" class="route-waypoint-info-card">
                <div class="waypoint-card-header">
                  <span class="waypoint-order-badge">Trạm dừng số {{ selectedStopIndex + 1 }} / {{ previewRoute.stops.length }}</span>
                  <div class="waypoint-card-nav">
                    <button
                      type="button"
                      class="btn btn-outline btn-sm"
                      :disabled="selectedStopIndex === 0"
                      aria-label="Xem trạm trước"
                      @click="selectedStopIndex = Math.max(0, selectedStopIndex - 1)"
                    >
                      <IconLine name="arrow-left" aria-hidden="true" /> Trước
                    </button>
                    <button
                      type="button"
                      class="btn btn-outline btn-sm"
                      :disabled="selectedStopIndex >= previewRoute.stops.length - 1"
                      aria-label="Xem trạm tiếp theo"
                      @click="selectedStopIndex = Math.min(previewRoute.stops.length - 1, selectedStopIndex + 1)"
                    >
                      Sau <IconLine name="arrow-right" aria-hidden="true" />
                    </button>
                  </div>
                </div>
                <h3 class="waypoint-card-title">{{ currentPreviewStop.name }}</h3>
                <p v-if="currentPreviewStop.note" class="waypoint-card-note">
                  {{ currentPreviewStop.note }}
                </p>
              </div>
            </div>

            <!-- Waypoint List Sidebar -->
            <div class="route-preview-sidebar">
              <h3 class="route-preview-sidebar-title">Lộ trình di chuyển</h3>
              <ol class="route-preview-stops-rail">
                <li
                  v-for="(stop, idx) in previewRoute.stops"
                  :key="idx"
                  class="preview-rail-li"
                >
                  <button
                    type="button"
                    class="preview-rail-item"
                    :class="{ 'is-selected': selectedStopIndex === idx }"
                    :aria-pressed="selectedStopIndex === idx"
                    @click="selectedStopIndex = idx"
                  >
                    <span class="preview-rail-badge">{{ idx + 1 }}</span>
                    <span class="preview-rail-meta">
                      <strong>{{ stop.name }}</strong>
                      <span v-if="stop.note">{{ stop.note }}</span>
                    </span>
                  </button>
                </li>
              </ol>
              <div class="route-preview-dialog-actions">
                <NuxtLink
                  :to="{ path: '/tao-lich-trinh', query: { title: previewRoute.name } }"
                  class="btn btn-primary btn-sm preview-action-btn"
                  @click="closeRoutePreview"
                >
                  <IconLine name="plus" /> Lập lịch trình tuyến này
                </NuxtLink>
                <NuxtLink
                  to="/ban-do"
                  class="btn btn-outline btn-sm preview-action-btn"
                  @click="closeRoutePreview"
                >
                  <IconLine name="compass" /> Mở trên bản đồ
                </NuxtLink>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
  </section>
</template>

<script setup lang="ts">
import { AREA_META, CURRENT_AREA_META } from '~/composables/useConstants'
import { DEFAULT_ROUTES, type RouteDef, type RouteStop } from '~/utils/routesContent'

useReveal()
const { f: pc } = usePageContent('tuyen_duong')
const { get: ss } = useSiteSettings()

const areaFilter = ref('all')

// Admin-editable via `tuyen_duong.routes` (JSON); falls back to DEFAULT_ROUTES.
const ROUTES = computed(() => {
  const r = ss('tuyen_duong.routes', DEFAULT_ROUTES)
  return Array.isArray(r) && r.length ? r : DEFAULT_ROUTES
})

const filtered = computed(() => {
  if (areaFilter.value === 'all') return ROUTES.value
  return ROUTES.value.filter(r => areaMatchesScope(r.area, areaFilter.value))
})

useFilterUrl({ vung: areaFilter }, { vung: 'all' })

// ── "Tuyến này hợp mùa nào?" (§2.5) ─────────────────────────────────────────
// Cross-references a route's OWN copy (id / tips) against explicit month
// ranges already stated in its `tips` field in routesContent.ts — we only tag
// routes that already carry an honest, explicit seasonal claim in their own
// text (no invented seasonality). Links to the shared /theo-mua almanac,
// reusing its existing `?mua=` query contract — no schema change.
const ROUTE_SEASON: Record<string, { month: number; label: string }> = {
  'vong-trai-cay-vinh-long': { month: 6, label: 'mùa chôm chôm, T5–T7' },
  'vong-mua-nuoc-noi': { month: 9, label: 'mùa nước nổi, T8–T11' },
}
function routeSeasonTag(r: RouteDef) {
  return ROUTE_SEASON[r.id] || null
}

const ROUTE_COVER_MAP: Record<string, string> = {
  'vong-trai-cay-vinh-long': '/img/spread/cu-lao-an-binh-640.webp',
  'lang-nghe-mang-thit': '/img/entities/lo-gach-mang-thit.webp',
  'vong-mua-nuoc-noi': '/img/spread/song-nuoc-640.webp',
  'chua-khmer-tra-vinh': '/img/entities/chua-ang.webp',
}
const ROUTE_AREA_COVER: Record<string, string> = {
  'vinh-long': '/img/area-vinh-long.webp',
  'ben-tre': '/img/area-ben-tre.webp',
  'tra-vinh': '/img/area-tra-vinh.webp',
  'lien-vung': '/img/spread/song-nuoc-640.webp',
}
function routeCover(r: RouteDef): string {
  const customCover = ROUTE_COVER_MAP[r.id]
  if (customCover) return customCover
  const text = (r.id + ' ' + (r.name || '')).toLowerCase()
  if (text.includes('gốm') || text.includes('mang-thit') || text.includes('làng nghề')) return '/img/entities/lo-gach-mang-thit.webp'
  if (text.includes('cù lao') || text.includes('trái cây') || text.includes('an-binh')) return '/img/spread/cu-lao-an-binh-640.webp'
  if (text.includes('chùa') || text.includes('khmer')) return '/img/entities/chua-ang.webp'
  if (text.includes('sông') || text.includes('nước nổi')) return '/img/spread/song-nuoc-640.webp'
  const areaCover = r.area ? ROUTE_AREA_COVER[r.area] : undefined
  return areaCover || '/img/spread/cu-lao-an-binh-640.webp'
}

const previewRoute = ref<RouteDef | null>(null)
const routePreviewDialog = ref<HTMLElement | null>(null)
const isRoutePreviewOpen = computed(() => Boolean(previewRoute.value))
const selectedStopIndex = ref(0)
const currentPreviewStop = computed<RouteStop | null>(() => {
  if (!previewRoute.value || !previewRoute.value.stops) return null
  return previewRoute.value.stops[selectedStopIndex.value] || null
})

function openRoutePreview(r: RouteDef) {
  previewRoute.value = r
  selectedStopIndex.value = 0
}

function closeRoutePreview() {
  previewRoute.value = null
}

useModalA11y(isRoutePreviewOpen, routePreviewDialog, { onClose: closeRoutePreview, inertBackground: true })

function stopCoords(index: number, total: number): [number, number] {
  if (total <= 1) return [300, 160]
  const progress = index / (total - 1)
  const x = 70 + progress * 460
  const wave = Math.sin(progress * Math.PI * 2) * 45
  const alt = (index % 2 === 1 ? 20 : -20)
  const y = 160 + wave + alt
  return [Math.round(x), Math.round(y)]
}

function routeSvgPath(stops?: any[]): string {
  if (!stops || !stops.length) return ''
  return stops.map((_, i) => {
    const [x, y] = stopCoords(i, stops.length)
    return `${i === 0 ? 'M' : 'L'} ${x} ${y}`
  }).join(' ')
}

function onModalKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape' && previewRoute.value) {
    closeRoutePreview()
  }
}

onMounted(() => {
  window.addEventListener('keydown', onModalKeydown)
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onModalKeydown)
})

useSeoMeta({
  ogType: 'website',
  title: () => pc('seo_title') || 'Tuyến đường gợi ý Vĩnh Long | Vĩnh Long 360',
  description: () => pc('seo_description') || 'Các tuyến đường tự khám phá qua miệt vườn, làng nghề và văn hóa tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025).',
  ogTitle: () => pc('og_title') || 'Tuyến đường gợi ý | Vĩnh Long 360',
  ogDescription: () => pc('og_description') || 'Tự khám phá Vĩnh Long bằng xe máy hoặc ô tô.',
  ogUrl: () => canonicalUrl('/tuyen-duong'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/tuyen-duong')
  const schemaGraph = omitGraphFaq(omitGraphBreadcrumb(buildRoutesCatalogSchemaGraph({
    routes: ROUTES.value.map((r: any) => ({
      id: r.id,
      name: r.name,
      description: r.description,
      duration: r.duration,
      distance: r.distance,
      area: r.area,
      stops: r.stops,
    })),
    totalCount: ROUTES.value.length,
    canonicalUrl: pageUrl,
  })))

  return {
    link: [{ rel: 'canonical', href: pageUrl }],
    script: [{
      key: 'site-website-jsonld',
      type: 'application/ld+json',
      innerHTML: safeJsonLd(schemaGraph),
    }],
  }
})
</script>

<style scoped>
/* DESIGN.md v8.0 Editorial Hairline Route Ledger — single accent (--color-action) */
.route-grid { display: flex; flex-direction: column; border-block-start: 1px solid var(--color-border); counter-reset: route-dossier; }
.route-card { counter-increment: route-dossier; position: relative; background: transparent; border: 0; border-block-end: 1px solid var(--color-border); border-radius: 0; padding: var(--space-6) 0; box-shadow: none; }
.route-header { display: flex; gap: var(--space-4); align-items: center; padding: 0 0 var(--space-4); background: transparent; color: var(--color-text); border: 0; }
.route-header::after { content: "TUYẾN " counter(route-dossier, decimal-leading-zero); margin-inline-start: auto; font-family: var(--font-sans); font-weight: var(--weight-semibold); font-size: var(--text-xs); font-variant-numeric: tabular-nums; color: var(--color-text-muted); white-space: nowrap; }
.route-header-copy { min-width: 0; }
.route-header .route-name { margin: 0 0 var(--space-1); font-family: var(--font-editorial); font-size: clamp(1.2rem, 2vw, 1.5rem); font-weight: 500; line-height: 1.25; letter-spacing: -0.015em; color: var(--color-text); text-wrap: balance; overflow-wrap: break-word; }
.route-meta-line { margin: 0; font-size: var(--text-sm); font-weight: var(--weight-medium); color: var(--color-text-muted); font-variant-numeric: tabular-nums; }
.route-thumb { width: 96px; height: 72px; border-radius: var(--radius-surface); object-fit: cover; flex-shrink: 0; background: var(--color-surface-subtle); }
.chip-area-icon { margin-right: .25rem; font-size: .95em; }
.route-body { padding: 0; }
.route-body > p { margin: 0 0 var(--space-3); max-width: var(--measure-read); line-height: var(--leading-relaxed); color: var(--color-text); }
.route-stops-head { font-size: var(--text-sm); font-weight: var(--weight-semibold); color: var(--color-text-muted); margin: var(--space-4) 0 var(--space-3); }

.route-season-tag {
  display: inline-flex; align-items: center; gap: var(--space-1); min-height: 44px;
  font-size: var(--text-sm); font-weight: var(--weight-medium); color: var(--color-action);
  text-decoration: underline; text-underline-offset: 3px; border-radius: var(--radius-control);
  margin-bottom: var(--space-2);
}
.route-season-tag:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

.route-rail { position: relative; list-style: none; margin: 0 0 var(--space-4); padding: 0 0 0 var(--space-8); }
.route-rail::before { content: ""; position: absolute; left: 10px; top: 6px; bottom: 6px; width: 1px; background: var(--color-border-strong); border-radius: var(--radius-pill, 999px); }
.rail-stop { position: relative; display: flex; align-items: baseline; gap: var(--space-3); padding: 2px 0; margin-bottom: var(--space-2); line-height: var(--leading-normal); }
.rail-stop:last-child { margin-bottom: 0; }
.rail-dot {
  position: absolute; left: -31px; top: 1px; width: 22px; height: 22px; border-radius: var(--radius-pill, 999px);
  display: flex; align-items: center; justify-content: center; font-size: var(--text-2xs); font-weight: var(--weight-bold);
  font-variant-numeric: tabular-nums; background: var(--color-surface); color: var(--color-action);
  border: 1px solid var(--color-action);
}
.rail-text { min-width: 0; flex: 1; overflow-wrap: break-word; }
.rail-text strong { color: var(--color-text); }
.rail-text span { color: var(--color-text-muted); font-size: var(--text-sm); }

/* Wave 9: Open Left-Rule Field Note — unboxed from nested card-in-card */
.route-tips {
  background: transparent; padding: var(--space-1) 0 var(--space-1) var(--space-3); border-radius: 0;
  font-size: var(--text-sm); margin-bottom: var(--space-4); line-height: var(--leading-normal);
  border: 0; border-inline-start: 2px solid var(--color-action); box-shadow: none; max-width: var(--measure-read);
}
.route-tips-eyebrow { display: block; font-size: var(--text-xs); font-weight: var(--weight-semibold); color: var(--color-action); margin-bottom: 2px; }
.route-links { display: flex; gap: var(--space-2); flex-wrap: wrap; }

@media (max-width: 640px) {
  .route-thumb { width: 72px; height: 54px; }
  .route-header { align-items: flex-start; }
  .route-header::after { display: none; }
}

/* ── Interactive Route Preview Modal ── */
.route-modal-backdrop {
  position: fixed; inset: 0; background: rgba(var(--black-rgb), 0.72);
  display: flex; align-items: center; justify-content: center;
  z-index: var(--z-modal); padding: var(--space-4);
}
.route-preview-dialog {
  background: var(--card); border: 1px solid var(--color-border); border-radius: var(--radius-sheet);
  box-shadow: var(--shadow-xl); width: 100%; max-width: 920px; max-height: 90dvh;
  display: flex; flex-direction: column; overflow: hidden;
  transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}
.route-preview-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: var(--space-4) var(--space-6); color: var(--color-on-action); background: var(--color-action);
}
.route-preview-kicker { display: block; font-size: var(--text-xs); opacity: 0.9; }
.route-preview-title { margin: 0; font-size: var(--text-xl); font-family: var(--font-editorial); font-weight: 500; line-height: 1.24; text-wrap: balance; overflow-wrap: break-word; }
.route-preview-close {
  display: inline-flex; align-items: center; justify-content: center; width: 44px; height: 44px; min-width: 44px; min-height: 44px;
  border-radius: var(--radius-pill, 999px); background: rgba(var(--white-rgb), 0.2); color: currentColor; border: 0; cursor: pointer;
}
.route-preview-close:hover { background: rgba(var(--white-rgb), 0.35); }
.route-preview-close:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.route-preview-body { display: grid; grid-template-columns: 1.4fr 1fr; gap: var(--space-4); padding: var(--space-5); overflow-y: auto; overscroll-behavior: contain; max-height: calc(90dvh - 80px); }
.route-preview-map-pane { display: flex; flex-direction: column; gap: var(--space-3); }
.route-preview-map-canvas { background: var(--bg-alt); border: 1px solid var(--line); border-radius: var(--radius-surface); overflow: hidden; }
.route-map-svg { width: 100%; height: auto; display: block; }
.route-path-line { stroke-linecap: round; }
.route-waypoint-pin { cursor: pointer; outline: none; }
.route-waypoint-pin:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 3px; }
.waypoint-circle {
  fill: var(--card); stroke: var(--color-action); stroke-width: 3;
  transform-box: fill-box; transform-origin: center;
  transition: fill 0.2s var(--ease-out), stroke 0.2s var(--ease-out), transform 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}
.waypoint-num { font-size: var(--text-2xs); font-weight: var(--weight-bold); fill: var(--ink); }
.waypoint-name-label { font-size: var(--text-2xs); font-weight: var(--weight-medium); fill: var(--muted); pointer-events: none; }
.route-waypoint-pin:hover .waypoint-circle, .route-waypoint-pin:focus-visible .waypoint-circle { fill: var(--color-action); transform: scale(1.12); }
.route-waypoint-pin:hover .waypoint-num, .route-waypoint-pin:focus-visible .waypoint-num,
.route-waypoint-pin.is-active .waypoint-num { fill: var(--color-on-action); }
.route-waypoint-pin:hover .waypoint-name-label, .route-waypoint-pin:focus-visible .waypoint-name-label,
.route-waypoint-pin.is-active .waypoint-name-label { fill: var(--color-action); font-weight: var(--weight-bold); }
.route-waypoint-pin.is-active .waypoint-circle { fill: var(--color-action); stroke: var(--card); stroke-width: 4; }
.route-waypoint-info-card { border-block-start: 1px solid var(--line); padding: var(--space-3) 0 0; }
.waypoint-card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: var(--space-2); }
.waypoint-order-badge { font-size: var(--text-xs); font-weight: var(--weight-semibold); color: var(--color-action); font-variant-numeric: tabular-nums; }
.waypoint-card-nav { display: flex; gap: var(--space-2); }
.waypoint-card-nav .btn { min-height: 44px; }
.waypoint-card-title { margin: 0 0 var(--space-1); font-size: var(--text-base); font-weight: var(--weight-bold); color: var(--ink); }
.waypoint-card-note { margin: 0; font-size: var(--text-sm); color: var(--muted); }
.route-preview-sidebar { display: flex; flex-direction: column; gap: var(--space-3); }
.route-preview-sidebar-title { margin: 0; font-size: var(--text-sm); font-weight: var(--weight-semibold); color: var(--muted); }
.route-preview-stops-rail { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; border-block-start: 1px solid var(--line); max-height: 280px; overflow-y: auto; overscroll-behavior: contain; }
.preview-rail-li { display: block; }
.preview-rail-item {
  width: 100%; display: flex; align-items: flex-start; gap: var(--space-2); padding: var(--space-2);
  background: transparent; color: inherit; font: inherit; text-align: left; border: 0;
  border-block-end: 1px solid var(--line); border-inline-start: 2px solid transparent;
  cursor: pointer; min-height: 44px; transition: background 0.2s var(--ease-out), border-color 0.2s var(--ease-out);
}
.preview-rail-item:hover { background: var(--overlay-subtle); }
.preview-rail-item:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; }
.preview-rail-item.is-selected { background: var(--color-action-surface); border-inline-start-color: var(--color-action); }
.preview-rail-badge {
  display: inline-flex; align-items: center; justify-content: center; width: 24px; height: 24px; min-width: 24px;
  border-radius: var(--radius-pill, 999px); font-size: var(--text-2xs); font-weight: var(--weight-bold);
  background: var(--bg-alt); color: var(--color-action); border: 1px solid var(--line);
}
.preview-rail-item.is-selected .preview-rail-badge { background: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); }
.preview-rail-meta { display: flex; flex-direction: column; gap: 1px; }
.preview-rail-meta strong { font-size: var(--text-sm); color: var(--ink); }
.preview-rail-meta span { font-size: var(--text-xs); color: var(--muted); }
.route-preview-dialog-actions { display: flex; flex-direction: column; gap: var(--space-2); margin-top: auto; padding-top: var(--space-3); border-top: 1px solid var(--line); }
.preview-action-btn { min-height: 44px; }

@media (max-width: 768px) {
  .route-preview-body { grid-template-columns: 1fr; }
  .route-preview-dialog { max-height: 95dvh; }
}
@media (prefers-reduced-motion: reduce) {
  .waypoint-circle, .route-preview-dialog, .preview-rail-item { transition: none; transform: none; }
}

/* ── High-Glare Outdoor Contrast Mode (>= 14:1) ── */
[data-outdoor-contrast="high"] .route-card { border-block-end: 2px solid var(--contrast-glare-border); background: var(--contrast-glare-bg); }
[data-outdoor-contrast="high"] .route-preview-dialog { border: 2px solid var(--contrast-glare-border); background: var(--contrast-glare-bg); }
[data-outdoor-contrast="high"] .route-preview-map-canvas { filter: var(--contrast-glare-map-filter, contrast(1.6) saturate(1.2) brightness(0.95)); }
[data-outdoor-contrast="high"] .route-map-svg { background: var(--contrast-glare-bg); }
[data-outdoor-contrast="high"] .route-path-line { stroke: var(--contrast-glare-border) !important; stroke-width: 4px !important; stroke-dasharray: none !important; }
[data-outdoor-contrast="high"] .waypoint-circle { fill: var(--contrast-glare-bg) !important; stroke: var(--contrast-glare-border) !important; stroke-width: 3px !important; }
[data-outdoor-contrast="high"] .route-waypoint-pin.is-active .waypoint-circle { fill: var(--contrast-glare-fg) !important; }
[data-outdoor-contrast="high"] .waypoint-num { fill: var(--contrast-glare-fg) !important; font-weight: 700 !important; }
[data-outdoor-contrast="high"] .route-waypoint-pin.is-active .waypoint-num { fill: var(--contrast-glare-bg) !important; }
[data-outdoor-contrast="high"] .waypoint-name-label { fill: var(--contrast-glare-fg) !important; font-weight: 700 !important; }
</style>
