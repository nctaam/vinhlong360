<template>
  <section
    class="map-list-surface"
    data-map-list-surface
    :data-panel="panel"
    :data-map-state="effectiveMapState"
    :data-outdoor-contrast="outdoorContrast ? 'high' : undefined"
  >
    <header
      class="map-list-surface__toolbar"
      :class="{ 'map-list-surface__toolbar--mobile-only': !showCount }"
    >
      <p v-if="showCount" aria-live="polite">{{ countLabel || `${results.length} kết quả` }}</p>
      <div class="map-list-surface__toggle" role="group" aria-label="Chế độ kết quả">
        <button type="button" :aria-pressed="panel === 'list'" @click="emit('panel-change', 'list')">
          <IconLine name="list" aria-hidden="true" /> Danh sách
        </button>
        <button type="button" :aria-pressed="panel === 'map'" @click="emit('panel-change', 'map')">
          <IconLine name="map" aria-hidden="true" /> Bản đồ
        </button>
      </div>
    </header>

    <div class="map-list-surface__body">
      <!-- ul/li chứ không phải div[role=list] + article[role=listitem]: <article>
           có vai trò ngầm là article và ARIA-in-HTML KHÔNG cho nó nhận listitem,
           nên 120 hàng × 2 chế độ = 240 trong tổng 274 node aria-allowed-role của
           cả đợt quét đều từ đây. Nặng hơn cái axe báo: vai trò listitem là
           name-from-author nên 120 hàng đó KHÔNG có tên khả truy cập, mà vẫn
           tabindex="0" — người dùng NVDA nghe 120 lần "list item" trống rỗng.

           Bỏ tabindex khỏi hàng: /ban-do có 240 điểm dừng Tab liên tiếp (đo được:
           điểm dừng thứ 20 đến 259, chỉ còn ~31 phần tử sau đó), không phím mũi
           tên, không link bỏ qua. Hàng tự nó không phải điều khiển — cái bấm được
           là link bên trong. Bỏ đi còn 120.

           @focusin chứ không @focus: focusin NỔI BỌT, nên việc đồng bộ bản đồ vẫn
           chạy khi bất cứ thứ gì bên trong hàng nhận tiêu điểm — kể cả nội dung do
           bên dùng thay qua <slot name="result"> (tim-kiem.vue:72 dùng EntityCard).
           Gắn thẳng vào link mặc định thì các slot đó mất đồng bộ. -->
      <ul ref="listElement" class="map-list-surface__list" aria-label="Kết quả tìm kiếm theo địa chỉ" @scroll="onListScroll">
        <li
          v-for="result in results"
          :key="result.id"
          :ref="element => rememberRow(result.id, element)"
          class="map-result-row"
          :class="{ 'is-selected': result.id === selectedId }"
          :data-result-id="result.id"
          :data-material-accent="resolveRegionalAccent(result.type)"
          data-result-role="list"
          @focusin="selectFromList(result.id)"
          @click="selectFromList(result.id)"
        >
          <slot name="result" :result="result">
            <div class="map-result-row__copy">
              <NuxtLink :to="entityPath(result.id)" class="map-result-row__title" @click="selectFromList(result.id)">{{ result.name }}</NuxtLink>
              <p class="map-result-row__address">{{ resultAddress(result) }}</p>
              <FreshnessLine
                v-if="result.source_freshness?.freshness_status === 'stale'"
                status="stale"
                :updated-label="String(result.source_freshness?.updated_at || '').slice(0, 10)"
              />
            </div>
          </slot>
          <span v-if="result.id === selectedId" class="map-result-row__selected">Đang chọn</span>
        </li>
      </ul>

      <div class="map-list-surface__map-pane" role="region" aria-label="Bản đồ kết quả">
        <button type="button" class="map-list-surface__mobile-close" aria-label="Đóng bản đồ và trở lại danh sách" @click="emit('panel-change', 'list')">
          <IconLine name="x" aria-hidden="true" /> Danh sách
        </button>
        <div
          v-show="showRenderer"
          ref="mapElement"
          class="map-list-surface__map"
          role="application"
          aria-label="Bản đồ vị trí kết quả"
          aria-describedby="map-list-instructions"
          tabindex="0"
        />
        <p id="map-list-instructions" class="sr-only">Kéo hoặc thu phóng bản đồ rồi chọn Tìm trong khu vực này để đổi phạm vi. Chọn danh sách bằng bàn phím không làm bản đồ tự di chuyển.</p>
        <MapFallback
          v-if="fallbackState"
          :state="fallbackState"
          :result-count="results.length"
          :selected-address="selectedAddress"
          @retry="retryMap"
        />
        <button
          v-if="pendingViewport && effectiveMapState !== 'error'"
          type="button"
          class="btn btn-primary map-list-surface__search-area"
          data-search-area
          @click="commitSearchArea"
        >
          <IconLine name="locate" aria-hidden="true" />
          Tìm trong khu vực này
        </button>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { ComponentPublicInstance } from 'vue'
