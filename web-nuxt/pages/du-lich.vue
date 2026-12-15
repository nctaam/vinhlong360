<template>
  <div class="page">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Du lịch' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title', 'Du lịch Vĩnh Long') }}</h1>
      <p>{{ pc('hero_subtitle', 'Điểm tham quan, miệt vườn, làng nghề, ẩm thực và lưu trú tại Vĩnh Long.') }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc điểm đến">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="q"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            placeholder="Tìm điểm đến, làng nghề, món ngon…"
            aria-label="Tìm kiếm du lịch"
          />
        </div>
        <div class="catalog-filter-controls">
          <select v-model="typeFilter" class="catalog-select" aria-label="Lọc theo loại hình">
            <option v-for="opt in typeFilterOptions" :key="opt.key" :value="opt.key">
              {{ opt.key === 'all' ? 'Tất cả loại hình' : opt.label }}
            </option>
          </select>
          <select v-model="seasonFilter" class="catalog-select" aria-label="Lọc theo thời điểm">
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
          <p class="catalog-result-count" aria-live="polite">{{ filtered.length }} kết quả</p>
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

    <section class="catalog-results block" data-catalog-section="results" aria-label="Danh sách điểm đến">
      <SkeletonGrid v-if="status === 'pending' && !allEntities.length" :count="6" />
      <EmptyState v-else-if="fetchError && !allEntities.length" icon-name="alert-triangle" tone="error" title="Không thể tải dữ liệu" message="Kết nối đang chậm. Vui lòng thử tải lại.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="refreshCatalog"><IconLine name="repeat" aria-hidden="true" /> Thử lại</button>
        </template>
      </EmptyState>
      <PageState
        v-else-if="catalogContinuityState"
        :state="catalogContinuityState"
        :retry="refreshCatalog"
      >
        <div :class="['catalog-result-surface', viewMode === 'list' ? 'list-view' : 'grid']">
          <div
            v-for="e in visible"
            :key="e.id"
            class="catalog-result-item"
            :data-entity-contract="catalogEntityContract(e)"
            data-catalog-result
          >
            <EntityCard :entity="e" :season-filter="seasonFilter" />
          </div>
        </div>
      </PageState>
      <div v-else-if="filtered.length" :class="['catalog-result-surface', viewMode === 'list' ? 'list-view' : 'grid']">
        <div
          v-for="e in visible"
          :key="e.id"
          class="catalog-result-item"
          :data-entity-contract="catalogEntityContract(e)"
          data-catalog-result
        >
          <EntityCard :entity="e" :season-filter="seasonFilter" />
          <FreshnessLine
            v-if="e.source_freshness?.freshness_status === 'stale'"
            status="stale"
            :updated-label="String(e.source_freshness?.updated_at || '').slice(0, 10)"
          />
        </div>
      </div>
      <EmptyState v-else icon-name="search" title="Không tìm thấy kết quả" message="Thử thay đổi bộ lọc hoặc từ khóa tìm kiếm.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="clearFilters"><IconLine name="x" aria-hidden="true" /> Xóa bộ lọc</button>
          <NuxtLink to="/theo-mua" class="btn btn-outline"><IconLine name="calendar" aria-hidden="true" /> Xem theo mùa</NuxtLink>
          <NuxtLink to="/san-pham" class="btn btn-outline"><IconLine name="gift" aria-hidden="true" /> Đặc sản</NuxtLink>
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
      :items="TOURISM_CATALOG_FAQS"
      title="Câu hỏi thường gặp về du lịch Vĩnh Long"
      kicker="Hỏi đáp"
    />
  </div>
</template>

<script lang="ts">
const MONTH_ABBR = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10', 'T11', 'T12']
const VI_DATE_FORMATTER = new Intl.DateTimeFormat('vi-VN', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  timeZone: 'Asia/Ho_Chi_Minh',
})
const VI_COLLATOR = new Intl.Collator('vi-VN')
</script>

<script setup lang="ts">
import type { Entity } from '~/types'
import type { RegionalAccent } from '~/utils/regionalColor'
import { resolveFreshnessStatus, resolveSourceTier } from '~/utils/regionalColor'
import { TYPE_META, TOURISM_TYPES } from '~/composables/useConstants'
import { inSeason, relevanceScore } from '~/composables/useSeason'
import { TOURISM_CATALOG_FAQS } from '~/composables/useSeoHelpers'
import PageState from '~/components/public/PageState.vue'

