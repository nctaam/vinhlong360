<template>
  <component :is="rootTag" :class="rootClass">
    <Breadcrumb :items="breadcrumbs" :json-ld="true" />

    <header v-if="title" class="catalog-head">
      <h1>{{ title }}</h1>
      <p v-if="subtitle">{{ subtitle }}</p>
    </header>

    <slot name="before-bar" />

    <section class="catalog-sticky-bar" :aria-label="barAriaLabel">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            :id="`${pageKey}-search`"
            :name="`${pageKey}-search`"
            :value="searchValue"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            :placeholder="searchPlaceholder"
            :aria-label="searchAriaLabel"
            @input="emit('update:searchValue', ($event.target as HTMLInputElement).value)"
            @keyup.enter="emit('apply-query')"
          />
        </div>
        <button
          type="button"
          class="catalog-mobile-filter-toggle"
          :aria-expanded="mobileFiltersOpen"
          :aria-controls="secondaryFiltersId"
          @click="mobileFiltersOpen = !mobileFiltersOpen"
        >
          <IconLine name="sliders" aria-hidden="true" />
          <span>Lọc</span>
          <span v-if="activeFilterCount > 0" class="catalog-filter-badge">{{ activeFilterCount }}</span>
        </button>
        <div :id="secondaryFiltersId" :class="['catalog-sticky-secondary', { 'is-open': mobileFiltersOpen }]">
          <div class="catalog-filter-controls">
            <select
              v-if="seasonOptions?.length"
              :id="`${pageKey}-season`"
              :name="`${pageKey}-season`"
              :value="seasonFilter"
              class="catalog-select"
              :aria-label="seasonAriaLabel"
              @change="emit('update:seasonFilter', ($event.target as HTMLSelectElement).value)"
            >
              <option v-for="opt in seasonOptions" :key="opt.key" :value="opt.key">
                {{ opt.key === 'all' ? 'Mọi thời điểm' : opt.label }}
              </option>
            </select>
            <slot name="extra-controls" />
            <select
              :id="`${pageKey}-sort`"
              :name="`${pageKey}-sort`"
              :value="sortBy"
              class="catalog-select"
              aria-label="Sắp xếp"
              @change="emit('update:sortBy', ($event.target as HTMLSelectElement).value as CatalogSortOption)"
            >
              <option v-for="opt in resolvedSortOptions" :key="opt.key" :value="opt.key">
                {{ opt.label }}
              </option>
            </select>
          </div>
          <div class="catalog-sticky-trailing">
            <p v-if="showResultCount" class="catalog-result-count" aria-live="polite">{{ resultCountText }}</p>
            <NuxtLink v-if="mapHref" :to="mapHref" class="catalog-map-link">
              <IconLine name="map" aria-hidden="true" />
              <span>Bản đồ</span>
            </NuxtLink>
            <div v-if="showViewToggle" class="view-toggle" role="group" aria-label="Chế độ hiển thị">
              <button
                type="button"
                :class="['vt-btn', { active: viewMode === 'grid' }]"
                :aria-pressed="viewMode === 'grid'"
                title="Dạng lưới"
                aria-label="Dạng lưới"
                @click="emit('update:viewMode', 'grid')"
              >
                <IconLine name="layout-dashboard" aria-hidden="true" />
              </button>
              <button
                type="button"
                :class="['vt-btn', { active: viewMode === 'list' }]"
                :aria-pressed="viewMode === 'list'"
                title="Dạng danh sách"
                aria-label="Dạng danh sách"
                @click="emit('update:viewMode', 'list')"
              >
                <IconLine name="list" aria-hidden="true" />
              </button>
            </div>
          </div>
        </div>
      </div>

      <div v-if="hasPrimaryRail || hasSubRail" ref="pillRailsRef" class="catalog-pill-rails">
        <div v-if="hasPrimaryRail" class="pill-rail-wrap">
          <button
            type="button"
            class="pill-scroll-btn pill-scroll-btn--prev"
            :aria-label="primaryScrollPrevLabel"
            @click="scrollRail($event, -240)"
          >
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div
            class="horizontal-pill-scroller"
            role="group"
            :aria-label="primaryAriaLabel"
            @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)"
          >
            <button
              v-if="primaryAllLabel"
              type="button"
              :class="['catalog-cat-pill', { active: primaryActiveKey === 'all' }]"
              :aria-pressed="primaryActiveKey === 'all'"
              @click="emit('select-primary', 'all')"
            >
              <span>{{ primaryAllLabel }}</span>
              <span v-if="primaryAllCount !== null && primaryAllCount !== undefined" class="catalog-pill-count">{{ primaryAllCount }}</span>
            </button>
            <button
              v-for="pill in primaryPills"
              :key="pill.key"
              type="button"
              :class="['catalog-cat-pill', { active: primaryActiveKey === pill.key }]"
              :aria-pressed="primaryActiveKey === pill.key"
              @click="onPrimaryClick(pill.key)"
            >
              <span>{{ pill.label }}</span>
              <span v-if="pill.count !== null && pill.count !== undefined" class="catalog-pill-count">{{ pill.count }}</span>
            </button>
          </div>
          <button
            type="button"
            class="pill-scroll-btn pill-scroll-btn--next"
            :aria-label="primaryScrollNextLabel"
            @click="scrollRail($event, 240)"
          >
            <IconLine name="chevron-right" aria-hidden="true" />
          </button>
        </div>

        <div
          v-if="hasSubRail"
          :class="['pill-rail-wrap', subRailIsSecondary ? ['catalog-rail-secondary', { 'is-open': mobileFiltersOpen }] : '']"
        >
          <button
            type="button"
            class="pill-scroll-btn pill-scroll-btn--prev"
            :aria-label="subScrollPrevLabel"
            @click="scrollRail($event, -240)"
          >
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div
            class="horizontal-pill-scroller catalog-sub-pills"
            role="group"
            :aria-label="subAriaLabel"
            @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)"
          >
            <button
              type="button"
              :class="['catalog-sub-pill', { active: subActiveKey === 'all' }]"
              :aria-pressed="subActiveKey === 'all'"
              @click="emit('select-sub', 'all')"
            >
              <span>{{ subAllLabel }}</span>
              <span v-if="subAllCount !== null && subAllCount !== undefined" class="catalog-pill-count">{{ subAllCount }}</span>
            </button>
            <button
              v-for="pill in subPills"
              :key="pill.key"
              type="button"
              :class="['catalog-sub-pill', { active: subActiveKey === pill.key }]"
              :aria-pressed="subActiveKey === pill.key"
              @click="emit('select-sub', subActiveKey === pill.key ? 'all' : pill.key)"
            >
              <span>{{ pill.label }}</span>
              <span v-if="pill.count !== null && pill.count !== undefined" class="catalog-pill-count">{{ pill.count }}</span>
            </button>
          </div>
          <button
            type="button"
            class="pill-scroll-btn pill-scroll-btn--next"
            :aria-label="subScrollNextLabel"
            @click="scrollRail($event, 240)"
          >
            <IconLine name="chevron-right" aria-hidden="true" />
          </button>
        </div>
      </div>

      <div
        v-if="activeFilterCount > 0"
        :class="['active-filter-ledger', 'catalog-rail-secondary', { 'is-open': mobileFiltersOpen }]"
        role="region"
        aria-label="Bộ lọc đang áp dụng"
      >
        <span class="afl-heading">Đang lọc:</span>
        <div class="afl-chips">
          <span v-for="chip in activeFilters" :key="chip.key" class="afl-chip">
            <span class="afl-text">{{ chip.label }}</span>
            <button
              type="button"
              class="afl-remove"
              :aria-label="chip.ariaLabel"
              @click="chip.onRemove()"
            >
              <IconLine name="x" aria-hidden="true" />
            </button>
          </span>
          <button type="button" class="afl-clear-all" @click="emit('clear-filters')">Xóa tất cả</button>
        </div>
      </div>
    </section>

    <section
      ref="resultsRef"
      class="catalog-results block"
      :data-catalog-section="resultsSectionKey || undefined"
      :aria-label="resultsAriaLabel"
    >
      <h2 class="catalog-results-heading sr-only">{{ resultsHeading }}</h2>

      <slot name="results">
        <EmptyState
          v-if="fetchError && !entities.length"
          tone="error"
          icon-name="alert-triangle"
          :title="errorTitle"
          :message="errorMessage"
          :hint="errorHint"
        >
          <template #actions>
            <button type="button" :class="errorBtnClass" @click="emit('refresh')">
              <IconLine v-if="errorBtnIcon" :name="errorBtnIcon" aria-hidden="true" />
              Thử lại
            </button>
          </template>
        </EmptyState>
        <SkeletonGrid v-else-if="status === 'pending' && !entities.length" :count="skeletonCount" />
        <template v-else-if="entities.length">
          <div :class="[viewMode === 'list' ? 'list-view' : 'grid', gridClass]">
            <slot v-for="entity in entities" :key="entity.id" name="item" :entity="entity" />
          </div>
        </template>
        <EmptyState v-else :icon-name="emptyIcon" :title="emptyTitle" :message="emptyMessage">
          <template #actions>
            <slot name="empty-actions">
              <button type="button" class="btn btn-outline" @click="emit('clear-filters')">
                <IconLine name="x" aria-hidden="true" /> Xóa bộ lọc
              </button>
            </slot>
          </template>
        </EmptyState>
      </slot>

      <CatalogPagination
        v-if="!hidePaginationWhenEmpty || entities.length > 0"
        :total="total"
        :current-page="page"
        :per-page="perPage"
        :build-page-to="buildPageTo"
        @update:page="emit('update:page', $event)"
        @update:per-page="emit('update:perPage', $event)"
      />
    </section>

    <slot name="after-results" />
  </component>
