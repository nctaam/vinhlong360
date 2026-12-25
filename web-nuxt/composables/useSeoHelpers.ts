import type { Entity } from '../types'
import type { ImageDescriptor } from '../types/image'
import { normalizeRenderableImageUrl } from '../utils/imageDescriptors'
import { PROVINCE_CONFIG, PROVINCE_DEFAULT_OG, PROVINCE_EMERGENCY_HOTLINES, PROVINCE_SITE_URL } from '../utils/provinceConfig'
import { entityPath, userPath } from '../utils/routePaths'

export const SITE_URL = PROVINCE_SITE_URL
const DEFAULT_OG = PROVINCE_DEFAULT_OG
const BRAND_NAME = PROVINCE_CONFIG.identity.brandName
const BRAND_DISPLAY = PROVINCE_CONFIG.identity.brandDisplayName
const DOMAIN_NAME = PROVINCE_CONFIG.identity.domain
const CONTACT_EMAIL = PROVINCE_CONFIG.identity.contactEmail
const PROVINCE_NAME = PROVINCE_CONFIG.identity.provinceName
const PROVINCE_FULL_NAME = PROVINCE_CONFIG.identity.provinceFullName
const PROVINCE_INLINE_NAME = `tỉnh ${PROVINCE_NAME}`
const ISO_CODE = PROVINCE_CONFIG.identity.isoCode || 'VN'
const CONTACT_PHONE = PROVINCE_CONFIG.identity.contactPhone || PROVINCE_EMERGENCY_HOTLINES[0]?.phone || ''
const WARD_COUNT = PROVINCE_CONFIG.identity.wardCount
const MERGED_DATE = PROVINCE_CONFIG.identity.mergedDate
const AREA_COUNT = PROVINCE_CONFIG.areas.items.length
const AREA_NAMES_SUMMARY = PROVINCE_CONFIG.areas.items.map(a => a.name).join(', ')
const SPATIAL_BOX = PROVINCE_CONFIG.bounds.spatialBox
const TERROIR_BASIN = PROVINCE_CONFIG.identity.terroirBasin

export interface ImageMeta {
  ogImage?: string
  ogImageAlt?: string
  twitterImage?: string
  twitterImageAlt?: string
}

function absoluteMetadataImageUrl(descriptor?: ImageDescriptor | null): string | null {
  if (!descriptor?.url || descriptor.source_class === 'placeholder') return null
  const normalized = normalizeRenderableImageUrl(descriptor.url)
  if (!normalized) return null
  return normalized.startsWith('/') ? `${SITE_URL}${normalized}` : normalized
}

export function appendImageDisclosureToShareText(
  text: string,
  descriptor?: ImageDescriptor | null,
): string {
  return descriptor?.url ? `${text}\n\n${descriptor.full_disclosure}` : text
}

export function buildImageMeta(descriptor?: ImageDescriptor | null): ImageMeta {
  const url = absoluteMetadataImageUrl(descriptor)
  if (!url || !descriptor) return {}
  const alt = `${descriptor.alt} — ${descriptor.full_disclosure}`
  return {
    ogImage: url,
    ogImageAlt: alt,
    twitterImage: url,
    twitterImageAlt: alt,
  }
}

export interface ImageObject {
  '@type': string
  contentUrl: string
  caption?: string
  description?: string
  creator?: {
    '@type': string
    name: string
  } | string
  creditText?: string
  copyrightNotice?: string
  license?: string
  acquireLicensePage?: string
  [key: string]: unknown
}

export function descriptorToImageObject(descriptor?: ImageDescriptor | null): ImageObject | null {
  const contentUrl = absoluteMetadataImageUrl(descriptor)
  if (!contentUrl || !descriptor || descriptor.source_class === 'placeholder') return null
  return {
    '@type': 'ImageObject',
    contentUrl,
    caption: descriptor.full_disclosure,
    description: `${descriptor.alt} — ${descriptor.full_disclosure}`,
  }
}

/** @deprecated Non-entity compatibility only; entity metadata must use ImageDescriptor helpers. */
export function entityOgImage(images?: string[] | null, fallback = DEFAULT_OG): string {
  if (Array.isArray(images) && images.length && images[0]) {
    const src = images[0]
    return src.startsWith('http') ? src : `${SITE_URL}${src.startsWith('/') ? '' : '/'}${src}`
  }
  return fallback
}

/** Profile cover/avatar metadata is intentionally separate from entity media. */
export function profileOgImage(images?: string[] | null, fallback = DEFAULT_OG): string {
  return entityOgImage(images, fallback)
}

const SCRIPT_CLOSE_RE = /<\//g

function isEmptyPlainObject(value: unknown): boolean {
  return value !== null
    && typeof value === 'object'
    && !Array.isArray(value)
    && Object.keys(value as Record<string, unknown>).length === 0
}

export function safeJsonLd(obj: unknown): string {
  const target = (obj && typeof obj === 'object' && 'value' in obj) ? (obj as { value: unknown }).value : obj
  if (import.meta.client && !import.meta.test && (target == null || isEmptyPlainObject(target))) {
    return ''
  }
  return JSON.stringify(target).replace(SCRIPT_CLOSE_RE, '<\\/')
}

export function buildSeoMeta<T extends Record<string, any>>(meta: T): T & {
  twitterTitle?: T['twitterTitle'] | T['ogTitle'] | T['title']
  twitterDescription?: T['twitterDescription'] | T['ogDescription'] | T['description']
} {
  return {
    ...meta,
    twitterTitle: meta.twitterTitle ?? meta.ogTitle ?? meta.title,
    twitterDescription: meta.twitterDescription ?? meta.ogDescription ?? meta.description,
  }
}

export function canonicalUrl(path = '/') {
  let end = path.length
  const hashIdx = path.indexOf('#')
  if (hashIdx !== -1 && hashIdx < end) end = hashIdx
  const queryIdx = path.indexOf('?')
  if (queryIdx !== -1 && queryIdx < end) end = queryIdx
  const clean = end > 0 ? path.slice(0, end) : '/'
  const normalized = clean.startsWith('/') ? clean : `/${clean}`
  return `${SITE_URL}${normalized === '/' ? '' : normalized}`
}

export function entityDetailUrl(id: string) {
  return canonicalUrl(`/dia-diem/${encodeURIComponent(id)}`)
}

export function itineraryUrl(id: string) {
  return canonicalUrl(`/lich-trinh/${encodeURIComponent(id)}`)
}

export interface FaqItem {
  q: string
  a: string
}

export const TOURISM_CATALOG_FAQS: FaqItem[] = import.meta.client && !import.meta.test
  ? []
  : (PROVINCE_CONFIG.seo?.faqs?.tourism?.length
  ? PROVINCE_CONFIG.seo.faqs.tourism.map(item => ({ q: item.q, a: item.a }))
  : [
      {
        q: `Đi du lịch ${PROVINCE_NAME} mùa nào trong năm là đẹp nhất?`,
        a: `Khí hậu sông nước tại ${PROVINCE_NAME} dễ chịu quanh năm; mùa khô và mùa nước nổi mỗi giai đoạn đều có đặc sản, lễ hội và sinh hoạt miệt vườn đặc trưng.`,
      },
      {
        q: `Những điểm đến du lịch nổi bật nhất tại ${PROVINCE_NAME} gồm những nơi nào?`,
        a: `Du khách có thể tra cứu danh mục điểm đến, di tích văn hóa, làng nghề và sinh thái theo ${AREA_COUNT} khu vực (${AREA_NAMES_SUMMARY}) trên ${BRAND_NAME}.`,
      },
      {
        q: `Phương tiện di chuyển phổ biến và thuận tiện nhất khi du lịch ${PROVINCE_NAME} là gì?`,
        a: `Xe máy và ô tô thuận tiện kết nối các trục đường liên vùng, kết hợp đi đò sông hoặc xuồng chèo qua kênh rạch địa phương.`,
      },
    ])

export const PRODUCT_CATALOG_FAQS: FaqItem[] = import.meta.client && !import.meta.test
  ? []
  : (PROVINCE_CONFIG.seo?.faqs?.product?.length
  ? PROVINCE_CONFIG.seo.faqs.product.map(item => ({ q: item.q, a: item.a }))
  : [
      {
        q: `${PROVINCE_NAME} có những loại đặc sản nào nổi tiếng nhất để mua làm quà?`,
        a: `Đặc sản và sản phẩm OCOP 3–5 sao của ${PROVINCE_NAME} được tổng hợp kèm xuất xứ địa bàn và cơ sở sản xuất trên ${BRAND_NAME}.`,
      },
      {
        q: `Làm thế nào để chọn mua được trái cây và đặc sản ${PROVINCE_NAME} đúng nguồn gốc?`,
        a: `Du khách nên ưu tiên hợp tác xã đạt chứng nhận OCOP và các điểm bán có địa chỉ, thông tin truy xuất rõ ràng.`,
      },
    ])

export const STAY_CATALOG_FAQS: FaqItem[] = import.meta.client && !import.meta.test
  ? []
  : (PROVINCE_CONFIG.seo?.faqs?.stay?.length
  ? PROVINCE_CONFIG.seo.faqs.stay.map(item => ({ q: item.q, a: item.a }))
  : [
      {
        q: `${PROVINCE_NAME} có những loại hình lưu trú nào phổ biến nhất?`,
        a: `Hệ thống lưu trú tại ${PROVINCE_NAME} gồm homestay nhà vườn, khu nghỉ dưỡng ven sông và khách sạn trung tâm phân bố qua ${AREA_COUNT} khu vực.`,
      },
      {
        q: `Du khách nên lưu ý điều gì khi đặt phòng homestay tại ${PROVINCE_NAME}?`,
        a: `Nên đặt trước vào cuối tuần, dịp lễ hội và kiểm tra khung giờ di chuyển bến phà, tuyến đường kết nối trước khi khởi hành.`,
      },
    ])

export const EVENT_CATALOG_FAQS: FaqItem[] = import.meta.client && !import.meta.test
  ? []
  : (PROVINCE_CONFIG.seo?.faqs?.event?.length
  ? PROVINCE_CONFIG.seo.faqs.event.map(item => ({ q: item.q, a: item.a }))
  : [
      {
        q: `${PROVINCE_NAME} thường tổ chức những sự kiện hoặc hội chợ lớn nào trong năm?`,
        a: `Trang Sự kiện trên ${BRAND_DISPLAY} cập nhật các lễ hội văn hóa truyền thống, hội chợ nông sản OCOP và sự kiện du lịch trong năm tại ${PROVINCE_NAME}.`,
      },
      {
        q: 'Người dân và du khách có thể theo dõi lịch sự kiện sắp diễn ra ở đâu?',
        a: `Trang Sự kiện trên ${BRAND_DISPLAY} hỗ trợ tra cứu lịch diễn ra và tải tệp .ics nhắc hẹn trực tiếp vào điện thoại.`,
      },
    ])

export function buildFaqPageSchema(faqItems: FaqItem[], id?: string): Record<string, any> | null {
  if (import.meta.client && !import.meta.test) return null
  if (!Array.isArray(faqItems) || faqItems.length === 0) return null
  return {
    '@type': 'FAQPage',
    ...(id ? { '@id': id } : {}),
    mainEntity: faqItems.map((f) => ({
      '@type': 'Question',
      name: f.q,
      acceptedAnswer: {
        '@type': 'Answer',
        text: f.a,
      },
    })),
  }
}

export function buildSpeakableSpecification(cssSelectors: string[] = ['.lead', 'h1', '.desc-heading']): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  return {
    '@type': 'SpeakableSpecification',
    cssSelector: cssSelectors,
  }
}

export type GeoMetaTag = {
  name: 'geo.region' | 'geo.placename' | 'geo.position' | 'ICBM'
  content: string
}

export function buildGeoMetaTags(
  coords?: [number, number] | null,
  placename?: string,
): GeoMetaTag[] {
  const lat = coords?.[0] ?? PROVINCE_CONFIG.areas.items[0]?.lat ?? 10.2537
  const lon = coords?.[1] ?? PROVINCE_CONFIG.areas.items[0]?.lon ?? 105.9722
  const cleanedPlace = placename?.trim() || ''
  const lowerPlace = cleanedPlace.toLowerCase()
  const lowerProvince = PROVINCE_NAME.toLowerCase()
  const lowerFullProvince = PROVINCE_FULL_NAME.toLowerCase()
  const resolvedPlace = !cleanedPlace || lowerPlace === lowerProvince || lowerPlace === lowerFullProvince
    ? `${PROVINCE_NAME}, Việt Nam`
    : lowerPlace.includes(lowerProvince)
      ? `${cleanedPlace}, Việt Nam`
      : `${cleanedPlace}, ${PROVINCE_NAME}, Việt Nam`
  return [
    { name: 'geo.region', content: ISO_CODE },
    { name: 'geo.placename', content: resolvedPlace },
    { name: 'geo.position', content: `${lat};${lon}` },
    { name: 'ICBM', content: `${lat}, ${lon}` },
  ]
}

const WEBSITE_SCHEMA_NODE: Readonly<Record<string, any>> = import.meta.client && !import.meta.test
  ? {}
  : Object.freeze({
  '@type': 'WebSite',
  '@id': `${SITE_URL}/#website`,
  url: SITE_URL,
  name: BRAND_NAME,
  alternateName: PROVINCE_CONFIG.identity.alternateName,
  description: `Cổng du lịch và sản phẩm địa phương ${PROVINCE_NAME}.`,
  inLanguage: 'vi-VN',
  publisher: Object.freeze({ '@id': `${SITE_URL}/#organization` }),
  potentialAction: Object.freeze({
    '@type': 'SearchAction',
    target: Object.freeze({
      '@type': 'EntryPoint',
      urlTemplate: `${SITE_URL}/tim-kiem?q={search_term_string}`,
    }),
    'query-input': 'required name=search_term_string',
  }),
})

