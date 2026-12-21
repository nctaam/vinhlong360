<template>
  <section class="page ce-area">
    <Breadcrumb :items="breadcrumbItems" :json-ld="true" />

    <header v-if="areaMeta" class="catalog-head">
      <h1>{{ areaMeta.name }}</h1>
      <p>{{ areaMeta.blurb }}</p>
    </header>

    <section class="catalog-sticky-bar" aria-label="Tìm kiếm và lọc trong khu vực">
      <div class="catalog-sticky-inner">
        <div class="catalog-search-field">
          <IconLine name="search" aria-hidden="true" />
          <input
            v-model="qInput"
            type="search"
            enterkeyhint="search"
            class="catalog-search-input"
            :placeholder="`Tìm địa điểm, món ngon tại ${areaMeta?.name || 'khu vực'}…`"
            aria-label="Tìm trong khu vực"
            @keyup.enter="applyQueryNow"
          />
        </div>
        <button
          type="button"
          class="catalog-mobile-filter-toggle"
          :aria-expanded="mobileFiltersOpen"
          aria-controls="khu-vuc-secondary-filters"
          @click="mobileFiltersOpen = !mobileFiltersOpen"
        >
          <IconLine name="sliders" aria-hidden="true" />
          <span>Lọc</span>
          <span v-if="activeFilterCount > 0" class="catalog-filter-badge">{{ activeFilterCount }}</span>
        </button>
        <div id="khu-vuc-secondary-filters" :class="['catalog-sticky-secondary', { 'is-open': mobileFiltersOpen }]">
          <div class="catalog-filter-controls">
            <select
              :value="sortBy"
              class="catalog-select"
              aria-label="Sắp xếp"
              @change="setSort(($event.target as HTMLSelectElement).value as CatalogSortOption)"
            >
              <option value="relevant">Mặc định</option>
              <option value="popular">Phổ biến</option>
              <option value="newest">Mới nhất</option>
              <option value="name">Tên A-Z</option>
            </select>
          </div>
          <div class="catalog-sticky-trailing">
            <p class="catalog-result-count" aria-live="polite">{{ total }} địa điểm</p>
            <button v-if="activeFilterCount > 0" type="button" class="catalog-reset-btn" @click="clearFilters">
              <IconLine name="x" aria-hidden="true" /> Đặt lại
            </button>
            <NuxtLink :to="mapHref" class="catalog-map-link">
              <IconLine name="map" aria-hidden="true" />
              <span>Bản đồ</span>
            </NuxtLink>
            <div class="view-toggle" role="group" aria-label="Chế độ hiển thị">
              <button type="button" :class="['vt-btn', { active: viewMode === 'grid' }]" :aria-pressed="viewMode === 'grid'" title="Dạng lưới" aria-label="Dạng lưới" @click="viewMode = 'grid'"><IconLine name="layout-dashboard" aria-hidden="true" /></button>
              <button type="button" :class="['vt-btn', { active: viewMode === 'list' }]" :aria-pressed="viewMode === 'list'" title="Dạng danh sách" aria-label="Dạng danh sách" @click="viewMode = 'list'"><IconLine name="list" aria-hidden="true" /></button>
            </div>
          </div>
        </div>
      </div>

      <div ref="pillRailsRef" class="catalog-pill-rails">
        <div class="pill-rail-wrap">
          <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn loại hình sang trái" @click="scrollRail($event, -240)">
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div class="horizontal-pill-scroller" role="group" aria-label="Lọc theo loại hình" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
            <button
              type="button"
              :class="['catalog-cat-pill', { active: typeFilter === 'all' }]"
              :aria-pressed="typeFilter === 'all'"
              @click="setType('all')"
            >
              <span>Tất cả</span>
              <span v-if="facets" class="catalog-pill-count">({{ facets.total }})</span>
            </button>
            <button
              v-for="t in typeChips"
              :key="t.key"
              type="button"
              :class="['catalog-cat-pill', { active: typeFilter === t.key }]"
              :aria-pressed="typeFilter === t.key"
              @click="setType(typeFilter === t.key ? 'all' : t.key)"
            >
              <span>{{ t.label }}</span>
              <span v-if="t.count !== null" class="catalog-pill-count">({{ t.count }})</span>
            </button>
          </div>
          <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn loại hình sang phải" @click="scrollRail($event, 240)">
            <IconLine name="chevron-right" aria-hidden="true" />
          </button>
        </div>

        <div v-if="subBucketOptions.length" :class="['pill-rail-wrap', 'catalog-rail-secondary', { 'is-open': mobileFiltersOpen }]">
          <button type="button" class="pill-scroll-btn pill-scroll-btn--prev" aria-label="Cuộn nhóm chi tiết sang trái" @click="scrollRail($event, -240)">
            <IconLine name="chevron-left" aria-hidden="true" />
          </button>
          <div class="horizontal-pill-scroller catalog-sub-pills" role="group" aria-label="Lọc theo nhóm chi tiết" @scroll.passive="syncRailWrap($event.currentTarget as HTMLElement)">
            <button
              type="button"
              :class="['catalog-sub-pill', { active: subBucket === 'all' }]"
              :aria-pressed="subBucket === 'all'"
              @click="setSubBucket('all')"
            >
              Tất cả nhóm
            </button>
            <button
              v-for="b in subBucketOptions"
              :key="b.key"
              type="button"
              :class="['catalog-sub-pill', { active: subBucket === b.key }]"
              :aria-pressed="subBucket === b.key"
              @click="setSubBucket(subBucket === b.key ? 'all' : b.key)"
            >
              <span>{{ b.label }}</span>
              <span class="catalog-pill-count">({{ b.count }})</span>
            </button>
          </div>
          <button type="button" class="pill-scroll-btn pill-scroll-btn--next" aria-label="Cuộn nhóm chi tiết sang phải" @click="scrollRail($event, 240)">
            <IconLine name="chevron-right" aria-hidden="true" />
          </button>
        </div>
      </div>

      <div v-if="activeFilterCount > 0" :class="['active-filter-ledger', 'catalog-rail-secondary', { 'is-open': mobileFiltersOpen }]" role="region" aria-label="Bộ lọc đang áp dụng">
        <span class="afl-heading">Đang lọc:</span>
        <div class="afl-chips">
          <span v-if="debouncedQ" class="afl-chip">
            <span class="afl-text">Tìm: “{{ debouncedQ }}”</span>
            <button type="button" class="afl-remove" aria-label="Xóa từ khóa" @click="clearSearchQuery"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="typeFilter !== 'all'" class="afl-chip">
            <span class="afl-text">{{ TYPE_META[typeFilter]?.label || typeFilter }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc loại hình" @click="setType('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="subBucket !== 'all'" class="afl-chip">
            <span class="afl-text">{{ activeSubLabel }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc nhóm chi tiết" @click="setSubBucket('all')"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <button type="button" class="afl-clear-all" @click="clearFilters">Xóa tất cả</button>
        </div>
      </div>
    </section>

    <section ref="gridSection" class="catalog-results block" aria-label="Danh sách địa điểm khu vực">
      <h2 class="sr-only">Địa điểm tiêu biểu</h2>
      <EmptyState v-if="fetchError && !entities.length" tone="error" icon-name="alert-triangle" title="Không thể tải dữ liệu" message="Lỗi kết nối. Vui lòng thử lại.">
        <template #actions>
          <button type="button" class="btn btn-outline btn-sm" @click="refresh()">Thử lại</button>
        </template>
      </EmptyState>

      <SkeletonGrid v-else-if="status === 'pending' && !entities.length" :count="8" />

      <template v-else-if="entities.length">
        <div :class="viewMode === 'list' ? 'list-view' : 'grid'">
          <EntityCard v-for="e in entities" :key="e.id" :entity="e" />
        </div>

        <CatalogPagination
          :total="total"
          :current-page="page"
          :per-page="perPage"
          :build-page-to="buildPageTo"
          @update:page="setPage"
          @update:per-page="setPerPage"
        />
      </template>

      <EmptyState v-else icon-name="pin" title="Chưa có dữ liệu" message="Chưa tìm thấy mục phù hợp trong khu vực này.">
        <template #actions>
          <button v-if="activeFilterCount > 0" type="button" class="btn btn-outline" @click="clearFilters">Xóa bộ lọc</button>
          <NuxtLink to="/du-lich" class="btn btn-outline">Khám phá du lịch</NuxtLink>
          <NuxtLink to="/dia-diem" class="btn btn-outline">Toàn bộ địa điểm</NuxtLink>
        </template>
      </EmptyState>
    </section>

    <section v-if="areaEditorial" class="page-article reveal">
      <h2>{{ areaEditorial.title }}</h2>
      <p v-for="(p, i) in areaEditorial.paragraphs" :key="i">{{ p }}</p>
    </section>

    <section v-if="wards.length" class="block band reveal">
      <details class="wards-fold">
        <summary class="wards-summary">
          <h2><IconLine name="chevron-right" class="wards-chevron" aria-hidden="true" /> Xã / phường ({{ wards.length }})</h2>
        </summary>
        <p class="section-desc">Mỗi xã/phường có trang riêng: du lịch, lưu trú, đặc sản và danh bạ hành chính.</p>
        <div class="chip-row wrap-mobile area-wards">
          <NuxtLink v-for="w in wards" :key="w.id" :to="`/xa-phuong/${w.id}`" class="chip">{{ w.name }}</NuxtLink>
        </div>
      </details>
    </section>

    <CatalogCrossLinks
      v-if="areaMeta"
      :title="`Khám phá thêm ${areaMeta.name}`"
      :links="[
        { to: '/du-lich?type=experience', label: 'Trải nghiệm', desc: 'Miệt vườn sông nước', icon: 'sprout' },
        { to: '/san-pham', label: 'Sản phẩm', desc: 'Đặc sản địa phương', icon: 'fruit' },
        { to: '/luu-tru', label: 'Lưu trú', desc: 'Homestay, nhà vườn', icon: 'home' },
      ]"
    />
  </section>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { AREA_META, CARD_TYPES, TYPE_META } from '~/composables/useConstants'
import { describeEntityImages } from '~/utils/imageDescriptors'
import {
  PROVINCE_CANONICAL_AREA_SLUG,
  PROVINCE_CONFIG,
} from '~/utils/provinceConfig'
import type { CatalogSortOption } from '~/composables/useCategoryCatalogPagination'

useReveal()
const route = useRoute()
const areaKey = route.params.area as string
const areaMeta = AREA_META[areaKey]
if (!areaMeta) throw createError({ statusCode: 404, statusMessage: 'Không tìm thấy khu vực', fatal: true })

const gridSection = ref<HTMLElement | null>(null)
const DIRECTORY_TYPES = CARD_TYPES as readonly string[]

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
  key: `area-${areaKey}`,
  allowedTypes: DIRECTORY_TYPES,
  area: areaKey,
  allowSeasonQuery: false,
  scrollTargetRef: gridSection,
})

