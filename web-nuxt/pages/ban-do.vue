<template>
  <section
    class="page"
    data-color-system="tri-region-v1"
    data-page-recipe="map"
    :data-outdoor-contrast="outdoorContrast ? 'high' : 'normal'"
    :data-panel="searchView.state.value.panel"
    :class="{ 'is-fullbleed': isFullBleed }"
  >
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Bản đồ' }]" :json-ld="true" />

    <section class="catalog-hero cat-map">
      <div class="catalog-hero-inner map-hero-inner">
        <span class="catalog-hero-icon" aria-hidden="true"><IconLine name="map" /></span>
        <div>
          <span class="dateline-eyebrow">Bản đồ · {{ PROVINCE_CONFIG.identity.wardCount }} xã, phường tỉnh {{ PROVINCE_CONFIG.identity.provinceName }}</span>
          <h1>Bản đồ</h1>
          <p>Xem vị trí trên bản đồ, đối chiếu danh sách địa điểm và địa chỉ ngay cả khi bản đồ nền chưa tải.</p>
        </div>
      </div>
    </section>

    <p v-if="searchView.hasMalformedUrl.value" class="search-state-notice" role="status">
      {{ searchView.malformedNotice.value }}
    </p>

    <ClientOnly>
      <div v-if="routeStopsIds.length" class="search-state-notice map-route-notice" role="region" aria-label="Đang xem tuyến lịch trình">
        <span><strong>{{ routePlanTitle }}</strong> ({{ mapResults.length }} điểm theo thứ tự)</span>
        <span class="map-route-notice-actions">
          <NuxtLink to="/lich-trinh?tab=builder" class="btn btn-sm btn-outline"><IconLine name="arrow-left" aria-hidden="true" /> Quay lại lịch trình</NuxtLink>
          <button type="button" class="btn btn-sm btn-ghost" @click="clearRouteStops">Xem toàn bộ bản đồ</button>
        </span>
      </div>
      <div class="controls map-filters reveal">
        <FilterChips
          :filters="typeFilterOptions"
          :model-value="activeTypeArray"
          aria-label="Lọc theo loại địa điểm"
          @update:model-value="onTypeFilterChange"
        />
        <div
          v-show="searchView.state.value.panel !== 'list'"
          class="map-field-dock map-floating-thumb-dock map-floating-dock"
          role="toolbar"
          aria-label="Tiện ích bản đồ và lọc nhanh"
        >
          <div class="map-quick-presets" role="group" aria-label="Lọc theo đặc trưng sông nước">
            <button
              v-for="preset in quickWaterPresets"
              :key="preset.id"
              type="button"
              :class="['map-quick-preset-btn', { 'is-active': activeWaterPreset === preset.id }]"
              :aria-pressed="activeWaterPreset === preset.id"
              @click="toggleWaterPreset(preset.id)"
            >
              <IconLine :name="preset.icon" aria-hidden="true" />
              <span>{{ preset.label }}</span>
            </button>
          </div>
          <div class="map-field-actions" role="group" aria-label="Thao tác một tay & tương phản ngoài trời">
            <button
              type="button"
              class="map-zoom-btn"
              aria-label="Phóng to bản đồ"
              title="Phóng to bản đồ (thao tác 1 tay)"
              @click="zoomIn"
            >
              <IconLine name="plus" aria-hidden="true" />
            </button>
            <button
              type="button"
              class="map-zoom-btn"
              aria-label="Thu nhỏ bản đồ"
              title="Thu nhỏ bản đồ (thao tác 1 tay)"
              @click="zoomOut"
            >
              <IconLine name="minus" aria-hidden="true" />
            </button>
            <button
              type="button"
              class="map-contrast-toggle"
              :class="{ 'is-high': outdoorContrast }"
              :aria-pressed="outdoorContrast"
              title="Tăng tương phản để dễ nhìn dưới nắng ngoài trời"
              @click="outdoorContrast = !outdoorContrast"
            >
              <IconLine :name="outdoorContrast ? 'sun' : 'bulb'" aria-hidden="true" />
              <span>{{ outdoorContrast ? 'Tương phản ngoài trời: BẬT' : 'Tương phản ngoài trời' }}</span>
            </button>
            <button
              type="button"
              class="map-fullbleed-toggle"
              :class="{ 'is-active': isFullBleed }"
              :aria-pressed="isFullBleed"
              title="Khám phá bản đồ tràn viền"
              aria-label="Bản đồ tràn viền"
              @click="isFullBleed = !isFullBleed"
            >
              <IconLine :name="isFullBleed ? 'minimize' : 'maximize'" aria-hidden="true" />
              <span>{{ isFullBleed ? 'Thu gọn' : 'Tràn viền' }}</span>
            </button>
          </div>
        </div>
        <div v-if="hasActiveFilters" class="active-filter-ledger" role="region" aria-label="Bộ lọc đang áp dụng">
          <span class="afl-heading">Đang lọc:</span>
          <div class="afl-chips">
            <span v-if="savedMode" class="afl-chip">
              <span class="afl-text">Đã lưu</span>
              <button type="button" class="afl-remove" aria-label="Bỏ lọc điểm đã lưu" @click="clearSavedMode"><IconLine name="x" aria-hidden="true" /></button>
            </span>
            <span v-if="activeWaterPreset !== 'all'" class="afl-chip">
              <span class="afl-text">{{ quickWaterPresets.find(p => p.id === activeWaterPreset)?.label }}</span>
              <button type="button" class="afl-remove" aria-label="Bỏ lọc đặc trưng" @click="activeWaterPreset = 'all'"><IconLine name="x" aria-hidden="true" /></button>
            </span>
            <template v-if="!activeTypeArray.includes('all')">
              <span v-for="t in activeTypeArray" :key="t" class="afl-chip">
                <span class="afl-text">{{ getTypeLabel(t) }}</span>
                <button type="button" class="afl-remove" :aria-label="`Bỏ lọc ${getTypeLabel(t)}`" @click="removeTypeFilter(t)"><IconLine name="x" aria-hidden="true" /></button>
              </span>
            </template>
            <button type="button" class="afl-clear-all" aria-label="Xóa tất cả bộ lọc" @click="clearAllFilters">Xóa tất cả</button>
          </div>
        </div>
        <p class="result-meta" aria-live="polite">{{ visibleLabel }}</p>
      </div>
    </ClientOnly>

    <PageState v-if="status === 'pending' && !mapPins.length" :state="{ kind: 'loading' }" />
    <PageState
      v-else-if="fetchError"
      :state="{ kind: 'error', retry: { label: 'Tải lại dữ liệu' }, fallback: mapPins }"
      title="Không tải được dữ liệu địa điểm"
      :retry="retryData"
    >
      <MapListSurface
        v-if="mapResults.length"
        :results="mapResults"
        :selected-id="searchView.state.value.selectedId"
        :viewport="searchView.state.value.viewport"
        :viewport-pending="searchView.viewportPending.value"
        map-state="partial"
        :outdoor-contrast="outdoorContrast"
        :panel="searchView.state.value.panel"
        :scroll-key="searchView.state.value.scrollKey"
        @select="searchView.selectResult"
        @viewport-change="searchView.setViewport"
        @search-area="commitSearchArea"
        @panel-change="searchView.openPanel"
        @scroll-key-change="searchView.setScrollKey"
      />
    </PageState>
    <MapListSurface
      v-else
      :results="mapResults"
      :selected-id="searchView.state.value.selectedId"
      :viewport="searchView.state.value.viewport"
      :viewport-pending="searchView.viewportPending.value"
      :map-state="mapNetworkState"
      :outdoor-contrast="outdoorContrast"
      :panel="searchView.state.value.panel"
      :scroll-key="searchView.state.value.scrollKey"
      @select="searchView.selectResult"
      @viewport-change="searchView.setViewport"
      @search-area="commitSearchArea"
      @panel-change="searchView.openPanel"
      @scroll-key-change="searchView.setScrollKey"
    />
    <p v-if="scopeAnnouncement" class="sr-only" aria-live="polite">{{ scopeAnnouncement }}</p>
  </section>