const ORGANIZATION_SCHEMA_NODE: Readonly<Record<string, any>> = import.meta.client && !import.meta.test
  ? {}
  : Object.freeze({
  '@type': 'Organization',
  '@id': `${SITE_URL}/#organization`,
  name: BRAND_NAME,
  alternateName: BRAND_DISPLAY,
  url: SITE_URL,
  logo: Object.freeze({
    '@type': 'ImageObject',
    url: `${SITE_URL}/icons/icon-512.png`,
    width: 512,
    height: 512,
  }),
  description: `Cổng du lịch và sản phẩm địa phương ${PROVINCE_NAME}.`,
  inLanguage: 'vi-VN',
  email: CONTACT_EMAIL,
  publishingPrinciples: `${SITE_URL}/gioi-thieu#ban-bien-tap`,
  correctionsPolicy: `${SITE_URL}/yeu-cau/sua-thong-tin`,
  contactPoint: Object.freeze({
    '@type': 'ContactPoint',
    telephone: CONTACT_PHONE,
    email: CONTACT_EMAIL,
    contactType: 'customer support',
    areaServed: ISO_CODE,
    availableLanguage: Object.freeze(['vi', 'en']),
  }),
  areaServed: Object.freeze({
    '@type': 'AdministrativeArea',
    name: PROVINCE_FULL_NAME,
    '@id': `${SITE_URL}/#province`,
  }),
  knowsAbout: Object.freeze([...PROVINCE_CONFIG.identity.knowsAbout]),
})

export function buildWebSiteSchema(): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  return WEBSITE_SCHEMA_NODE
}

export function buildOrganizationSchema(): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  return ORGANIZATION_SCHEMA_NODE
}

export function buildDatasetSchema(): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  return {
    '@type': 'Dataset',
    '@id': `${SITE_URL}/#dataset`,
    name: `Cơ sở dữ liệu du lịch, di sản, ẩm thực và sản phẩm OCOP ${PROVINCE_INLINE_NAME}`,
    description: `Tập dữ liệu cấu trúc mở về điểm đến, di tích, làng nghề, ẩm thực, sản phẩm OCOP, lộ trình và ${PROVINCE_CONFIG.identity.wardCount} xã/phường tại ${PROVINCE_INLINE_NAME}.`,
    url: `${SITE_URL}/`,
    inLanguage: 'vi-VN',
    version: '2026.1',
    temporalCoverage: '2025-07/..',
    isAccessibleForFree: true,
    license: `${SITE_URL}/dieu-khoan-su-dung`,
    keywords: [...PROVINCE_CONFIG.identity.knowsAbout],
    creator: { '@id': `${SITE_URL}/#organization` },
    publisher: { '@id': `${SITE_URL}/#organization` },
    spatialCoverage: {
      '@type': 'AdministrativeArea',
      name: PROVINCE_FULL_NAME,
      geo: {
        '@type': 'GeoShape',
        box: SPATIAL_BOX,
      },
    },
    distribution: [
      {
        '@type': 'DataDownload',
        encodingFormat: 'text/plain',
        contentUrl: `${SITE_URL}/llms.txt`,
        name: `${BRAND_NAME} LLMs Knowledge Summary`,
      },
      {
        '@type': 'DataDownload',
        encodingFormat: 'text/plain',
        contentUrl: `${SITE_URL}/llms-full.txt`,
        name: `${BRAND_NAME} LLMs Full Knowledge Base`,
      },
      {
        '@type': 'DataDownload',
        encodingFormat: 'application/json',
        contentUrl: `${SITE_URL}/data/entity-index.json`,
        name: `${BRAND_NAME} Entity Index JSON`,
      },
    ],
  }
}

export function buildUnifiedSchemaGraph(nodes: Array<Record<string, any> | null | undefined>): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  return {
    '@context': 'https://schema.org',
    '@graph': nodes.filter(Boolean),
  }
}

/**
 * Strip BreadcrumbList from an @graph when the page already renders
 * `<Breadcrumb :json-ld="true" />` (which emits `#breadcrumb` on its own script)
 * so SSR HTML never duplicates BreadcrumbList JSON-LD.
 */
export function omitGraphBreadcrumb<T extends Record<string, any>>(graph: T): T {
  if (!graph || !Array.isArray(graph['@graph'])) return graph
  return {
    ...graph,
    '@graph': graph['@graph'].filter((node: any) => node?.['@type'] !== 'BreadcrumbList'),
  }
}

/**
 * Strip FAQPage nodes from a JSON-LD @graph when a route intentionally omits
 * visible FAQ markup (Google Structured Data Policy: no invisible FAQPage).
 */
export function omitGraphFaq<T extends Record<string, any>>(graph: T): T {
  if (!graph || !Array.isArray(graph['@graph'])) return graph
  return {
    ...graph,
    '@graph': graph['@graph'].filter((node: any) => node?.['@type'] !== 'FAQPage'),
  }
}

/**
 * Normalize backend JSON-LD nodes before embedding into a unified @graph so
 * the primary entity uses `${pageUrl}#entity` and never shares `@id` with the
 * WebPage node (`${pageUrl}#webpage`).
 */
export function normalizeDetailGraphNodes(
  nodes: Record<string, unknown>[],
  pageUrl: string,
): Record<string, unknown>[] {
  if (import.meta.client && !import.meta.test) return []
  const entityId = `${pageUrl}#entity`
  const webpageId = `${pageUrl}#webpage`
  const seenIds = new Set<string>()
  const out: Record<string, unknown>[] = []

  for (const node of nodes) {
    if (!node || typeof node !== 'object') continue
    const next: Record<string, unknown> = { ...node }
    const nodeType = next['@type']
    if (nodeType !== 'WebPage' && next['@id'] === pageUrl) {
      next['@id'] = entityId
    }
    const meop = next.mainEntityOfPage
    if (meop && typeof meop === 'object' && !Array.isArray(meop)) {
      next.mainEntityOfPage = { '@id': webpageId }
    }
    const id = typeof next['@id'] === 'string' ? next['@id'] : ''
    if (id) {
      if (seenIds.has(id)) continue
      seenIds.add(id)
    }
    out.push(next)
  }

  return out
}

import { normalizeCoords } from './useCoords'
import { ocopBadgeLabel } from '../utils/ocop'

const FREE_FEE_RE = /miễn phí|free|không mất phí|0\s*đ/i
const PRICE_NON_DIGIT_RE = /[^\d]/g
const PRICE_RANGE_SCHEMA_TYPES = new Set(['LocalBusiness', 'LodgingBusiness', 'FoodEstablishment', 'Restaurant', 'CafeOrCoffeeShop'])

const TYPE_TO_SCHEMA: Record<string, string> = {
  product: 'Product',
  drink: 'Product',
  accommodation: 'LodgingBusiness',
  dish: 'Recipe',
  restaurant: 'Restaurant',
  cafe: 'CafeOrCoffeeShop',
  craft_village: 'LocalBusiness',
  organization: 'LocalBusiness',
  attraction: 'TouristAttraction',
  experience: 'TouristAttraction',
  nature: 'TouristAttraction',
  history: 'LandmarksOrHistoricalBuildings',
  facility: 'CivicStructure',
  person: 'Person',
  event: 'Event',
  place: 'Place',
}

export interface EntityDetailSchemaOptions {
  entity: Entity | null | undefined
  typeLabel?: string
  areaName?: string
  adminUnitBreadcrumb?: { label: string; to?: string } | null
  heroDescriptor?: ImageDescriptor | null
  typeBreadcrumbUrl?: string
}

function extractEntitySourceCitations(entity: Entity): Array<{ title?: string; url: string }> {
  const attrs = entity.attributes as Record<string, any> | undefined
  if (Array.isArray(attrs?.source_citations) && attrs.source_citations.length) {
    return attrs.source_citations
      .filter((c: any) => c && typeof c.url === 'string' && c.url.startsWith('http'))
      .map((c: any) => ({ title: c.title || c.url, url: c.url }))
  }
  const out: Array<{ title?: string; url: string }> = []
  if (entity.quality?.source_url && entity.quality.source_url.startsWith('http')) {
    out.push({ title: entity.quality.source_title || entity.quality.source_url, url: entity.quality.source_url })
  }
  const rawSource = (entity as any).source
  if (!out.length && Array.isArray(rawSource)) {
    for (const s of rawSource) {
      if (s && typeof s.url === 'string' && s.url.startsWith('http')) {
        out.push({ title: s.title || s.name || s.url, url: s.url })
      }
    }
  } else if (!out.length && rawSource && typeof rawSource === 'object' && typeof rawSource.url === 'string' && rawSource.url.startsWith('http')) {
    out.push({ title: rawSource.title || rawSource.name || rawSource.url, url: rawSource.url })
  }
  return out
}