useReveal()
const { f: pc } = usePageContent('du_lich')
const TYPES = TOURISM_TYPES as readonly string[]
function typeMeta(type: string) {
  return TYPE_META[type] || { label: type, cat: type, icon: 'compass' }
}

const typeChips = TYPES.map(t => ({
  value: t,
  label: typeMeta(t).label,
}))

const q = ref('')
const typeFilter = ref('all')
const seasonFilter = ref('all')

type DiscoveryMode = {
  key: string
  icon: string
  label: string
  line: string
  sub: string
  filterType: string
  accent: RegionalAccent
}

const heroModes: readonly DiscoveryMode[] = [
  { key: 'trai-nghiem', icon: 'compass', label: 'Trải nghiệm', line: 'Miệt vườn, cù lao và hoạt động địa phương theo mùa.', sub: 'Chọn điểm đến gắn với mùa trái cây, làng nghề và sinh hoạt vùng.', filterType: 'experience', accent: 'leaf' },
  { key: 'am-thuc', icon: 'bowl', label: 'Ẩm thực', line: 'Món ngon địa phương và quán ăn tiêu biểu.', sub: 'Tra cứu món ăn đặc trưng cùng địa chỉ và thông tin cập nhật.', filterType: 'dish', accent: 'amber' },
  { key: 'lang-nghe', icon: 'vase', label: 'Làng nghề', line: 'Làng gốm, chiếu lác và các nghề thủ công truyền thống.', sub: 'Các cơ sở nghề và không gian sản xuất có thể ghé tham quan.', filterType: 'craft_village', accent: 'clay' },
  { key: 'luu-tru', icon: 'home', label: 'Lưu trú', line: 'Chỗ nghỉ gần điểm tham quan và thuận tiện di chuyển.', sub: 'Nhà vườn, homestay và điểm nghỉ ven sông tại Vĩnh Long.', filterType: 'accommodation', accent: 'river' },
]
const overviewMode: DiscoveryMode = {
  key: 'tat-ca',
  icon: 'compass',
  label: 'Tất cả loại hình',
  line: 'Tổng hợp điểm tham quan, miệt vườn, làng nghề, ẩm thực và lưu trú.',
  sub: 'Lọc theo loại hình, tháng trong năm hoặc tìm trực tiếp theo tên địa điểm.',
  filterType: 'all',
  accent: 'river',
}
const filterAccents: Readonly<Record<string, RegionalAccent>> = {
  experience: 'leaf',
  attraction: 'leaf',
  nature: 'leaf',
  dish: 'amber',
  craft_village: 'clay',
  history: 'clay',
  accommodation: 'river',
}
const activeMode = computed<DiscoveryMode>(() => {
  const effectiveType = typeFilter.value
  const mode = heroModes.find(candidate => candidate.filterType === effectiveType)
  if (mode) return mode
  if (effectiveType === 'all') return overviewMode

  const meta = typeMeta(effectiveType)
  return {
    key: `type-${effectiveType}`,
    icon: meta.icon,
    label: meta.label,
    line: `Danh sách ${meta.label.toLocaleLowerCase('vi-VN')} hiện có.`,
    sub: 'Kết quả được lọc trực tiếp theo loại hình bạn đang chọn.',
    filterType: effectiveType,
    accent: filterAccents[effectiveType] || 'river',
  }
})
const activeModeKey = computed(() => activeMode.value.key)

function selectDiscoveryMode(mode: DiscoveryMode) {
  typeFilter.value = mode.filterType
}

const typeFilterOptions = [
  { key: 'all', label: 'Tất cả' },
  ...TYPES.map(t => ({ key: t, label: typeMeta(t).label })),
]
const seasonFilterOptions = [
  { key: 'all', label: 'Tất cả' },
  ...Array.from({ length: 12 }, (_, i) => ({ key: String(i + 1), label: `T${i + 1}` })),
  { key: 'flood', label: 'Mùa nước nổi' },
]
const sortBy = ref('relevant')
const sortLabels: Record<string, string> = { popular: 'Phổ biến', newest: 'Mới nhất', name: 'Tên A-Z' }
const viewMode = ref('grid')
const currentMonthNumber = new Date().getMonth() + 1

useFilterUrl({ q, type: typeFilter, mua: seasonFilter, sort: sortBy }, { q: '', type: 'all', mua: 'all', sort: 'relevant' })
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

