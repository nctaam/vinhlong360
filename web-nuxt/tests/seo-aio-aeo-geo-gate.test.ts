// @vitest-environment node
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import {
  buildFaqPageSchema,
  buildSpeakableSpecification,
  buildWebSiteSchema,
  buildOrganizationSchema,
  buildUnifiedSchemaGraph,
  omitGraphBreadcrumb,
  buildDirectorySchemaGraph,
  buildNewsArticleSchemaGraph,
  buildHomeSchemaGraph,
  buildCatalogDirectorySchemaGraph,
  buildAboutPageSchemaGraph,
  buildContactPageSchemaGraph,
  buildGuideSchemaGraph,
  buildLeaderboardSchemaGraph,
  buildMemberGuideSchemaGraph,
  buildPrivacyPolicySchemaGraph,
  buildTermsOfServiceSchemaGraph,
  buildInterestCategorySchemaGraph,
  buildOcopLedgerSchemaGraph,
  buildFestivalEventSchemaGraph,
  buildRoutesCatalogSchemaGraph,
  buildTourismCatalogSchemaGraph,
  buildStayCatalogSchemaGraph,
  buildProductCatalogSchemaGraph,
  buildCuisineCatalogSchemaGraph,
  buildEntityDetailSchemaGraph,
  buildDatasetSchema,
  buildGeoMetaTags,
  CUISINE_CATALOG_FAQS,
  buildSeasonalitySchemaGraph,
  buildContemporaryEventSchemaGraph,
  buildMapPageSchemaGraph,
  buildCommunityPageSchemaGraph,
  buildSearchPageSchemaGraph,
  buildLunarCalendarSchemaGraph,
  buildAreaHubSchemaGraph,
  buildItineraryCatalogSchemaGraph,
  safeJsonLd,
  SITE_URL,
} from '../composables/useSeoHelpers'
import { PROVINCE_CONFIG, PROVINCE_EMERGENCY_HOTLINES } from '../utils/provinceConfig'

const root = resolve(process.cwd())
const doc = (rel: string) => readFileSync(resolve(root, rel), 'utf8')