export function buildEntityDetailSchemaGraph(options: EntityDetailSchemaOptions): Record<string, any> | null {
  if (import.meta.client && !import.meta.test) return null
  const e = options.entity
  if (!e) return null

  const ldType = e.attributes?.aeo_schema_type || e.attributes?.schema_type || TYPE_TO_SCHEMA[e.type] || 'TouristAttraction'
  const entityUrl = entityDetailUrl(e.id)
  const areaName = options.areaName || ''
  const typeLabel = options.typeLabel || ''
  const typeBreadcrumbUrl = options.typeBreadcrumbUrl || '/du-lich'
  const isPerson = ldType === 'Person' || e.type === 'person'
  const isRecipe = ldType === 'Recipe'
  const isProduct = ldType === 'Product'
  const isNonPlaceSchema = isPerson || isRecipe || isProduct

  const postalAddress: Record<string, unknown> = {
    '@type': 'PostalAddress',
    addressLocality: e.place_name || '',
    addressRegion: areaName,
    addressCountry: 'VN',
  }
  if (e.attributes?.address) postalAddress.streetAddress = e.attributes.address

  const ld: Record<string, unknown> = {
    '@type': ldType,
    '@id': `${entityUrl}#entity`,
    name: e.name,
    description: e.description || e.summary,
    inLanguage: 'vi-VN',
    url: entityUrl,
  }
  if (!isNonPlaceSchema) {
    ld.address = postalAddress
  } else if (isPerson) {
    if (e.attributes?.role) ld.jobTitle = e.attributes.role
    if (e.attributes?.birth_year) ld.birthDate = String(e.attributes.birth_year)
    if (e.attributes?.death_year) ld.deathDate = String(e.attributes.death_year)
    if (e.place_name) {
      ld.homeLocation = { '@type': 'Place', name: e.place_name, address: postalAddress }
    }
  }

  const modifiedIso = e.source_freshness?.updated_at || e.updatedAt || ''
  const publishedIso = (e as any).created_at || ''
  if (modifiedIso) ld.dateModified = modifiedIso
  if (publishedIso) ld.datePublished = publishedIso

  const imageObject = descriptorToImageObject(options.heroDescriptor)
  if (imageObject) {
    if (e.attributes?.is_verified_photo && e.attributes?.image_author) {
      const author = String(e.attributes.image_author).trim()
      const source = String(e.attributes.image_source || '').trim()
      const credit = source ? `${author} · ${source}` : author
      imageObject.caption = `Ảnh: ${credit}`
      imageObject.description = `${e.name}, ảnh tư liệu: ${credit}`
      imageObject.creator = {
        '@type': 'Person',
        name: author,
      }
      imageObject.creditText = credit
      imageObject.copyrightNotice = `Ảnh tư liệu báo chí: ${credit}`
      imageObject.license = `${SITE_URL}/dieu-khoan-su-dung`
      imageObject.acquireLicensePage = `${SITE_URL}/lien-he`
    }
    ld.image = imageObject
  }
  if (!isNonPlaceSchema && e.attributes?.phone) ld.telephone = e.attributes.phone
  const sameAs = [e.attributes?.website, e.quality?.source_url].filter(Boolean)
  if (sameAs.length) ld.sameAs = sameAs.length === 1 ? sameAs[0] : sameAs
  const citations = extractEntitySourceCitations(e)
  if (citations.length > 1) {
    ld.citation = citations.map(c => ({
      '@type': 'CreativeWork',
      name: c.title || c.url,
      url: c.url,
    }))
  } else if (citations.length === 1) {
    ld.citation = {
      '@type': 'CreativeWork',
      name: citations[0]!.title || citations[0]!.url,
      url: citations[0]!.url,
    }
  }
  if (e.attributes?.cultural_notes) ld.disambiguatingDescription = e.attributes.cultural_notes
  const geoCoords = normalizeCoords(e.coordinates)
  if (geoCoords && !isNonPlaceSchema) {
    ld.geo = { '@type': 'GeoCoordinates', latitude: geoCoords[0], longitude: geoCoords[1] }
    ld.hasMap = `https://www.google.com/maps/search/?api=1&query=${geoCoords[0]},${geoCoords[1]}`
  }
  if (!isNonPlaceSchema && (e.attributes?.opening_hours || e.attributes?.hours)) {
    ld.openingHours = e.attributes?.opening_hours || e.attributes?.hours
  }

  // isAccessibleForFree
  const fee = e.attributes?.fee || e.attributes?.admission || e.attributes?.price_range || ''
  const isFree = FREE_FEE_RE.test(String(fee))
    || (e.attributes?.amenities && Array.isArray(e.attributes.amenities) && e.attributes.amenities.includes('free_entry'))
  if (isFree && !isNonPlaceSchema) ld.isAccessibleForFree = true

  // LocalBusiness/LodgingBusiness/FoodEstablishment/Restaurant enrichment
  if (PRICE_RANGE_SCHEMA_TYPES.has(ldType)) {
    if (e.attributes?.price_range) ld.priceRange = e.attributes.price_range
    if (ldType === 'Restaurant' || ldType === 'CafeOrCoffeeShop' || ldType === 'FoodEstablishment') {
      const cuisine = e.attributes?.specialty || e.attributes?.food_type
      if (cuisine) ld.servesCuisine = cuisine
    }
  }
  if (ldType === 'Recipe') {
    const cuisine = e.attributes?.specialty || e.attributes?.food_type || `Ẩm thực ${PROVINCE_NAME}`
    ld.recipeCuisine = cuisine
    const rawIngredients = e.attributes?.ingredients
    if (Array.isArray(rawIngredients) && rawIngredients.length) {
      ld.recipeIngredient = rawIngredients.map((item: unknown) => String(item).trim()).filter(Boolean)
    } else if (typeof rawIngredients === 'string' && rawIngredients.trim()) {
      ld.recipeIngredient = rawIngredients.split(/[,;]/).map(s => s.trim()).filter(Boolean)
    }
    const rawInstructions = e.attributes?.instructions || e.attributes?.preparation || e.attributes?.how_to_eat
    if (typeof rawInstructions === 'string' && rawInstructions.trim()) {
      ld.recipeInstructions = rawInstructions.trim()
    }
  }
  if (ldType === 'LodgingBusiness') {
    if (e.attributes?.checkin || e.attributes?.check_in) ld.checkinTime = e.attributes?.checkin || e.attributes?.check_in
    if (e.attributes?.checkout || e.attributes?.check_out) ld.checkoutTime = e.attributes?.checkout || e.attributes?.check_out
  }

  if (ldType === 'Event' || ldType === 'Festival') {
    if (e.attributes?.date_start) ld.startDate = e.attributes.date_start
    if (e.attributes?.date_end) ld.endDate = e.attributes.date_end
    if (e.attributes?.organizer) ld.organizer = { '@type': 'Organization', name: e.attributes.organizer }
    if (e.place_name || areaName) {
      const eventLocation: Record<string, unknown> = {
        '@type': 'Place',
        name: e.place_name || areaName,
        address: { '@type': 'PostalAddress', addressRegion: areaName, addressCountry: 'VN' },
      }
      if (geoCoords) {
        eventLocation.geo = { '@type': 'GeoCoordinates', latitude: geoCoords[0], longitude: geoCoords[1] }
      }
      ld.location = eventLocation
    }
    ld.eventStatus = 'https://schema.org/EventScheduled'
    ld.eventAttendanceMode = 'https://schema.org/OfflineEventAttendanceMode'
    if (isFree) {
      ld.offers = { '@type': 'Offer', price: '0', priceCurrency: 'VND', availability: 'https://schema.org/InStock' }
    }
  }

  if (ldType === 'Product') {
    if (e.attributes?.price) {
      ld.offers = {
        '@type': 'Offer',
        price: String(e.attributes.price).replace(PRICE_NON_DIGIT_RE, '') || '0',
        priceCurrency: 'VND',
        availability: 'https://schema.org/InStock',
        url: entityUrl,
      }
    }
    const ocopLabel = ocopBadgeLabel(e)
    if (ocopLabel) {
      ld.brand = { '@type': 'Brand', name: ocopLabel }
      ld.award = ocopLabel
      ld.category = 'Sản phẩm OCOP'
    }
    ld.countryOfOrigin = { '@type': 'Country', name: 'Việt Nam' }
  }

  // Geographic containment (place/business/event entity types only)
  if (e.place_name && !isNonPlaceSchema) {
    ld.containedInPlace = {
      '@type': 'AdministrativeArea',
      name: e.place_name,
      ...(areaName ? { containedInPlace: { '@type': 'AdministrativeArea', name: areaName } } : {}),
    }
  }

  // BreadcrumbList (without redundant inner @context inside @graph)
  const bcItems: Array<Record<string, unknown>> = [
    { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
    { '@type': 'ListItem', position: 2, name: typeLabel, item: `${SITE_URL}${typeBreadcrumbUrl}` },
  ]
  const unitCrumb = options.adminUnitBreadcrumb
  if (unitCrumb) {
    bcItems.push({
      '@type': 'ListItem',
      position: bcItems.length + 1,
      name: unitCrumb.label,
      ...(unitCrumb.to ? { item: `${SITE_URL}${unitCrumb.to}` } : {}),
    })
  }
  bcItems.push({ '@type': 'ListItem', position: bcItems.length + 1, name: e.name, item: entityUrl })

  const breadcrumb = {
    '@type': 'BreadcrumbList',
    '@id': `${entityUrl}#breadcrumb`,
    itemListElement: bcItems,
  }

  // FAQPage from entity attributes
  const faqItems: FaqItem[] = []
  if (e.attributes?.hours)
    faqItems.push({ q: `${e.name} mở cửa lúc mấy giờ?`, a: `Giờ mở cửa: ${e.attributes.hours}` })
  if (e.attributes?.fee || e.attributes?.admission)
    faqItems.push({ q: `Phí vào ${e.name} bao nhiêu?`, a: String(e.attributes.fee || e.attributes.admission) })
  if (e.attributes?.transport)
    faqItems.push({ q: `Đi đến ${e.name} bằng cách nào?`, a: e.attributes.transport })
  if (e.attributes?.parking)
    faqItems.push({ q: `${e.name} có chỗ đậu xe không?`, a: e.attributes.parking })
  if (e.attributes?.best_time)
    faqItems.push({ q: `Thời điểm nào đẹp nhất để đến ${e.name}?`, a: e.attributes.best_time })

  const webpageNode: Record<string, unknown> = {
    '@type': 'WebPage',
    '@id': `${entityUrl}#webpage`,
    url: entityUrl,
    name: `${e.name} | ${typeLabel} | ${BRAND_NAME}`,
    description: e.summary || e.description,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${entityUrl}#breadcrumb` },
    mainEntity: { '@id': `${entityUrl}#entity` },
    speakable: buildSpeakableSpecification(['h1', '.lead', '.desc-heading', '.detail-aeo-summary__highlight', '.detail-aeo-summary__tip']),
    publisher: { '@id': `${SITE_URL}/#organization` },
  }
  if (modifiedIso) webpageNode.dateModified = modifiedIso
  if (publishedIso) webpageNode.datePublished = publishedIso

  const faqNode = faqItems.length >= 2 ? buildFaqPageSchema(faqItems, `${entityUrl}#faq`) : null

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumb,
    ld,
    faqNode,
  ])
}

export interface HomeSchemaOptions {
  upcomingEvents?: Array<{
    id: string | number
    name: string
    attributes?: { date_start?: string; date_end?: string }
    place_name?: string
    area?: string
    place_area?: string
  }>
}

export function buildHomeSchemaGraph(options?: HomeSchemaOptions): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const webpageNode = {
    '@type': 'WebPage',
    '@id': `${SITE_URL}/#webpage`,
    url: `${SITE_URL}/`,
    name: `${BRAND_NAME}: Du lịch và đặc sản ${PROVINCE_NAME}`,
    description: PROVINCE_CONFIG.identity.seoDescription || `Cẩm nang du lịch, ẩm thực, đặc sản OCOP và nơi lưu trú tại 124 xã, phường tỉnh ${PROVINCE_NAME}.`,
    inLanguage: 'vi-VN',
    primaryImageOfPage: {
      '@type': 'ImageObject',
      url: `${SITE_URL}/img/og-default.jpg`,
    },
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: { '@id': `${SITE_URL}/#organization` },
    speakable: buildSpeakableSpecification(['h1', '.hero-lead', '.home-section__head']),
  }

  const websiteNode = {
    ...buildWebSiteSchema(),
    potentialAction: {
      '@type': 'SearchAction',
      target: {
        '@type': 'EntryPoint',
        urlTemplate: `${SITE_URL}/tim-kiem?q={search_term_string}`,
      },
      'query-input': 'required name=search_term_string',
    },
  }

  const catalogHubs = [
    { name: 'Điểm đến và di tích', url: `${SITE_URL}/du-lich` },
    { name: `Món ngon và quán ăn ${PROVINCE_NAME}`, url: `${SITE_URL}/am-thuc` },
    { name: 'Nơi lưu trú', url: `${SITE_URL}/luu-tru` },
    { name: 'Sản phẩm địa phương', url: `${SITE_URL}/san-pham` },
    { name: `Đặc sản OCOP ${PROVINCE_NAME}`, url: `${SITE_URL}/ocop` },
    { name: 'Lễ hội truyền thống', url: `${SITE_URL}/le-hoi` },
    { name: 'Sự kiện sắp tới', url: `${SITE_URL}/su-kien` },
    { name: 'Du lịch theo mùa', url: `${SITE_URL}/theo-mua` },
    { name: 'Tuyến đường gợi ý', url: `${SITE_URL}/tuyen-duong` },
    { name: 'Bản đồ địa điểm', url: `${SITE_URL}/ban-do` },
    { name: 'Danh bạ 124 xã, phường', url: `${SITE_URL}/danh-ba` },
  ]

  const itemList = {
    '@type': 'ItemList',
    '@id': `${SITE_URL}/#catalog-hubs`,
    name: `Danh mục du lịch và đặc sản ${PROVINCE_NAME}`,
    numberOfItems: catalogHubs.length,
    itemListElement: catalogHubs.map((hub, index) => ({
      '@type': 'ListItem',
      position: index + 1,
      name: hub.name,
      url: hub.url,
    })),
  }

  const nodes = [
    websiteNode,
    buildOrganizationSchema(),
    webpageNode,
    buildDatasetSchema(),
    itemList,
  ]

  if (options?.upcomingEvents && options.upcomingEvents.length > 0) {
    const eventItems = options.upcomingEvents.map((ev, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      item: {
        '@type': 'Event',
        name: ev.name,
        startDate: ev.attributes?.date_start,
        endDate: ev.attributes?.date_end || ev.attributes?.date_start,
        url: `${SITE_URL}/dia-diem/${encodeURIComponent(String(ev.id))}`,
        eventStatus: 'https://schema.org/EventScheduled',
        eventAttendanceMode: 'https://schema.org/OfflineEventAttendanceMode',
        location: {
          '@type': 'Place',
          name: ev.place_name || PROVINCE_NAME,
          address: {
            '@type': 'PostalAddress',
            addressRegion: PROVINCE_NAME,
            addressCountry: 'VN',
          },
        },
      },
    }))
    nodes.push({
      '@type': 'ItemList',
      '@id': `${SITE_URL}/#upcoming-events`,
      name: `Sự kiện sắp tới tại ${PROVINCE_NAME}`,
      numberOfItems: eventItems.length,
      itemListElement: eventItems,
    })
  }

  return buildUnifiedSchemaGraph(nodes)
}

export interface PostDetailSchemaOptions {
  post: {
    id: string | number
    display_name?: string
    content?: string
    post_type?: string
    created_at?: string
    updated_at?: string
    user_id?: string | number
    rating?: number
    comments_count?: number
  }
  bestAnswer?: {
    id?: string | number
    content?: string
    created_at?: string
    author?: { id?: string | number; display_name?: string | null }
  } | null
  commentsCount?: number
}

export function buildPostDetailSchemaGraph(options: PostDetailSchemaOptions): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const p = options.post
  const postId = String(p.id)
  const postUrl = canonicalUrl(`/bai-viet/${encodeURIComponent(postId)}`)
  const postTitle = p.display_name || 'Bài viết'
  const postDesc = (p.content || '').substring(0, 160)
  const commentsCount = options.commentsCount ?? p.comments_count ?? 0

  const webpageNode = {
    '@type': p.post_type === 'question' ? 'QAPage' : 'WebPage',
    '@id': `${postUrl}#webpage`,
    url: postUrl,
    name: `${postTitle} | ${BRAND_NAME}`,
    description: postDesc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${postUrl}#breadcrumb` },
    mainEntity: { '@id': `${postUrl}#post` },
    speakable: buildSpeakableSpecification(['.thread-detail', 'h1', '.thread-comments']),
    publisher: { '@id': `${SITE_URL}/#organization` },
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${postUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Cộng đồng', item: `${SITE_URL}/cong-dong` },
      { '@type': 'ListItem', position: 3, name: postTitle, item: postUrl },
    ],
  }

  let postNode: Record<string, any>
  const authorNode = {
    '@type': 'Person',
    name: p.display_name || 'Người dùng',
    ...(p.user_id ? { url: canonicalUrl(`/nguoi-dung/${encodeURIComponent(String(p.user_id))}`) } : {}),
  }

  if (p.post_type === 'question') {
    const questionNode: Record<string, any> = {
      '@type': 'Question',
      '@id': `${postUrl}#post`,
      name: postTitle,
      text: p.content || postTitle,
      dateCreated: p.created_at,
      url: postUrl,
      answerCount: commentsCount,
      author: authorNode,
    }

    if (options.bestAnswer) {
      const ba = options.bestAnswer
      questionNode.acceptedAnswer = {
        '@type': 'Answer',
        text: ba.content,
        dateCreated: ba.created_at,
        url: `${postUrl}#comment-${ba.id}`,
        author: {
          '@type': 'Person',
          name: ba.author?.display_name || 'Người dùng',
          ...(ba.author?.id ? { url: canonicalUrl(`/nguoi-dung/${encodeURIComponent(String(ba.author.id))}`) } : {}),
        },
      }
    }
    postNode = questionNode
  } else if (p.post_type === 'review') {
    postNode = {
      '@type': 'Review',
      '@id': `${postUrl}#post`,
      headline: postTitle,
      reviewBody: p.content || postTitle,
      url: postUrl,
      datePublished: p.created_at,
      dateModified: p.updated_at || p.created_at,
      author: authorNode,
      publisher: { '@id': `${SITE_URL}/#organization` },
      ...(p.rating ? { reviewRating: { '@type': 'Rating', ratingValue: p.rating, bestRating: 5 } } : {}),
      itemReviewed: {
        '@type': 'TouristAttraction',
        name: `Địa điểm du lịch ${PROVINCE_NAME}`,
        containedInPlace: { '@type': 'AdministrativeArea', name: PROVINCE_FULL_NAME },
      },
    }
  } else {
    postNode = {
      '@type': 'DiscussionForumPosting',
      '@id': `${postUrl}#post`,
      headline: postTitle,
      articleBody: p.content || postTitle,
      description: postDesc,
      url: postUrl,
      datePublished: p.created_at,
      dateModified: p.updated_at || p.created_at,
      author: authorNode,
      publisher: { '@id': `${SITE_URL}/#organization` },
      interactionStatistic: {
        '@type': 'InteractionCounter',
        interactionType: 'https://schema.org/CommentAction',
        userInteractionCount: commentsCount,
      },
    }
  }

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    postNode,
  ])
}