</template>

<script setup lang="ts">
import MapListSurface from '~/components/public/MapListSurface.vue'
import PageState from '~/components/public/PageState.vue'
import type { Entity } from '~/types'
import type { MapViewport } from '~/types/publicExperience'
import { normalizeCoords } from '~/composables/useCoords'
import { useCognitiveTerroir } from '~/composables/useCognitiveTerroir'
import { PROVINCE_CONFIG, PROVINCE_MAP_CENTER, PROVINCE_MAP_ZOOM } from '~/utils/provinceConfig'
import { viewportTileBounds } from '~/utils/publicStateUrl'

type MapListResult = Entity & {
  lat?: number | string
  lng?: number | string
  category_color?: string
  emoji?: string
}

type MapPin = MapListResult & {
  lat: number | string
  lng: number | string
  category_color?: string
  emoji?: string
}

const typeFilters = [
  { value: 'all', label: 'Tất cả' },
  { value: 'attraction', label: 'Tham quan' },
  { value: 'experience', label: 'Trải nghiệm' },
  { value: 'nature', label: 'Thiên nhiên' },
  { value: 'history', label: 'Lịch sử' },
  { value: 'dish', label: 'Ẩm thực' },
  { value: 'craft_village', label: 'Làng nghề' },
  { value: 'accommodation', label: 'Lưu trú' },
  { value: 'product', label: 'Đặc sản' },
]

