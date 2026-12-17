<template>
  <section v-if="itinerary" class="page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Lịch trình', to: '/lich-trinh' }, { label: itineraryTitle }]" :json-ld="true">
      <template #before>
        <button type="button" class="bc-back" aria-label="Quay lại" @click="goBack">
          <IconLine name="arrow-left" aria-hidden="true" />
        </button>
      </template>
    </Breadcrumb>

    <header class="itin-head">
      <div class="itin-head-main">
        <h1>{{ itineraryTitle }}</h1>
        <p class="itin-head-meta">{{ areaMeta.name }} · {{ itinerary.duration }} · {{ itinerary.stops?.length || 0 }} điểm dừng</p>
      </div>

      <!-- Sun-arc rail: real per-stop dots positioned by parsed stop.time -->
      <div v-if="sunArcDots.length" class="day-arc day-arc-hero" role="img" :aria-label="`Hình dạng ngày: ${sunArcDots.length} điểm dừng từ sáng tới tối`">
        <div class="day-arc-rail">
          <span class="day-arc-track" aria-hidden="true"></span>
          <span v-for="(d, i) in sunArcDots" :key="i" class="day-arc-dot" :style="{ left: d.pct + '%' }" :title="d.name">
            <span class="day-arc-dot-num" aria-hidden="true">{{ i + 1 }}</span>
          </span>
        </div>
        <div class="day-arc-legend" aria-hidden="true">
          <span><IconLine name="cloud-sun" /> Sáng sớm</span><span><IconLine name="sun" /> Trưa</span><span><IconLine name="haze" /> Hoàng hôn</span>
        </div>
      </div>
    </header>
    <p v-if="itinerarySummaryText" class="lead lead-flush">{{ itinerarySummaryText }}</p>

    <div class="itin-actions">
      <ClientOnly>
        <SaveButton :entity="itinerarySaveShape" :show-label="true" />
        <ShareButton :title="itineraryTitle" :text="itinerary.summary || itinerary.description" />
        <button
          type="button"
          class="btn btn-outline btn-sm btn-export-pass"
          aria-label="Xuất thẻ hành trình bỏ túi"
          @click="showPassModal = true"
        >
          <IconLine name="ticket" aria-hidden="true" />
          <span>Thẻ bỏ túi</span>
        </button>
        <button
          type="button"
          class="btn btn-outline btn-sm btn-export-ics"
          aria-label="Tải lịch trình định dạng lịch (.ics)"
          @click="exportItineraryIcs"
        >
          <IconLine name="calendar" aria-hidden="true" />
          <span>Tải lịch (.ics)</span>
        </button>
        <button type="button" class="btn btn-ghost btn-sm" aria-label="Báo cáo lịch trình" @click="openReport('entity', id)"><IconLine name="flag" /> Báo cáo</button>
      </ClientOnly>
      <NuxtLink to="/tao-lich-trinh" no-prefetch class="btn btn-outline btn-sm"><IconLine name="plus" aria-hidden="true" /> Tự tạo lịch trình</NuxtLink>
    </div>

    <!-- Pocket Travel Pass: Offline Field Companion Card -->
    <div class="pocket-pass-section" role="region" aria-label="Thẻ hành trình bỏ túi ngoại tuyến">
      <div class="pocket-pass-card" data-pocket-pass-inline>
        <div class="pocket-pass-head">
          <div class="pocket-pass-meta-top">
            <span class="pocket-pass-badge"><IconLine name="ticket" aria-hidden="true" /> Thẻ hành trình bỏ túi</span>
            <span class="pocket-pass-offline-tag"><IconLine name="wifi" aria-hidden="true" /> Hoạt động ngoại tuyến</span>
          </div>
          <h2 class="pocket-pass-title">Thẻ tra cứu hành trình ngoại tuyến</h2>
          <p class="pocket-pass-subtitle">{{ itinerary.stops?.length || 0 }} chặng dừng chân · {{ PROVINCE_CONFIG.identity.provinceFullName }}</p>
        </div>
        <div class="pocket-pass-qr-wrap">
          <div class="pocket-pass-qr" role="img" aria-label="Mã QR tra cứu hành trình ngoại tuyến">
            <svg viewBox="0 0 80 80" class="qr-svg" aria-hidden="true">
              <rect x="4" y="4" width="24" height="24" rx="3" fill="none" stroke="currentColor" stroke-width="4" />
              <rect x="10" y="10" width="12" height="12" fill="currentColor" />
              <rect x="52" y="4" width="24" height="24" rx="3" fill="none" stroke="currentColor" stroke-width="4" />
              <rect x="58" y="10" width="12" height="12" fill="currentColor" />
              <rect x="4" y="52" width="24" height="24" rx="3" fill="none" stroke="currentColor" stroke-width="4" />
              <rect x="10" y="58" width="12" height="12" fill="currentColor" />
              <rect x="34" y="34" width="12" height="12" fill="currentColor" />
            </svg>
          </div>
          <button type="button" class="btn btn-outline btn-sm btn-open-pass" @click="showPassModal = true">
            <IconLine name="maximize-2" aria-hidden="true" /> Mở toàn màn hình
          </button>
        </div>
      </div>
    </div>


    <!-- Transport mode + total -->
    <ClientOnly>
      <div v-if="stopsWithCoords.length >= 2" class="transport-mode transport-mode-spaced">
        <span class="tm-label">Phương tiện:</span>
        <button type="button" v-for="m in transportModes" :key="m.value" :class="['chip', { active: transportMode === m.value }]" :aria-pressed="transportMode === m.value" @click="switchMode(m.value)">
          <IconLine :name="m.icon" aria-hidden="true" />
          <span>{{ m.label }}</span>
        </button>
      </div>
    </ClientOnly>

    <PlannerRiverTransitWarning v-if="itinerary.stops?.length" :stops="itinerary.stops" />

    <div class="sediment-head timeline-head">
      <h2>Lịch trình chi tiết</h2>
    </div>
    <ol class="timeline">
      <template v-for="(stop, idx) in (itinerary.stops || [])" :key="stopIdentity(stop) || idx">
        <!-- Chapter divider — "chapters of the day," inserted the first time
             a stop crosses into a new time-of-day band (§3: Buổi sáng / Buổi
             trưa / Buổi chiều). Quiet hairline + serif label, not a full
             section break; reuses the .sediment-head recipe's tick colors. -->
        <li v-if="isNewChapter(idx)" class="timeline-chapter" :key="'chapter-' + idx" aria-hidden="true">
          <span class="tc-label">{{ CHAPTER_LABEL[stopChapters[idx]!] }}</span>
        </li>
        <li class="step">
          <div class="step-time">
            <span class="step-index">#{{ idx + 1 }}</span>
            <span v-if="stop.time" class="step-time-val">{{ stop.time }}</span>
          </div>
          <div :class="['step-card', stop.type ? `cat-${catClass(stop.type)}` : '']">
            <span class="step-emoji" aria-hidden="true"><IconLine :name="typeIcon(stop.type)" /></span>
            <div class="step-content">
              <h3>
                <NuxtLink v-if="stopIdentity(stop)" :to="entityPath(stopIdentity(stop))" class="stop-link">{{ stop.name || stopIdentity(stop) }}</NuxtLink>
                <span v-else>{{ stop.name || 'Điểm dừng' }}</span>
              </h3>
              <div class="step-badge-row">
                <span v-if="stop.type" class="step-type-label">{{ typeLabel(stop.type) }}</span>
                <span v-if="stop.place_name" class="step-place-label">{{ stop.place_name }}</span>
                <span v-if="isMangThitStop(stop)" class="step-mangthit-badge">
                  <IconLine name="award" aria-hidden="true" />
                  <span>Di sản Mang Thít</span>
                </span>
              </div>
              <p v-if="cleanDisplayText(stop.summary)" class="summary">{{ cleanDisplayText(stop.summary) }}</p>
              <p v-if="cleanStopNote(stop)" class="step-note-callout"><IconLine name="bulb" class="tnc-icon" aria-hidden="true" /><span>{{ cleanStopNote(stop) }}</span></p>
            </div>
          </div>
        </li>
        <!-- Route leg info between stops — extended into a narrative bridge:
             not just a distance stat, but a whisper of what's coming next
             (§5/§7: "1.2km · 15 phút → tới Chợ nổi Trà Ôn"). -->
        <li v-if="idx < (itinerary.stops || []).length - 1 && routeLegs[idx]" class="route-leg" :key="'leg-' + idx">
          <div class="route-leg-line"></div>
          <div class="route-leg-info">
            {{ formatDistance(routeLegs[idx].distance) }} · {{ formatDuration(routeLegs[idx].duration) }}
            <span v-if="nextStopName(idx)" class="route-leg-next"><IconLine name="arrow-right" class="rl-arrow" aria-hidden="true" /> tới {{ nextStopName(idx) }}</span>
          </div>
        </li>
      </template>
    </ol>

    <!-- Route map -->
    <ClientOnly>
      <div v-if="stopsWithCoords.length >= 2" class="route-map-section">
        <h3>Bản đồ lộ trình</h3>
        <!-- declutter-3 T4: route-total dời từ panel transport-mode xuống đây —
             số liệu lộ trình đứng cạnh bản đồ, hết tranh chỗ với chips phương tiện -->
        <div v-if="routeResult" class="route-total">
          {{ formatDistance(routeResult.totalDistance) }} · {{ formatDuration(routeResult.totalDuration) }}
        </div>
        <div v-if="routeLoading" class="route-total route-loading">Đang tính…</div>
        <div v-if="routeError && !routeLoading" class="route-total" role="status">Chưa tính được lộ trình. <button type="button" class="chip" @click="computeRoute">Thử lại</button></div>
        <div class="route-map-wrap">
          <div v-if="routeLoading" class="route-map-loading" role="status"><IconLine name="map" /> Đang vẽ lộ trình…</div>
          <div ref="routeMapEl" class="route-map"></div>
        </div>
      </div>
    </ClientOnly>

    <!-- Related itineraries -->
    <div>
      <NuxtErrorBoundary>
        <ClientOnly>
          <LazySmartRecommendations v-if="itinerary.area" context="itinerary" title="Khám phá thêm" :limit="4" />
        </ClientOnly>
      </NuxtErrorBoundary>
    </div>

    <PocketPassModal
      v-model:open="showPassModal"
      :title="itineraryTitle"
      :stops="modalStops"
    />
  </section>
  <div v-else-if="pending" class="page" data-color-system="tri-region-v1">
    <SkeletonList :count="4" />
  </div>
  <div v-else-if="fetchError" class="page" data-color-system="tri-region-v1">
    <EmptyState :heading-level="1" icon-name="alert-triangle" tone="error" title="Không thể tải lịch trình" message="Lỗi kết nối. Vui lòng thử lại.">
      <template #actions><NuxtLink to="/lich-trinh" class="btn btn-outline btn-sm">Về danh sách</NuxtLink></template>
    </EmptyState>
  </div>
  <div v-else class="page" data-color-system="tri-region-v1">
    <EmptyState
      :heading-level="1"
      icon-name="map"
      title="Không tìm thấy lịch trình"
      message="Lịch trình này không tồn tại hoặc đã được chuyển sang chế độ riêng tư."
    >
      <template #actions>
        <NuxtLink to="/lich-trinh" class="btn btn-primary btn-sm">Xem lịch trình gợi ý</NuxtLink>
        <NuxtLink to="/tao-lich-trinh" class="btn btn-outline btn-sm">Tạo lịch trình mới</NuxtLink>
      </template>
    </EmptyState>
  </div>

  <!-- declutter-3 T14 (A3c): ReportModal page-level — trang này là 1 trong 2 consumer thật -->
  <ClientOnly><LazyReportModal /></ClientOnly>
