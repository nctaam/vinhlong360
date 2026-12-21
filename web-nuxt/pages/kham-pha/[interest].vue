<template>
  <CatalogPageShell
    page-key="kham-pha"
    :breadcrumbs="breadcrumbItems"
    :title="interestMeta.label"
    :subtitle="interestMeta.description"
    bar-aria-label="Tìm kiếm và lọc trong chủ đề"
    :search-value="qInput"
    :search-placeholder="`Tìm trong ${interestMeta.label.toLowerCase()}…`"
    :search-aria-label="`Tìm trong ${interestMeta.label.toLowerCase()}`"
    :sort-by="sortBy"
    :result-count-text="`${total} kết quả`"
    :map-href="mapHref"
    :view-mode="viewMode"
    :sub-pills="subBucketOptions"
    :sub-active-key="subBucket"
    :sub-is-secondary="false"
    :active-filters="activeFilters"
    :active-filter-count="activeFilterCount"
    results-aria-label="Danh sách địa điểm"
    :results-heading="`Duyệt tất cả ${interestMeta.label.toLowerCase()}`"
    grid-class="int-grid"
    :entities="entities"
    :total="total"
    :page="page"
    :per-page="perPage"
    :status="status"
    :fetch-error="fetchError"
    error-message="Lỗi kết nối. Vui lòng thử lại."
    error-btn-class="btn btn-outline btn-sm"
    empty-title="Chưa tìm thấy mục phù hợp"
    :empty-message="emptyMessage"
    :build-page-to="buildPageTo"
    @update:search-value="qInput = $event"
    @apply-query="applyQueryNow"
    @update:sort-by="setSort"
    @update:view-mode="viewMode = $event"
    @select-sub="setSubBucket"
    @clear-filters="clearFilters"
    @refresh="refresh()"
    @update:page="setPage"
    @update:per-page="setPerPage"
    @results-el="gridEl = $event"
  >
    <template #before-bar>
      <div ref="interestNavRef" class="pill-rail-wrap interest-nav-wrap">
        <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn chủ đề sang trái" @click="scrollInterestRail($event, -240)">
          <IconLine name="chevron-left" aria-hidden="true" />
        </button>
        <nav class="interest-nav horizontal-pill-scroller" aria-label="Các chủ đề khám phá" @scroll.passive="syncInterestRail($event.currentTarget as HTMLElement)">
          <NuxtLink
            v-for="(meta, key) in INTEREST_META"
            :key="key"
            :to="key === 'am-thuc' ? '/am-thuc' : `/kham-pha/${key}`"
            :class="['catalog-cat-pill', { active: key === interest }]"
            :aria-current="key === interest ? 'page' : undefined"
          >
            <IconLine :name="meta.icon" aria-hidden="true" />
            <span>{{ meta.label }}</span>
          </NuxtLink>
        </nav>
        <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn chủ đề sang phải" @click="scrollInterestRail($event, 240)">
          <IconLine name="chevron-right" aria-hidden="true" />
        </button>
      </div>
    </template>

    <template v-if="typeBreakdown.length > 1" #extra-controls>
      <select
        :value="typeFilter"
        class="catalog-select"
        aria-label="Lọc theo loại hình"
        @change="setType(($event.target as HTMLSelectElement).value)"
      >
        <option value="all">
          {{ facets ? `Tất cả loại hình (${facets.total})` : 'Tất cả loại hình' }}
        </option>
        <option v-for="t in typeBreakdown" :key="t.type" :value="t.type">
          {{ t.count !== null ? `${t.label} (${t.count})` : t.label }}
        </option>
      </select>
    </template>

    <template #item="{ entity }">
      <EntityCard :entity="entity" />
    </template>

    <template #empty-actions>
      <button
        v-if="activeFilterCount > 0"
        type="button"
        class="btn btn-outline"
        @click="clearFilters"
      >
        <IconLine name="repeat" aria-hidden="true" /> Xóa bộ lọc
      </button>
      <NuxtLink to="/du-lich" class="btn btn-outline">
        <IconLine name="leaf" aria-hidden="true" /> Khám phá du lịch
      </NuxtLink>
      <NuxtLink to="/san-pham" class="btn btn-outline">
        <IconLine name="gift" aria-hidden="true" /> Đặc sản và OCOP
      </NuxtLink>
    </template>

    <template #after-results>
      <CatalogCrossLinks
        title="Đi tiếp"
        subtitle="Khám phá theo hình thức khác"
        :links="interestCrossLinks"
      />
    </template>
  </CatalogPageShell>
</template>

<script setup lang="ts">
import { INTEREST_META, TYPE_META } from '~/composables/useConstants'
import CatalogPageShell, { type CatalogActiveFilter } from '~/components/CatalogPageShell.vue'

useReveal()
const route = useRoute()
const interest = route.params.interest as string

const resolvedInterestMeta = INTEREST_META[interest]
if (!resolvedInterestMeta) {
  throw createError({ statusCode: 404, statusMessage: 'Chủ đề không tồn tại' })
}

const interestMeta = computed(() => resolvedInterestMeta)
const gridEl = ref<HTMLElement | null>(null)
const interestNavRef = ref<HTMLElement | null>(null)
const interestTypes = resolvedInterestMeta.types

const {
  qInput,
  debouncedQ,
  typeFilter,
  subBucket,
  sortBy,
  page,
  perPage,
  viewMode,
  entities,
  total,
  facets,
  status,
  fetchError,
  refresh,
  subBucketOptions,
  activeFilterCount,
  applyQueryNow,
  buildPageTo,
  setType,
  setSubBucket,
  setSort,
  setPage,
  setPerPage,
  clearFilters,
} = await useCategoryCatalogPagination({
  key: `kham-pha-${interest}`,
  fixedType: interestTypes.length === 1 ? interestTypes[0] : null,
  allowedTypes: interestTypes,
  allowSeasonQuery: false,
  scrollTargetRef: gridEl,
})