const allowedTypes = new Set(typeFilters.map(filter => filter.value))
const route = useRoute()
const router = useRouter()
const searchView = useSearchViewState()
const { favorites } = useFavorites()
const terroir = useCognitiveTerroir()
const mapNetworkState = ref<'ready' | 'offline'>('ready')
const scopeAnnouncement = ref('')
const outdoorContrast = computed({
  get: () => terroir.isHighGlare.value,
  set: (val: boolean) => terroir.toggleHighGlare(val),
})
const isFullBleed = ref(false)
const activeWaterPreset = ref<'all' | 'river' | 'pottery' | 'ferry'>('all')

const primaryPresetLabel = PROVINCE_CONFIG.identity.slug === 'vinhlong360'
  ? 'Lò gốm Mang Thít'
  : (PROVINCE_CONFIG.areas.items[0]?.hub || 'Điểm di sản & Làng nghề')

const quickWaterPresets = [
  { id: 'river' as const, label: 'Cù lao & Ven sông', icon: 'droplet' },
  { id: 'pottery' as const, label: primaryPresetLabel, icon: 'flame' },
  { id: 'ferry' as const, label: 'Bến phà & Đò ngang', icon: 'compass' },
]

function toggleWaterPreset(presetId: 'river' | 'pottery' | 'ferry') {
  activeWaterPreset.value = activeWaterPreset.value === presetId ? 'all' : presetId
}

function zoomIn() {
  const current = searchView.state.value.viewport || { center: [...PROVINCE_MAP_CENTER] as [number, number], zoom: PROVINCE_MAP_ZOOM }
  const newZoom = Math.min(18, (current.zoom || PROVINCE_MAP_ZOOM) + 1)
  searchView.setViewport({ center: current.center, zoom: newZoom })
}

function zoomOut() {
  const current = searchView.state.value.viewport || { center: [...PROVINCE_MAP_CENTER] as [number, number], zoom: PROVINCE_MAP_ZOOM }
  const newZoom = Math.max(5, (current.zoom || PROVINCE_MAP_ZOOM) - 1)
  searchView.setViewport({ center: current.center, zoom: newZoom })
}

function filterTypes(value: unknown) {
  const values = Array.isArray(value) ? value : typeof value === 'string' ? value.split(',') : []
  const filtered = values.map(item => String(item).trim()).filter(item => allowedTypes.has(item) && item !== 'all')
  return filtered.length ? [...new Set(filtered)] : ['all']
}