</template>

<script setup lang="ts">
import type { Map as MapLibreMap, Marker as MapLibreMarker } from 'maplibre-gl'
import type { Itinerary, ItineraryStop } from '~/types'
import type { MapLibreModule } from '~/utils/maplibre-loader'
import { TYPE_META, AREA_META } from '~/composables/useConstants'
import { fetchRoute, formatDistance, formatDuration, type TransportMode, type RouteResult, type RouteLeg } from '~/composables/useRouting'
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'
import { downloadItineraryIcs } from '~/utils/itineraryIcal'
import PlannerRiverTransitWarning from '~/components/planner/PlannerRiverTransitWarning.vue'
import PocketPassModal from '~/components/PocketPassModal.vue'

const route = useRoute()
const id = normalizeRouteParam(route.params.id)
const encodedId = encodePathId(id)

const goBack = () => goBackOr('/lich-trinh')

const { openReport } = useReport()
const showPassModal = ref(false)

type ItineraryStopView = ItineraryStop & { place?: string; duration_minutes?: number }

function exportItineraryIcs() {
  const stops = itinerary.value?.stops as ItineraryStopView[] | undefined
  if (!stops?.length) return
  downloadItineraryIcs({
    id,
    title: itineraryTitle.value,
    summary: itinerary.value?.summary || itinerary.value?.description,
    stops: stops.map((s, i) => ({
      id: String(s.id || s.entityId || s.entity_id || `stop-${i + 1}`),
      name: s.name || `Điểm dừng ${i + 1}`,
      place_name: s.place_name || s.place || '',
      time: s.time || '',
      duration_minutes: typeof s.duration_minutes === 'number' ? s.duration_minutes : undefined,
      summary: s.summary || '',
      note: s.note || '',
    })),
  })
}