</template>

<script setup lang="ts">
import type { RouteLocationRaw } from 'vue-router'
import type { Entity } from '~/types'
import type { CatalogPerPage, CatalogSortOption } from '~/composables/useCategoryCatalogPagination'

export interface CatalogBreadcrumbItem {
  label: string
  to?: string
}

export interface CatalogPillItem {
  key: string
  label: string
  count?: number | null
}

export interface CatalogOptionItem {
  key: string
  label: string
}

export interface CatalogActiveFilter {
  key: string
  label: string
  ariaLabel: string
  onRemove: () => void
}

const DEFAULT_SORT_OPTIONS: CatalogOptionItem[] = [
  { key: 'relevant', label: 'Phù hợp nhất' },
  { key: 'popular', label: 'Phổ biến' },
  { key: 'newest', label: 'Mới nhất' },
  { key: 'name', label: 'Tên A-Z' },
]

const props = withDefaults(defineProps<{
  pageKey: string
  rootTag?: 'div' | 'section'
  rootClass?: string
  breadcrumbs: CatalogBreadcrumbItem[]
  title?: string
  subtitle?: string
  barAriaLabel: string
  searchValue: string
  searchPlaceholder: string
  searchAriaLabel: string
  sortBy: CatalogSortOption
  sortOptions?: CatalogOptionItem[]
  seasonOptions?: CatalogOptionItem[]
  seasonFilter?: string
  seasonAriaLabel?: string
  resultCountText: string
  showResultCount?: boolean
  mapHref?: string
  showViewToggle?: boolean
  viewMode?: 'grid' | 'list'
  primaryPills?: CatalogPillItem[]
  primaryActiveKey?: string
  primaryAllLabel?: string
  primaryAllCount?: number | null
  primaryAriaLabel?: string
  primaryScrollPrevLabel?: string
  primaryScrollNextLabel?: string
  primaryToggleReset?: boolean
  subPills?: CatalogPillItem[]
  subActiveKey?: string
  subAllLabel?: string
  subAllCount?: number | null
  subAriaLabel?: string
  subScrollPrevLabel?: string
  subScrollNextLabel?: string
  subIsSecondary?: boolean
  activeFilters?: CatalogActiveFilter[]
  activeFilterCount: number
  resultsAriaLabel: string
  resultsHeading: string
  resultsSectionKey?: string
  gridClass?: string
  entities: Entity[]
  total: number
  page: number
  perPage: CatalogPerPage
  status: string
  fetchError: unknown
  skeletonCount?: number
  errorTitle?: string
  errorMessage?: string
  errorHint?: string
  errorBtnClass?: string
  errorBtnIcon?: string
  emptyIcon?: string
  emptyTitle?: string
  emptyMessage?: string
  hidePaginationWhenEmpty?: boolean
  buildPageTo: (targetPage: number) => RouteLocationRaw
}>(), {
  rootTag: 'section',
  rootClass: 'page',
  title: '',
  subtitle: '',
  sortOptions: undefined,
  seasonOptions: undefined,
  seasonFilter: 'all',
  seasonAriaLabel: 'Lọc theo thời điểm',
  showResultCount: true,
  mapHref: '',
  showViewToggle: true,
  viewMode: 'grid',
  primaryPills: undefined,
  primaryActiveKey: 'all',
  primaryAllLabel: '',
  primaryAllCount: null,
  primaryAriaLabel: 'Lọc theo loại hình',
  primaryScrollPrevLabel: 'Cuộn loại hình sang trái',
  primaryScrollNextLabel: 'Cuộn loại hình sang phải',
  primaryToggleReset: true,
  subPills: undefined,
  subActiveKey: 'all',
  subAllLabel: 'Tất cả nhóm',
  subAllCount: null,
  subAriaLabel: 'Lọc theo nhóm chi tiết',
  subScrollPrevLabel: 'Cuộn nhóm chi tiết sang trái',
  subScrollNextLabel: 'Cuộn nhóm chi tiết sang phải',
  subIsSecondary: undefined,
  activeFilters: () => [],
  resultsSectionKey: '',
  gridClass: '',
  skeletonCount: 6,
  errorTitle: 'Không thể tải dữ liệu',
  errorMessage: 'Kết nối đang chậm. Vui lòng thử tải lại.',
  errorHint: undefined,
  errorBtnClass: 'btn btn-outline',
  errorBtnIcon: '',
  emptyIcon: 'search',
  emptyTitle: 'Không tìm thấy kết quả',
  emptyMessage: 'Thử thay đổi bộ lọc hoặc từ khóa tìm kiếm.',
  hidePaginationWhenEmpty: false,
})