export interface ItineraryDetailSchemaOptions {
  itinerary: {
    id?: string | number
    title?: string
    name?: string
    summary?: string
    description?: string
    duration?: string
    stops?: Array<{ id?: string | number; name?: string; entity_id?: string | number }>
  }
  itineraryTitle: string
  itineraryDesc?: string
  itineraryUrl: string
}

export function buildItineraryDetailSchemaGraph(options: ItineraryDetailSchemaOptions): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const it = options.itinerary
  const itTitle = options.itineraryTitle
  const itDesc = options.itineraryDesc || it.summary || it.description || ''
  const itUrl = options.itineraryUrl

  const webpageNode = {
    '@type': 'WebPage',
    '@id': `${itUrl}#webpage`,
    url: itUrl,
    name: `${itTitle} | ${BRAND_NAME}`,
    description: itDesc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${itUrl}#breadcrumb` },
    mainEntity: { '@id': `${itUrl}#trip` },
    speakable: buildSpeakableSpecification(['.lead', 'h1', '.timeline-head', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek', '.step-card strong', '.step-card .summary', '.step-note-callout']),
    publisher: { '@id': `${SITE_URL}/#organization` },
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${itUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Lịch trình', item: `${SITE_URL}/lich-trinh` },
      { '@type': 'ListItem', position: 3, name: itTitle, item: itUrl },
    ],
  }

  const tripNode: Record<string, any> = {
    '@type': 'TouristTrip',
    '@id': `${itUrl}#trip`,
    name: itTitle,
    description: itDesc,
    touristType: 'Sightseeing',
    url: itUrl,
    spatialCoverage: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: { '@type': 'GeoShape', box: PROVINCE_CONFIG.bounds.spatialBox },
    },
  }

  if (Array.isArray(it.stops) && it.stops.length) {
    tripNode.itinerary = {
      '@type': 'ItemList',
      numberOfItems: it.stops.length,
      itemListElement: it.stops.map((s, i: number) => {
        const stopId = String(s.entity_id || s.id || '')
        const item: Record<string, any> = {
          '@type': 'ListItem',
          position: i + 1,
          name: s.name || stopId || `Điểm dừng ${i + 1}`,
        }
        if (stopId) item.item = canonicalUrl(entityPath(stopId))
        return item
      }),
    }
  }

  const faqItems: FaqItem[] = []
  if (it.duration) {
    faqItems.push({
      q: `Lịch trình "${itTitle}" kéo dài bao lâu?`,
      a: `Thời lượng dự kiến cho toàn bộ lịch trình là ${it.duration}.`,
    })
  }
  if (it.stops?.length) {
    faqItems.push({
      q: `Lịch trình "${itTitle}" có bao nhiêu điểm dừng tham quan?`,
      a: `Lịch trình gồm ${it.stops.length} điểm dừng tiêu biểu tại ${PROVINCE_NAME}.`,
    })
  }
  const faqNode = faqItems.length ? buildFaqPageSchema(faqItems, `${itUrl}#faq`) : null

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    tripNode,
    faqNode,
  ])
}

export interface DirectorySchemaOptions {
  totalWards?: number
  selectedArea?: string
  dirTitle?: string
  dirDesc?: string
  dirUrl?: string
  facilities?: Array<{
    id: string
    name: string
    address?: string
    phone?: string
    hours?: string
    kind?: string
  }>
}

export function buildDirectorySchemaGraph(options: DirectorySchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const dirUrl = options.dirUrl || canonicalUrl('/danh-ba')
  const dirTitle = options.dirTitle || `Danh bạ hành chính | ${BRAND_NAME}`
  const dirDesc = options.dirDesc || `Danh bạ ${WARD_COUNT} xã/phường, cơ quan hành chính ${PROVINCE_INLINE_NAME} hợp nhất (${AREA_COUNT} vùng trước ${MERGED_DATE}).`
  const total = options.totalWards || WARD_COUNT

  const webpageNode: Record<string, any> = {
    '@type': 'CollectionPage',
    '@id': `${dirUrl}#webpage`,
    url: dirUrl,
    name: dirTitle,
    description: dirDesc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${dirUrl}#breadcrumb` },
    mainEntity: {
      '@type': 'ItemList',
      numberOfItems: total,
    },
    speakable: buildSpeakableSpecification(['h1', '.catalog-hero p', '.ward-caveat']),
    publisher: { '@id': `${SITE_URL}/#organization` },
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${dirUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Danh bạ', item: dirUrl },
    ],
  }

  const govServiceNode = {
    '@type': 'GovernmentService',
    '@id': `${dirUrl}#service`,
    name: `Dịch vụ tra cứu danh bạ hành chính và hỗ trợ du khách ${PROVINCE_NAME}`,
    serviceType: 'Administrative Directory & Visitor Support',
    provider: { '@id': `${SITE_URL}/#organization` },
    serviceArea: {
      '@type': 'AdministrativeArea',
      name: PROVINCE_FULL_NAME,
      description: `Bao gồm ${WARD_COUNT} xã/phường hợp nhất từ ${AREA_COUNT} vùng trước tháng ${MERGED_DATE}.`,
    },
    availableChannel: {
      '@type': 'ServiceChannel',
      serviceUrl: dirUrl,
      servicePhone: {
        '@type': 'ContactPoint',
        telephone: CONTACT_PHONE,
        contactType: 'customer support, emergency, administrative information',
        areaServed: ISO_CODE,
        availableLanguage: ['vi', 'en'],
      },
    },
  }

  const facilityNodes = (options.facilities || [])
    .filter(f => f.address || f.phone)
    .slice(0, 20)
    .map(f => ({
      '@type': 'GovernmentOffice',
      '@id': `${dirUrl}#office-${f.id}`,
      name: f.name,
      ...(f.address ? {
        address: {
          '@type': 'PostalAddress',
          streetAddress: f.address,
          addressRegion: PROVINCE_NAME,
          addressCountry: 'VN',
        },
      } : {}),
      ...(f.phone ? { telephone: f.phone } : {}),
      ...(f.hours ? { openingHours: f.hours } : {}),
    }))

  const faqItems: FaqItem[] = [
    {
      q: `Danh bạ hành chính ${BRAND_NAME} gồm những đơn vị nào?`,
      a: `Danh bạ tra cứu gồm ${WARD_COUNT} xã, phường thuộc ${PROVINCE_INLINE_NAME} hợp nhất từ ${AREA_COUNT} khu vực (${AREA_NAMES_SUMMARY}) trước tháng ${MERGED_DATE}.`,
    },
    {
      q: 'Làm thế nào để tra cứu số điện thoại UBND và Công an xã/phường?',
      a: 'Bạn có thể chọn khu vực vùng, sau đó chọn tên xã/phường để xem địa chỉ trụ sở, số điện thoại liên hệ trực tiếp và thời gian tiếp công dân.',
    },
    {
      q: 'Dữ liệu danh bạ cơ quan có được kiểm chứng từ nguồn chính thống không?',
      a: 'Các thông tin có huy hiệu xác minh được đối soát trực tiếp từ cổng thông tin điện tử của cơ quan nhà nước (.gov.vn).',
    },
  ]
  const faqNode = buildFaqPageSchema(faqItems, `${dirUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    govServiceNode,
    ...facilityNodes,
    faqNode,
  ])
}

export interface NewsArticleSchemaOptions {
  article: {
    id?: string | number
    title: string
    headline?: string
    description?: string
    summary?: string
    body?: string
    content?: string
    url?: string
    image?: string | ImageDescriptor
    datePublished?: string
    dateModified?: string
    author?: {
      name?: string
      url?: string
      avatar?: string
    } | string
    category?: string
    tags?: string[]
  }
  canonicalUrl?: string
}

export function buildNewsArticleSchemaGraph(options: NewsArticleSchemaOptions): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const a = options.article
  const articleUrl = options.canonicalUrl || a.url || canonicalUrl(`/tin-tuc/${a.id || ''}`)
  const title = a.headline || a.title
  const desc = a.description || a.summary || ''
  const body = a.body || a.content || desc

  const webpageNode = {
    '@type': 'WebPage',
    '@id': `${articleUrl}#webpage`,
    url: articleUrl,
    name: `${title} | Tin tức ${BRAND_DISPLAY}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${articleUrl}#breadcrumb` },
    mainEntity: { '@id': `${articleUrl}#article` },
    speakable: buildSpeakableSpecification(['h1', '.news-summary', '.lead', 'article p']),
    publisher: { '@id': `${SITE_URL}/#organization` },
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${articleUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Tin tức', item: `${SITE_URL}/tin-tuc` },
      { '@type': 'ListItem', position: 3, name: title, item: articleUrl },
    ],
  }

  const authorName = typeof a.author === 'string' ? a.author : (a.author?.name || `Ban biên tập ${BRAND_NAME}`)
  const authorNode = {
    '@type': 'Person',
    name: authorName,
    ...(typeof a.author === 'object' && a.author?.url ? { url: a.author.url } : {}),
  }

  const fallbackPublishedAt = a.datePublished || a.dateModified || '2026-01-01T00:00:00Z'
  const articleMeta: Record<string, any> = {
    '@type': 'NewsArticle',
    '@id': `${articleUrl}#article`,
    isPartOf: { '@id': `${articleUrl}#webpage` },
    headline: title,
    description: desc,
    articleBody: body,
    url: articleUrl,
    mainEntityOfPage: { '@id': `${articleUrl}#webpage` },
    inLanguage: 'vi-VN',
    datePublished: fallbackPublishedAt,
    dateModified: a.dateModified || fallbackPublishedAt,
    author: authorNode,
    publisher: { '@id': `${SITE_URL}/#organization` },
  }

  if (a.image) {
    if (typeof a.image === 'string') {
      articleMeta.image = [a.image.startsWith('http') ? a.image : `${SITE_URL}${a.image}`]
    } else {
      const imgObj = descriptorToImageObject(a.image)
      if (imgObj) articleMeta.image = [imgObj.contentUrl]
    }
  }

  if (a.category) articleMeta.articleSection = a.category
  if (Array.isArray(a.tags) && a.tags.length) articleMeta.keywords = a.tags.join(', ')

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    articleMeta,
  ])
}

export interface AboutPageSchemaOptions {
  title?: string
  description?: string
  updatedDate?: string
  canonicalUrl?: string
}