const mobileFiltersOpen = ref(false)
const pillRailsRef = ref<HTMLElement | null>(null)
const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)
function clearSearchQuery() {
  qInput.value = ''
  applyQueryNow()
}
function syncRailWrap(scroller: HTMLElement | null) {
  const wrap = scroller?.parentElement
  if (!scroller || !wrap) return
  if (scroller.scrollLeft > 4) wrap.setAttribute('data-scroll-left', 'true')
  else wrap.removeAttribute('data-scroll-left')
  if (scroller.scrollWidth - scroller.clientWidth - scroller.scrollLeft > 4) wrap.setAttribute('data-scroll-right', 'true')
  else wrap.removeAttribute('data-scroll-right')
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
  syncAllRails()
  window.addEventListener('resize', syncAllRails, { passive: true })
})
onBeforeUnmount(() => {
  window.removeEventListener('resize', syncAllRails)
})
watch([subBucketOptions, facets, mobileFiltersOpen], () => { nextTick(syncAllRails) })

const { data: placesData } = await useAsyncData(`area-wards-${areaKey}`, () =>
  apiFetch<Entity[]>('/api/places').catch(() => []),
)

const areaEditorial = computed(() => {
  const cfgEditorial = PROVINCE_CONFIG.seo?.areaEditorial?.[areaKey]
  if (cfgEditorial) return { title: cfgEditorial.title, paragraphs: [...cfgEditorial.paragraphs] }
  return {
    title: `Khu vực ${areaMeta.name}: ${areaMeta.hub || PROVINCE_CONFIG.identity.provinceName}`,
    paragraphs: [areaMeta.blurb],
  }
})

