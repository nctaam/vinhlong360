import { computed, onMounted, onUnmounted, ref, watch, type Ref } from 'vue'
import type { RouteLocationRaw } from 'vue-router'
import type { Entity } from '~/types'
import { getSubBucketsForType, resolveBucketSlugs, type SubBucketOption } from '~/utils/catalogTaxonomy'

export type CatalogSortOption = 'relevant' | 'popular' | 'rating' | 'newest' | 'name'
export type CatalogPerPage = 12 | 24

export interface CatalogFacets {
  total: number
  by_type: Record<string, number>
  by_sub_category: Record<string, number>
  by_type_sub_category?: Record<string, Record<string, number>>
  by_ocop_star?: Record<string, number>
}

export interface CategoryCatalogOptions {
  key: string
  /** Optional stable useAsyncData key (e.g. 'catalog-tourism') so refreshNuxtData(key) works regardless of dynamic filters. */
  asyncDataKey?: string
  /** Fixed single type (e.g. 'accommodation', 'product'), or null if hub spans multiple types. */
  fixedType?: string | null
  /** Allowed types for multi-type hubs (e.g. TOURISM_TYPES, CARD_TYPES, INTEREST_META.types). */
  allowedTypes?: readonly string[]
  /** Area slug (e.g. 'vinh-long' on /khu-vuc/[area]). */
  area?: string | null
  /** Restrict to OCOP certified products (/ocop). */
  ocopOnly?: boolean
  /** Default sort mode. */
  defaultSort?: CatalogSortOption
  /** Allow switching type via URL query `?type=` */
  allowTypeQuery?: boolean
  /** Allow season filter via URL query `?mua=` */
  allowSeasonQuery?: boolean
  /** Element to scroll into view cleanly when changing page */
  scrollTargetRef?: Ref<HTMLElement | null>
  /** Optional legacy entity filter applied if API responds without facets (for tests) */
  localTypeFilterFallback?: boolean
}

function parsePerPage(raw: unknown): CatalogPerPage {
  const n = Number(Array.isArray(raw) ? raw[0] : raw)
  return n === 12 ? 12 : 24
}

function parsePage(raw: unknown): number {
  const n = Number.parseInt(String(Array.isArray(raw) ? raw[0] : (raw ?? '1')), 10)
  return Number.isFinite(n) && n >= 1 ? n : 1
}

function parseQueryStr(raw: unknown, fallback = ''): string {
  const v = Array.isArray(raw) ? raw[0] : raw
  return typeof v === 'string' && v.trim() ? v.trim() : fallback
}