export function buildAboutPageSchemaGraph(options: AboutPageSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/gioi-thieu')
  const title = options.title || `Giới thiệu về ${BRAND_NAME}`
  const desc = options.description || `Về ${BRAND_NAME}: Sứ mệnh, văn hóa, con người và phương pháp biên tập cổng du lịch ${PROVINCE_NAME}.`

  const webpageNode = {
    '@type': 'AboutPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    mainEntity: { '@id': `${SITE_URL}/#organization` },
    about: { '@id': `${SITE_URL}/#organization` },
    speakable: buildSpeakableSpecification(['.about-intro', 'h1', '.about-mission-quote', '#ban-bien-tap', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek']),
  }

  const nodes: Array<Record<string, unknown>> = [
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    buildDatasetSchema(),
  ]

  return buildUnifiedSchemaGraph(nodes)
}

export interface ContactPageSchemaOptions {
  title?: string
  description?: string
  email?: string
  claimEmail?: string
  hotline?: string
  canonicalUrl?: string
}

export function buildContactPageSchemaGraph(options: ContactPageSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/lien-he')
  const title = options.title || `Liên hệ ${BRAND_NAME}`
  const desc = options.description || `Liên hệ ${DOMAIN_NAME}: yêu cầu sửa thông tin, hợp tác quảng bá, đăng ký quản lý trang.`
  const email = options.email || CONTACT_EMAIL
  const hotline = options.hotline || CONTACT_PHONE

  const webpageNode = {
    '@type': 'ContactPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    mainEntity: { '@id': `${SITE_URL}/#organization` },
    speakable: buildSpeakableSpecification(['.bm-inner h1', '.bm-sub', '.bm-sla', '.contact-quote', '.contact-cards h2', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek']),
  }

  const contactPointNode = {
    '@type': 'ContactPoint',
    '@id': `${pageUrl}#contact-point`,
    telephone: hotline,
    email,
    contactType: 'customer support',
    areaServed: { '@type': 'AdministrativeArea', name: PROVINCE_NAME },
    availableLanguage: ['vi', 'en'],
  }

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    contactPointNode,
  ])
}

export interface CatalogDirectorySchemaOptions {
  total: number
  items?: Array<{ id: string | number; name: string; type?: string; place_name?: string }>
  activeType?: string
  activeArea?: string
  canonicalUrl?: string
}

export function buildCatalogDirectorySchemaGraph(options: CatalogDirectorySchemaOptions): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/dia-diem')
  const total = options.total || 0
  const title = `Danh bạ địa điểm du lịch và văn hóa ${PROVINCE_NAME}`
  const desc = `Toàn bộ điểm đến, đặc sản OCOP, làng nghề, lưu trú và di tích lịch sử ${PROVINCE_INLINE_NAME}. Lọc theo ${AREA_COUNT} vùng và loại hình.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    about: {
      '@type': 'Thing',
      name: `Địa điểm du lịch và đặc sản ${PROVINCE_INLINE_NAME}`,
    },
    speakable: buildSpeakableSpecification(['.catalog-hero-inner h1', '.catalog-hero-inner p', '.almanac-stats', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek']),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Địa điểm', item: pageUrl },
    ],
  }

  const itemListElements = (options.items || []).slice(0, 30).map((item, index) => ({
    '@type': 'ListItem',
    position: index + 1,
    name: item.name,
    url: canonicalUrl(`/dia-diem/${encodeURIComponent(String(item.id))}`),
  }))

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Danh sách địa điểm nổi bật tại ${PROVINCE_NAME}`,
    numberOfItems: total,
    itemListElement: itemListElements,
  }

  const faqItems = [
    {
      q: `Danh bạ địa điểm ${BRAND_DISPLAY} bao gồm những danh mục nào?`,
      a: `Danh bạ tổng hợp đầy đủ các điểm tham quan sinh thái, di tích lịch sử văn hóa, homestay nhà vườn, quán ăn đặc sản và cơ sở OCOP trên địa bàn toàn ${PROVINCE_INLINE_NAME}.`,
    },
    {
      q: 'Làm thế nào để lọc điểm đến theo khu vực hành chính hoặc khoảng cách?',
      a: `Bạn có thể bấm chọn các con dấu khu vực (${AREA_NAMES_SUMMARY}) hoặc lọc theo loại hình để tìm đúng địa điểm mong muốn.`,
    },
    {
      q: 'Thông tin giờ mở cửa và số điện thoại trên danh bạ có được cập nhật thường xuyên không?',
      a: 'Dữ liệu được Ban biên tập đối chiếu thường xuyên và tiếp nhận phản hồi cập nhật liên tục từ các chủ cơ sở kinh doanh và người dùng địa phương.',
    },
  ]
  const faqNode = buildFaqPageSchema(faqItems, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export interface GuideSchemaOptions {
  title?: string
  description?: string
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildGuideSchemaGraph(options: GuideSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/huong-dan')
  const title = options.title || `Hướng dẫn sử dụng ${BRAND_NAME}`
  const desc = options.description || `Cẩm nang đầy đủ mọi tính năng trên ${BRAND_NAME}: tìm kiếm, bản đồ, tạo lịch trình, cộng đồng, điểm thưởng và xử lý sự cố.`

  const webpageNode = {
    '@type': 'WebPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: { '@id': `${SITE_URL}/#organization` },
    mainEntity: { '@id': `${SITE_URL}/#organization` },
    speakable: buildSpeakableSpecification(['.bm-inner h1', '.bm-sub', '.section-intro', '#bat-dau h2', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek']),
  }

  const defaultFaqs = [
    {
      q: `Làm thế nào để tìm kiếm địa điểm và sản phẩm OCOP trên ${BRAND_NAME}?`,
      a: 'Bạn chỉ cần nhập từ khóa vào thanh tìm kiếm ở đầu trang hoặc chọn các danh mục Du lịch, Ẩm thực, OCOP để duyệt nhanh mà không cần tạo tài khoản.',
    },
    {
      q: 'Tính năng tạo lịch trình tham quan hoạt động như thế nào?',
      a: 'Du khách có thể chọn các điểm đến yêu thích từ danh sách đã lưu, kéo thả sắp xếp thứ tự và hệ thống sẽ tự động tính toán lộ trình hiển thị trực quan trên bản đồ.',
    },
    {
      q: `Bản đồ du lịch ${BRAND_NAME} có hỗ trợ tìm điểm quanh tôi không?`,
      a: 'Có, tính năng Tìm quanh tôi trên bản đồ giúp bạn định vị vị trí hiện tại và lọc các điểm tham quan, ẩm thực, lưu trú gần nhất trong bán kính mong muốn.',
    },
    {
      q: `Tham gia cộng đồng du lịch ${PROVINCE_NAME} mang lại những quyền lợi gì?`,
      a: 'Thành viên đăng nhập có thể viết bài chia sẻ kinh nghiệm, đánh giá địa điểm, lưu trữ lịch trình cá nhân và tích lũy điểm danh tiếng để thăng hạng huy hiệu.',
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    faqNode,
  ])
}

export interface LeaderboardSchemaOptions {
  title?: string
  description?: string
  canonicalUrl?: string
  totalCount?: number
  podium?: Array<{
    id?: string | number
    username?: string
    display_name?: string
    rank?: number
    points?: number
    level?: number
    level_label?: string
  }>
  faqs?: Array<{ q: string; a: string }>
}

export function buildLeaderboardSchemaGraph(options: LeaderboardSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/bang-xep-hang')
  const title = options.title || 'Thành viên tích cực: Bảng xếp hạng'
  const desc = options.description || `Bảng xếp hạng thành viên đóng góp tích cực nhất cộng đồng ${BRAND_NAME}: đánh giá, bài viết, ảnh và lượt theo dõi.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: { '@id': `${SITE_URL}/#organization` },
    mainEntity: { '@id': `${pageUrl}#leaderboard` },
    speakable: buildSpeakableSpecification(['.bxh-h1', '.bxh-head p', '.bxh-eyebrow', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek']),
  }

  const podiumList = options.podium || []
  const itemListElements = podiumList.map((m, index) => {
    const position = m.rank ?? (index + 1)
    const name = m.display_name || `Thành viên ${BRAND_NAME}`
    const memberUrl = m.username || m.id ? canonicalUrl(userPath(m.username || m.id)) : pageUrl
    return {
      '@type': 'ListItem',
      position,
      name,
      url: memberUrl,
      item: {
        '@type': 'Person',
        name,
        url: memberUrl,
        ...(m.level_label ? { jobTitle: m.level_label } : {}),
      },
    }
  })

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#leaderboard`,
    name: `Bảng xếp hạng thành viên tích cực | ${BRAND_NAME}`,
    description: `Danh sách các thành viên đóng góp tích cực nhất trong cộng đồng ${BRAND_NAME}.`,
    numberOfItems: options.totalCount ?? podiumList.length,
    itemListElement: itemListElements,
  }

  const defaultFaqs = [
    {
      q: `Bảng xếp hạng thành viên ${BRAND_NAME} được tính điểm như thế nào?`,
      a: 'Điểm danh tiếng được tính tự động từ các hoạt động đóng góp hữu ích: viết đánh giá địa điểm (tối đa 130 điểm), đăng bài viết (tối đa 45 điểm), chia sẻ ảnh (tối đa 40 điểm), lượt thích nhận được và người theo dõi.',
    },
    {
      q: `Bao lâu thì bảng xếp hạng cộng đồng ${BRAND_NAME} được làm mới một lần?`,
      a: 'Bảng xếp hạng được cập nhật liên tục theo thời gian thực khi các hoạt động đánh giá và bài viết được hệ thống kiểm duyệt và ghi nhận thành công.',
    },
    {
      q: 'Làm thế nào để xuất hiện trên bục vinh danh 3 thành viên tích cực?',
      a: 'Thành viên cần duy trì các đóng góp chất lượng và đều đặn ở nhiều danh mục (đánh giá, bài viết, ảnh chụp thực tế) để tích lũy điểm danh tiếng trong tuần, tháng hoặc toàn thời gian.',
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    itemListNode,
    faqNode,
  ])
}

export interface MemberGuideSchemaOptions {
  title?: string
  description?: string
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildMemberGuideSchemaGraph(options: MemberGuideSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/huong-dan-thanh-vien')
  const title = options.title || 'Hướng dẫn thành viên: Hệ thống cấp bậc và điểm danh tiếng'
  const desc = options.description || `Tìm hiểu cách tính điểm danh tiếng, cấp bậc thành viên và huy hiệu trên cộng đồng ${BRAND_NAME}.`

  const webpageNode = {
    '@type': 'WebPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: { '@id': `${SITE_URL}/#organization` },
    mainEntity: { '@id': `${SITE_URL}/#organization` },
    speakable: buildSpeakableSpecification(['.guide-hero h1', '.guide-hero p', '.guide-section h2', '.guide-intro', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek']),
  }

  const defaultFaqs = [
    {
      q: `Hệ thống cấp bậc thành viên trên ${BRAND_NAME} gồm những cấp độ nào?`,
      a: 'Hệ thống gồm 4 cấp bậc chính: Cấp 1 (Người mới: 0–19 điểm), Cấp 2 (Người đóng góp: 20–79 điểm), Cấp 3 (Đóng góp tích cực: 80–199 điểm) và Cấp 4 (Đại sứ: từ 200 điểm trở lên).',
    },
    {
      q: 'Công thức tính điểm danh tiếng có bị giới hạn số lượng đóng góp không?',
      a: 'Có, mỗi loại hoạt động đều có mức trần điểm tối đa nhằm tránh lạm phát và khuyến khích đóng góp đa dạng. Tổng điểm tối đa lý thuyết là 315 điểm.',
    },
    {
      q: `Làm thế nào để nhận huy hiệu thành tích trên ${BRAND_NAME}?`,
      a: 'Huy hiệu được trao tự động ngay khi thành viên hoàn thành điều kiện tương ứng, ví dụ: Đánh giá đầu tiên (1 đánh giá), Nhiếp ảnh cộng đồng (10 bài có ảnh), Tác giả năng nổ (10 địa điểm khác nhau), và Đa năng.',
    },
    {
      q: 'Đóng góp loại nào mang lại điểm danh tiếng cao nhất?',
      a: 'Đánh giá địa điểm thực tế mang lại điểm cao nhất (5 điểm/bài cho 10 bài đầu tiên), tiếp theo là chia sẻ ảnh thực tế (3 điểm/bài cho 10 bài đầu tiên).',
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    faqNode,
  ])
}

export interface LegalDocumentSchemaOptions {
  title?: string
  description?: string
  canonicalUrl?: string
  policyVersion?: string
  updatedDate?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildPrivacyPolicySchemaGraph(options: LegalDocumentSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/chinh-sach-bao-mat')
  const title = options.title || 'Chính sách bảo mật'
  const desc = options.description || `Chính sách bảo mật và quyền riêng tư dữ liệu trên ${BRAND_NAME}.`

  const webpageNode = {
    '@type': 'WebPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: { '@id': `${SITE_URL}/#organization` },
    mainEntity: { '@id': `${SITE_URL}/#organization` },
    speakable: buildSpeakableSpecification(['.bm-inner h1', '.bm-sub', '.legal-metadata', '.about-section-content h2']),
  }

  const defaultFaqs = [
    {
      q: `Dữ liệu cá nhân nào được thu thập khi người dùng sử dụng ${BRAND_NAME}?`,
      a: `${BRAND_NAME} chỉ thu thập các thông tin cần thiết để xác thực tài khoản và tương tác cộng đồng (tên hiển thị, email/số điện thoại, bài viết, đánh giá) và thông tin kỹ thuật cơ bản (cookie phiên làm việc, tùy biến giao diện).`,
    },
    {
      q: 'Người dùng có quyền yêu cầu trích xuất hoặc xóa dữ liệu tài khoản không?',
      a: 'Có, người dùng có đầy đủ quyền yêu cầu cung cấp bản sao dữ liệu cá nhân hoặc yêu cầu khóa và xóa dữ liệu tài khoản theo quy định bảo vệ dữ liệu cá nhân.',
    },
    {
      q: `Cookie trên hệ thống ${BRAND_NAME} được phân loại và kiểm soát như thế nào?`,
      a: 'Cookie bắt buộc dùng cho bảo mật phiên và xác thực biểu mẫu. Cookie tùy chọn lưu các cấu hình giao diện người dùng và có thể xóa bất cứ lúc nào qua trang cài đặt hoặc trình duyệt.',
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    faqNode,
  ])
}

export function buildTermsOfServiceSchemaGraph(options: LegalDocumentSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/dieu-khoan-su-dung')
  const title = options.title || 'Điều khoản sử dụng'
  const desc = options.description || `Điều khoản sử dụng và quy định dịch vụ trên ${BRAND_NAME}.`

  const webpageNode = {
    '@type': 'WebPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: { '@id': `${SITE_URL}/#organization` },
    mainEntity: { '@id': `${SITE_URL}/#organization` },
    speakable: buildSpeakableSpecification(['.bm-inner h1', '.bm-sub', '.legal-metadata', '.about-section-content h2']),
  }

  const defaultFaqs = [
    {
      q: `Quy định đối với việc chia sẻ bài viết, đánh giá và ảnh trên cộng đồng ${BRAND_NAME}?`,
      a: 'Nội dung chia sẻ phải dựa trên ghi nhận thực tế, trung thực, tôn trọng văn hóa địa phương, không sao chép hình ảnh không thuộc quyền sở hữu, không phát tán thư rác hoặc thông tin sai lệch.',
    },
    {
      q: `Bản quyền đối với tư liệu và dữ liệu liên kết địa phương trên ${BRAND_NAME} thuộc về ai?`,
      a: `Cơ sở dữ liệu biên tập, hình ảnh bản quyền và dữ liệu liên kết địa phương thuộc sở hữu của ${BRAND_NAME} và các đối tác ủy quyền. Tác giả giữ quyền đối với các bài viết và đánh giá đóng góp cá nhân.`,
    },
    {
      q: 'Quy trình xử lý khi phát hiện nội dung có dấu hiệu vi phạm điều khoản?',
      a: 'Thành viên có thể sử dụng nút Báo cáo trực tiếp trên bài viết hoặc liên hệ ban quản trị. Hệ thống sẽ tiếp nhận, đối soát và xử lý trong vòng 24–48 giờ.',
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    faqNode,
  ])
}

export interface InterestCategorySchemaOptions {
  interestKey: string
  title?: string
  description?: string
  canonicalUrl?: string
  totalCount?: number
  items?: Array<{
    id: string | number
    name: string
    type?: string
  }>
  faqs?: Array<{ q: string; a: string }>
}

export function buildInterestCategorySchemaGraph(options: InterestCategorySchemaOptions): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl(`/kham-pha/${encodeURIComponent(options.interestKey)}`)
  const title = options.title || `Chuyên mục ${PROVINCE_NAME}`
  const desc = options.description || `Danh mục du lịch, ẩm thực và văn hóa ${PROVINCE_INLINE_NAME}.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: { '@id': `${SITE_URL}/#organization` },
    mainEntity: { '@id': `${pageUrl}#items` },
    speakable: buildSpeakableSpecification(['.catalog-hero-inner h1', '.catalog-lead', '.int-cross-sub', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek']),
  }

  const itemListElements = (options.items || []).slice(0, 30).map((item, index) => ({
    '@type': 'ListItem',
    position: index + 1,
    name: item.name,
    url: canonicalUrl(entityPath(item.id)),
  }))

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Danh sách ${title}`,
    description: desc,
    numberOfItems: options.totalCount ?? (options.items?.length || 0),
    itemListElement: itemListElements,
  }

  const defaultFaqs = [
    {
      q: `Chuyên mục ${title} trên ${BRAND_NAME} gồm những nội dung gì?`,
      a: `Chuyên mục tổng hợp các địa điểm, hoạt động văn hóa, ẩm thực và đặc sản tại ${PROVINCE_INLINE_NAME}.`,
    },
    {
      q: 'Làm thế nào để lọc kết quả theo vùng hoặc loại hình?',
      a: `Du khách có thể sử dụng bộ lọc danh mục và bộ lọc ${AREA_COUNT} vùng địa lý (${AREA_NAMES_SUMMARY}) để thu hẹp kết quả tìm kiếm.`,
    },
    {
      q: 'Thông tin về giờ mở cửa, địa chỉ và số điện thoại liên hệ có chính xác không?',
      a: 'Mọi địa điểm trong danh mục đều được Ban biên tập kiểm tra, xác minh vị trí và cập nhật liên tục từ cộng đồng địa phương.',
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    itemListNode,
    faqNode,
  ])
}

export interface SeasonalitySchemaOptions {
  month?: number
  currentMonth?: number
  quarterTag?: string
  quarterNote?: string
  totalInSeason?: number
  items?: Array<{ id: string | number; name: string; type?: string; summary?: string }>
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildSeasonalitySchemaGraph(options: SeasonalitySchemaOptions): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const m = options.currentMonth || options.month || 1
  const pageUrl = options.canonicalUrl || canonicalUrl('/theo-mua')
  const title = `Tháng ${m}: đi đâu, ăn gì ở ${PROVINCE_NAME}, lịch mùa vụ nông sản và sông nước`
  const desc = `Những đặc sản đang mùa, ngon nhất vào tháng ${m} tại ${PROVINCE_NAME}, gồm trái cây, nông sản miệt vườn và điểm đến theo mùa.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: { '@type': 'GeoShape', box: SPATIAL_BOX },
    },
    speakable: buildSpeakableSpecification([
      '.catalog-hero h1',
      '.season-moment-text strong',
      '.season-moment-text p',
      '.season-tide-cue',
      '.catalog-aeo-plaque__title',
      '.catalog-aeo-plaque__dek',
    ]),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Theo mùa', item: pageUrl },
    ],
  }

  const itemListElements = (options.items || []).slice(0, 30).map((item, index) => ({
    '@type': 'ListItem',
    position: index + 1,
    name: item.name,
    url: canonicalUrl(entityPath(item.id)),
  }))

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Đặc sản và điểm đến tháng ${m} tại ${PROVINCE_NAME}`,
    description: `Danh mục đặc sản và điểm đến ngon nhất vào tháng ${m}.`,
    numberOfItems: options.totalInSeason ?? (options.items?.length || 0),
    itemListElement: itemListElements,
  }

  const defaultFaqs = [
    {
      q: `Mùa trái cây rộ nhất tại ${PROVINCE_NAME} diễn ra vào những tháng nào?`,
      a: `Thời điểm trái cây chín rộ và mùa vụ ngon nhất tại ${PROVINCE_NAME} thường tập trung từ tháng 5 đến tháng 8 tại các nhà vườn sinh thái ven sông.`,
    },
    {
      q: `Đến ${PROVINCE_NAME} vào mùa nước nổi (tháng 9 đến tháng 11) có gì nổi bật?`,
      a: 'Mùa nước nổi đem lại nguồn thủy sản dồi dào cùng sinh hoạt đồng quê vùng sông nước Cửu Long qua các khu vực địa phương.',
    },
    {
      q: `Nhịp con nước và nông vụ ${PROVINCE_NAME} trong tháng ${m} ra sao?`,
      a: options.quarterNote || 'Thông tin mùa vụ nông sản và lộ trình miệt vườn theo chu kỳ con nước đồng bằng.',
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export interface FestivalEventSchemaOptions {
  events?: Array<{
    id: string | number
    name: string
    summary?: string
    place_name?: string
    date_start?: string
    date_end?: string
  }>
  totalCount?: number
  todayLunarLabel?: string
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildFestivalEventSchemaGraph(options: FestivalEventSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/le-hoi')
  const total = options.totalCount ?? (options.events?.length || 0)
  const title = `Lễ hội truyền thống ${PROVINCE_NAME}: Di sản văn hóa và lễ hội địa phương`
  const desc = `Lễ hội đình miếu truyền thống, nghi lễ dân gian và sinh hoạt văn hóa cộng đồng tại ${PROVINCE_INLINE_NAME}.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: { '@type': 'GeoShape', box: SPATIAL_BOX },
    },
    speakable: buildSpeakableSpecification([
      '.catalog-hero h1',
      '.dateline-eyebrow',
      '.now-banner',
      '.sediment-head h2',
      '.catalog-aeo-plaque__title',
      '.catalog-aeo-plaque__dek',
    ]),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Lễ hội', item: pageUrl },
    ],
  }

  const eventListElements = (options.events || []).slice(0, 30).map((e, index) => {
    const eventUrl = canonicalUrl(entityPath(e.id))
    const itemNode: Record<string, any> = {
      '@type': 'Event',
      '@id': `${eventUrl}#event`,
      name: e.name,
      description: e.summary || e.name,
      url: eventUrl,
      eventAttendanceMode: 'https://schema.org/OfflineEventAttendanceMode',
      eventStatus: 'https://schema.org/EventScheduled',
    }
    if (e.date_start) itemNode.startDate = e.date_start
    if (e.date_end) itemNode.endDate = e.date_end
    if (e.place_name) {
      itemNode.location = {
        '@type': 'Place',
        name: e.place_name,
        address: { '@type': 'PostalAddress', addressRegion: PROVINCE_NAME, addressCountry: 'VN' },
      }
    }
    return {
      '@type': 'ListItem',
      position: index + 1,
      item: itemNode,
    }
  })

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#events`,
    name: `Danh sách lễ hội truyền thống tiêu biểu tại ${PROVINCE_NAME}`,
    description: 'Các sự kiện văn hóa, lễ hội dân gian và nghi thức tâm linh.',
    numberOfItems: total,
    itemListElement: eventListElements,
  }

  const defaultFaqs = [
    {
      q: `Văn hóa lễ hội ${PROVINCE_NAME} có những nét đặc trưng gì?`,
      a: `${PROVINCE_NAME} lưu giữ hệ thống lễ hội đình miếu truyền thống, nghi lễ dân gian và sinh hoạt cộng đồng gắn liền với ${AREA_NAMES_SUMMARY}.`,
    },
    {
      q: `Du khách tham gia lễ hội ở ${PROVINCE_NAME} cần lưu ý những quy tắc gì?`,
      a: 'Hầu hết các lễ hội truyền thống mở cửa tự do không thu phí. Du khách nên mặc trang phục lịch sự khi vào không gian di tích và tham dự nghi thức chính vào buổi sáng.',
    },
    {
      q: 'Làm thế nào để theo dõi lịch diễn ra các lễ hội theo cả âm lịch và dương lịch?',
      a: `Trang Lễ hội trên ${BRAND_DISPLAY} tích hợp bảng chuyển đổi âm - dương lịch, chu kỳ trăng và tải lịch nhắc sự kiện dạng tập tin .ics về điện thoại tiện lợi.`,
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export interface OcopLedgerSchemaOptions {
  items?: Array<{
    id: string | number
    name: string
    summary?: string
    stars?: number
    category?: string
  }>
  totalCount?: number
  topStarTier?: number
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildOcopLedgerSchemaGraph(options: OcopLedgerSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/ocop')
  const total = options.totalCount ?? (options.items?.length || 0)
  const title = `Sản phẩm OCOP ${PROVINCE_NAME}: Danh mục đặc sản đạt chuẩn`
  const desc = `Chương trình Mỗi xã một sản phẩm (OCOP) ${PROVINCE_INLINE_NAME} xếp hạng 3 đến 5 sao: nông sản sạch, thủ công mỹ nghệ và ẩm thực địa phương kiểm định chất lượng cao.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: {
      '@type': 'Thing',
      name: 'Chương trình Mỗi xã một sản phẩm (OCOP)',
      description: `Chương trình phát triển kinh tế nông thôn nâng cao giá trị đặc sản địa phương ${PROVINCE_INLINE_NAME}.`,
    },
    speakable: buildSpeakableSpecification([
      '.catalog-hero h1',
      '.ledger-kicker',
      '.ledger-dek',
      '.hero-creds',
      '.catalog-aeo-plaque__title',
      '.catalog-aeo-plaque__dek',
    ]),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Sản phẩm', item: `${SITE_URL}/san-pham` },
      { '@type': 'ListItem', position: 3, name: 'OCOP', item: pageUrl },
    ],
  }

  const itemListElements = (options.items || []).slice(0, 30).map((e, index) => {
    const itemUrl = canonicalUrl(entityPath(e.id))
    const itemNode: Record<string, any> = {
      '@type': 'Product',
      '@id': `${itemUrl}#product`,
      name: e.name,
      description: e.summary || e.name,
      url: itemUrl,
      category: 'OCOP Certified Products',
    }
    if (e.stars) {
      itemNode.award = `Chứng nhận OCOP ${e.stars} sao ${PROVINCE_FULL_NAME}`
    }
    return {
      '@type': 'ListItem',
      position: index + 1,
      item: itemNode,
    }
  })

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Danh sách sản phẩm OCOP ${PROVINCE_NAME}`,
    description: 'Danh mục sản phẩm nông nghiệp và làng nghề đạt chuẩn OCOP từ 3 đến 5 sao.',
    numberOfItems: total,
    itemListElement: itemListElements,
  }

  const defaultFaqs = [
    {
      q: `Sản phẩm OCOP ${PROVINCE_NAME} là gì?`,
      a: `Chương trình Mỗi xã một sản phẩm (OCOP) tại ${PROVINCE_NAME} đánh giá và chứng nhận các đặc sản nông nghiệp, làng nghề thủ công và ẩm thực truyền thống đạt tiêu chuẩn chất lượng từ 3 sao đến 5 sao.`,
    },
    {
      q: `${PROVINCE_NAME} hiện có những sản phẩm OCOP nổi bật nào?`,
      a: `${PROVINCE_NAME} quy tụ nhiều nông sản chế biến, trái cây đặc sản và sản phẩm thủ công truyền thống đạt chứng nhận OCOP 3–5 sao qua ${AREA_COUNT} khu vực (${AREA_NAMES_SUMMARY}).`,
    },
    {
      q: `Làm thế nào để tìm và mua đặc sản OCOP ${PROVINCE_NAME} chính gốc?`,
      a: `Du khách và người tiêu dùng có thể tra cứu thông tin nhà sản xuất, địa chỉ điểm bán, số điện thoại liên hệ và định vị bản đồ trực tiếp trên hệ thống ${BRAND_DISPLAY}.`,
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export interface ProductCatalogSchemaOptions {
  products?: ProductCatalogSchemaOptions['items']
  items?: Array<{
    id: string | number
    name: string
    summary?: string
    ocop_stars?: number
    category?: string
  }>
  totalCount?: number
  inSeasonCount?: number
  currentMonth?: number
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildProductCatalogSchemaGraph(options: ProductCatalogSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const items = options.items || options.products || []
  const pageUrl = options.canonicalUrl || canonicalUrl('/san-pham')
  const total = options.totalCount ?? items.length
  const month = options.currentMonth || new Date().getMonth() + 1
  const title = `Đặc sản và sản phẩm ${PROVINCE_NAME}: Sản phẩm nổi bật tháng ${month}`
  const desc = `Trái cây nhiệt đới chính vụ, nông sản đạt chuẩn, đặc sản OCOP và quà quê địa phương ${PROVINCE_INLINE_NAME}.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: {
      '@type': 'Thing',
      name: `Đặc sản và sản phẩm địa phương ${PROVINCE_NAME}`,
      description: `Trái cây nhiệt đới, nông sản chất lượng cao, sản phẩm OCOP và làng nghề truyền thống ${PROVINCE_NAME}.`,
    },
    speakable: buildSpeakableSpecification([
      '.catalog-hero h1',
      '.market-kicker',
      '.market-dek',
      '.seasonal-banner-title',
      '.catalog-aeo-plaque__title',
      '.catalog-aeo-plaque__dek',
    ]),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Sản phẩm', item: pageUrl },
    ],
  }

  const itemListElements = items.slice(0, 30).map((e, index) => {
    const itemUrl = canonicalUrl(entityPath(e.id))
    const itemNode: Record<string, any> = {
      '@type': 'Product',
      '@id': `${itemUrl}#product`,
      name: e.name,
      description: e.summary || e.name,
      url: itemUrl,
      category: e.category || `Nông sản đặc sản ${PROVINCE_NAME}`,
    }
    if (e.ocop_stars) {
      itemNode.award = `Chứng nhận OCOP ${e.ocop_stars} sao`
    }
    return {
      '@type': 'ListItem',
      position: index + 1,
      item: itemNode,
    }
  })

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Danh mục đặc sản ${PROVINCE_NAME} phiên chợ tháng ${month}`,
    description: 'Sản phẩm nông nghiệp và đặc sản địa phương đang chính vụ.',
    numberOfItems: total,
    itemListElement: itemListElements,
  }

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : PRODUCT_CATALOG_FAQS
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export interface RoutesCatalogSchemaOptions {
  routes?: Array<{
    id: string
    name: string
    description?: string
    duration?: string
    distance?: string
    area?: string
    stops?: Array<{ name: string; type?: string }>
  }>
  totalCount?: number
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildRoutesCatalogSchemaGraph(options: RoutesCatalogSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/tuyen-duong')
  const total = options.totalCount ?? (options.routes?.length || 0)
  const title = `Tuyến đường gợi ý ${PROVINCE_NAME}: Lộ trình du lịch miệt vườn và sông nước`
  const desc = `Các tuyến đường du lịch tự túc bằng xe máy và ô tô kết nối các điểm di sản và sinh thái tại ${PROVINCE_INLINE_NAME}.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: {
      '@type': 'TouristTrip',
      name: `Lộ trình du lịch ${PROVINCE_NAME}`,
      description: `Tuyến đường gợi ý tham quan miệt vườn, làng nghề và sông nước tại ${PROVINCE_NAME}.`,
      spatialCoverage: {
        '@type': 'Place',
        name: PROVINCE_FULL_NAME,
        geo: { '@type': 'GeoShape', box: SPATIAL_BOX },
      },
    },
    speakable: buildSpeakableSpecification([
      '.catalog-hero h1',
      '.hero-lede',
      '.route-header',
      '.route-stops-head',
      '.catalog-aeo-plaque__title',
      '.catalog-aeo-plaque__dek',
    ]),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Tuyến đường gợi ý', item: pageUrl },
    ],
  }

  const itemListElements = (options.routes || []).map((r, index) => {
    const routeUrl = `${pageUrl}#route-${r.id}`
    const itemNode: Record<string, any> = {
      '@type': 'TouristTrip',
      '@id': routeUrl,
      name: r.name,
      description: r.description || `${r.duration || ''} · ${r.distance || ''}`,
      url: pageUrl,
      touristType: ['RoadTrip', 'CulturalTourism', 'Ecotourism'],
    }
    if (r.distance) itemNode.distance = r.distance
    if (r.stops && r.stops.length > 0) {
      itemNode.itinerary = {
        '@type': 'ItemList',
        numberOfItems: r.stops.length,
        itemListElement: r.stops.map((s, si) => ({
          '@type': 'ListItem',
          position: si + 1,
          name: s.name,
        })),
      }
    }
    return {
      '@type': 'ListItem',
      position: index + 1,
      item: itemNode,
    }
  })

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Danh sách các tuyến đường du lịch gợi ý tại ${PROVINCE_NAME}`,
    description: 'Lộ trình tự túc qua các danh lam, làng nghề và cù lao.',
    numberOfItems: total,
    itemListElement: itemListElements,
  }

  const defaultFaqs = [
    {
      q: `Nên chọn phương tiện gì để đi các tuyến đường du lịch tại ${PROVINCE_NAME}?`,
      a: `Xe máy phù hợp nhất cho các cung đường miệt vườn, đường làng và phà sông; ô tô thuận tiện cho các trục quốc lộ liên kết ${AREA_NAMES_SUMMARY}.`,
    },
    {
      q: 'Thời điểm nào trong năm thích hợp nhất để đi các tuyến đường này?',
      a: `Từ tháng 5 đến tháng 8 là mùa trái cây chín rộ; từ tháng 9 đến tháng 11 là mùa nước nổi tại ${PROVINCE_NAME}.`,
    },
    {
      q: 'Các cung đường gợi ý có dễ tìm trạm xăng và điểm dừng chân nghỉ ngơi không?',
      a: 'Dọc các trục đường tỉnh lộ và quốc lộ đều có trạm xăng và điểm dừng chân ven sông; khi vào sâu đường cù lao nên đổ đầy nhiên liệu trước khi qua phà.',
    },
  ]

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : defaultFaqs
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export interface ContemporaryEventSchemaOptions {
  events?: Array<{
    id: string | number
    name: string
    summary?: string
    place_name?: string
    date_start?: string
    date_end?: string
  }>
  totalCount?: number
  todayGregorianLabel?: string
  todayLunarLabel?: string
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildContemporaryEventSchemaGraph(options: ContemporaryEventSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/su-kien')
  const total = options.totalCount ?? (options.events?.length || 0)
  const title = `Sự kiện và hội chợ ${PROVINCE_NAME}: Sinh hoạt văn hóa và xúc tiến thương mại`
  const desc = `Hội chợ, triển lãm nông nghiệp OCOP, ngày hội du lịch và sinh hoạt văn hóa cộng đồng tại ${PROVINCE_NAME}.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: {
      '@type': 'Thing',
      name: `Sự kiện văn hóa và hội chợ thương mại ${PROVINCE_NAME}`,
      description: `Các hoạt động sự kiện xúc tiến thương mại, ngày hội văn hóa và triển lãm nghệ thuật tại ${PROVINCE_NAME}.`,
    },
    speakable: buildSpeakableSpecification([
      '.catalog-hero h1',
      '.dateline-eyebrow',
      '.now-banner',
      '.register-toggle',
      '.catalog-aeo-plaque__title',
      '.catalog-aeo-plaque__dek',
    ]),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Sự kiện', item: pageUrl },
    ],
  }

  const eventListElements = (options.events || []).slice(0, 30).map((e, index) => {
    const eventUrl = canonicalUrl(entityPath(e.id))
    const itemNode: Record<string, any> = {
      '@type': 'Event',
      '@id': `${eventUrl}#event`,
      name: e.name,
      description: e.summary || e.name,
      url: eventUrl,
      eventAttendanceMode: 'https://schema.org/OfflineEventAttendanceMode',
      eventStatus: 'https://schema.org/EventScheduled',
    }
    if (e.date_start) itemNode.startDate = e.date_start
    if (e.date_end) itemNode.endDate = e.date_end
    if (e.place_name) {
      itemNode.location = {
        '@type': 'Place',
        name: e.place_name,
        address: { '@type': 'PostalAddress', addressRegion: PROVINCE_NAME, addressCountry: 'VN' },
      }
    }
    return {
      '@type': 'ListItem',
      position: index + 1,
      item: itemNode,
    }
  })

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#events`,
    name: `Danh sách sự kiện và hội chợ tiêu biểu tại ${PROVINCE_NAME}`,
    description: 'Các sự kiện văn hóa, ngày hội du lịch và triển lãm thương mại.',
    numberOfItems: total,
    itemListElement: eventListElements,
  }

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : EVENT_CATALOG_FAQS
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export interface TourismCatalogSchemaOptions {
  items?: Array<{
    id: string | number
    name: string
    summary?: string
    type?: string
  }>
  totalCount?: number
  currentMonth?: number
  canonicalUrl?: string
  faqs?: Array<{ q: string; a: string }>
}