const modalStops = computed(() => {
  const stops = (itinerary.value?.stops || []) as ItineraryStopView[]
  return stops.map((s, i) => ({
    id: String(s.id || s.entityId || s.entity_id || `stop-${i}`),
    name: s.name || `Điểm dừng ${i + 1}`,
    place_name: s.place_name || s.place || '',
  }))
})

function isMangThitStop(stop: ItineraryStopView | null | undefined) {
  const text = `${stop?.name || ''} ${stop?.summary || ''} ${stop?.note || ''} ${stop?.place_name || ''}`.toLowerCase()
  return text.includes('mang thít') || text.includes('gốm') || text.includes('thầy cai')
}

const itineraryAsyncData = useAsyncData(`itinerary-${id}`, () =>
  apiFetch<Itinerary>(`/api/itineraries/${encodedId}`)
)
const { data: itinerary, error: fetchError, status } = itineraryAsyncData
const pending = computed(() => status.value === 'pending')
const itineraryTitle = computed(() => cleanDisplayText(itinerary.value?.title || itinerary.value?.name || 'Lịch trình'))
const itinerarySummaryText = computed(() => cleanDisplayText(itinerary.value?.summary || itinerary.value?.description || ''))

const areaMeta = computed(() => {
  const area = itinerary.value?.area
  return (area ? AREA_META[area] : null) || { icon: 'pin', name: area || '', blurb: '' }
})

const itinerarySaveShape = computed(() => ({
  id: `itinerary-${id}`,
  name: itinerary.value?.title || itinerary.value?.name || '',
  type: 'itinerary',
  summary: itinerary.value?.summary || itinerary.value?.description || '',
  images: [] as string[],
}))

function typeIcon(type?: string) {
  if (!type) return 'pin'
  return TYPE_META[type]?.icon || 'pin'
}