import MapFallback from '~/components/public/MapFallback.vue'
import type { Entity } from '~/types'
import type { MapViewport } from '~/types/publicExperience'
import type { FreshnessStatus, SourceTier } from '~/utils/regionalColor'
import { entityPath } from '~/utils/routePaths'
import { resolveFreshnessStatus, resolveRegionalAccent, resolveSourceTier } from '~/utils/regionalColor'
import { normalizeCoords } from '~/composables/useCoords'
import { useNDAMap, type NDAMapState } from '~/composables/useNDAMap'
import { PROVINCE_MAP_CENTER, PROVINCE_MAP_ZOOM } from '~/utils/provinceConfig'
import { yieldToMain } from '~/utils/yieldToMain'

type MapListResult = Entity & {
  lat?: number | string
  lng?: number | string
  category_color?: string
  emoji?: string
}

type PublicMapState = 'loading' | 'ready' | 'partial' | 'stale' | 'error' | 'offline'
const DEFAULT_VIEWPORT: MapViewport = { center: [...PROVINCE_MAP_CENTER], zoom: PROVINCE_MAP_ZOOM }

const props = withDefaults(defineProps<{
  results: MapListResult[]
  selectedId?: string
  viewport?: MapViewport
  mapState: PublicMapState
  panel?: 'list' | 'map'
  scrollKey?: string
  viewportPending?: boolean
  outdoorContrast?: boolean
  showCount?: boolean
  countLabel?: string
}>(), {
  selectedId: undefined,
  viewport: undefined,
  panel: 'list',
  scrollKey: undefined,
  viewportPending: false,
  outdoorContrast: false,
  showCount: true,
  countLabel: '',
})

const emit = defineEmits<{
  select: [id: string]
  'viewport-change': [viewport: MapViewport]
  'search-area': [viewport: MapViewport]
  'panel-change': [panel: 'list' | 'map']
  'scroll-key-change': [scrollKey: string]
}>()

const mapElement = ref<HTMLElement | null>(null)
const listElement = ref<HTMLElement | null>(null)
const internalMapState = ref<NDAMapState>('loading')
const pendingViewport = ref<MapViewport | null>(props.viewportPending && props.viewport
  ? { center: [...props.viewport.center], zoom: props.viewport.zoom }
  : null)
const rowElements = new Map<string, HTMLElement>()
const markers = new Map<string, { marker: { remove: () => void }; element: HTMLButtonElement }>()
const clusterMarkers: Array<{ remove: () => void }> = []
const CLUSTER_ZOOM_THRESHOLD = 12
const CLUSTER_CELL_PX = 56
const { createMap } = useNDAMap()
let map: any = null
let maplibregl: any = null
let active = true
let starting = false
let suppressNextMoveEnd = false
let lastMapViewport: MapViewport | undefined
let resizeObserver: ResizeObserver | null = null

const mappableResults = computed(() => props.results.flatMap(result => {
  const coordinates = resultCoordinates(result)
  return coordinates ? [{ result, coordinates }] : []
}))

const effectiveMapState = computed<PublicMapState>(() => {
  if (props.mapState === 'error' || props.mapState === 'offline' || props.mapState === 'partial' || props.mapState === 'stale') return props.mapState
  if (!mappableResults.value.length) return 'ready'
  if (internalMapState.value === 'error') return 'error'
  if (internalMapState.value === 'loading') return 'loading'
  if (internalMapState.value === 'fallback') return 'partial'
  return 'ready'
})