export function buildTourismCatalogSchemaGraph(options: TourismCatalogSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/du-lich')
  const total = options.totalCount ?? (options.items?.length || 0)
  const title = `Du lịch ${PROVINCE_NAME}: Danh mục điểm đến ${AREA_COUNT} vùng sông nước`
  const desc = `Điểm tham quan sinh thái, di sản văn hóa, làng nghề và ẩm thực miệt vườn ${PROVINCE_NAME}.`

  const webpageNode = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    about: {
      '@type': 'TouristDestination',
      name: `Điểm đến du lịch ${PROVINCE_NAME}`,
      description: `Du lịch sinh thái, di sản làng nghề và miệt vườn ${PROVINCE_INLINE_NAME}.`,
      geo: { '@type': 'GeoShape', box: SPATIAL_BOX },
    },
    speakable: buildSpeakableSpecification([
      '.atlas-hero-title',
      '.atlas-hero-eyebrow',
      '.atlas-hero-sub',
      '.catalog-filter-ledger__header',
      '.catalog-aeo-plaque__title',
      '.catalog-aeo-plaque__dek',
    ]),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Du lịch', item: pageUrl },
    ],
  }

  const itemListElements = (options.items || []).slice(0, 30).map((e, index) => {
    const itemUrl = canonicalUrl(entityPath(e.id))
    return {
      '@type': 'ListItem',
      position: index + 1,
      item: {
        '@type': 'TouristAttraction',
        '@id': `${itemUrl}#attraction`,
        name: e.name,
        description: e.summary || e.name,
        url: itemUrl,
      },
    }
  })

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Danh mục điểm đến du lịch ${PROVINCE_NAME}`,
    description: `Điểm tham quan, lưu trú, làng nghề và ẩm thực ${PROVINCE_NAME}.`,
    numberOfItems: total,
    itemListElement: itemListElements,
  }

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : TOURISM_CATALOG_FAQS
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export interface StayCatalogItem {
  id: string
  name: string
  summary?: string
  place_name?: string
  type?: string
}

export interface StayCatalogSchemaOptions {
  items: StayCatalogItem[]
  totalCount?: number
  typeCounts?: Record<string, number>
  canonicalUrl?: string
  faqs?: FaqItem[]
}

/**
 * Đồ thị tri thức hợp nhất danh mục Lưu trú và nghỉ dưỡng (Mốc 145):
 * CollectionPage + LodgingBusiness/BedAndBreakfast ItemList + BreadcrumbList + GeoShape + FAQPage
 */
export function buildStayCatalogSchemaGraph(options: StayCatalogSchemaOptions): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/luu-tru')
  const total = options.totalCount ?? options.items.length

  const webpageNode: Record<string, any> = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `Lưu trú ${PROVINCE_INLINE_NAME}`,
    description: `Hệ thống homestay miệt vườn, khách sạn trung tâm và khu nghỉ dưỡng sinh thái tại ${PROVINCE_INLINE_NAME}.`,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    numberOfItems: total,
    about: [
      {
        '@type': 'Thing',
        name: `Dịch vụ lưu trú và homestay ${PROVINCE_NAME}`,
        description: `Hệ thống homestay nhà vườn, khách sạn tiện nghi và khu nghỉ dưỡng ven sông tại ${PROVINCE_NAME}.`,
      },
      {
        '@type': 'TouristDestination',
        name: PROVINCE_NAME,
        description: 'Điểm đến du lịch sinh thái sông nước miệt vườn đồng bằng sông Cửu Long.',
      },
    ],
    spatialCoverage: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: {
        '@type': 'GeoShape',
        box: SPATIAL_BOX,
      },
    },
    speakable: buildSpeakableSpecification([
      '.catalog-hero h1',
      '.catalog-lead',
      '.catalog-type-breakdown',
      '.catalog-aeo-plaque__title',
      '.catalog-aeo-plaque__dek',
    ]),
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${pageUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Lưu trú', item: pageUrl },
    ],
  }

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Danh sách cơ sở lưu trú ${PROVINCE_NAME}`,
    description: `Homestay miệt vườn, khách sạn trung tâm và khu nghỉ dưỡng sinh thái ${PROVINCE_NAME}.`,
    numberOfItems: total,
    itemListElement: options.items.slice(0, 30).map((item, index) => {
      const isHomestay = (item.type || '').toLowerCase().includes('homestay') || item.name.toLowerCase().includes('homestay')
      return {
        '@type': 'ListItem',
        position: index + 1,
        item: {
          '@type': isHomestay ? 'BedAndBreakfast' : 'LodgingBusiness',
          name: item.name,
          description: item.summary || undefined,
          url: `${SITE_URL}${entityPath(item.id)}`,
          ...(item.place_name ? {
            address: {
              '@type': 'PostalAddress',
              addressLocality: item.place_name,
              addressRegion: PROVINCE_NAME,
              addressCountry: 'VN',
            },
          } : {}),
        },
      }
    }),
  }

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : STAY_CATALOG_FAQS
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    itemListNode,
    faqNode,
  ])
}