const activeTypeArray = computed(() => filterTypes(searchView.state.value.filters.type))
const activeTypeQuery = computed(() => activeTypeArray.value.includes('all') ? '' : activeTypeArray.value.join(','))
const savedMode = computed(() => String(route.query.source || '').toLowerCase() === 'saved')
const routeStopsIds = computed(() => {
  const raw = Array.isArray(route.query.stops) ? route.query.stops[0] : route.query.stops
  return typeof raw === 'string' && raw.trim()
    ? raw.split(',').map(s => s.trim()).filter(Boolean)
    : []
})
const routePlanTitle = computed(() => {
  const raw = Array.isArray(route.query.title) ? route.query.title[0] : route.query.title
  return typeof raw === 'string' && raw.trim() ? raw.trim() : 'Lộ trình từ trình lập lịch'
})
function clearRouteStops() {
  const query = { ...route.query }
  delete query.stops
  delete query.title
  router.push({ path: '/ban-do', query })
}
const mapSearchQuery = computed(() => searchView.state.value.query.trim().toLocaleLowerCase('vi-VN'))
const areaQuery = computed(() => searchView.state.value.area?.id || '')
const savedPinIds = computed(() => new Set(
  favorites.value.map((item: { id?: unknown }) => String(item?.id || '').trim()).filter(Boolean),
))

type MapFilterOption = { key: string; label: string }
const typeFilterOptions: MapFilterOption[] = typeFilters.map(filter => ({ key: filter.value, label: filter.label }))

function onTypeFilterChange(values: string[]) {
  const current = activeTypeArray.value
  if (!values.length || (values.includes('all') && !current.includes('all'))) {
    searchView.setFilter('type', undefined)
    return
  }
  const filtered = values.filter(value => value !== 'all' && allowedTypes.has(value))
  searchView.setFilter('type', filtered.length ? filtered : undefined)
}

const hasActiveFilters = computed(() => savedMode.value || !activeTypeArray.value.includes('all') || activeWaterPreset.value !== 'all')

function clearSavedMode() {
  const query = { ...route.query }
  delete query.source
  router.push({ path: '/ban-do', query })
}

function removeTypeFilter(typeToRemove: string) {
  const remaining = activeTypeArray.value.filter(t => t !== typeToRemove && t !== 'all')
  searchView.setFilter('type', remaining.length ? remaining : undefined)
}

function clearAllFilters() {
  searchView.setFilter('type', undefined)
  activeWaterPreset.value = 'all'
  if (savedMode.value) {
    clearSavedMode()
  }
}

function getTypeLabel(type: string): string {
  return typeFilters.find(f => f.value === type)?.label || type
}

const mapPinApiPath = computed(() => {
  const params = new URLSearchParams()
  if (activeTypeQuery.value) params.set('type', activeTypeQuery.value)
  if (areaQuery.value) params.set('area', areaQuery.value)
  const query = params.toString()
  return `/api/map-pins${query ? `?${query}` : ''}`
})

const mapAsyncData = useAsyncData(
  computed(() => `map-pins-${activeTypeQuery.value || 'all'}-${areaQuery.value || 'all'}`),
  () => apiFetch<MapPin[]>(mapPinApiPath.value),
  { watch: [mapPinApiPath] },
)
const { data, error: fetchError, status, refresh } = mapAsyncData
const retryData = () => refresh()

const lastSuccessfulMapPins = ref<MapPin[]>([])
watch(data, (value) => {
  if (Array.isArray(value)) lastSuccessfulMapPins.value = value
}, { immediate: true })
const mapPins = computed(() => Array.isArray(data.value)
  ? data.value
  : fetchError.value ? lastSuccessfulMapPins.value : [])