const fallbackState = computed<'loading' | 'error' | 'offline' | 'empty' | 'partial' | 'stale' | null>(() => {
  if (!mappableResults.value.length) return 'empty'
  if (effectiveMapState.value === 'ready') return null
  return effectiveMapState.value
})
const showRenderer = computed(() => !['error', 'offline'].includes(effectiveMapState.value) && mappableResults.value.length > 0)
const selectedAddress = computed(() => resultAddress(props.results.find(result => result.id === props.selectedId)))

function resultCoordinates(result: MapListResult): [number, number] | null {
  if (result.coordinates) return normalizeCoords(result.coordinates)
  return normalizeCoords({ lat: result.lat, lng: result.lng })
}

function resultAddress(result?: MapListResult) {
  if (!result) return ''
  return String(result.attributes?.address || result.place_name || result.place_area || result.area || 'Chưa có địa chỉ chi tiết')
}

function resultSourceTier(result: MapListResult): SourceTier {
  return resolveSourceTier(result.source_freshness?.source_tier || result.quality?.source_tier)
}

function resultSourceTitle(result: MapListResult) {
  return String(result.source_freshness?.source_title || result.quality?.source_title || result.source?.[0]?.name || '')
}

function resultSourceUrl(result: MapListResult) {
  return String(result.source_freshness?.source_url || result.quality?.source_url || result.source?.[0]?.url || '')
}

function resultVerifiedAt(result: MapListResult) {
  return String(result.source_freshness?.verified_at || result.quality?.verified_at || '')
}

function resultFreshness(result: MapListResult): FreshnessStatus {
  return resolveFreshnessStatus(result.source_freshness?.freshness_status)
}

function resultUpdatedLabel(result: MapListResult) {
  return String(result.source_freshness?.updated_at || result.updatedAt || '')
}

function rememberRow(id: string, element: Element | ComponentPublicInstance | null) {
  const htmlElement = element instanceof HTMLElement ? element : element && '$el' in element ? element.$el as HTMLElement : null
  if (htmlElement) rowElements.set(id, htmlElement)
  else rowElements.delete(id)
}

function restoreListScroll(scrollKey?: string) {
  const match = /^list:(\d+)$/.exec(scrollKey || '')
  if (listElement.value && match) listElement.value.scrollTop = Number(match[1])
}

function onListScroll() {
  if (!listElement.value) return
  emit('scroll-key-change', `list:${Math.max(0, Math.round(listElement.value.scrollTop))}`)
}

function selectFromList(id: string) {
  emit('select', id)
}