const areaAeoDigest = computed(() => {
  const cfgDigest = PROVINCE_CONFIG.seo?.areaAeoDigest?.[areaKey]
  if (cfgDigest) {
    return {
      entries: [...cfgDigest.entries],
    }
  }
  return {
    entries: [
      {
        heading: areaMeta.hub || areaMeta.name,
        text: areaMeta.blurb,
      },
    ],
  }
})

const VI_COLLATOR = new Intl.Collator('vi')
const ADMIN_LEVELS = ['phuong', 'xa']
const wards = computed(() =>
  (placesData.value || [])
    .filter((p: Entity) => ADMIN_LEVELS.includes(p.level || '') && (
      areaKey === PROVINCE_CANONICAL_AREA_SLUG
        ? entityMatchesAreaScope(p, areaKey) || p.parentId === PROVINCE_CANONICAL_AREA_SLUG
        : p.area === areaKey
    ))
    .sort((a: Entity, b: Entity) => VI_COLLATOR.compare(a.name, b.name)),
)

const typeChips = computed(() =>
  DIRECTORY_TYPES.map((t) => {
    const count = facets.value?.by_type ? Number(facets.value.by_type[t] || 0) : null
    return {
      key: t,
      label: TYPE_META[t]?.label || t,
      count,
    }
  }).filter(item => item.count === null || item.count > 0 || typeFilter.value === item.key),
)