function typeLabel(type?: string) {
  if (!type) return ''
  return TYPE_META[type]?.label || type
}

function catClass(type?: string) {
  if (!type) return 'place'
  return TYPE_META[type]?.cat || 'place'
}

function stopIdentity(stop: ItineraryStopView | null | undefined): string {
  return String(stop?.id || stop?.entityId || stop?.entity_id || '')
}

function cleanDisplayText(raw?: string | null): string {
  if (!raw) return ''
  return String(raw).replace(/\s*—\s*/g, ', ').replace(/\s+/g, ' ').trim()
}

function cleanStopNote(stop: ItineraryStopView | null | undefined): string {
  const note = typeof stop?.note === 'string' ? stop.note.trim() : ''
  if (!note || note === stop?.summary) return ''
  const sid = stopIdentity(stop)
  if (sid && note.includes(sid) && stop?.name) {
    return cleanDisplayText(note.replaceAll(sid, stop.name))
  }
  return cleanDisplayText(note)
}

// ── Time-of-day parsing (signature moment, §10 sun-arc rail + timeline
// chaptering). `stop.time` is free Vietnamese text — literal clock times
// ("06:30", "6h sáng"), period labels ("Sáng sớm", "Trưa", "Hoàng hôn"), and
// multi-day/weekday prefixes ("Ngày 2 – Chiều", "CN – Sáng"), plus non-time
// labels ("Mua quà", "Tráng miệng"). We resolve each to an hour-of-day (0–24)
// for positioning along the dawn→dusk gradient — real per-stop math, not
// decorative (§7 premium cue).
const PERIOD_HOUR: Record<string, number> = {
  'sáng sớm': 5.5, 'sớm': 5.5, 'bình minh': 5.5,
  'giữa sáng': 8.5, 'sáng': 7.5,
  'trưa': 11.5,
  'xế chiều': 15.5, 'xế': 15,
  'chiều': 14.5,
  'hoàng hôn': 17.5,
  'tối': 19, 'đêm': 20.5,
  'mua quà': 16, 'tráng miệng': 13,
}
function parseStopHour(timeStr?: string): number | null {
  if (!timeStr) return null
  // Strip a leading "Ngày N – " / "CN – " / "Thứ 7 – " day/weekday prefix —
  // the time-of-day tail is what matters for the sun-arc position.
  const tail = timeStr.split('–').pop()?.trim().toLowerCase() || timeStr.trim().toLowerCase()
  const clockMatch = tail.match(/(\d{1,2})[:h](\d{2})?/)
  if (clockMatch) {
    const h = Number(clockMatch[1])
    const m = clockMatch[2] ? Number(clockMatch[2]) : 0
    if (h >= 0 && h <= 24) return h + m / 60
  }
  for (const key of Object.keys(PERIOD_HOUR)) {
    if (tail.includes(key)) return PERIOD_HOUR[key] ?? null
  }
  return null
}

// Chapter boundaries mirror the sun-arc's dawn/noon/dusk bands (§3 detail-page
// layout: "Buổi sáng" / "Buổi trưa" / "Buổi chiều" dividers before 11:00 /
// 11:00–14:00 / after 14:00).
function stopChapter(hour: number | null): 'morning' | 'noon' | 'afternoon' | null {
  if (hour === null) return null
  if (hour < 11) return 'morning'
  if (hour < 14) return 'noon'
  return 'afternoon'
}
const CHAPTER_LABEL: Record<string, string> = { morning: 'Buổi sáng', noon: 'Buổi trưa', afternoon: 'Buổi chiều' }

const stopHours = computed(() => (itinerary.value?.stops || []).map(s => parseStopHour(s.time)))
const stopChapters = computed(() => stopHours.value.map(h => stopChapter(h)))
// Only render a chapter divider the FIRST time a chapter is seen, in order —
// turns one long list into 2-3 legible "chapters of the day."
function isNewChapter(idx: number) {
  const ch = stopChapters.value[idx]
  if (!ch) return false
  return stopChapters.value.slice(0, idx).every(prev => prev !== ch)
}

// Sun-arc rail dot positions (0–100%) — real per-stop time when available,
// even spread as a graceful fallback so the rail still reads meaningfully
// with zero timed stops.
const sunArcDots = computed(() => {
  const stops = itinerary.value?.stops || []
  const hours = stopHours.value
  return stops.map((s, i) => {
    const h = hours[i]
    const pct = h != null
      ? Math.min(98, Math.max(2, ((h - 5) / 15) * 100)) // 5:00–20:00 span → 0–100%
      : (i / (stops.length - 1 || 1)) * 100
    return { name: s.name || stopIdentity(s), pct }
  })
})
const nextStopName = (idx: number) => {
  const stops = itinerary.value?.stops || []
  const next = stops[idx + 1]
  return next ? (next.name || stopIdentity(next)) : ''
}

// --- Route map & routing ---
const transportModes = [
  { value: 'driving' as TransportMode, icon: 'car', label: 'Ô tô' },
  { value: 'cycling' as TransportMode, icon: 'bike', label: 'Xe đạp' },
  { value: 'foot' as TransportMode, icon: 'foot', label: 'Đi bộ' },
]