export const CUISINE_CATALOG_FAQS: FaqItem[] = [
  {
    q: `Ẩm thực ${PROVINCE_NAME} có những món ăn tiêu biểu nào?`,
    a: `Các món ăn tiêu biểu tại ${PROVINCE_NAME} gồm bún nước lèo, cá tai tượng chiên xù, cá lóc nướng trui, bánh canh bột xắt nước cốt dừa và các món cá linh mùa nước nổi.`,
  },
  {
    q: `Nên mua đặc sản nào tại ${PROVINCE_NAME} về làm quà?`,
    a: `Các đặc sản dễ bảo quản và đạt chuẩn OCOP gồm kẹo dừa, bánh tét, bánh tráng cù lao Mây, tàu hũ ky, bưởi Năm Roi, dừa sáp và các loại mứt trái cây.`,
  },
  {
    q: `Có thể tìm quán ăn ngon và cơ sở đặc sản gần vị trí hiện tại bằng cách nào?`,
    a: `Bạn có thể tra cứu trực tiếp trên danh mục Ẩm thực hoặc mở Bản đồ trên ${BRAND_NAME} để định vị quán ăn, chợ địa phương và điểm bán đặc sản gần nhất.`,
  },
]

export interface CuisineCatalogSchemaOptions {
  items?: Array<{
    id: string | number
    name: string
    summary?: string
    type?: string
  }>
  totalCount?: number
  canonicalUrl?: string
  faqs?: FaqItem[]
}