const emit = defineEmits<{
  'update:searchValue': [value: string]
  'apply-query': []
  'update:sortBy': [value: CatalogSortOption]
  'update:seasonFilter': [value: string]
  'update:viewMode': [value: 'grid' | 'list']
  'select-primary': [key: string]
  'select-sub': [key: string]
  'clear-filters': []
  'refresh': []
  'update:page': [page: number]
  'update:perPage': [perPage: CatalogPerPage]
  'results-el': [el: HTMLElement | null]
}>()

const mobileFiltersOpen = ref(false)
const pillRailsRef = ref<HTMLElement | null>(null)
const resultsRef = ref<HTMLElement | null>(null)

const secondaryFiltersId = computed(() => `${props.pageKey}-secondary-filters`)
const resolvedSortOptions = computed(() => props.sortOptions?.length ? props.sortOptions : DEFAULT_SORT_OPTIONS)
const hasPrimaryRail = computed(() => Boolean(props.primaryPills?.length))
const hasSubRail = computed(() => Boolean(props.subPills?.length))
const subRailIsSecondary = computed(() => (
  props.subIsSecondary !== undefined ? props.subIsSecondary : hasPrimaryRail.value
))

function onPrimaryClick(key: string) {
  if (props.primaryToggleReset && props.primaryActiveKey === key) {
    emit('select-primary', 'all')
    return
  }
  emit('select-primary', key)
}