const routeMapEl = ref<HTMLElement | null>(null)
const routeResult = ref<RouteResult | null>(null)
const routeLoading = ref(false)
const transportMode = ref<TransportMode>('driving')

const routeLegs = computed<Record<number, RouteLeg>>(() => {
  if (!routeResult.value?.legs) return {}
  const map: Record<number, RouteLeg> = {}
  const coordIdxs = stopsWithCoords.value.map(s => s.idx)
  for (let i = 0; i < routeResult.value.legs.length; i++) {
    const stopIdx = coordIdxs[i]
    const leg = routeResult.value.legs[i]
    if (stopIdx !== undefined && leg) {
      map[stopIdx] = leg
    }
  }
  return map
})

interface StopCoord {
  name: string
  idx: number
  coords: [number, number]
}

const stopsWithCoords = ref<StopCoord[]>([])

const { createMap: createNDAMap } = useNDAMap()
let mapInstance: MapLibreMap | null = null
let maplibre: MapLibreModule | null = null
let markers: MapLibreMarker[] = []

// F3: dùng chuẩn chung normalizeCoords (validate hữu hạn + tự hoán đổi lat/lng đảo)
function extractCoords(raw: unknown): [number, number] | null {
  return normalizeCoords(raw)
}

function loadCoords() {
  const stops = itinerary.value?.stops
  if (!stops?.length) return

  const results: StopCoord[] = []
  for (let i = 0; i < stops.length; i++) {
    const s = stops[i]
    if (!s) continue
    const coords = extractCoords(s.coordinates)
    const stopId = s.id || s.entityId || s.entity_id || ''
    if (coords) {
      results.push({ name: s.name || stopId, idx: i, coords })
    }
  }

  stopsWithCoords.value = results
}

const routeError = ref(false)
async function computeRoute() {
  const coords = stopsWithCoords.value.map(s => s.coords)
  if (coords.length < 2) { routeResult.value = null; routeError.value = false; return }

  routeLoading.value = true
  routeResult.value = await fetchRoute(coords, transportMode.value)
  routeError.value = !routeResult.value
  routeLoading.value = false
  renderMap(routeResult.value)
}

function switchMode(mode: TransportMode) {
  transportMode.value = mode
  computeRoute()
}

let renderingMap = false
async function renderMap(result: RouteResult | null) {
  if (!import.meta.client || !routeMapEl.value || renderingMap) return
  renderingMap = true
  try {

  if (!mapInstance) {
    const res = await createNDAMap(routeMapEl.value as unknown as HTMLElement)
    mapInstance = res.map
    maplibre = res.maplibregl
    const createdMap = res.map
    createdMap.on('styleimagemissing', (e: { id: string }) => {
      if (!createdMap.hasImage(e.id)) createdMap.addImage(e.id, { width: 1, height: 1, data: new Uint8Array(4) })
    })
  }

  const map = mapInstance
  const gl = maplibre
  if (!map || !gl) return

  markers.forEach(m => m.remove())
  markers = []

  const stops = stopsWithCoords.value
  if (!stops.length) return

  stops.forEach((s) => {
    const num = s.idx + 1
    const el = document.createElement('div')
    el.className = 'route-marker'
    el.innerHTML = `<div class="rm-num">${num}</div>`
    const marker = new gl.Marker({ element: el })
      .setLngLat([s.coords[1], s.coords[0]])
      .setPopup(new gl.Popup({ offset: 25 }).setHTML(`<strong>${num}. ${escapeHtml(s.name)}</strong>`))
      .addTo(map)
    markers.push(marker)
  })

  function addRouteLine() {
    if (!map || !gl) return
    if (map.getSource('route')) {
      map.removeLayer('route-line')
      map.removeSource('route')
    }
    if (result?.geometry?.length) {
      const coords: [number, number][] = result.geometry.map((p: [number, number]) => [p[1], p[0]])
      map.addSource('route', {
        type: 'geojson',
        data: { type: 'Feature', properties: {}, geometry: { type: 'LineString', coordinates: coords } },
      })
      map.addLayer({
        id: 'route-line',
        type: 'line',
        source: 'route',
        paint: { 'line-color': 'rgb(var(--blue-rgb))', 'line-width': 4, 'line-opacity': 0.8 },
      })
      const bounds = coords.reduce(
        (b, c) => b.extend(c),
        new gl.LngLatBounds(coords[0]!, coords[0]!)
      )
      map.fitBounds(bounds, { padding: 40 })
    } else {
      const coords: [number, number][] = stops.map(s => [s.coords[1], s.coords[0]])
      const bounds = coords.reduce(
        (b, c) => b.extend(c),
        new gl.LngLatBounds(coords[0]!, coords[0]!)
      )
      map.fitBounds(bounds, { padding: 40 })
    }
  }

  if (map.isStyleLoaded()) {
    addRouteLine()
  } else {
    map.once('load', addRouteLine)
  }

  } finally { renderingMap = false }
}

watch(routeMapEl, (el) => {
  if (el && stopsWithCoords.value.length >= 2) {
    renderMap(routeResult.value)
  }
})

onMounted(() => {
  loadCoords()
  computeRoute()
})

onBeforeUnmount(() => {
  mapInstance?.remove()
  mapInstance = null
})