function esc(value: unknown) {
  return String(value || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
}

function popupHTML(result: MapListResult) {
  return `<div data-entity-image-policy="no-image-invariant"><strong>${esc(result.name)}</strong><small>${esc(resultAddress(result))}</small><a class="map-popup-link" href="${entityPath(result.id)}">Xem chi tiết</a></div>`
}

function selectFromMarker(result: MapListResult, coordinates: [number, number]) {
  emit('select', result.id)
  const prefersReduced = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
  rowElements.get(result.id)?.scrollIntoView?.({ block: 'nearest', behavior: prefersReduced ? 'auto' : 'smooth' })
  if (maplibregl?.Popup && map) {
    new maplibregl.Popup({ offset: 18 })
      .setLngLat([coordinates[1], coordinates[0]])
      .setHTML(popupHTML(result))
      .addTo(map)
  }
}

const MARKER_YIELD_BATCH = 30
let markerSyncToken = 0

function clearMarkers() {
  markerSyncToken += 1
  for (const entry of markers.values()) entry.marker.remove()
  markers.clear()
  while (clusterMarkers.length) clusterMarkers.pop()?.remove()
}

function createSingleMarker(result: MapListResult, coordinates: [number, number]) {
  const element = document.createElement('button')
  element.type = 'button'
  element.className = 'map-locator-marker'
  element.dataset.resultId = result.id
  element.dataset.resultRole = 'marker'
  element.dataset.materialAccent = resolveRegionalAccent(result.type)
  element.setAttribute('aria-label', `Chọn ${result.name}`)
  element.addEventListener('click', () => selectFromMarker(result, coordinates))
  const marker = new maplibregl.Marker({ element, anchor: 'bottom' })
    .setLngLat([coordinates[1], coordinates[0]])
    .addTo(map)
  markers.set(result.id, { marker, element })
}

async function syncMarkers() {
  if (!map || !maplibregl?.Marker) return
  clearMarkers()
  const token = markerSyncToken
  const items = mappableResults.value
  const zoom = typeof map.getZoom === 'function' ? Number(map.getZoom()) : 12
  const canCluster = items.length > 36 && Number.isFinite(zoom) && zoom < CLUSTER_ZOOM_THRESHOLD && typeof map.project === 'function'

  if (canCluster) {
    const cells = new Map<string, Array<{ result: MapListResult; coordinates: [number, number] }>>()
    for (const item of items) {
      if (item.result.id === props.selectedId) {
        createSingleMarker(item.result, item.coordinates)
        continue
      }
      const pt = map.project([item.coordinates[1], item.coordinates[0]])
      const key = `${Math.floor(pt.x / CLUSTER_CELL_PX)}:${Math.floor(pt.y / CLUSTER_CELL_PX)}`
      const bucket = cells.get(key)
      if (bucket) bucket.push(item)
      else cells.set(key, [item])
    }
    for (const bucket of cells.values()) {
      if (!active || token !== markerSyncToken) return
      if (bucket.length === 1) {
        createSingleMarker(bucket[0]!.result, bucket[0]!.coordinates)
        continue
      }
      const avgLat = bucket.reduce((sum, i) => sum + i.coordinates[0], 0) / bucket.length
      const avgLng = bucket.reduce((sum, i) => sum + i.coordinates[1], 0) / bucket.length
      const el = document.createElement('button')
      el.type = 'button'
      el.className = 'map-cluster-marker'
      el.textContent = String(bucket.length)
      el.setAttribute('aria-label', `Cụm ${bucket.length} địa điểm, nhấn để phóng to`)
      el.addEventListener('click', () => {
        if (!map) return
        const targetZoom = Math.min(16, (Number(map.getZoom?.()) || zoom) + 2)
        if (typeof map.easeTo === 'function') map.easeTo({ center: [avgLng, avgLat], zoom: targetZoom, duration: 240 })
        else map.jumpTo?.({ center: [avgLng, avgLat], zoom: targetZoom })
      })
      const marker = new maplibregl.Marker({ element: el, anchor: 'center' })
        .setLngLat([avgLng, avgLat])
        .addTo(map)
      clusterMarkers.push(marker)
    }
    syncMarkerSelection()
    return
  }

  for (let i = 0; i < items.length; i += 1) {
    if (!active || token !== markerSyncToken) return
    const { result, coordinates } = items[i]!
    createSingleMarker(result, coordinates)
    if ((i + 1) % MARKER_YIELD_BATCH === 0 && i + 1 < items.length) {
      await yieldToMain()
    }
  }
  if (!active || token !== markerSyncToken) return
  syncMarkerSelection()
}

function currentViewport(): MapViewport | null {
  if (!map?.getCenter || !map?.getZoom) return null
  const center = map.getCenter()
  const zoom = Number(map.getZoom())
  if (!Number.isFinite(center?.lng) || !Number.isFinite(center?.lat) || !Number.isFinite(zoom)) return null
  return { center: [Number(center.lng), Number(center.lat)], zoom }
}

function sameViewport(left?: MapViewport, right?: MapViewport) {
  if (!left || !right) return left === right
  return left.zoom === right.zoom && left.center[0] === right.center[0] && left.center[1] === right.center[1]
}

function syncMarkerSelection() {
  for (const [id, entry] of markers) {
    const selected = id === props.selectedId
    entry.element.classList.toggle('is-selected', selected)
    entry.element.setAttribute('aria-pressed', String(selected))
  }
}

function onViewportChange() {
  if (suppressNextMoveEnd) {
    suppressNextMoveEnd = false
    return
  }
  const viewport = currentViewport()
  if (!viewport) return
  lastMapViewport = viewport
  pendingViewport.value = viewport
  if (mappableResults.value.length > 36) void syncMarkers()
  emit('viewport-change', viewport)
}

function syncExternalViewport(viewport?: MapViewport, isPending = props.viewportPending) {
  const target = viewport || DEFAULT_VIEWPORT
  pendingViewport.value = isPending && viewport ? { center: [...viewport.center], zoom: viewport.zoom } : null
  if (!map || sameViewport(lastMapViewport, target)) return
  lastMapViewport = { center: [...target.center], zoom: target.zoom }
  suppressNextMoveEnd = true
  const reduced = typeof window !== 'undefined' && typeof window.matchMedia === 'function' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (!reduced && typeof map.easeTo === 'function') {
    map.easeTo({ center: target.center, zoom: target.zoom, duration: 260, essential: true })
  } else {
    map.jumpTo?.({ center: target.center, zoom: target.zoom })
  }
}

function commitSearchArea() {
  if (!pendingViewport.value) return
  emit('search-area', pendingViewport.value)
  pendingViewport.value = null
}

function resizeMap() {
  if (!active || !map || typeof map.resize !== 'function') return
  map.resize()
}

async function startMap() {
  if (!active || starting || map || !mapElement.value || !mappableResults.value.length || ['error', 'offline'].includes(props.mapState)) return
  starting = true
  internalMapState.value = 'loading'
  try {
    const created = await createMap(mapElement.value as unknown as HTMLElement, {
      center: props.viewport?.center,
      zoom: props.viewport?.zoom,
      isActive: () => active,
      onStateChange: state => { internalMapState.value = state },
    })
    if (!created || !active) return
    map = created.map
    maplibregl = created.maplibregl
    lastMapViewport = props.viewport ? { center: [...props.viewport.center], zoom: props.viewport.zoom } : DEFAULT_VIEWPORT
    map.on('load', () => {
      resizeMap()
      syncMarkers()
    })
    map.on('moveend', onViewportChange)
    syncMarkers()
    if (typeof map.loaded === 'function' && map.loaded()) {
      internalMapState.value = 'ready'
      resizeMap()
    }
  } catch {
    internalMapState.value = 'error'
  } finally {
    starting = false
  }
}

function retryMap() {
  clearMarkers()
  map?.remove?.()
  map = null
  maplibregl = null
  internalMapState.value = 'loading'
  nextTick(startMap)
}

watch(() => props.selectedId, syncMarkerSelection)
watch([() => props.viewport, () => props.viewportPending], ([viewport, isPending]) => syncExternalViewport(viewport, isPending), { deep: true })
watch(() => props.scrollKey, scrollKey => nextTick(() => restoreListScroll(scrollKey)))
watch(mappableResults, () => {
  if (map) syncMarkers()
  else nextTick(startMap)
})
watch(() => props.mapState, state => {
  if (state === 'ready' && !map) nextTick(startMap)
})
watch(() => props.panel, (panel) => {
  if (panel !== 'map') return
  nextTick(() => {
    if (!map) {
      startMap()
      return
    }
    resizeMap()
    if (typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(resizeMap)
    }
  })
})

onMounted(() => {
  if (!navigator.onLine) internalMapState.value = 'error'
  restoreListScroll(props.scrollKey)
  startMap()
  if (typeof ResizeObserver !== 'undefined' && mapElement.value) {
    resizeObserver = new ResizeObserver((entries) => {
      const rect = entries[0]?.contentRect
      if (rect && rect.width > 0 && rect.height > 0) {
        if (typeof requestAnimationFrame === 'function') requestAnimationFrame(resizeMap)
        else resizeMap()
      }
    })
    resizeObserver.observe(mapElement.value)
  }
})

onBeforeUnmount(() => {
  active = false
  resizeObserver?.disconnect()
  resizeObserver = null
  clearMarkers()
  map?.remove?.()
  map = null
  listElement.value = null
  rowElements.clear()
})
</script>

<style scoped>
.map-result-row__title,
.map-result-row__address {
  font-family: var(--font-sans);
}
:deep(.map-cluster-marker) {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 36px;
  min-height: 36px;
  padding: 0 var(--space-2);
  border-radius: var(--radius-pill, 999px);
  border: 2px solid var(--color-canvas);
  background: var(--color-action);
  color: var(--color-on-action);
  font-family: var(--font-sans);
  font-size: var(--text-xs);
  font-weight: var(--weight-bold);
  font-variant-numeric: tabular-nums;
  box-shadow: var(--shadow-md);
  cursor: pointer;
}
:deep(.map-cluster-marker:focus-visible) {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
@media (min-width: 761px) {
  .map-list-surface__toolbar--mobile-only,
  .map-list-surface__toggle {
    display: none;
  }
}
</style>