const mapHref = computed(() =>
  typeFilter.value !== 'all' ? `/ban-do?type=${encodeURIComponent(typeFilter.value)}` : '/ban-do',
)

const featured = computed(() => entities.value.filter(e => describeEntityImages(e).length).slice(0, 4))
const featuredImageDescriptor = computed(() => (
  featured.value[0]
    ? describeEntityImages(featured.value[0]).find(descriptor => descriptor.url !== null) ?? null
    : null
))
const featuredImageMeta = computed(() => buildImageMeta(featuredImageDescriptor.value))

const breadcrumbItems = computed(() => [
  { label: 'Trang chủ', to: '/' },
  { label: areaMeta?.name || 'Khu vực' },
])

if (areaMeta) {
  const areaCfg = PROVINCE_CONFIG.areas.items.find(item => item.slug === areaKey)
  const areaCoords: [number, number] | null = areaCfg && typeof areaCfg.lat === 'number' && typeof areaCfg.lon === 'number'
    ? [areaCfg.lat, areaCfg.lon]
    : null

  useSeoMeta({
    ogType: 'website',
    title: `Khu vực ${areaMeta.name} | ${PROVINCE_CONFIG.identity.brandName}`,
    description: areaMeta.blurb,
    ogTitle: `Khu vực ${areaMeta.name} | ${PROVINCE_CONFIG.identity.brandName}`,
    ogDescription: areaMeta.blurb,
    ogUrl: canonicalUrl(`/khu-vuc/${areaKey}`),
    twitterCard: 'summary_large_image',
    ogImage: () => featuredImageMeta.value.ogImage,
    ogImageAlt: () => featuredImageMeta.value.ogImageAlt,
    twitterImage: () => featuredImageMeta.value.twitterImage,
    twitterImageAlt: () => featuredImageMeta.value.twitterImageAlt,
  })

  useHead(() => {
    const pageUrl = canonicalUrl(`/khu-vuc/${areaKey}`)
    const repImage = descriptorToImageObject(featuredImageDescriptor.value)
    const digestSummary = areaAeoDigest.value.entries.map(entry => `${entry.heading}: ${entry.text}`).join(' ')

    const faqItems: FaqItem[] = [
      {
        q: `Khu vực ${areaMeta.name} có những nét văn hóa và địa danh nào tiêu biểu?`,
        a: digestSummary || `Khu vực ${areaMeta.name} nổi bật với hệ sinh thái sông nước, các di tích lịch sử - văn hóa địa phương và các làng nghề truyền thống gắn liền với ${PROVINCE_CONFIG.identity.terroirBasin}.`,
      },
      {
        q: `Làm thế nào để di chuyển đến và khám phá ${areaMeta.name}?`,
        a: `Du khách có thể tiếp cận ${areaMeta.name} bằng đường bộ qua các trục quốc lộ hoặc trải nghiệm các tuyến đò ngang, phà sông kết nối giữa các cù lao và ${wards.value.length || ''} xã, phường trong khu vực.`,
      },
      {
        q: `Đặc sản và sản phẩm OCOP nổi bật của ${areaMeta.name} gồm những gì?`,
        a: `Tại ${areaMeta.name}, du khách có thể thưởng thức trái cây đặc sản theo mùa, nông thủy sản tươi ngon và tìm mua sản phẩm thủ công truyền thống, sản phẩm OCOP 3–5 sao của địa phương.`,
      },
    ]

    const graphNodes: any[] = [
      buildWebSiteSchema(),
      buildOrganizationSchema(),
      {
        '@type': 'AdministrativeArea',
        '@id': `${pageUrl}#adminarea`,
        name: areaMeta.name,
        description: areaMeta.blurb,
        url: pageUrl,
        containedInPlace: {
          '@type': 'AdministrativeArea',
          name: PROVINCE_CONFIG.identity.provinceFullName,
          '@id': `${SITE_URL}/#province`,
        },
        ...(areaCoords
          ? {
              geo: {
                '@type': 'GeoCoordinates',
                latitude: areaCoords[0],
                longitude: areaCoords[1],
              },
            }
          : {}),
        ...(repImage ? { image: repImage } : {}),
      },
      {
        '@type': 'CollectionPage',
        '@id': `${pageUrl}#webpage`,
        name: `Khu vực ${areaMeta.name} | ${PROVINCE_CONFIG.identity.brandName}`,
        description: areaMeta.blurb,
        url: pageUrl,
        inLanguage: 'vi-VN',
        isPartOf: { '@id': `${SITE_URL}/#website` },
        publisher: { '@id': `${SITE_URL}/#organization` },
        breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
        mainEntity: { '@id': `${pageUrl}#adminarea` },
        speakable: buildSpeakableSpecification(['.catalog-head h1', '.catalog-head p', '.page-article h2', '.page-article p']),
      },
    ]

    if (entities.value?.length) {
      graphNodes.push({
        '@type': 'ItemList',
        '@id': `${pageUrl}#items`,
        name: `Khu vực ${areaMeta.name}`,
        description: areaMeta.blurb,
        numberOfItems: total.value || entities.value.length,
        itemListElement: entities.value.slice(0, 30).map((e: Entity, i: number) => ({
          '@type': 'ListItem',
          position: i + 1,
          name: e.name,
          url: `${SITE_URL}${entityPath(e.id)}`,
        })),
      })
    }

    const faqNode = buildFaqPageSchema(faqItems, `${pageUrl}#faq`)
    if (faqNode) graphNodes.push(faqNode)

    return {
      meta: buildGeoMetaTags(areaCoords, areaMeta.name),
      link: [{ rel: 'canonical', href: pageUrl }],
      script: [
        {
          key: 'site-website-jsonld',
          type: 'application/ld+json',
          innerHTML: safeJsonLd({
            '@context': 'https://schema.org',
            '@graph': graphNodes,
          }),
        },
      ],
    }
  })
}
</script>

<style scoped>
.wards-summary { cursor: pointer; list-style: none; display: flex; align-items: center; }
.wards-summary::-webkit-details-marker { display: none; }
.wards-summary h2 { display: inline-flex; align-items: center; gap: var(--space-1); margin: 0; font-size: var(--text-lg); }
.wards-chevron { transition: transform var(--duration-fast) var(--ease-out); }
.wards-fold[open] .wards-chevron { transform: rotate(90deg); }
.area-wards { display: flex; flex-wrap: wrap; gap: var(--space-2); margin-top: var(--space-3); }
</style>
