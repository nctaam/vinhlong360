<template>
  <CatalogPageShell
    page-key="khu-vuc"
    root-class="page ce-area"
    :breadcrumbs="breadcrumbItems"
    :title="areaMeta?.name || ''"
    :subtitle="areaMeta?.blurb || ''"
    bar-aria-label="Tìm kiếm và lọc trong khu vực"
    :search-value="qInput"
    :search-placeholder="`Tìm địa điểm, món ngon tại ${areaMeta?.name || 'khu vực'}…`"
    search-aria-label="Tìm trong khu vực"
    :sort-by="sortBy"
    :sort-options="SORT_OPTIONS"
    :result-count-text="`${total} địa điểm`"
    :map-href="mapHref"
    :view-mode="viewMode"
    :primary-pills="typeChips"
    :primary-active-key="typeFilter"
    primary-all-label="Tất cả"
    :primary-all-count="facets ? facets.total : null"
    primary-aria-label="Lọc theo loại hình"
    :sub-pills="subBucketOptions"
    :sub-active-key="subBucket"
    :active-filters="activeFilters"
    :active-filter-count="activeFilterCount"
    results-aria-label="Danh sách địa điểm khu vực"
    results-heading="Địa điểm tiêu biểu"
    :entities="entities"
    :total="total"
    :page="page"
    :per-page="perPage"
    :status="status"
    :fetch-error="fetchError"
    :skeleton-count="8"
    error-message="Lỗi kết nối. Vui lòng thử lại."
    error-btn-class="btn btn-outline btn-sm"
    empty-icon="pin"
    empty-title="Chưa có dữ liệu"
    empty-message="Chưa tìm thấy mục phù hợp trong khu vực này."
    :hide-pagination-when-empty="true"
    :build-page-to="buildPageTo"
    @update:search-value="qInput = $event"
    @apply-query="applyQueryNow"
    @update:sort-by="setSort"
    @update:view-mode="viewMode = $event"
    @select-primary="setType"
    @select-sub="setSubBucket"
    @clear-filters="clearFilters"
    @refresh="refresh()"
    @update:page="setPage"
    @update:per-page="setPerPage"
    @results-el="gridSection = $event"
  >
    <template #item="{ entity }">
      <EntityCard :entity="entity" />
    </template>

    <template #empty-actions>
      <button v-if="activeFilterCount > 0" type="button" class="btn btn-outline" @click="clearFilters">Xóa bộ lọc</button>
      <NuxtLink to="/du-lich" class="btn btn-outline">Khám phá du lịch</NuxtLink>
      <NuxtLink to="/dia-diem" class="btn btn-outline">Toàn bộ địa điểm</NuxtLink>
    </template>

    <template #after-results>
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
    </template>
  </CatalogPageShell>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { AREA_META, CARD_TYPES, TYPE_META } from '~/composables/useConstants'
import { describeEntityImages } from '~/utils/imageDescriptors'
import {
  PROVINCE_CANONICAL_AREA_SLUG,
  PROVINCE_CONFIG,
} from '~/utils/provinceConfig'
import CatalogPageShell, { type CatalogActiveFilter } from '~/components/CatalogPageShell.vue'

useReveal()
const route = useRoute()
const areaKey = route.params.area as string
const areaMeta = AREA_META[areaKey]
if (!areaMeta) throw createError({ statusCode: 404, statusMessage: 'Không tìm thấy khu vực', fatal: true })

const gridSection = ref<HTMLElement | null>(null)
const DIRECTORY_TYPES = CARD_TYPES as readonly string[]
const SORT_OPTIONS = [
  { key: 'relevant', label: 'Mặc định' },
  { key: 'popular', label: 'Phổ biến' },
  { key: 'newest', label: 'Mới nhất' },
  { key: 'name', label: 'Tên A-Z' },
]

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

const activeSubLabel = computed(() => subBucketOptions.value.find(b => b.key === subBucket.value)?.label || subBucket.value)

function clearSearchQuery() {
  qInput.value = ''
  applyQueryNow()
}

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