const committedBounds = computed(() => searchView.committedViewport.value ? viewportTileBounds(searchView.committedViewport.value) : undefined)
const filteredPins = computed(() => {
  if (routeStopsIds.value.length) {
    const order = new Map(routeStopsIds.value.map((id, i) => [id, i]))
    return mapPins.value
      .filter(pin => order.has(String(pin.id)))
      .sort((a, b) => (order.get(String(a.id)) ?? 0) - (order.get(String(b.id)) ?? 0))
  }
  return mapPins.value.filter((pin) => {
  const matchesQuery = !mapSearchQuery.value || [pin.name, pin.type, pin.place_name, pin.place_area, pin.area]
    .some(part => String(part || '').toLocaleLowerCase('vi-VN').includes(mapSearchQuery.value))
  const bounds = committedBounds.value
  const coordinates = bounds ? normalizeCoords(pin.coordinates || { lat: pin.lat, lng: pin.lng }) : null
  const matchesViewport = !bounds || Boolean(coordinates
    && coordinates[1] >= bounds.west
    && coordinates[1] <= bounds.east
    && coordinates[0] >= bounds.south
    && coordinates[0] <= bounds.north)
  return (
    (!savedMode.value || savedPinIds.value.has(String(pin.id)))
    && (activeTypeArray.value.includes('all') || activeTypeArray.value.includes(pin.type))
    && (!areaQuery.value || entityMatchesAreaScope(pin, areaQuery.value))
    && matchesQuery
    && matchesViewport
    && (activeWaterPreset.value === 'all' || (() => {
      const text = `${pin.name || ''} ${pin.place_name || ''} ${pin.place_area || ''} ${pin.area || ''}`.toLocaleLowerCase('vi-VN')
      if (activeWaterPreset.value === 'river') return text.includes('cù lao') || text.includes('sông') || text.includes('an bình') || text.includes('đồng phú') || text.includes('bình hòa phước')
      if (activeWaterPreset.value === 'pottery') return text.includes('gốm') || text.includes('mang thít') || text.includes('lò gạch') || text.includes('thầy cai')
      if (activeWaterPreset.value === 'ferry') return text.includes('phà') || text.includes('đò') || text.includes('bến phà') || text.includes('bến đò') || text.includes('cổ chiên') || text.includes('sông tiền') || text.includes('đình khao') || text.includes('bến tàu')
      return true
    })())
  )
}) })

const mapResults = computed<MapListResult[]>(() => filteredPins.value.slice(0, 120).map((pin) => {
  const coordinates = normalizeCoords(pin.coordinates || { lat: pin.lat, lng: pin.lng })
  return {
    ...pin,
    ...(coordinates ? { coordinates: { lat: coordinates[0], lng: coordinates[1] } } : {}),
    attributes: {
      ...(pin.attributes || {}),
      address: pin.attributes?.address || pin.place_name || pin.place_area || pin.area || '',
    },
  }
}))

const visibleLabel = computed(() => {
  const count = filteredPins.value.length
  if (savedMode.value) return `${count} địa điểm đã lưu`
  if (activeWaterPreset.value !== 'all') {
    const preset = quickWaterPresets.find(p => p.id === activeWaterPreset.value)
    return `${count} địa điểm ${preset?.label || ''}`
  }
  return activeTypeArray.value.includes('all')
    ? `${count} địa điểm`
    : `${count} địa điểm phù hợp`
})

function commitSearchArea(viewport: MapViewport) {
  searchView.commitViewport(viewport)
  scopeAnnouncement.value = 'Đã xác nhận phạm vi bản đồ mới.'
}

function updateNetworkState() {
  mapNetworkState.value = navigator.onLine ? 'ready' : 'offline'
}

onMounted(() => {
  updateNetworkState()
  const selectedFromLegacyLink = Array.isArray(route.query.id) ? route.query.id[0] : route.query.id
  if (typeof selectedFromLegacyLink === 'string' && selectedFromLegacyLink) searchView.selectResult(selectedFromLegacyLink)
  if (route.query.id || route.query.lat || route.query.lng) router.replace(searchView.url.value).catch(() => {})
  window.addEventListener('online', updateNetworkState)
  window.addEventListener('offline', updateNetworkState)
})

onBeforeUnmount(() => {
  window.removeEventListener('online', updateNetworkState)
  window.removeEventListener('offline', updateNetworkState)
})

await mapAsyncData

useReveal()

const mapPageDesc = `Bản đồ và danh sách địa chỉ điểm du lịch, đặc sản, lưu trú, làng nghề tại tỉnh ${PROVINCE_CONFIG.identity.provinceName} hợp nhất (${PROVINCE_CONFIG.areas.items.length} vùng trước ${PROVINCE_CONFIG.identity.mergedDate}).`