export function buildCuisineCatalogSchemaGraph(options: CuisineCatalogSchemaOptions = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = options.canonicalUrl || canonicalUrl('/am-thuc')
  const items = options.items || []
  const total = options.totalCount ?? items.length
  const title = `Ẩm thực ${PROVINCE_NAME}: Đặc sản và món ngon địa phương`
  const desc = PROVINCE_CONFIG.home.culinaryTrail.subtitle || `Món ngon và đặc sản địa phương ${PROVINCE_INLINE_NAME}.`

  const webpageNode: Record<string, any> = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `${title} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    mainEntity: { '@id': `${pageUrl}#items` },
    about: {
      '@type': 'Thing',
      name: `Ẩm thực và đặc sản ${PROVINCE_INLINE_NAME}`,
      description: desc,
    },
    spatialCoverage: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: { '@type': 'GeoShape', box: SPATIAL_BOX },
    },
    speakable: buildSpeakableSpecification([
      '.wake-hero-title',
      '.wake-hero-sub',
      '.cuisine-tile-title',
      '.editorial-body p',
    ]),
    publisher: { '@id': `${SITE_URL}/#organization` },
  }

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Danh mục món ngon và đặc sản ${PROVINCE_NAME}`,
    description: desc,
    numberOfItems: total,
    itemListElement: items.slice(0, 30).map((item, index) => {
      const itemUrl = canonicalUrl(entityPath(item.id))
      const itemType = (item.type && TYPE_TO_SCHEMA[item.type]) || 'Recipe'
      return {
        '@type': 'ListItem',
        position: index + 1,
        item: {
          '@type': itemType,
          '@id': `${itemUrl}#entity`,
          name: item.name,
          description: item.summary || item.name,
          url: itemUrl,
          ...(itemType === 'Recipe' ? { recipeCuisine: `Ẩm thực ${PROVINCE_NAME}` } : {}),
          ...(itemType === 'Restaurant' || itemType === 'CafeOrCoffeeShop' ? { servesCuisine: `Ẩm thực ${PROVINCE_NAME}` } : {}),
        },
      }
    }),
  }

  const faqs = options.faqs && options.faqs.length > 0 ? options.faqs : CUISINE_CATALOG_FAQS
  const faqNode = buildFaqPageSchema(faqs, `${pageUrl}#faq`)

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    itemListNode,
    faqNode,
  ])
}

/**
 * Interactive Map Hub Knowledge Graph (/ban-do)
 */
export function buildMapPageSchemaGraph(options: {
  totalPins?: number
  description?: string
  spatialBox?: string
} = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = canonicalUrl('/ban-do')
  const desc = options.description || `Bản đồ và danh sách địa chỉ điểm du lịch, đặc sản, lưu trú, làng nghề tại ${PROVINCE_INLINE_NAME} hợp nhất (${PROVINCE_CONFIG.areas.items.length} vùng trước ${PROVINCE_CONFIG.identity.mergedDate}).`

  const webpageNode: Record<string, any> = {
    '@type': 'WebPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: `Bản đồ du lịch ${PROVINCE_NAME} | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    publisher: { '@id': `${SITE_URL}/#organization` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    mainEntity: { '@id': `${pageUrl}#app` },
    spatialCoverage: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: { '@type': 'GeoShape', box: options.spatialBox || SPATIAL_BOX },
    },
    speakable: buildSpeakableSpecification(['.catalog-hero h1', '.catalog-hero p', '.dateline-eyebrow']),
  }

  const appNode: Record<string, any> = {
    '@type': 'WebApplication',
    '@id': `${pageUrl}#app`,
    name: `Bản đồ tương tác ${PROVINCE_CONFIG.identity.wardCount} xã, phường ${PROVINCE_NAME}`,
    description: desc,
    url: pageUrl,
    inLanguage: 'vi-VN',
    applicationCategory: 'TravelApplication',
    operatingSystem: 'All',
    offers: { '@type': 'Offer', price: '0', priceCurrency: 'VND' },
    publisher: { '@id': `${SITE_URL}/#organization` },
    ...(options.totalPins ? { featureList: `Tra cứu ${options.totalPins} địa điểm có tọa độ GPS và địa chỉ đối chiếu` } : {}),
  }

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    appNode,
  ])
}

/**
 * Community Almanac Feed Knowledge Graph (/cong-dong)
 */
export function buildCommunityPageSchemaGraph(options: {
  title?: string
  description?: string
  speakableSelectors?: string[]
} = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = canonicalUrl('/cong-dong')
  const title = options.title || `Cộng đồng ${BRAND_NAME}`
  const desc = options.description || `Bảng tin cộng đồng chia sẻ trải nghiệm du lịch, đánh giá và báo cáo dữ liệu cho ${PROVINCE_INLINE_NAME} hợp nhất (${PROVINCE_CONFIG.areas.items.length} vùng trước ${PROVINCE_CONFIG.identity.mergedDate}).`

  const collectionNode: Record<string, any> = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: title,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    publisher: { '@id': `${SITE_URL}/#organization` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    spatialCoverage: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: { '@type': 'GeoShape', box: SPATIAL_BOX },
    },
    speakable: buildSpeakableSpecification(options.speakableSelectors || ['h1', '.threads-layout h2']),
  }

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    collectionNode,
  ])
}

/**
 * Search Hub Knowledge Graph (/tim-kiem)
 */
export function buildSearchPageSchemaGraph(options: {
  query?: string
  title?: string
  description?: string
  searchActionTarget?: { '@type': 'EntryPoint'; urlTemplate: string }
} = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = canonicalUrl('/tim-kiem')
  const q = (options.query || '').trim()
  const title = options.title || (q ? `"${q}" | Tìm kiếm | ${BRAND_NAME}` : `Tìm kiếm | ${BRAND_NAME}`)
  const desc = options.description || `Tra cứu điểm tham quan, di tích, ẩm thực, lưu trú, đặc sản OCOP và ${PROVINCE_CONFIG.identity.wardCount} xã, phường tỉnh ${PROVINCE_NAME}.`

  const websiteNode = options.searchActionTarget
    ? {
        ...buildWebSiteSchema(),
        potentialAction: {
          '@type': 'SearchAction',
          target: options.searchActionTarget,
          'query-input': 'required name=search_term_string',
        },
      }
    : buildWebSiteSchema()

  const searchPageNode: Record<string, any> = {
    '@type': 'SearchResultsPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: title,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    publisher: { '@id': `${SITE_URL}/#organization` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    spatialCoverage: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: { '@type': 'GeoShape', box: SPATIAL_BOX },
    },
    speakable: buildSpeakableSpecification(['.search-hero h1', '.search-lead']),
  }

  return buildUnifiedSchemaGraph([
    websiteNode,
    buildOrganizationSchema(),
    searchPageNode,
  ])
}

/**
 * Lunar Calendar Utility Knowledge Graph (/lich-van-nien)
 */
export function buildLunarCalendarSchemaGraph(options: {
  title: string
  description: string
  yearMin: number
  yearMax: number
}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = canonicalUrl('/lich-van-nien')
  const webpageNode: Record<string, any> = {
    '@type': 'WebPage',
    '@id': `${pageUrl}#webpage`,
    url: pageUrl,
    name: options.title,
    description: options.description,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    publisher: { '@id': `${SITE_URL}/#organization` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    mainEntity: { '@id': `${pageUrl}#app` },
    speakable: buildSpeakableSpecification(['.lvn-head h1', '.lvn-lede', '.lvn-today', '.lvn-scope h2']),
  }

  const appNode: Record<string, any> = {
    '@type': 'WebApplication',
    '@id': `${pageUrl}#app`,
    name: options.title,
    description: options.description,
    applicationCategory: 'UtilitiesApplication',
    operatingSystem: 'All',
    inLanguage: 'vi-VN',
    url: pageUrl,
    isPartOf: { '@id': `${SITE_URL}/#website` },
    publisher: { '@id': `${SITE_URL}/#organization` },
    offers: { '@type': 'Offer', price: '0', priceCurrency: 'VND' },
  }

  const faqItems: FaqItem[] = [
    {
      q: `Lịch vạn niên trên ${BRAND_DISPLAY} được tính toán theo quy chuẩn nào?`,
      a: 'Trang áp dụng thuật toán thiên văn Jean Meeus kết hợp công thức chuyển đổi âm lịch Việt Nam chính xác của Hồ Ngọc Đức, quy đổi theo múi giờ UTC+7 tiêu chuẩn quốc gia.',
    },
    {
      q: 'Hệ thống hỗ trợ tra cứu âm lịch và tiết khí trong khoảng thời gian nào?',
      a: `Bảng lịch hỗ trợ tra cứu đầy đủ can chi ngày tháng năm, tiết khí và tháng nhuận từ năm ${options.yearMin} đến năm ${options.yearMax}.`,
    },
    {
      q: 'Trang có hiển thị xem ngày tốt xấu, giờ hoàng đạo hay bói toán không?',
      a: `Không. ${BRAND_DISPLAY} chỉ hiển thị dữ liệu lịch pháp và thiên văn học kiểm chứng được, không cung cấp các yếu tố bói toán hay ngày hoàng đạo dân gian.`,
    },
  ]

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    appNode,
    buildFaqPageSchema(faqItems, `${pageUrl}#faq`),
  ])
}

/**
 * Regional Area Hub Knowledge Graph (/khu-vuc/[area])
 */
export function buildAreaHubSchemaGraph(options: {
  areaKey: string
  areaName: string
  blurb: string
  entities?: Array<{ id: string; name: string }>
  image?: Record<string, any> | null
  faqs?: FaqItem[]
  coords?: [number, number] | null
}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = canonicalUrl(`/khu-vuc/${options.areaKey}`)
  const adminNode: Record<string, any> = {
    '@type': 'AdministrativeArea',
    '@id': `${pageUrl}#adminarea`,
    name: options.areaName,
    description: options.blurb,
    url: pageUrl,
    containedInPlace: {
      '@type': 'AdministrativeArea',
      name: PROVINCE_FULL_NAME,
      '@id': `${SITE_URL}/#province`,
    },
    ...(options.coords
      ? {
          geo: {
            '@type': 'GeoCoordinates',
            latitude: options.coords[0],
            longitude: options.coords[1],
          },
        }
      : {}),
    ...(options.image ? { image: options.image } : {}),
  }

  const pageNode: Record<string, any> = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#webpage`,
    name: `Khu vực ${options.areaName} | ${BRAND_NAME}`,
    description: options.blurb,
    url: pageUrl,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    publisher: { '@id': `${SITE_URL}/#organization` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    mainEntity: { '@id': `${pageUrl}#adminarea` },
    speakable: buildSpeakableSpecification(['.catalog-hero-inner h1', '.catalog-hero-inner p', '.page-article h2', '.page-article p']),
  }

  const items = options.entities || []
  const itemListNode = items.length
    ? {
        '@type': 'ItemList',
        '@id': `${pageUrl}#items`,
        name: `Khu vực ${options.areaName}`,
        description: options.blurb,
        numberOfItems: items.length,
        itemListElement: items.slice(0, 30).map((e, i) => ({
          '@type': 'ListItem',
          position: i + 1,
          name: e.name,
          url: `${SITE_URL}${entityPath(e.id)}`,
        })),
      }
    : null

  const faqNode = options.faqs?.length ? buildFaqPageSchema(options.faqs, `${pageUrl}#faq`) : null

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    adminNode,
    pageNode,
    itemListNode,
    faqNode,
  ])
}

/**
 * Itinerary Catalog Hub Knowledge Graph (/lich-trinh)
 */
export function buildItineraryCatalogSchemaGraph(options: {
  items?: Array<{ id?: string; title?: string; name?: string }>
} = {}): Record<string, any> {
  if (import.meta.client && !import.meta.test) return {}
  const pageUrl = canonicalUrl('/lich-trinh')
  const items = options.items || []
  const desc = `Tuyến tham quan ${PROVINCE_INLINE_NAME} hợp nhất (${PROVINCE_CONFIG.areas.items.length} vùng trước ${PROVINCE_CONFIG.identity.mergedDate}) được thiết kế sẵn.`

  const collectionNode: Record<string, any> = {
    '@type': 'CollectionPage',
    '@id': `${pageUrl}#collection`,
    url: pageUrl,
    name: `Lịch trình gợi ý | ${BRAND_NAME}`,
    description: desc,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    publisher: { '@id': `${SITE_URL}/#organization` },
    breadcrumb: { '@id': `${pageUrl}#breadcrumb` },
    mainEntity: { '@id': `${pageUrl}#items` },
    spatialCoverage: {
      '@type': 'Place',
      name: PROVINCE_FULL_NAME,
      geo: { '@type': 'GeoShape', box: SPATIAL_BOX },
    },
    speakable: buildSpeakableSpecification(['.day-arc-title', '.cat-itinerary p', '.page-article h2', '.page-article p']),
  }

  const itemListNode = {
    '@type': 'ItemList',
    '@id': `${pageUrl}#items`,
    name: `Lịch trình du lịch ${PROVINCE_NAME}`,
    description: desc,
    numberOfItems: items.length,
    itemListElement: items.slice(0, 24).map((item, index) => ({
      '@type': 'ListItem',
      position: index + 1,
      name: item.title || item.name || `Lịch trình ${index + 1}`,
      url: item.id ? canonicalUrl(`/lich-trinh/${encodeURIComponent(String(item.id))}`) : undefined,
    })),
  }

  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    collectionNode,
    itemListNode,
  ])
}