export async function useCategoryCatalogPagination(options: CategoryCatalogOptions) {
  const route = useRoute()
  const router = useRouter()

  const allowedSet = new Set(options.allowedTypes || [])
  const defaultSort: CatalogSortOption = options.defaultSort || 'relevant'

  function readTypeFromQuery(): string {
    if (options.fixedType) return options.fixedType
    if (options.allowTypeQuery === false) return 'all'
    const raw = parseQueryStr(route.query.type ?? route.query.loai, 'all')
    if (raw === 'all') return 'all'
    if (allowedSet.size && !allowedSet.has(raw)) return 'all'
    return raw
  }

  function readSortFromQuery(): CatalogSortOption {
    const raw = parseQueryStr(route.query.sort, defaultSort)
    if (raw === 'relevant' || raw === 'popular' || raw === 'rating' || raw === 'newest' || raw === 'name') {
      return raw
    }
    return defaultSort
  }

  function readOcopMinStar(): number | null {
    const raw = Number.parseInt(parseQueryStr(route.query.sao ?? route.query.ocop_star, ''), 10)
    return raw >= 3 && raw <= 5 ? raw : null
  }

  const qInput = ref(parseQueryStr(route.query.q, ''))
  const debouncedQ = ref(qInput.value)
  const typeFilter = ref<string>(readTypeFromQuery())
  const subBucket = ref<string>(parseQueryStr(route.query.nhom ?? route.query.sub, 'all'))
  const seasonFilter = ref<string>(options.allowSeasonQuery === false ? 'all' : parseQueryStr(route.query.mua, 'all'))
  const sortBy = ref<CatalogSortOption>(readSortFromQuery())
  const ocopMinStar = ref<number | null>(readOcopMinStar())
  const ocopOnlyFlag = ref<boolean>(Boolean(options.ocopOnly) || parseQueryStr(route.query.ocop, '') === '1')
  const page = ref<number>(parsePage(route.query.page))
  const perPage = ref<CatalogPerPage>(parsePerPage(route.query.limit ?? route.query.perPage))
  const viewMode = ref<'grid' | 'list'>('grid')

  let qTimer: ReturnType<typeof setTimeout> | null = null
  watch(qInput, (next) => {
    const trimmed = next.trim()
    if (trimmed === debouncedQ.value) return
    if (import.meta.server) {
      debouncedQ.value = trimmed
      return
    }
    if (qTimer) clearTimeout(qTimer)
    qTimer = setTimeout(() => {
      debouncedQ.value = trimmed
      page.value = 1
      syncUrl()
    }, 240)
  })

  function applyQueryNow() {
    if (qTimer) clearTimeout(qTimer)
    debouncedQ.value = qInput.value.trim()
    page.value = 1
    syncUrl()
  }

  function buildRouteQuery(targetPage = page.value, targetLimit = perPage.value): Record<string, string> {
    const out: Record<string, string> = {}
    if (debouncedQ.value) out.q = debouncedQ.value
    if (!options.fixedType && typeFilter.value !== 'all') out.type = typeFilter.value
    if (subBucket.value !== 'all') out.nhom = subBucket.value
    if (options.allowSeasonQuery !== false && seasonFilter.value !== 'all') out.mua = seasonFilter.value
    if (sortBy.value !== defaultSort) out.sort = sortBy.value
    if (ocopMinStar.value !== null) out.sao = String(ocopMinStar.value)
    if (!options.ocopOnly && ocopOnlyFlag.value) out.ocop = '1'
    if (targetPage > 1) out.page = String(targetPage)
    if (targetLimit !== 24) out.limit = String(targetLimit)
    return out
  }

  function buildPageTo(targetPage: number): RouteLocationRaw {
    return { path: route.path, query: buildRouteQuery(targetPage, perPage.value) }
  }

  function syncUrl() {
    if (!import.meta.client) return
    const nextQuery = buildRouteQuery(page.value, perPage.value)
    const curKeys = Object.keys(route.query).sort().join(',')
    const nextKeys = Object.keys(nextQuery).sort().join(',')
    const same = curKeys === nextKeys && Object.entries(nextQuery).every(([k, v]) => String(route.query[k] ?? '') === v)
    if (!same) {
      void router.replace({ path: route.path, query: nextQuery })
    }
  }

  // Sync back on external URL changes (NuxtLink pagination, back/forward)
  watch(
    () => route.fullPath,
    () => {
      const nextQ = parseQueryStr(route.query.q, '')
      if (nextQ !== qInput.value.trim()) {
        qInput.value = nextQ
        debouncedQ.value = nextQ
      }
      const nextType = readTypeFromQuery()
      if (nextType !== typeFilter.value) typeFilter.value = nextType
      const nextSub = parseQueryStr(route.query.nhom ?? route.query.sub, 'all')
      if (nextSub !== subBucket.value) subBucket.value = nextSub
      if (options.allowSeasonQuery !== false) {
        const nextSeason = parseQueryStr(route.query.mua, 'all')
        if (nextSeason !== seasonFilter.value) seasonFilter.value = nextSeason
      }
      const nextSort = readSortFromQuery()
      if (nextSort !== sortBy.value) sortBy.value = nextSort
      const nextStar = readOcopMinStar()
      if (nextStar !== ocopMinStar.value) ocopMinStar.value = nextStar
      const nextPage = parsePage(route.query.page)
      if (nextPage !== page.value) page.value = nextPage
      const nextPerPage = parsePerPage(route.query.limit ?? route.query.perPage)
      if (nextPerPage !== perPage.value) perPage.value = nextPerPage
    },
  )

  const activeSubType = computed(() => options.fixedType || (typeFilter.value !== 'all' ? typeFilter.value : ''))
  const activeSubSlugs = computed(() => {
    if (!activeSubType.value || subBucket.value === 'all') return []
    return resolveBucketSlugs(activeSubType.value, subBucket.value)
  })

  const apiUrl = computed(() => {
    const params = new URLSearchParams()
    params.set('fields', 'card')
    params.set('include_facets', '1')
    params.set('limit', String(perPage.value))
    params.set('offset', String((page.value - 1) * perPage.value))

    if (options.fixedType) {
      params.set('type', options.fixedType)
    } else if (typeFilter.value !== 'all') {
      params.set('type', typeFilter.value)
    } else if (options.allowedTypes?.length) {
      params.set('type', options.allowedTypes.join(','))
    }
    if (options.allowedTypes && options.allowedTypes.length > 1) {
      params.set('facet_types', options.allowedTypes.join(','))
    }

    if (activeSubSlugs.value.length) {
      params.set('sub_category', activeSubSlugs.value.join(','))
    }
    if (options.area) params.set('area', options.area)
    if (debouncedQ.value) params.set('q', debouncedQ.value)
    if (seasonFilter.value === 'flood') {
      params.set('season', 'flood')
    } else if (/^\d+$/.test(seasonFilter.value)) {
      params.set('month', seasonFilter.value)
    }
    if (ocopOnlyFlag.value) params.set('ocop_only', 'true')
    if (ocopMinStar.value !== null) params.set('ocop_min_star', String(ocopMinStar.value))
    if (sortBy.value !== 'relevant') params.set('sort', sortBy.value)

    return `/api/entities?${params.toString()}`
  })

  const asyncData = useAsyncData(
    options.asyncDataKey || (() => `cat-${options.key}-${apiUrl.value}`),
    () => apiFetch<{ entities?: Entity[]; total?: number; facets?: CatalogFacets | null }>(apiUrl.value),
    {
      watch: [apiUrl],
    },
  )
  const { data, status, error: fetchError, refresh } = asyncData

  const entities = computed<Entity[]>(() => data.value?.entities || [])
  const total = computed<number>(() => {
    if (typeof data.value?.total === 'number') return data.value.total
    return entities.value.length
  })
  const facets = computed<CatalogFacets | null>(() => data.value?.facets || null)

  // Clamp out-of-range ?page=99 cleanly back to last page
  watch([total, perPage], () => {
    if (status.value !== 'success') return
    const maxPages = Math.max(1, Math.ceil(total.value / perPage.value))
    if (page.value > maxPages) {
      page.value = maxPages
      syncUrl()
    }
  })

  const subBucketOptions = computed<SubBucketOption[]>(() => {
    const targetType = activeSubType.value
    if (!targetType) return []
    const byTypeSub = facets.value?.by_type_sub_category?.[targetType] || null
    const opts = getSubBucketsForType(targetType, byTypeSub)
    return opts.length > 1 ? opts : []
  })

  function scrollToResults() {
    if (!import.meta.client) return
    const el = options.scrollTargetRef?.value
    if (!el || typeof el.scrollIntoView !== 'function') return
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    el.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' })
  }

  function setType(nextType: string) {
    typeFilter.value = nextType
    subBucket.value = 'all'
    page.value = 1
    syncUrl()
  }

  function setSubBucket(nextBucket: string) {
    subBucket.value = nextBucket
    page.value = 1
    syncUrl()
  }

  function setSeason(nextSeason: string) {
    seasonFilter.value = nextSeason
    page.value = 1
    syncUrl()
  }

  function setSort(nextSort: CatalogSortOption) {
    sortBy.value = nextSort
    page.value = 1
    syncUrl()
  }

  function setOcopMinStar(star: number | null) {
    ocopMinStar.value = star
    page.value = 1
    syncUrl()
  }

  function setOcopOnly(enabled: boolean) {
    ocopOnlyFlag.value = enabled
    if (!enabled) ocopMinStar.value = null
    page.value = 1
    syncUrl()
  }

  function setPage(nextPage: number) {
    const maxPages = Math.max(1, Math.ceil(total.value / perPage.value))
    const clamped = Math.min(Math.max(1, nextPage), maxPages)
    if (clamped === page.value) return
    page.value = clamped
    syncUrl()
    scrollToResults()
  }

  function setPerPage(size: CatalogPerPage) {
    if (perPage.value === size) return
    perPage.value = size
    page.value = 1
    syncUrl()
  }

  function clearFilters() {
    if (qTimer) clearTimeout(qTimer)
    qInput.value = ''
    debouncedQ.value = ''
    if (!options.fixedType) typeFilter.value = 'all'
    subBucket.value = 'all'
    seasonFilter.value = 'all'
    sortBy.value = defaultSort
    ocopMinStar.value = null
    if (!options.ocopOnly) ocopOnlyFlag.value = false
    page.value = 1
    syncUrl()
  }

  const activeFilterCount = computed(() => {
    let count = 0
    if (debouncedQ.value) count++
    if (!options.fixedType && typeFilter.value !== 'all') count++
    if (subBucket.value !== 'all') count++
    if (seasonFilter.value !== 'all') count++
    if (ocopMinStar.value !== null) count++
    if (!options.ocopOnly && ocopOnlyFlag.value) count++
    return count
  })

  // Keyboard shortcut `/` focuses `.catalog-search-field input[type="search"]`
  function onCatalogSlashKey(e: KeyboardEvent) {
    if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey) return
    const t = e.target as HTMLElement | null
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) return
    const input = document.querySelector<HTMLInputElement>('.catalog-search-field input[type="search"]')
    if (!input) return
    e.preventDefault()
    input.focus()
  }

  onMounted(() => {
    window.addEventListener('keydown', onCatalogSlashKey)
  })
  onUnmounted(() => {
    if (qTimer) clearTimeout(qTimer)
    window.removeEventListener('keydown', onCatalogSlashKey)
  })

  await asyncData

  return {
    qInput,
    debouncedQ,
    typeFilter,
    subBucket,
    seasonFilter,
    sortBy,
    ocopMinStar,
    ocopOnlyFlag,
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
    setSeason,
    setSort,
    setOcopMinStar,
    setOcopOnly,
    setPage,
    setPerPage,
    clearFilters,
  }
}