useSeoMeta({
  ogType: 'website',
  title: `Bản đồ du lịch ${PROVINCE_CONFIG.identity.provinceName} — ${PROVINCE_CONFIG.identity.brandName}`,
  description: mapPageDesc,
  ogTitle: `Bản đồ du lịch — ${PROVINCE_CONFIG.identity.brandName}`,
  ogDescription: 'Khám phá vị trí và đối chiếu địa chỉ trên danh sách luôn khả dụng.',
  ogImage: () => canonicalUrl('/icons/icon-512.png'),
  ogUrl: () => canonicalUrl('/ban-do'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/ban-do')
  return {
    meta: buildGeoMetaTags(),
    link: [{ rel: 'canonical', href: pageUrl }],
    script: [{
      key: 'site-website-jsonld',
      type: 'application/ld+json',
      innerHTML: safeJsonLd({
        '@context': 'https://schema.org',
        '@graph': [
          buildWebSiteSchema(),
          buildOrganizationSchema(),
          {
            '@type': 'WebPage',
            '@id': `${pageUrl}#webpage`,
            name: `Bản đồ du lịch ${PROVINCE_CONFIG.identity.provinceName} — ${PROVINCE_CONFIG.identity.brandName}`,
            description: mapPageDesc,
            url: pageUrl,
            inLanguage: 'vi-VN',
            isPartOf: { '@id': `${SITE_URL}/#website` },
            publisher: { '@id': `${SITE_URL}/#organization` },
            breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
            mainEntity: { '@id': `${pageUrl}#app` },
            spatialCoverage: {
              '@type': 'Place',
              name: `${PROVINCE_CONFIG.identity.provinceFullName} hợp nhất (${PROVINCE_CONFIG.areas.items.length} vùng trước ${PROVINCE_CONFIG.identity.mergedDate})`,
              geo: { '@type': 'GeoShape', box: PROVINCE_CONFIG.bounds.spatialBox },
            },
            speakable: buildSpeakableSpecification(['.catalog-hero h1', '.catalog-hero p', '.dateline-eyebrow']),
          },
          {
            '@type': 'WebApplication',
            '@id': `${pageUrl}#app`,
            name: `Bản đồ tương tác ${PROVINCE_CONFIG.identity.wardCount} xã, phường ${PROVINCE_CONFIG.identity.provinceName}`,
            description: mapPageDesc,
            url: pageUrl,
            inLanguage: 'vi-VN',
            applicationCategory: 'TravelApplication',
            operatingSystem: 'All',
            offers: { '@type': 'Offer', price: '0', priceCurrency: 'VND' },
            publisher: { '@id': `${SITE_URL}/#organization` },
            ...(mapPins.value.length ? { featureList: `Tra cứu ${mapPins.value.length} địa điểm có tọa độ GPS và địa chỉ đối chiếu` } : {}),
          },
        ],
      }),
    }],
  }
})
</script>

<style scoped>
.map-route-notice {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-2);
}
.map-route-notice-actions {
  display: flex;
  gap: var(--space-2);
}
.map-hero-inner { display: flex; flex-direction: column; align-items: flex-start; }
.map-hero-inner .dateline-eyebrow {
  display: block;
  width: 100%;
  margin: 0 0 var(--space-3);
  padding-bottom: var(--space-2);
  border-bottom: .5px solid var(--line);
  color: var(--muted);
  font-size: var(--text-2xs);
  font-weight: var(--weight-bold);
  line-height: 1.4;
  letter-spacing: var(--tracking-caps);
  text-transform: uppercase;
  overflow-wrap: break-word;
}
.controls.map-filters {
  flex-direction: column;
  align-items: stretch;
  flex-wrap: nowrap;
  overflow: visible;
}
.controls.map-filters .result-meta {
  white-space: nowrap;
  flex-shrink: 0;
  align-self: flex-start;
}
@media (max-width: 840px) {
  .controls.map-filters {
    flex-direction: column;
    align-items: stretch;
    flex-wrap: nowrap;
    overflow: visible;
  }
}
.map-field-dock,
.map-floating-thumb-dock {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  margin-top: var(--space-3);
  padding-top: var(--space-2);
  border-top: none;
}
@media (max-width: 768px) {
  .map-floating-thumb-dock {
    position: fixed;
    bottom: calc(var(--shell-public-bottom-nav-reserved-height) + var(--space-2));
    left: 12px;
    right: 12px;
    z-index: var(--z-overlay-raised);
    max-width: calc(100vw - 24px);
    flex-wrap: nowrap;
    overflow-x: auto;
    justify-content: flex-start;
    scrollbar-width: none;
    background: color-mix(in srgb, var(--card) 92%, transparent);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--border-liquid-glass, var(--line));
    border-radius: var(--radius-pill, 999px);
    box-shadow: var(--shadow-card-hover, var(--shadow-lg)), 0 8px 30px rgba(var(--black-rgb), 0.16);
    padding: 6px var(--space-3);
    margin-top: 0;
  }
  .map-floating-thumb-dock::-webkit-scrollbar {
    display: none;
  }
  .map-floating-thumb-dock .map-quick-presets,
  .map-floating-thumb-dock .map-field-actions {
    flex-wrap: nowrap;
    flex-shrink: 0;
  }
}
[data-panel="list"] .map-floating-thumb-dock {
  display: none !important;
}
.is-fullbleed,
.page.is-fullbleed {
  max-width: 100vw;
  width: 100vw;
  margin-inline: calc(50% - 50vw);
  padding-inline: 0;
}
.page.is-fullbleed .catalog-hero {
  padding-block: var(--space-3);
  padding-inline: var(--space-4);
  margin-bottom: var(--space-2);
}
.page.is-fullbleed .controls.map-filters {
  padding-inline: var(--space-4);
}
.page.is-fullbleed :deep(.map-list-surface) {
  margin-top: 0;
  border-radius: 0;
  border-inline: none;
  height: calc(100dvh - 140px);
  min-height: calc(100dvh - 140px);
}
.page.is-fullbleed :deep(.map-list-surface__body) {
  height: calc(100% - 48px);
}
.page.is-fullbleed :deep(.map-list-surface__map-pane) {
  height: 100%;
  min-height: 100%;
}
.page.is-fullbleed :deep(.map-list-surface__map) {
  height: 100%;
}
@media (min-width: 769px) {
  .page.is-fullbleed .map-floating-thumb-dock {
    position: fixed;
    bottom: calc(env(safe-area-inset-bottom) + 72px);
    right: 16px;
    z-index: var(--z-overlay-raised);
    background: color-mix(in srgb, var(--card) 90%, transparent);
    backdrop-filter: var(--glass-frosted-nav, saturate(1.8) blur(20px));
    -webkit-backdrop-filter: var(--glass-frosted-nav, saturate(1.8) blur(20px));
    border: 1px solid var(--border-liquid-glass, var(--line));
    border-radius: var(--radius-sheet);
    box-shadow: var(--shadow-card-hover, var(--shadow-lg));
    padding: var(--space-2) var(--space-3);
    margin-top: 0;
  }
}
.map-quick-presets { display: flex; flex-wrap: wrap; gap: var(--space-2); }
.map-quick-preset-btn,
.map-contrast-toggle,
.map-fullbleed-toggle {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-1) var(--space-3);
  font-size: var(--text-xs);
  white-space: nowrap;
  color: var(--muted);
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: var(--radius-pill, 999px);
  cursor: pointer;
  transition: background 0.2s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s cubic-bezier(0.16, 1, 0.3, 1), color 0.2s cubic-bezier(0.16, 1, 0.3, 1), transform 0.16s cubic-bezier(0.16, 1, 0.3, 1);
}
.map-quick-preset-btn { min-height: 44px; font-weight: var(--weight-medium); }
.map-contrast-toggle { min-height: 44px; background: transparent; }
.map-fullbleed-toggle { min-height: 44px; }
.map-quick-preset-btn:hover,
.map-contrast-toggle:hover,
.map-fullbleed-toggle:hover { background: var(--bg-warm); color: var(--ink); }
.map-quick-preset-btn:hover { border-color: var(--border); transform: translateY(-1px); }
.map-quick-preset-btn:active,
.map-contrast-toggle:active,
.map-fullbleed-toggle:active { transform: scale(0.98); }
.map-quick-preset-btn:focus-visible,
.map-contrast-toggle:focus-visible,
.map-fullbleed-toggle:focus-visible,
.map-zoom-btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.map-quick-preset-btn.is-active,
.map-fullbleed-toggle.is-active {
  background: color-mix(in srgb, var(--color-brand) 14%, var(--card));
  border-color: var(--color-brand);
  color: var(--color-brand);
  font-weight: var(--weight-semibold);
}
.map-contrast-toggle.is-high {
  background: var(--color-brand);
  border-color: var(--color-brand);
  color: var(--color-on-action, var(--white));
  font-weight: var(--weight-semibold);
}
.map-field-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2);
}
.map-zoom-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 46px;
  min-height: 46px;
  padding: var(--space-2);
  font-size: var(--text-base);
  color: var(--color-text);
  background: var(--card);
  border: 1.5px solid var(--border-liquid-glass, var(--line));
  border-radius: var(--radius-pill, 999px);
  box-shadow: 0 2px 8px rgba(var(--black-rgb), 0.08);
  cursor: pointer;
  transition: background 0.2s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.2s cubic-bezier(0.16, 1, 0.3, 1), transform 0.15s cubic-bezier(0.16, 1, 0.3, 1);
}
.map-zoom-btn:hover { background: var(--bg-warm); border-color: var(--color-brand); color: var(--color-brand); transform: translateY(-1px); box-shadow: 0 4px 12px rgba(var(--black-rgb), 0.12); }
.map-zoom-btn:active { transform: scale(0.94); }