describe('SEO / AIO / AEO / GEO Architecture Quality Gate', () => {
  describe('Schema Helpers (composables/useSeoHelpers.ts)', () => {
    it('buildFaqPageSchema creates compliant FAQPage nodes with Question and Answer', () => {
      expect(buildFaqPageSchema([])).toBeNull()

      const faqs = [
        { q: `${PROVINCE_CONFIG.identity.provinceName} có gì chơi?`, a: `Du lịch văn hóa, làng nghề và điểm đến tại ${PROVINCE_CONFIG.identity.provinceName}.` },
        { q: 'Đi mùa nào đẹp?', a: 'Mùa trái cây chín và mùa nước nổi theo chu kỳ địa phương.' },
      ]
      const schema = buildFaqPageSchema(faqs, `${SITE_URL}/test#faq`)
      expect(schema).toEqual({
        '@type': 'FAQPage',
        '@id': `${SITE_URL}/test#faq`,
        mainEntity: [
          {
            '@type': 'Question',
            name: faqs[0]!.q,
            acceptedAnswer: { '@type': 'Answer', text: faqs[0]!.a },
          },
          {
            '@type': 'Question',
            name: faqs[1]!.q,
            acceptedAnswer: { '@type': 'Answer', text: faqs[1]!.a },
          },
        ],
      })
    })

    it('buildSpeakableSpecification generates valid Schema.org SpeakableSpecification', () => {
      const defaultSpeakable = buildSpeakableSpecification()
      expect(defaultSpeakable).toEqual({
        '@type': 'SpeakableSpecification',
        cssSelector: ['.lead', 'h1', '.desc-heading'],
      })

      const customSpeakable = buildSpeakableSpecification(['.hero', 'h2'])
      expect(customSpeakable).toEqual({
        '@type': 'SpeakableSpecification',
        cssSelector: ['.hero', 'h2'],
      })
    })

    it('buildWebSiteSchema connects to #organization publisher', () => {
      const site = buildWebSiteSchema()
      expect(site['@type']).toBe('WebSite')
      expect(site['@id']).toBe(`${SITE_URL}/#website`)
      expect(site.publisher).toEqual({ '@id': `${SITE_URL}/#organization` })
      expect(site.inLanguage).toBe('vi-VN')
    })

    it('buildOrganizationSchema defines geographic knowledge authority', () => {
      const org = buildOrganizationSchema()
      expect(org['@type']).toBe('Organization')
      expect(org['@id']).toBe(`${SITE_URL}/#organization`)
      expect(org.areaServed).toEqual({
        '@type': 'AdministrativeArea',
        name: PROVINCE_CONFIG.identity.provinceFullName,
        '@id': `${SITE_URL}/#province`,
      })
      for (const topic of PROVINCE_CONFIG.identity.knowsAbout.slice(0, 2)) {
        expect(org.knowsAbout).toContain(topic)
      }
    })

    it('buildUnifiedSchemaGraph strips nullish entries and wraps in @graph', () => {
      const graph = buildUnifiedSchemaGraph([
        buildWebSiteSchema(),
        null,
        undefined,
        buildOrganizationSchema(),
      ])
      expect(graph['@context']).toBe('https://schema.org')
      expect(Array.isArray(graph['@graph'])).toBe(true)
      expect(graph['@graph']).toHaveLength(2)
      expect(graph['@graph'][0]['@type']).toBe('WebSite')
      expect(graph['@graph'][1]['@type']).toBe('Organization')
    })

    it('safeJsonLd secures output against script injection and parses cleanly', () => {
      const maliciousData = {
        title: '</script><script>alert("xss")</script>',
        graph: buildUnifiedSchemaGraph([buildWebSiteSchema()]),
      }
      const serialized = safeJsonLd(maliciousData)
      expect(serialized).not.toContain('</script>')
      expect(serialized).toContain('<\\/script>')
      expect(() => JSON.parse(serialized)).not.toThrow()
    })
  })

  describe('Place Detail Knowledge Graph (pages/dia-diem/[id].vue)', () => {
    it('integrates unified @graph via buildEntityDetailSchemaGraph with Clean Code SFC < 1.200 lines', () => {
      const detail = doc('pages/dia-diem/[id].vue')
      expect(detail).toContain('buildEntityDetailSchemaGraph')
      expect(detail).toContain('<DetailCoverLightbox')
      expect(detail).toContain('<DetailActionSuite')
      expect(detail).not.toContain('<DetailAeoSummary')
      const lines = detail.split('\n').length
      expect(lines).toBeLessThan(1200)

      const seoHelpers = doc('composables/useSeoHelpers.ts')
      expect(seoHelpers).toContain('buildEntityDetailSchemaGraph')
      expect(seoHelpers).toContain('buildUnifiedSchemaGraph')
      expect(seoHelpers).toContain('buildSpeakableSpecification')
      expect(seoHelpers).toContain('.detail-aeo-summary__highlight')
      expect(seoHelpers).toContain('.detail-aeo-summary__tip')
      expect(seoHelpers).toContain('buildFaqPageSchema')
      expect(seoHelpers).toContain("isPartOf: { '@id': `${SITE_URL}/#website` }")
      expect(seoHelpers).toContain("publisher: { '@id': `${SITE_URL}/#organization` }")
      expect(seoHelpers).toContain("breadcrumb: { '@id': `${entityUrl}#breadcrumb` }")
      expect(seoHelpers).toContain("mainEntity: { '@id': `${entityUrl}#entity` }")
    })
  })

  describe('Homepage Knowledge Graph Builder (composables/useSeoHelpers.ts)', () => {
    it('provides unified @graph builder with WebSite, Organization, SearchAction, ItemList and Localized FAQ', () => {
      const seoHelpers = doc('composables/useSeoHelpers.ts')
      expect(seoHelpers).toContain('buildHomeSchemaGraph')
      expect(seoHelpers).toContain("'@type': 'SearchAction'")
      expect(seoHelpers).toContain("'@id': `${SITE_URL}/#catalog-hubs`")

      const eventTitle = `Lễ hội sông nước ${PROVINCE_CONFIG.identity.provinceName}`
      const homeGraph = buildHomeSchemaGraph({
        upcomingEvents: [
          {
            id: 'ev-1',
            name: eventTitle,
            attributes: { date_start: '2026-10-01', date_end: '2026-10-03' },
            place_name: PROVINCE_CONFIG.areas.items[0]?.hub || PROVINCE_CONFIG.identity.provinceName,
          },
        ],
      })
      expect(homeGraph['@context']).toBe('https://schema.org')
      const types = homeGraph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('WebPage')
      expect(types).toContain('ItemList')
      expect(types).not.toContain('FAQPage')

      const webpage = homeGraph['@graph'].find((n: any) => n['@type'] === 'WebPage')
      expect(webpage).toBeDefined()
      expect(webpage.speakable.cssSelector).toContain('h1')
      expect(webpage.speakable.cssSelector).toContain('.hero-lead')
      expect(webpage.speakable.cssSelector).toContain('.home-section__head')

      const dataset = homeGraph['@graph'].find((n: any) => n['@type'] === 'Dataset')
      expect(dataset).toBeDefined()
      expect(dataset.distribution.map((d: any) => d.contentUrl)).toEqual([
        `${SITE_URL}/llms.txt`,
        `${SITE_URL}/llms-full.txt`,
        `${SITE_URL}/data/entity-index.json`,
      ])

      const eventsList = homeGraph['@graph'].find((n: any) => n['@id'] === `${SITE_URL}/#upcoming-events`)
      expect(eventsList).toBeDefined()
      expect(eventsList.itemListElement[0].item['@type']).toBe('Event')
      expect(eventsList.itemListElement[0].item.name).toBe(eventTitle)
    })

    it('pages/index.vue integrates buildHomeSchemaGraph and maintains Clean Code SFC < 1.100 lines', () => {
      const index = doc('pages/index.vue')
      expect(index).toContain('buildHomeSchemaGraph')
      expect(index).not.toContain('<CatalogAeoPlaque')
      expect(index).not.toContain('<HomeCommunityFeed')
      expect(index).not.toContain('<HomeContinuation')
      const lines = index.split('\n').length
      expect(lines).toBeLessThan(1100)
    })
  })

  describe('Administrative Ward Knowledge Graph (pages/xa-phuong/[id].vue)', () => {
    it('integrates unified @graph with AdministrativeArea, geo, hasMap, and localized FAQ', () => {
      const ward = doc('pages/xa-phuong/[id].vue')
      expect(ward).toContain('buildUnifiedSchemaGraph')
      expect(ward).toContain('buildSpeakableSpecification')
      expect(ward).toContain('buildFaqPageSchema')
      expect(ward).toContain("'@type': 'AdministrativeArea'")
      expect(ward).toContain('schema.hasMap = `https://www.google.com/maps/search/?api=1&query=${c[0]},${c[1]}`')
      expect(ward).toContain("containedInPlace: {")
    })
  })

  describe('OCOP Hub Knowledge Graph (pages/ocop.vue)', () => {
    it('publishes CollectionPage with program About node, Speakable, and 3-to-5 star FAQ', () => {
      const ocop = doc('pages/ocop.vue')
      expect(ocop).toContain('buildOcopLedgerSchemaGraph')
      expect(ocop).not.toContain('<CatalogAeoPlaque')
      expect(ocop).toContain('safeJsonLd(schemaGraph)')

      const graph = buildOcopLedgerSchemaGraph({ items: [] })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('CollectionPage')
      expect(types).toContain('FAQPage')
    })
  })

  describe('Festival Cultural Knowledge Graph (pages/le-hoi.vue)', () => {
    it('publishes CollectionPage with tri-ethnic cultural About node and etiquette FAQ', () => {
      const festival = doc('pages/le-hoi.vue')
      expect(festival).toContain('buildFestivalEventSchemaGraph')
      expect(festival).not.toContain('<CatalogAeoPlaque')
      expect(festival).toContain('safeJsonLd(schemaGraph)')

      const graph = buildFestivalEventSchemaGraph({ events: [] })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('CollectionPage')
      expect(types).toContain('FAQPage')
    })
  })

  describe('Routes Travel Knowledge Graph (pages/tuyen-duong.vue)', () => {
    it('publishes CollectionPage with route ItemList, road-trip Speakable, and transit FAQ', () => {
      const routes = doc('pages/tuyen-duong.vue')
      expect(routes).toContain('buildRoutesCatalogSchemaGraph')
      expect(routes).not.toContain('<CatalogAeoPlaque')
      expect(routes).toContain('safeJsonLd(schemaGraph)')

      const graph = buildRoutesCatalogSchemaGraph({ routes: [] })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('CollectionPage')
      expect(types).toContain('FAQPage')
    })
  })

  describe('Perpetual Calendar Astronomical Utility (pages/lich-van-nien.vue)', () => {
    it('publishes WebApplication schema with astronomical Speakable and computation FAQ', () => {
      const lvn = doc('pages/lich-van-nien.vue')
      expect(lvn).toContain('buildWebSiteSchema()')
      expect(lvn).toContain('buildOrganizationSchema()')
      expect(lvn).toContain('buildSpeakableSpecification')
      expect(lvn).toContain('buildFaqPageSchema')
      expect(lvn).toContain("'@type': 'WebApplication'")
      expect(lvn).toContain('safeJsonLd(lvnSchema.value)')
    })
  })

  describe('Regional Area Knowledge Graph (pages/khu-vuc/[area].vue)', () => {
    it('publishes AdministrativeArea with WebPage and Speakable without hidden FAQPage', () => {
      const area = doc('pages/khu-vuc/[area].vue')
      expect(area).toContain('buildWebSiteSchema()')
      expect(area).toContain('buildOrganizationSchema()')
      expect(area).toContain('buildSpeakableSpecification')
      expect(area).not.toContain('buildFaqPageSchema')
      expect(area).not.toContain("'@type': 'FAQPage'")
      expect(area).toContain("'@type': 'AdministrativeArea'")
      expect(area).toContain('PROVINCE_CONFIG.identity.provinceFullName')
      expect(area).toContain("safeJsonLd({")
    })
  })

  describe('Tourism Hub Knowledge Graph (pages/du-lich.vue)', () => {
    it('publishes CollectionPage with about Tourism, Speakable, and itinerary FAQ', () => {
      const tourism = doc('pages/du-lich.vue')
      expect(tourism).toContain('buildTourismCatalogSchemaGraph')
      expect(tourism).not.toContain('<CatalogAeoPlaque')
      expect(tourism).toContain('safeJsonLd(schemaGraph)')

      const graph = buildTourismCatalogSchemaGraph({ items: [] })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('CollectionPage')
      expect(types).toContain('FAQPage')
    })
  })

  describe('Lodging Hub Knowledge Graph (pages/luu-tru.vue)', () => {
    it('publishes CollectionPage with about Lodging, Speakable, and homestay FAQ', () => {
      const lodging = doc('pages/luu-tru.vue')
      expect(lodging).toContain('buildStayCatalogSchemaGraph')
      expect(lodging).not.toContain('<CatalogAeoPlaque')
      expect(lodging).toContain('safeJsonLd(schemaGraph)')

      const graph = buildStayCatalogSchemaGraph({ items: [] })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('CollectionPage')
      expect(types).toContain('FAQPage')
    })
  })

  describe('Product Catalog Knowledge Graph (pages/san-pham.vue)', () => {
    it('publishes CollectionPage with about Products, Speakable, and gift FAQ', () => {
      const product = doc('pages/san-pham.vue')
      expect(product).toContain('buildProductCatalogSchemaGraph')
      expect(product).not.toContain('<CatalogAeoPlaque')
      expect(product).toContain('safeJsonLd(schemaGraph)')

      const graph = buildProductCatalogSchemaGraph({ products: [] })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('CollectionPage')
      expect(types).toContain('FAQPage')
    })
  })

  describe('Seasonal Almanac Knowledge Graph (pages/theo-mua.vue)', () => {
    it('publishes CollectionPage with about Seasonal crops, Speakable, and harvest FAQ', () => {
      const season = doc('pages/theo-mua.vue')
      expect(season).toContain('buildSeasonalitySchemaGraph')
      expect(season).not.toContain('<CatalogAeoPlaque')
      expect(season).toContain('safeJsonLd(schemaGraph)')

      const graph = buildSeasonalitySchemaGraph({ currentMonth: 1 })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('CollectionPage')
      expect(types).toContain('FAQPage')
    })
  })

  describe('Events Hub Knowledge Graph (pages/su-kien.vue)', () => {
    it('publishes CollectionPage with about Events, Speakable, and cultural fair FAQ', () => {
      const events = doc('pages/su-kien.vue')
      expect(events).toContain('buildContemporaryEventSchemaGraph')
      expect(events).not.toContain('<CatalogAeoPlaque')
      expect(events).toContain('safeJsonLd(schemaGraph)')

      const graph = buildContemporaryEventSchemaGraph({ events: [] })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('CollectionPage')
      expect(types).toContain('FAQPage')
    })
  })

  describe('Community Post Detail Knowledge Graph (pages/bai-viet/[id].vue)', () => {
    it('publishes unified @graph with DiscussionForumPosting, QAPage, Review, BreadcrumbList, and Speakable', () => {
      const post = doc('pages/bai-viet/[id].vue')
      expect(post).toContain('buildPostDetailSchemaGraph')
      expect(post).toContain('safeJsonLd(articleLd)')

      const seoHelpers = doc('composables/useSeoHelpers.ts')
      expect(seoHelpers).toContain('buildPostDetailSchemaGraph')
      expect(seoHelpers).toContain("'@type': 'DiscussionForumPosting'")
      expect(seoHelpers).toContain("'@type': p.post_type === 'question' ? 'QAPage' : 'WebPage'")
      expect(seoHelpers).toContain("'@type': 'Question'")
      expect(seoHelpers).toContain("'@type': 'Review'")
      expect(seoHelpers).toContain("name: 'Cộng đồng'")
    })
  })

  describe('Itinerary Detail Knowledge Graph (pages/lich-trinh/[id].vue)', () => {
    it('publishes unified @graph with TouristTrip, stops ItemList, BreadcrumbList, Speakable, and FAQPage', () => {
      const itinerary = doc('pages/lich-trinh/[id].vue')
      expect(itinerary).toContain('buildItineraryDetailSchemaGraph')
      expect(itinerary).toContain('safeJsonLd(ld)')

      const seoHelpers = doc('composables/useSeoHelpers.ts')
      expect(seoHelpers).toContain('buildItineraryDetailSchemaGraph')
      expect(seoHelpers).toContain("'@type': 'TouristTrip'")
      expect(seoHelpers).toContain("touristType: 'Sightseeing'")
      expect(seoHelpers).toContain("name: 'Lịch trình'")
      expect(seoHelpers).toContain('name: `${itTitle} | ${BRAND_NAME}`')
    })
  })

  describe('Directory Knowledge Graph (pages/danh-ba.vue)', () => {
    it('publishes unified @graph with CollectionPage, GovernmentService, ContactPoint, and FAQPage', () => {
      const danhba = doc('pages/danh-ba.vue')
      expect(danhba).toContain('buildDirectorySchemaGraph')
      expect(danhba).toContain('safeJsonLd(directorySchema.value)')

      const seoHelpers = doc('composables/useSeoHelpers.ts')
      expect(seoHelpers).toContain('buildDirectorySchemaGraph')
      expect(seoHelpers).toContain("'@type': 'GovernmentService'")
      expect(seoHelpers).toContain("'@type': 'ContactPoint'")
      expect(seoHelpers).toContain("'@type': 'GovernmentOffice'")

      const graph = buildDirectorySchemaGraph({
        totalWards: 124,
        facilities: [
          { id: 'ubnd-1', name: 'UBND Phường 1', address: 'Số 1 đường 2/9', phone: '02703822182', hours: 'T2-T6 07:00-17:00' },
        ],
      })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('CollectionPage')
      expect(types).toContain('BreadcrumbList')
      expect(types).toContain('GovernmentService')
      expect(types).toContain('GovernmentOffice')
      expect(types).toContain('FAQPage')

      const govService = graph['@graph'].find((n: any) => n['@type'] === 'GovernmentService')
      expect(govService.availableChannel?.servicePhone?.['@type']).toBe('ContactPoint')
      expect(govService.availableChannel?.servicePhone?.telephone).toBe(
        PROVINCE_CONFIG.identity.contactPhone || PROVINCE_EMERGENCY_HOTLINES[0]?.phone || '',
      )
    })
  })

  describe('NewsArticle Knowledge Graph (composables/useSeoHelpers.ts)', () => {
    it('generates unified @graph with NewsArticle, Person author, BreadcrumbList, and SpeakableSpecification', () => {
      const seoHelpers = doc('composables/useSeoHelpers.ts')
      expect(seoHelpers).toContain('buildNewsArticleSchemaGraph')
      expect(seoHelpers).toContain("'@type': 'NewsArticle'")

      const graph = buildNewsArticleSchemaGraph({
        article: {
          id: 'tin-123',
          title: 'Khai mạc lễ hội gốm Mang Thít 2026',
          description: 'Hàng ngàn du khách đổ về tham quan di sản lò gốm.',
          body: 'Nội dung chi tiết về ngày hội...',
          author: { name: 'Nguyễn Văn A', url: 'https://vinhlong360.vn/tac-gia/nva' },
          datePublished: '2026-09-01T08:00:00Z',
          tags: ['Gốm', 'Lễ hội'],
          category: 'Văn hóa',
        },
      })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('WebPage')
      expect(types).toContain('BreadcrumbList')
      expect(types).toContain('NewsArticle')

      const articleNode = graph['@graph'].find((n: any) => n['@type'] === 'NewsArticle')
      expect(articleNode.headline).toBe('Khai mạc lễ hội gốm Mang Thít 2026')
      expect(articleNode.author?.['@type']).toBe('Person')
      expect(articleNode.author?.name).toBe('Nguyễn Văn A')
      expect(articleNode.publisher?.['@id']).toBe(`${SITE_URL}/#organization`)
      expect(articleNode.articleSection).toBe('Văn hóa')
      expect(articleNode.keywords).toBe('Gốm, Lễ hội')
    })
  })

  describe('AboutPage Knowledge Graph (pages/gioi-thieu.vue)', () => {
    it('publishes unified @graph with AboutPage, WebSite, Organization, and Speakable', () => {
      const about = doc('pages/gioi-thieu.vue')
      expect(about).toContain('buildAboutPageSchemaGraph')
      expect(about).toContain('safeJsonLd(aboutJsonLd)')

      const brand = PROVINCE_CONFIG.identity.brandName
      const graph = buildAboutPageSchemaGraph({
        title: `Giới thiệu về ${brand}`,
        description: `Sứ mệnh và tầm nhìn ${brand}.`,
      })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('AboutPage')

      const aboutNode = graph['@graph'].find((n: any) => n['@type'] === 'AboutPage')
      expect(aboutNode.name).toContain(`Giới thiệu về ${brand}`)
      expect(aboutNode.speakable?.['@type']).toBe('SpeakableSpecification')
      expect(aboutNode.mainEntity?.['@id']).toBe(`${SITE_URL}/#organization`)
    })
  })

  describe('ContactPage Knowledge Graph (pages/lien-he.vue)', () => {
    it('publishes unified @graph with ContactPage, Organization, ContactPoint hotline, and Speakable', () => {
      const contact = doc('pages/lien-he.vue')
      expect(contact).toContain('buildContactPageSchemaGraph')
      expect(contact).toContain('safeJsonLd(contactJsonLd.value)')

      const expectedHotline = PROVINCE_CONFIG.identity.contactPhone || PROVINCE_CONFIG.emergencyHotlines[0]?.phone || '113'
      const expectedEmail = PROVINCE_CONFIG.identity.contactEmail
      const graph = buildContactPageSchemaGraph({
        hotline: expectedHotline,
        email: expectedEmail,
      })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('ContactPage')
      expect(types).toContain('ContactPoint')

      const contactPoint = graph['@graph'].find((n: any) => n['@type'] === 'ContactPoint')
      expect(contactPoint.telephone).toBe(expectedHotline)
      expect(contactPoint.email).toBe(expectedEmail)
    })
  })

  describe('Catalog Directory Knowledge Graph (pages/dia-diem/index.vue)', () => {
    it('publishes unified @graph with CollectionPage, BreadcrumbList, ItemList, and FAQPage', () => {
      const catalog = doc('pages/dia-diem/index.vue')
      expect(catalog).toContain('buildCatalogDirectorySchemaGraph')
      expect(catalog).toContain('safeJsonLd({')

      const graph = buildCatalogDirectorySchemaGraph({
        total: 105,
        items: [
          { id: 1, name: 'Chùa Phật Ngọc Xá Lợi', type: 'di-tich' },
          { id: 2, name: 'Lò gạch Mang Thít', type: 'di-san' },
        ],
      })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('CollectionPage')
      expect(types).toContain('BreadcrumbList')
      expect(types).toContain('ItemList')
      expect(types).toContain('FAQPage')

      const itemListNode = graph['@graph'].find((n: any) => n['@type'] === 'ItemList')
      expect(itemListNode.numberOfItems).toBe(105)
      expect(itemListNode.itemListElement).toHaveLength(2)
      expect(itemListNode.itemListElement[0].name).toBe('Chùa Phật Ngọc Xá Lợi')
    })
  })

  describe('Guide Knowledge Graph (pages/huong-dan.vue)', () => {
    it('publishes unified @graph with WebPage, Organization, WebSite, Speakable, and FAQPage', () => {
      const guide = doc('pages/huong-dan.vue')
      expect(guide).toContain('buildGuideSchemaGraph')
      expect(guide).toContain('safeJsonLd(guideSchema.value)')
      expect(guide).toContain("twitterCard: 'summary_large_image'")

      const lines = guide.split('\n').length
      expect(lines).toBeLessThan(700)

      const graph = buildGuideSchemaGraph()
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('WebPage')
      expect(types).toContain('FAQPage')

      const webpage = graph['@graph'].find((n: any) => n['@type'] === 'WebPage')
      expect(webpage.name).toContain('Hướng dẫn sử dụng')
      expect(webpage.speakable?.['@type']).toBe('SpeakableSpecification')

      const faq = graph['@graph'].find((n: any) => n['@type'] === 'FAQPage')
      expect(faq.mainEntity.length).toBeGreaterThanOrEqual(3)
    })
  })

  describe('Leaderboard Knowledge Graph (pages/bang-xep-hang.vue)', () => {
    it('publishes unified @graph with CollectionPage, ItemList, Organization, WebSite, Speakable, and FAQPage without duplicate BreadcrumbList', () => {
      const leaderboard = doc('pages/bang-xep-hang.vue')
      expect(leaderboard).toContain('buildLeaderboardSchemaGraph')
      expect(leaderboard).toContain('safeJsonLd(leaderboardSchema.value)')
      expect(leaderboard).toContain("twitterCard: 'summary_large_image'")

      const graph = buildLeaderboardSchemaGraph({
        totalCount: 50,
        podium: [
          { id: 1, username: 'lethihong', display_name: 'Lê Thị Hồng', rank: 1, points: 280, level: 4, level_label: 'Đại sứ' },
          { id: 2, username: 'nguyenvanan', display_name: 'Nguyễn Văn An', rank: 2, points: 195, level: 3, level_label: 'Đóng góp tích cực' },
          { id: 3, username: 'tranminh', display_name: 'Trần Minh', rank: 3, points: 140, level: 3, level_label: 'Đóng góp tích cực' },
        ],
      })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('CollectionPage')
      expect(types).toContain('ItemList')
      expect(types).toContain('FAQPage')
      expect(types).not.toContain('BreadcrumbList')

      const collectionPage = graph['@graph'].find((n: any) => n['@type'] === 'CollectionPage')
      expect(collectionPage.name).toContain('Bảng xếp hạng')
      expect(collectionPage.speakable?.['@type']).toBe('SpeakableSpecification')

      const itemList = graph['@graph'].find((n: any) => n['@type'] === 'ItemList')
      expect(itemList.numberOfItems).toBe(50)
      expect(itemList.itemListElement).toHaveLength(3)
      expect(itemList.itemListElement[0].name).toBe('Lê Thị Hồng')
      expect(itemList.itemListElement[0].item?.['@type']).toBe('Person')
      expect(itemList.itemListElement[0].item?.jobTitle).toBe('Đại sứ')

      const faq = graph['@graph'].find((n: any) => n['@type'] === 'FAQPage')
      expect(faq.mainEntity.length).toBeGreaterThanOrEqual(3)
    })
  })

  describe('Member Guide Knowledge Graph (pages/huong-dan-thanh-vien.vue)', () => {
    it('publishes unified @graph with WebPage, Organization, WebSite, Speakable, and FAQPage without duplicate BreadcrumbList', () => {
      const guide = doc('pages/huong-dan-thanh-vien.vue')
      expect(guide).toContain('buildMemberGuideSchemaGraph')
      expect(guide).toContain('safeJsonLd(guideSchema.value)')
      expect(guide).toContain("twitterCard: 'summary_large_image'")

      const graph = buildMemberGuideSchemaGraph()
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('WebPage')
      expect(types).toContain('FAQPage')
      expect(types).not.toContain('BreadcrumbList')

      const webpage = graph['@graph'].find((n: any) => n['@type'] === 'WebPage')
      expect(webpage.name).toContain('Hướng dẫn thành viên')
      expect(webpage.speakable?.['@type']).toBe('SpeakableSpecification')

      const faq = graph['@graph'].find((n: any) => n['@type'] === 'FAQPage')
      expect(faq.mainEntity.length).toBeGreaterThanOrEqual(4)
    })
  })

  describe('Privacy Policy Knowledge Graph (pages/chinh-sach-bao-mat.vue)', () => {
    it('publishes unified @graph with WebPage, Organization, WebSite, Speakable, and FAQPage without duplicate BreadcrumbList', () => {
      const privacy = doc('pages/chinh-sach-bao-mat.vue')
      expect(privacy).toContain('buildPrivacyPolicySchemaGraph')
      expect(privacy).toContain('safeJsonLd(privacySchema.value)')
      expect(privacy).toContain("twitterCard: 'summary_large_image'")

      const graph = buildPrivacyPolicySchemaGraph()
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('WebPage')
      expect(types).toContain('FAQPage')
      expect(types).not.toContain('BreadcrumbList')

      const webpage = graph['@graph'].find((n: any) => n['@type'] === 'WebPage')
      expect(webpage.name).toContain('Chính sách bảo mật')
      expect(webpage.speakable?.['@type']).toBe('SpeakableSpecification')

      const faq = graph['@graph'].find((n: any) => n['@type'] === 'FAQPage')
      expect(faq.mainEntity.length).toBeGreaterThanOrEqual(3)
    })
  })

  describe('Terms of Service Knowledge Graph (pages/dieu-khoan-su-dung.vue)', () => {
    it('publishes unified @graph with WebPage, Organization, WebSite, Speakable, and FAQPage without duplicate BreadcrumbList', () => {
      const terms = doc('pages/dieu-khoan-su-dung.vue')
      expect(terms).toContain('buildTermsOfServiceSchemaGraph')
      expect(terms).toContain('safeJsonLd(termsSchema.value)')
      expect(terms).toContain("twitterCard: 'summary_large_image'")

      const graph = buildTermsOfServiceSchemaGraph()
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('WebPage')
      expect(types).toContain('FAQPage')
      expect(types).not.toContain('BreadcrumbList')

      const webpage = graph['@graph'].find((n: any) => n['@type'] === 'WebPage')
      expect(webpage.name).toContain('Điều khoản sử dụng')
      expect(webpage.speakable?.['@type']).toBe('SpeakableSpecification')

      const faq = graph['@graph'].find((n: any) => n['@type'] === 'FAQPage')
      expect(faq.mainEntity.length).toBeGreaterThanOrEqual(3)
    })
  })

  describe('Interest Exploration Hub Knowledge Graph (pages/kham-pha/[interest].vue)', () => {
    it('publishes unified @graph with CollectionPage, ItemList, Organization, WebSite, Speakable, and FAQPage without duplicate BreadcrumbList', () => {
      const interest = doc('pages/kham-pha/[interest].vue')
      expect(interest).toContain('buildInterestCategorySchemaGraph')
      expect(interest).toContain('safeJsonLd(interestSchema.value)')
      expect(interest).toContain("twitterCard: 'summary_large_image'")

      const graph = buildInterestCategorySchemaGraph({
        interestKey: 'am-thuc',
        title: `Ẩm thực — Khám phá ${PROVINCE_CONFIG.identity.provinceName}`,
        description: `Khám phá món ngon đặc sản ${PROVINCE_CONFIG.identity.provinceName}.`,
        totalCount: 42,
        items: [
          { id: 101, name: 'Khoai lang Bình Tân' },
          { id: 102, name: 'Bưởi năm roi Bình Minh' },
        ],
      })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('CollectionPage')
      expect(types).toContain('ItemList')
      expect(types).toContain('FAQPage')
      expect(types).not.toContain('BreadcrumbList')

      const collectionPage = graph['@graph'].find((n: any) => n['@type'] === 'CollectionPage')
      expect(collectionPage.name).toContain('Ẩm thực')
      expect(collectionPage.speakable?.['@type']).toBe('SpeakableSpecification')

      const itemList = graph['@graph'].find((n: any) => n['@type'] === 'ItemList')
      expect(itemList.numberOfItems).toBe(42)
      expect(itemList.itemListElement).toHaveLength(2)
      expect(itemList.itemListElement[0].name).toBe('Khoai lang Bình Tân')

      const faq = graph['@graph'].find((n: any) => n['@type'] === 'FAQPage')
      expect(faq.mainEntity.length).toBeGreaterThanOrEqual(3)
    })
  })

  describe('Phase 3 GEO/AIO/AEO Machine-Readable & Speakable DOM Parity Gate', () => {
    it('publishes Dataset schema with LLMs/JSON distributions on Home & About and declares alternate links in nuxt.config.ts', () => {
      const nuxtConfig = doc('nuxt.config.ts')
      expect(nuxtConfig).toContain("rel: 'alternate', type: 'text/plain', title: 'LLMs Knowledge Summary'")
      expect(nuxtConfig).toContain('/llms.txt')
      expect(nuxtConfig).toContain('/llms-full.txt')

      const aboutGraph = buildAboutPageSchemaGraph()
      const dataset = aboutGraph['@graph'].find((n: any) => n['@type'] === 'Dataset')
      expect(dataset).toBeDefined()
      expect(dataset.isAccessibleForFree).toBe(true)
      expect(dataset.distribution.map((d: any) => d.contentUrl)).toContain(`${SITE_URL}/llms.txt`)
      expect(dataset.distribution.map((d: any) => d.contentUrl)).toContain(`${SITE_URL}/llms-full.txt`)
      expect(dataset.distribution.map((d: any) => d.contentUrl)).toContain(`${SITE_URL}/data/entity-index.json`)
    })

    it('keeps 100% DOM parity between Home & Detail SpeakableSpecification cssSelectors and rendered markup', () => {
      const indexSrc = doc('pages/index.vue')
      const plaqueSrc = doc('components/CatalogAeoPlaque.vue')
      const detailSrc = doc('pages/dia-diem/[id].vue')
      const summarySrc = doc('components/DetailAeoSummary.vue')

      const homeGraph = buildHomeSchemaGraph({ upcomingEvents: [] })
      const homeWebPage = homeGraph['@graph'].find((n: any) => n['@type'] === 'WebPage')
      for (const sel of homeWebPage.speakable.cssSelector as string[]) {
        if (sel.startsWith('.')) {
          const cls = sel.slice(1)
          expect(indexSrc.includes(cls) || plaqueSrc.includes(cls), `Missing home speakable class: ${sel}`).toBe(true)
        }
      }

      const detailGraph = buildEntityDetailSchemaGraph({
        entity: { id: 'e-1', type: 'attraction', name: 'Test Point', summary: 'Mô tả điểm đến' },
      })
      const detailWebPage = detailGraph!['@graph'].find((n: any) => n['@type'] === 'WebPage')
      expect(detailWebPage.speakable.cssSelector).not.toContain('.highlights')
      for (const sel of detailWebPage.speakable.cssSelector as string[]) {
        if (sel.startsWith('.')) {
          const cls = sel.slice(1)
          expect(detailSrc.includes(cls) || summarySrc.includes(cls), `Missing detail speakable class: ${sel}`).toBe(true)
        }
      }
    })
  })

  describe('Phase 4 — 2026 SEO / GEO / AIO / AEO Standards & Stage 10 Anti-Slop', () => {
    it('gives /am-thuc complete canonical, OG/Twitter, CollectionPage+ItemList+FAQPage JSON-LD without visible FAQ accordion or redundant showcase tiles', () => {
      const amThuc = doc('pages/am-thuc.vue')
      expect(amThuc).toContain("canonicalUrl('/am-thuc')")
      expect(amThuc).toContain("ogType: 'website'")
      expect(amThuc).toContain("twitterCard: 'summary_large_image'")
      expect(amThuc).toContain('buildCuisineCatalogSchemaGraph')
      expect(amThuc).not.toContain('<CatalogFaqAccordion')
      expect(amThuc).not.toContain('areaFilter')
      expect(amThuc).not.toContain('cuisine-tile-icon')

      const graph = buildCuisineCatalogSchemaGraph({
        items: [
          { id: 'bun-nuoc-leo-tra-vinh', name: 'Bún nước lèo Trà Vinh', type: 'dish', summary: 'Món đặc sản.' },
          { id: 'keo-dua-ben-tre', name: 'Kẹo dừa Bến Tre', type: 'product', summary: 'Đặc sản xứ dừa.' },
        ],
        totalCount: 2,
      })
      expect(graph['@context']).toBe('https://schema.org')
      const types = graph['@graph'].map((n: any) => n['@type'])
      expect(types).toContain('WebSite')
      expect(types).toContain('Organization')
      expect(types).toContain('CollectionPage')
      expect(types).toContain('ItemList')
      expect(types).toContain('FAQPage')
      expect(types).not.toContain('BreadcrumbList')
      expect(CUISINE_CATALOG_FAQS.length).toBeGreaterThanOrEqual(3)

      const listNode = graph['@graph'].find((n: any) => n['@type'] === 'ItemList')
      expect(listNode.itemListElement[0].item['@type']).toBe('Recipe')
      expect(listNode.itemListElement[1].item['@type']).toBe('Product')
    })

    it('enriches Organization and Dataset with E-E-A-T, licensing, GeoShape spatialCoverage, and zero nested @context in @graph', () => {
      const org = buildOrganizationSchema()
      expect(org.logo['@type']).toBe('ImageObject')
      expect(org.logo.url).toContain('/icons/icon-512.png')
      expect(org.publishingPrinciples).toContain('/gioi-thieu#ban-bien-tap')
      expect(org.correctionsPolicy).toContain('/yeu-cau/sua-thong-tin')
      expect(org.contactPoint['@type']).toBe('ContactPoint')

      const dataset = buildDatasetSchema()
      expect(dataset.license).toContain('/dieu-khoan-su-dung')
      expect(dataset.temporalCoverage).toBe('2025-07/..')
      expect(dataset.spatialCoverage.geo['@type']).toBe('GeoShape')
      expect(dataset.spatialCoverage.geo.box).toBe(PROVINCE_CONFIG.bounds.spatialBox)

      const personGraph = buildEntityDetailSchemaGraph({
        entity: {
          id: 'phan-thanh-gian',
          type: 'person',
          name: 'Phan Thanh Giản',
          summary: 'Danh nhân lịch sử Nam Bộ.',
          place_name: 'Phường Long Châu',
          updatedAt: '2026-09-18T00:00:00Z',
          attributes: { role: 'Tiến sĩ đầu tiên của Nam Kỳ', birth_year: '1796', death_year: '1867' },
        },
        typeLabel: 'Nhân vật',
      })
      expect(personGraph).not.toBeNull()
      for (const node of personGraph!['@graph']) {
        expect(node['@context']).toBeUndefined()
      }
      const personNode = personGraph!['@graph'].find((n: any) => n['@type'] === 'Person')
      expect(personNode).toBeDefined()
      expect(personNode.jobTitle).toBe('Tiến sĩ đầu tiên của Nam Kỳ')
      expect(personNode.birthDate).toBe('1796')
      expect(personNode.address).toBeUndefined()
      expect(personNode.dateModified).toBe('2026-09-18T00:00:00Z')
    })

    it('emits AIO googlebot snippet directives, GEO meta tags, Breadcrumb @id + safeJsonLd, and zero internal 301 redirect links', () => {
      const nuxtConfig = doc('nuxt.config.ts')
      expect(nuxtConfig).toContain("name: 'googlebot', content: 'max-image-preview:large, max-snippet:-1, max-video-preview:-1'")
      expect(nuxtConfig).toContain("name: 'geo.region'")
      expect(nuxtConfig).toContain("name: 'geo.position'")
      expect(nuxtConfig).toContain("name: 'ICBM'")

      const geoTags = buildGeoMetaTags([10.2537, 105.9722], 'Phường Long Châu')
      expect(geoTags.find(t => t.name === 'geo.region')?.content).toBe(PROVINCE_CONFIG.identity.isoCode)
      expect(geoTags.find(t => t.name === 'geo.position')?.content).toBe('10.2537;105.9722')
      expect(geoTags.find(t => t.name === 'ICBM')?.content).toBe('10.2537, 105.9722')

      expect(doc('pages/dia-diem/[id].vue')).toContain('buildGeoMetaTags(')
      expect(doc('pages/xa-phuong/[id].vue')).toContain('buildGeoMetaTags(')

      const bc = doc('components/Breadcrumb.vue')
      expect(bc).toContain('safeJsonLd(')
      expect(bc).toContain("'@id': `${canonicalUrl(route.path)}#breadcrumb`")

      for (const rel of ['components/CatalogCrossLinks.vue', 'pages/theo-mua.vue', 'utils/guideContent.ts', 'public/data/guide-content.json', 'utils/homeNocturnePresentation.ts']) {
        expect(doc(rel), `${rel} should link directly to /am-thuc instead of 301 /kham-pha/am-thuc`).not.toContain('/kham-pha/am-thuc')
      }
    })

    it('enforces strict Recipe/Restaurant schema hygiene, SSR WebSite+BreadcrumbList dedupe, GEO placename dedupe, and festival factual accuracy', () => {
      // GEO placename must never duplicate province name
      const sameProvinceTags = buildGeoMetaTags([10.2537, 105.9722], PROVINCE_CONFIG.identity.provinceName)
      expect(sameProvinceTags.find(t => t.name === 'geo.placename')?.content).toBe(`${PROVINCE_CONFIG.identity.provinceName}, Việt Nam`)

      // Recipe (dish) must not emit invalid Place/LocalBusiness properties
      const dishGraph = buildEntityDetailSchemaGraph({
        entity: {
          id: 'bun-nuoc-leo-tra-vinh',
          name: 'Bún nước lèo Trà Vinh',
          type: 'dish',
          summary: 'Đặc sản bún nước lèo mắm bò hóc.',
          place_name: 'Phường Trà Vinh',
          coordinates: [9.9347, 106.3452],
          attributes: { opening_hours: '06:00-20:00', address: 'Phường Trà Vinh', phone: '0294123456' },
        },
        typeLabel: 'Ẩm thực',
      })
      const recipeNode = dishGraph!['@graph'].find((n: any) => n['@type'] === 'Recipe')
      expect(recipeNode).toBeDefined()
      expect(recipeNode.recipeCuisine).toBeTruthy()
      expect(recipeNode.address).toBeUndefined()
      expect(recipeNode.geo).toBeUndefined()
      expect(recipeNode.hasMap).toBeUndefined()
      expect(recipeNode.openingHours).toBeUndefined()
      expect(recipeNode.telephone).toBeUndefined()
      expect(recipeNode.containedInPlace).toBeUndefined()

      // Cuisine catalog maps restaurants to Restaurant (not Recipe)
      const cuisineGraph = buildCuisineCatalogSchemaGraph({
        items: [
          { id: 'bun-nuoc-leo-tra-vinh', name: 'Bún nước lèo', type: 'dish' },
          { id: 'nha-hang-phuong-thuy', name: 'Nhà hàng Phương Thủy', type: 'restaurant' },
          { id: 'keo-dua', name: 'Kẹo dừa', type: 'product' },
        ],
      })
      const list = cuisineGraph['@graph'].find((n: any) => n['@type'] === 'ItemList')
      const itemTypes = list.itemListElement.map((el: any) => el.item['@type'])
      expect(itemTypes).toEqual(['Recipe', 'Restaurant', 'Product'])

      // omitGraphBreadcrumb strips BreadcrumbList cleanly for pages with <Breadcrumb :json-ld="true" />
      const tourismWithBc = buildTourismCatalogSchemaGraph({ items: [], totalCount: 0, currentMonth: 6 })
      expect(tourismWithBc['@graph'].some((n: any) => n['@type'] === 'BreadcrumbList')).toBe(true)
      const tourismDeduped = omitGraphBreadcrumb(tourismWithBc)
      expect(tourismDeduped['@graph'].some((n: any) => n['@type'] === 'BreadcrumbList')).toBe(false)

      // WebSite schema carries SearchAction for single-graph SSR deduplication
      const ws = buildWebSiteSchema()
      expect(ws.potentialAction?.['@type']).toBe('SearchAction')

      // /am-thuc includes dishes, products, restaurants and cafes, omits deleted area-filter copy, and deduplicates WebSite
      const amThuc = doc('pages/am-thuc.vue')
      expect(amThuc).toContain("'dish'")
      expect(amThuc).toContain("'product'")
      expect(amThuc).toContain("'restaurant'")
      expect(amThuc).toContain('useCategoryCatalogPagination')
      expect(amThuc).not.toContain('bộ lọc vùng')
      expect(amThuc).toContain("key: 'site-website-jsonld'")

      // /le-hoi editorial accuracy (no Sóc Trăng sông Maspéro or Cần Thơ Bùi Hữu Nghĩa misattribution)
      const leHoi = doc('pages/le-hoi.vue')
      expect(leHoi).not.toContain('Maspéro')
      expect(leHoi).not.toContain('Bùi Hữu Nghĩa')
      expect(leHoi).toContain('sông Long Bình')
      expect(leHoi).toContain("key: 'site-website-jsonld'")
      expect(leHoi).toContain('omitGraphBreadcrumb(')
    })

    it('Stage 13: modernizes secondary routes (/ban-do, /cong-dong, /tim-kiem, /lich-van-nien, /khu-vuc/[area], /lich-trinh) with unified @graph, GEO meta, live speakable selectors & duplicate canonical handling', () => {
      // 1. Unified @graph builders output valid Schema.org graphs with vi-VN & #breadcrumb link
      const mapGraph = buildMapPageSchemaGraph({ totalPins: 320 })
      expect(mapGraph['@graph'].some((n: any) => n['@type'] === 'WebApplication' && n.offers?.price === '0')).toBe(true)
      expect(mapGraph['@graph'].some((n: any) => n['@type'] === 'WebPage' && n.inLanguage === 'vi-VN' && n.breadcrumb?.['@id'] === `${SITE_URL}/ban-do#breadcrumb`)).toBe(true)

      const communityGraph = buildCommunityPageSchemaGraph()
      const commPage = communityGraph['@graph'].find((n: any) => n['@type'] === 'CollectionPage')
      expect(commPage.inLanguage).toBe('vi-VN')
      expect(commPage.speakable.cssSelector).not.toContain('.catalog-aeo-plaque__title')

      const searchGraph = buildSearchPageSchemaGraph({ query: 'cù lao an bình' })
      expect(searchGraph['@graph'].some((n: any) => n['@type'] === 'SearchResultsPage' && n.inLanguage === 'vi-VN')).toBe(true)

      const lvnGraph = buildLunarCalendarSchemaGraph({
        title: 'Lịch vạn niên',
        description: 'Tra cứu âm lịch',
        yearMin: 1968,
        yearMax: 2100,
      })
      expect(lvnGraph['@graph'].some((n: any) => n['@type'] === 'WebApplication' && n.offers?.price === '0' && n.inLanguage === 'vi-VN')).toBe(true)
      expect(lvnGraph['@graph'].some((n: any) => n['@type'] === 'FAQPage')).toBe(true)

      const areaGraph = buildAreaHubSchemaGraph({
        areaKey: 'vinh-long',
        areaName: 'Vĩnh Long',
        blurb: 'Khu vực Vĩnh Long',
        entities: [{ id: 'chua-tien-chau-tien-chau-tu', name: 'Chùa Tiên Châu' }],
        coords: [10.2537, 105.9722],
      })
      const areaPageNode = areaGraph['@graph'].find((n: any) => n['@type'] === 'CollectionPage')
      expect(areaPageNode.inLanguage).toBe('vi-VN')
      expect(areaPageNode.speakable.cssSelector).not.toContain('.catalog-lead')
      expect(areaPageNode.speakable.cssSelector).not.toContain('.catalog-aeo-plaque__title')
      const adminNode = areaGraph['@graph'].find((n: any) => n['@type'] === 'AdministrativeArea')
      expect(adminNode.geo?.latitude).toBe(10.2537)

      const itinGraph = buildItineraryCatalogSchemaGraph({ items: [{ id: 'tour-1', title: '1 ngày Vĩnh Long' }] })
      const itinPageNode = itinGraph['@graph'].find((n: any) => n['@type'] === 'CollectionPage')
      expect(itinPageNode.inLanguage).toBe('vi-VN')
      expect(itinPageNode.speakable.cssSelector).not.toContain('.catalog-aeo-plaque__title')

      // 2. All 6 secondary routes wire site-website-jsonld dedup key & GEO meta tags
      for (const rel of [
        'pages/ban-do.vue',
        'pages/cong-dong.vue',
        'pages/tim-kiem.vue',
        'pages/lich-van-nien.vue',
        'pages/khu-vuc/[area].vue',
        'pages/lich-trinh/index.vue',
      ]) {
        const src = doc(rel)
        expect(src, `${rel} should deduplicate global WebSite JSON-LD`).toContain("key: 'site-website-jsonld'")
        expect(src, `${rel} should emit GEO meta tags`).toContain('buildGeoMetaTags(')
      }
      expect(doc('pages/khu-vuc/[area].vue')).not.toContain('.catalog-aeo-plaque__')
      expect(doc('pages/khu-vuc/[area].vue')).not.toContain('.catalog-lead')

      // 3. No hardcoded vinhlong360.vn on planner/post-detail or relative ogImage on secondary routes
      expect(doc('pages/tao-lich-trinh.vue')).not.toContain("'https://vinhlong360.vn'")
      expect(doc('pages/bai-viet/[id].vue')).not.toContain('https://vinhlong360.vn')
      expect(doc('pages/lich-trinh/index.vue')).not.toContain("ogImage: '/icons/icon-512.png'")
      expect(doc('pages/khu-vuc/[area].vue')).toContain("ogType: 'website'")
      expect(doc('pages/khu-vuc/[area].vue')).toContain('useCategoryCatalogPagination')
      expect(doc('pages/khu-vuc/[area].vue')).toContain('<CatalogPageShell')
      expect(doc('components/CatalogPageShell.vue')).toContain('<CatalogPagination')

      // 4. Duplicate entity canonicalization on /dia-diem/[id] (while preserving centralized launch-head robots authority)
      const detail = doc('pages/dia-diem/[id].vue')
      expect(detail).toContain('canonicalTargetId')
      expect(detail).not.toContain('robots:')
    })

    it('Stage 14: eliminates dead-code schema duplication across secondary routes & adds 301 archived duplicate redirect on /dia-diem/[id]', () => {
      // Secondary routes call shared @graph builders instead of hand-coding duplicate schemas
      expect(doc('pages/ban-do.vue')).toContain('buildMapPageSchemaGraph(')
      expect(doc('pages/cong-dong.vue')).toContain('buildCommunityPageSchemaGraph(')
      expect(doc('pages/tim-kiem.vue')).toContain('buildSearchPageSchemaGraph(')

      // /dia-diem/[id] redirects archived duplicates with HTTP 301 to their canonical entity
      const detail = doc('pages/dia-diem/[id].vue')
      expect(detail).toContain('archivedCanonicalRedirectId')
      expect(detail).toContain('redirectCode: 301')
    })
  })
})