await itineraryAsyncData

if (import.meta.server && fetchError.value) {
  throw createError({ statusCode: 404, statusMessage: 'Không tìm thấy lịch trình' })
}

// --- SEO ---
if (itinerary.value && !itinerary.value.error) {
  const it = itinerary.value
  const itTitle = it.title || it.name || ''
  const itDesc = it.summary || it.description || ''
  useSeoMeta({
    title: `${itTitle} - vinhlong360`,
    description: itDesc,
    ogTitle: `${itTitle} - vinhlong360`,
    ogDescription: itDesc,
    ogUrl: () => itineraryUrl(String(it.id || id)),
    twitterCard: 'summary_large_image',
  })

  // Schema stops mapped via canonicalUrl(entityPath(stopId))
  const ld = omitGraphBreadcrumb(buildItineraryDetailSchemaGraph({
    itinerary: it,
    itineraryTitle: itTitle,
    itineraryDesc: itDesc,
    itineraryUrl: itineraryUrl(String(it.id || id)),
  }))

  useHead({
    link: [{ rel: 'canonical', href: itineraryUrl(String(it.id || id)) }],
    script: [
      { key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(ld) },
    ],
  })
}
</script>

<!-- detail.css nạp theo route (bỏ khỏi global entry.css; phần dùng-chung ở detail-shared.css) -->
<style src="~/assets/css/detail.css"></style>

<style scoped>
/* ══════════════════════════════════════════════════════════════════════
   Clean Utility Itinerary Detail (DESIGN.md v5.0)
   ══════════════════════════════════════════════════════════════════════ */
.itin-head {
  padding-block: var(--space-4) var(--space-4);
  border-bottom: 1px solid var(--color-border);
  margin-bottom: var(--space-4);
}
.itin-head-main h1 {
  margin: 0 0 var(--space-2);
  font-family: var(--font-sans);
  font-size: clamp(1.5rem, 2.8vw, 2.15rem);
  font-weight: var(--weight-bold);
  line-height: var(--leading-heading);
  letter-spacing: var(--tracking-tight);
  color: var(--color-text);
  text-wrap: balance;
  overflow-wrap: break-word;
}
.itin-head-meta {
  margin: 0;
  color: var(--color-text-muted);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  max-width: var(--measure-read);
}
.lead-flush {
  max-width: var(--measure-read);
  margin: 0 0 var(--space-4);
  color: var(--color-text-muted);
  font-size: var(--text-base);
  line-height: var(--leading-body);
  text-wrap: pretty;
}
:deep(.bc-back) {
  min-width: 44px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.day-arc { position: relative; margin-top: var(--space-5); }
.day-arc-hero { min-height: 58px; }
.day-arc-rail { position: relative; height: 28px; margin-inline: 14px; }
.day-arc-track {
  position: absolute; left: 0; right: 0; top: 13px; height: 2px; border-radius: var(--radius-pill);
  background: var(--color-border-strong);
  transform-origin: left center;
}
.day-arc-dot {
  position: absolute; top: 3px; transform: translateX(-50%);
  display: flex; align-items: center; justify-content: center;
  width: 22px; height: 22px; border-radius: 50%;
  background: var(--color-surface); color: var(--color-brand);
  border: 2px solid var(--color-brand);
  box-shadow: none;
  font-size: var(--text-2xs); font-weight: var(--weight-bold); font-variant-numeric: tabular-nums;
  cursor: default;
  transition: transform var(--duration-fast) var(--ease-ui);
}
.day-arc-dot:hover { transform: translateX(-50%) scale(1.1); }
.day-arc-dot-num { line-height: 1; }
.day-arc-legend {
  display: flex; justify-content: space-between; margin-top: var(--space-2);
  font-size: var(--text-xs); color: var(--color-text-muted);
  font-weight: var(--weight-medium);
}

.itin-actions { display: flex; gap: var(--space-2); flex-wrap: wrap; margin: var(--space-4) 0; }
.itin-actions .btn { min-height: 44px; min-width: 44px; box-shadow: none; background-image: none; transition: border-color var(--duration-fast) var(--ease-ui), background-color var(--duration-fast) var(--ease-ui), transform var(--duration-fast) var(--ease-ui); }
.itin-actions :deep(.btn),
.itin-actions :deep(.save-btn-sm) { min-height: 44px; min-width: 44px; box-shadow: none; background-image: none; }
:deep(.planner-river-transit) { box-shadow: none; }
.transport-mode .chip.active { box-shadow: none; }
.itin-actions .btn:hover { transform: translateY(-1px); box-shadow: none; }
.itin-actions .btn:active { transform: scale(.97); transition-duration: var(--duration-instant); }
.itin-actions .btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

.btn-export-pass {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
}

.pocket-pass-section { margin: var(--space-4) 0 var(--space-6); }
.pocket-pass-card {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-4);
  padding: var(--space-4) var(--space-5);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  box-shadow: none;
}
.pocket-pass-badge { display: inline-flex; align-items: center; gap: var(--space-1); font-size: var(--text-xs); font-weight: var(--weight-bold); color: var(--color-action); }
.pocket-pass-offline-tag { display: inline-flex; align-items: center; gap: var(--space-1); font-size: var(--text-xs); color: var(--color-text-muted); margin-left: var(--space-3); }
.pocket-pass-title { font-family: var(--font-sans); font-size: var(--text-base); font-weight: var(--weight-semibold); margin: var(--space-1) 0; color: var(--color-text); }
.pocket-pass-subtitle { font-size: var(--text-xs); color: var(--color-text-muted); margin: 0; }
.pocket-pass-qr-wrap { display: flex; align-items: center; gap: var(--space-3); flex-shrink: 0; }
.pocket-pass-qr { width: 48px; height: 48px; color: var(--color-text); }
.pocket-pass-qr .qr-svg { width: 100%; height: 100%; }
.btn-open-pass { min-height: 44px; }
@media (max-width: 640px) {
  .pocket-pass-card { flex-direction: column; align-items: flex-start; padding: var(--space-4); }
  .pocket-pass-qr-wrap { width: 100%; justify-content: space-between; margin-top: var(--space-2); }
}