const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)

function clearSearchQuery() {
  qInput.value = ''
  applyQueryNow()
}

function syncInterestRail(scroller: HTMLElement | null) {
  const wrap = scroller?.parentElement
  if (!scroller || !wrap) return
  if (scroller.scrollLeft > 4) wrap.setAttribute('data-scroll-left', 'true')
  else wrap.removeAttribute('data-scroll-left')
  if (scroller.scrollWidth - scroller.clientWidth - scroller.scrollLeft > 4) wrap.setAttribute('data-scroll-right', 'true')
  else wrap.removeAttribute('data-scroll-right')
}

function syncNavRail() {
  const scroller = interestNavRef.value?.querySelector<HTMLElement>('.horizontal-pill-scroller') || null
  syncInterestRail(scroller)
}

function scrollInterestRail(e: MouseEvent, delta: number) {
  const btn = e.currentTarget as HTMLElement | null
  const scroller = btn?.parentElement?.querySelector<HTMLElement>('.horizontal-pill-scroller')
  if (!scroller) return
  scroller.scrollBy({ left: delta, behavior: 'smooth' })
  setTimeout(() => syncInterestRail(scroller), 180)
}

onMounted(() => {
  syncNavRail()
  window.addEventListener('resize', syncNavRail, { passive: true })
})
onBeforeUnmount(() => {
  window.removeEventListener('resize', syncNavRail)
})

const activeFilters = computed<CatalogActiveFilter[]>(() => {
  const chips: CatalogActiveFilter[] = []
  if (debouncedQ.value) {
    chips.push({ key: 'q', label: `Tìm: “${debouncedQ.value}”`, ariaLabel: 'Xóa từ khóa', onRemove: clearSearchQuery })
  }
  if (typeFilter.value !== 'all') {
    chips.push({ key: 'type', label: TYPE_META[typeFilter.value]?.label || typeFilter.value, ariaLabel: 'Bỏ lọc loại hình', onRemove: () => setType('all') })
  }
  if (subBucket.value !== 'all') {
    chips.push({ key: 'sub', label: activeSubLabel.value, ariaLabel: 'Bỏ lọc nhóm chi tiết', onRemove: () => setSubBucket('all') })
  }
  return chips
})

const breadcrumbItems = computed(() => [
  { label: 'Trang chủ', to: '/' },
  { label: interestMeta.value.label },
])

const typeBreakdown = computed(() => {
  const byType = facets.value?.by_type
  return interestTypes
    .map((t) => {
      const count = byType ? Number(byType[t] || 0) : null
      return {
        type: t,
        count,
        label: TYPE_META[t]?.label || t,
      }
    })
    .filter(item => item.count === null || item.count > 0 || typeFilter.value === item.type)
})

const mapHref = computed(() =>
  typeFilter.value !== 'all' ? `/ban-do?type=${encodeURIComponent(typeFilter.value)}` : '/ban-do',
)

const emptyMessage = computed(() => {
  const typeName = typeFilter.value !== 'all' ? (TYPE_META[typeFilter.value]?.label || '') : ''
  if (typeName) return `Chưa có “${typeName.toLowerCase()}” trong chuyên mục ${interestMeta.value.label.toLowerCase()} của tỉnh Vĩnh Long.`
  return 'Không tìm thấy kết quả phù hợp.'
})

const interestCrossLinks = computed(() => [
  ...(interestMeta.value.relatedRoutes?.length ? [{
    to: '/tuyen-duong',
    label: 'Tuyến đường',
    desc: `Vòng ${interestMeta.value.label.toLowerCase()} gợi ý sẵn`,
    icon: 'map',
  }] : []),
  {
    to: '/ban-do',
    label: 'Bản đồ',
    desc: 'Vị trí thật của từng nơi trong chuyên mục này',
    icon: 'compass',
    noPrefetch: true,
  },
  {
    to: '/lich-trinh',
    label: 'Lịch trình',
    desc: `Ghép ${interestMeta.value.label.toLowerCase()} vào một tuyến đi`,
    icon: 'calendar',
  },
  {
    to: '/ocop',
    label: 'OCOP',
    desc: 'Sản phẩm đã qua kiểm định sao',
    icon: 'star',
  },
])

useSeoMeta({
  title: `${interestMeta.value.label} | Khám phá Vĩnh Long | Vĩnh Long 360`,
  description: interestMeta.value.description,
  ogTitle: `${interestMeta.value.label} | Vĩnh Long 360`,
  ogDescription: interestMeta.value.description,
  ogUrl: () => canonicalUrl(`/kham-pha/${interest}`),
  twitterCard: 'summary_large_image',
})

const interestSchema = computed(() =>
  omitGraphFaq(buildInterestCategorySchemaGraph({
    interestKey: interest,
    title: `${interestMeta.value.label} | Khám phá Vĩnh Long`,
    description: interestMeta.value.description,
    totalCount: total.value || entities.value.length,
    items: entities.value,
  })),
)

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl(`/kham-pha/${interest}`) }],
  script: [{
    key: 'site-website-jsonld',
    type: 'application/ld+json',
    innerHTML: safeJsonLd(interestSchema.value),
  }],
}))
</script>

<style scoped>
.interest-nav-wrap {
  margin-block: var(--space-2) var(--space-1);
}

.interest-nav {
  margin-bottom: 0;
}

.interest-nav a {
  text-decoration: none;
}
</style>