function syncRailWrap(scroller: HTMLElement | null) {
  const wrap = scroller?.parentElement
  if (!scroller || !wrap) return
  if (scroller.scrollLeft > 4) wrap.setAttribute('data-scroll-left', 'true')
  else wrap.removeAttribute('data-scroll-left')
  if (scroller.scrollWidth - scroller.clientWidth - scroller.scrollLeft > 4) {
    wrap.setAttribute('data-scroll-right', 'true')
  } else {
    wrap.removeAttribute('data-scroll-right')
  }
}

function syncAllRails() {
  pillRailsRef.value?.querySelectorAll<HTMLElement>('.horizontal-pill-scroller').forEach(syncRailWrap)
}

function scrollRail(e: MouseEvent, delta: number) {
  const btn = e.currentTarget as HTMLElement | null
  const scroller = btn?.parentElement?.querySelector<HTMLElement>('.horizontal-pill-scroller')
  if (!scroller) return
  scroller.scrollBy({ left: delta, behavior: 'smooth' })
  setTimeout(() => syncRailWrap(scroller), 180)
}

onMounted(() => {
  emit('results-el', resultsRef.value)
  syncAllRails()
  window.addEventListener('resize', syncAllRails, { passive: true })
})

onBeforeUnmount(() => {
  emit('results-el', null)
  window.removeEventListener('resize', syncAllRails)
})

watch(
  [() => props.primaryPills, () => props.subPills, mobileFiltersOpen],
  () => { nextTick(syncAllRails) },
)

defineExpose({ resultsEl: resultsRef, syncAllRails, syncRailWrap, scrollRail })
</script>