/* Mode selector panel: Wave 9 Open Editorial Control Strip */
.transport-mode-spaced {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-bottom: var(--space-4);
  padding: var(--space-3) 0;
  background: transparent;
  border: 0;
  border-block: 1px solid var(--color-border);
  border-radius: 0;
  box-shadow: none;
  min-height: 56px;
}
.transport-mode .chip { min-height: 44px; box-shadow: none; transition: background-color var(--duration-fast) var(--ease-ui), border-color var(--duration-fast) var(--ease-ui), transform var(--duration-fast) var(--ease-ui); }
.transport-mode .chip:hover { transform: translateY(-1px); box-shadow: none; }
.transport-mode .chip:active { transform: scale(.97); transition-duration: var(--duration-instant); }
.transport-mode .chip:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* Section head introducing the timeline */
.timeline-head { margin: var(--space-5) 0 var(--space-2); }
.timeline-head h2 {
  font-family: var(--font-sans);
  font-size: var(--text-xl);
  font-weight: var(--weight-bold);
  line-height: var(--leading-heading);
  color: var(--color-text);
  letter-spacing: -0.01em;
  text-wrap: balance;
  overflow-wrap: break-word;
}
.timeline { list-style: none; margin: 0; padding: 0 0 0 24px; position: relative; }
.timeline::before {
  content: "";
  position: absolute;
  left: 6px;
  top: 6px;
  bottom: 6px;
  width: 2px;
  border-radius: var(--radius-pill);
  background: var(--color-border-strong);
}
.timeline-chapter { position: relative; margin: var(--space-6) 0 var(--space-3); padding-left: var(--space-1); }
.timeline-chapter:first-child { margin-top: 0; }
.tc-label {
  position: relative; display: inline-flex; align-items: center; gap: var(--space-2);
  font-family: var(--font-sans); font-size: var(--text-xs); font-weight: var(--weight-semibold);
  color: var(--color-text-muted);
  padding-left: var(--space-3);
}
.tc-label::before {
  content: ""; position: absolute; left: 0; top: 50%; transform: translateY(-50%);
  width: 3px; height: .95em; border-radius: var(--radius-pill);
  background: var(--color-action);
}

.step { position: relative; }
.step-time {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-1);
}
.step-time-val {
  font-family: var(--font-sans);
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  font-variant-numeric: tabular-nums;
  color: var(--color-text-muted);
}
.step-index {
  display: inline-flex;
  align-items: baseline;
  font-family: var(--font-sans);
  font-style: normal;
  font-size: var(--text-lg);
  font-weight: var(--weight-bold);
  font-variant-numeric: tabular-nums;
  line-height: 1;
  color: var(--color-brand);
}
.step::before {
  content: "";
  position: absolute;
  left: -20px;
  top: 20px;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--color-brand);
  border: 2px solid var(--color-canvas);
  box-shadow: none;
  z-index: 1;
}
.step-card {
  display: flex;
  gap: var(--space-3);
  align-items: flex-start;
  padding: var(--space-3) 0 var(--space-4);
  background: transparent;
  border: 0;
  border-block-end: 1px solid var(--line);
  border-radius: 0;
  box-shadow: none;
  transition: border-color var(--duration-fast) var(--ease-ui);
}
.step-card:hover { border-color: var(--color-brand); }
.step-emoji { font-size: 1.5rem; line-height: 1; color: var(--color-action); padding-top: var(--space-2); }
.step-content { min-width: 0; flex: 1; }
.step-content h3 {
  font-family: var(--font-sans);
  font-size: var(--text-base);
  font-weight: var(--weight-semibold);
  line-height: 1.3;
  text-wrap: balance;
  overflow-wrap: break-word;
  margin: 0 0 var(--space-1);
}
.stop-link {
  color: var(--color-text);
  font-weight: var(--weight-semibold);
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  border-radius: var(--radius-control);
  transition: color var(--duration-fast) var(--ease-ui);
}
.stop-link:hover { color: var(--color-action); }
.stop-link:active { opacity: .75; }
.stop-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

.step-badge-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-bottom: var(--space-1);
}