const catalogAsyncData = useAsyncData('catalog-tourism', () =>
  apiFetch<{ entities: Entity[]; total: number }>(`/api/entities?type=${TYPES.join(',')}&limit=500`)
)
const { data, error: fetchError, status, refresh } = catalogAsyncData

const catalogOnline = ref(true)
const lastSuccessfulCatalog = ref<Entity[]>([])
watch(data, (value) => {
  if (Array.isArray(value?.entities)) lastSuccessfulCatalog.value = value.entities
}, { immediate: true })

const allEntities = computed(() => {
  const raw = data.value
  if (Array.isArray(raw?.entities)) return raw.entities
  return fetchError.value ? lastSuccessfulCatalog.value : []
})

const catalogContinuityState = computed(() => {
  if (!allEntities.value.length) return null
  if (!catalogOnline.value) return { kind: 'offline' as const, cached: allEntities.value }
  if (fetchError.value) return { kind: 'partial' as const, data: allEntities.value, failedPanels: ['catalog'] }
  return null
})

const refreshCatalog = () => refresh()

function updateCatalogConnectivity() {
  if (!import.meta.client) return
  catalogOnline.value = navigator.onLine
}

onMounted(() => {
  updateCatalogConnectivity()
  window.addEventListener('online', updateCatalogConnectivity)
  window.addEventListener('offline', updateCatalogConnectivity)
})

onBeforeUnmount(() => {
  window.removeEventListener('online', updateCatalogConnectivity)
  window.removeEventListener('offline', updateCatalogConnectivity)
})

await catalogAsyncData

const activeFilterCount = computed(() => {
  let n = 0
  if (typeFilter.value !== 'all') n++
  if (seasonFilter.value !== 'all') n++
  if (q.value.trim()) n++
  return n
})

function clearFilters() {
  typeFilter.value = 'all'
  seasonFilter.value = 'all'
  q.value = ''
  sortBy.value = 'relevant'
}

const filtered = computed(() => {
  let list = allEntities.value

  if (typeFilter.value !== 'all') {
    list = list.filter((e: Entity) => e.type === typeFilter.value)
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
const evidenceEntities = computed(() => visible.value.slice(0, 3))
watch([q, typeFilter, seasonFilter, sortBy], () => { visibleCount.value = PAGE_SIZE })

function firstText(...values: unknown[]): string {
  const value = values.find(item => typeof item === 'string' && item.trim())
  return typeof value === 'string' ? value.trim() : ''
}

function hasCatalogMedia(entity: Entity): boolean {
  return Boolean(
    entity.image_descriptor?.url
    || entity.image_descriptors?.some(descriptor => descriptor.url)
    || entity.images?.some(Boolean)
    || entity.image_urls?.some(Boolean)
    || entity.image,
  )
}

function catalogEntityContract(entity: Entity): 'entity-row' | 'entity-tile' {
  return viewMode.value === 'grid' && hasCatalogMedia(entity) ? 'entity-tile' : 'entity-row'
}

function entitySourceTier(entity: Entity) {
  return resolveSourceTier(entity.source_freshness?.source_tier || entity.quality?.source_tier)
}

function entitySourceTitle(entity: Entity): string {
  return firstText(entity.source_freshness?.source_title, entity.quality?.source_title, entity.source?.[0]?.name)
}

function entitySourceUrl(entity: Entity): string {
  return firstText(entity.source_freshness?.source_url, entity.quality?.source_url, entity.source?.[0]?.url)
}

function entityVerifiedAt(entity: Entity): string {
  return firstText(entity.source_freshness?.verified_at, entity.quality?.verified_at)
}

function entityFreshnessStatus(entity: Entity) {
  return resolveFreshnessStatus(entity.source_freshness?.freshness_status)
}

function catalogUpdatedLabel(entity: Entity): string {
  const value = firstText(entity.source_freshness?.updated_at, entity.updatedAt)
  if (!value || !Number.isFinite(Date.parse(value))) return ''
  return `Cập nhật ${VI_DATE_FORMATTER.format(new Date(value))}`
}

useSeoMeta({
  title: () => pc('seo_title'),
  description: () => pc('seo_description'),
  ogTitle: () => pc('og_title'),
  ogDescription: () => pc('og_description'),
  ogUrl: canonicalUrl('/du-lich'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/du-lich')
  const schemaGraph = omitGraphBreadcrumb(buildTourismCatalogSchemaGraph({
    items: filtered.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      type: e.type,
    })),
    totalCount: allEntities.value.length,
    currentMonth: currentMonthNumber,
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