[data-outdoor-contrast="high"] .map-filters {
  border: 2px solid var(--color-brand);
  box-shadow: var(--shadow-md);
  background: var(--card);
}
[data-outdoor-contrast="high"] .map-quick-preset-btn,
[data-outdoor-contrast="high"] .map-zoom-btn,
[data-outdoor-contrast="high"] .map-contrast-toggle,
[data-outdoor-contrast="high"] .map-fullbleed-toggle {
  border: 2px solid var(--color-brand);
  font-weight: var(--weight-bold);
}
[data-outdoor-contrast="high"] .map-quick-preset-btn,
[data-outdoor-contrast="high"] .map-zoom-btn,
[data-outdoor-contrast="high"] .result-meta {
  color: var(--color-text);
}
[data-outdoor-contrast="high"] .map-filter-summary,
[data-outdoor-contrast="high"] .result-meta { font-weight: var(--weight-bold); }
[data-outdoor-contrast="high"] :deep(.maplibregl-canvas),
[data-outdoor-contrast="high"] .maplibregl-canvas {
  filter: var(--contrast-glare-map-filter, contrast(1.6) saturate(1.2) brightness(0.95));
}
[data-outdoor-contrast="high"] :deep(.map-locator-marker),
[data-outdoor-contrast="high"] .map-locator-marker {
  border: 4px solid var(--ink);
  box-shadow: 0 0 0 2px var(--card), 0 6px 20px rgba(var(--black-rgb), 0.5);
}
[data-outdoor-contrast="high"] :deep(.maplibregl-popup-content),
[data-outdoor-contrast="high"] .maplibregl-popup-content {
  border: 2px solid var(--color-brand);
  box-shadow: 0 8px 24px rgba(var(--black-rgb), 0.5);
  background: var(--card);
}
@media (prefers-reduced-motion: reduce) {
  .map-quick-preset-btn,
  .map-quick-preset-btn:hover,
  .map-quick-preset-btn:active,
  .map-contrast-toggle,
  .map-contrast-toggle:active,
  .map-fullbleed-toggle,
  .map-fullbleed-toggle:active,
  .map-zoom-btn,
  .map-zoom-btn:hover,
  .map-zoom-btn:active {
    transition: none;
    transform: none;
  }
}
</style>