.step-type-label,
.step-place-label {
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  padding: 2px var(--space-2);
  border-radius: var(--radius-pill);
  line-height: 1.4;
  font-size: var(--text-xs);
  color: var(--color-text);
}
.step-place-label {
  color: var(--color-text-muted);
}
.dark .step-type-label,
.dark .step-place-label {
  background: var(--color-surface-raised);
  border-color: var(--color-border);
}

.step-mangthit-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--color-brand);
  background: var(--color-brand-surface);
  border: 1px solid var(--color-action-border);
  border-radius: var(--radius-pill);
  padding: 1px var(--space-2);
}

.step-card .summary {
  max-width: var(--measure-read);
  color: var(--color-text-muted);
  line-height: var(--leading-body);
  text-wrap: pretty;
}

.step-note-callout {
  display: flex; align-items: flex-start; gap: var(--space-2);
  margin: var(--space-2) 0 0; padding: var(--space-1) 0 var(--space-1) var(--space-3);
  background: transparent;
  border: 0; border-inline-start: 2px solid var(--color-warning);
  border-radius: 0; font-size: var(--text-sm); line-height: var(--leading-normal);
  color: var(--color-text);
  max-width: var(--measure-read);
}
.tnc-icon { flex-shrink: 0; color: var(--color-warning); font-size: 1.1em; line-height: 1.4; }

.transport-mode-spaced .chip { display: inline-flex; align-items: center; gap: var(--space-1); }
.transport-mode-spaced .chip .line-icon { font-size: 1.05em; }

.route-leg { display: flex; align-items: center; gap: var(--space-2); padding: var(--space-2) 0 var(--space-2) var(--space-6); }
.route-leg-line { width: 1.5px; height: 18px; background: var(--color-border-strong); }
.route-leg-info { font-family: var(--font-sans); font-style: normal; font-size: var(--text-xs); color: var(--color-text-muted); }
.route-leg-next { color: var(--color-brand); font-weight: var(--weight-medium); }
.rl-arrow { font-size: .85em; vertical-align: -.05em; margin: 0 var(--space-1); }

.route-map-section { margin-top: var(--space-6); }
.route-map-section h3 {
  font-family: var(--font-sans);
  font-size: var(--text-lg);
  font-weight: var(--weight-semibold);
  margin-bottom: var(--space-3);
  color: var(--color-text);
}
.route-map { height: clamp(240px, 50vh, 400px); height: clamp(240px, 50dvh, 400px); border-radius: var(--radius-surface); overflow: hidden; border: 1px solid var(--color-border); box-shadow: none; }
.route-map-wrap { position: relative; }
.route-map-loading {
  position: absolute; inset: 0; z-index: 1;
  display: flex; align-items: center; justify-content: center; gap: var(--space-2);
  color: var(--color-text-muted); border-radius: var(--radius-surface); font-size: var(--text-sm);
  background: var(--color-surface-subtle);
  animation: routePulse 1.5s var(--ease-in-out) infinite;
}
@media (max-width: 640px) { .route-map { height: clamp(200px, 45vh, 300px); height: clamp(200px, 45dvh, 300px); } }

.route-loading { opacity: .82; animation: routePulse 1.5s var(--ease-in-out) infinite; }
@keyframes routePulse { 0%, 100% { opacity: .82; } 50% { opacity: 1; } }
.route-total {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  margin: 0 0 var(--space-3);
  font-size: var(--text-sm);
  color: var(--color-brand);
  font-weight: var(--weight-bold);
  padding: var(--space-1) 0 var(--space-1) var(--space-3);
  background: transparent;
  border: 0;
  border-inline-start: 2px solid var(--color-brand);
  border-radius: 0;
  box-shadow: none;
}
.route-total[role="status"] {
  color: var(--color-brand);
  font-weight: var(--weight-semibold);
}
.route-total[role="status"] .chip { font-weight: var(--weight-semibold); min-height: 44px; min-width: 44px; }

@media (prefers-reduced-motion: reduce) {
  .step-card:hover { transform: none; }
  .step-card:active { transform: none; }
  .itin-actions .btn:hover { transform: none; }
  .itin-actions .btn:active { transform: none; }
  .transport-mode .chip:hover { transform: none; }
  .transport-mode .chip:active { transform: none; }
  .route-loading, .route-map-loading { animation: none; }
  .day-arc-dot:hover { transform: translateX(-50%); }
}
@media (max-width: 640px) {
  .day-arc-legend { display: none; }
  .day-arc-hero { height: 44px; }
}
@media print {
  .itin-actions, .transport-mode-spaced, .route-map-section, .day-arc-hero { display: none; }
  .step-card { box-shadow: none; border: 1px solid var(--line); break-inside: avoid; }
  .timeline { padding-left: var(--space-4); }
  .timeline::before { background: var(--color-text-muted); }
  .timeline-chapter { break-after: avoid; }
  .step-note-callout { background: none; border-left: 1px solid var(--color-text-muted); }
}

:deep(.route-marker) {
  width: 44px;
  height: 44px;
  min-width: 44px;
  min-height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}
:deep(.route-marker .rm-num) {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--color-brand);
  color: var(--color-on-action);
  border: 2px solid var(--color-surface);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: var(--weight-bold);
  font-size: var(--text-xs);
  box-shadow: none;
}
</style>
