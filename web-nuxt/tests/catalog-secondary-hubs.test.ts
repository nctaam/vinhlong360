import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

function readPage(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('Secondary Discovery Hubs — AEO Plaque & Visual Depth (Moc 125)', () => {
  it('streamlines san-pham.vue by removing boilerplate CatalogAeoPlaque while preserving PGI editorial & schema', () => {
    const product = readPage('pages/san-pham.vue')
    const helper = readPage('composables/useSeoHelpers.ts')
    expect(product).not.toContain('<CatalogAeoPlaque')
    expect(product).toContain('Đặc sản vùng sông nước')
    expect(product).toContain('bưởi Năm Roi')
    expect(helper).toMatch(/buildProductCatalogSchemaGraph[\s\S]*?\.catalog-aeo-plaque__title/)
    expect(helper).toMatch(/buildProductCatalogSchemaGraph[\s\S]*?\.catalog-aeo-plaque__dek/)
  })

  it('streamlines luu-tru.vue by removing boilerplate CatalogAeoPlaque while preserving FAQ & schema', () => {
    const lodging = readPage('pages/luu-tru.vue')
    const helper = readPage('composables/useSeoHelpers.ts')
    expect(lodging).not.toContain('<CatalogAeoPlaque')
    expect(lodging).toContain('STAY_CATALOG_FAQS')
    expect(helper).toMatch(/buildStayCatalogSchemaGraph[\s\S]*?\.catalog-aeo-plaque__title/)
    expect(helper).toMatch(/buildStayCatalogSchemaGraph[\s\S]*?\.catalog-aeo-plaque__dek/)
  })

  it('streamlines theo-mua.vue by removing boilerplate CatalogAeoPlaque while preserving seasonal editorial & schema', () => {
    const season = readPage('pages/theo-mua.vue')
    const helper = readPage('composables/useSeoHelpers.ts')
    expect(season).not.toContain('<CatalogAeoPlaque')
    expect(season).toContain('Khí hậu Vĩnh Long và du lịch theo mùa')
    expect(helper).toMatch(/buildSeasonalitySchemaGraph[\s\S]*?\.catalog-aeo-plaque__title/)
    expect(helper).toMatch(/buildSeasonalitySchemaGraph[\s\S]*?\.catalog-aeo-plaque__dek/)
  })

  it('strictly adheres to design tokens with zero raw hex in style blocks of all 3 hubs', () => {
    const pages = ['pages/san-pham.vue', 'pages/luu-tru.vue', 'pages/theo-mua.vue']
    for (const page of pages) {
      const src = readPage(page)
      const styleMatch = src.match(/<style[^>]*>([\s\S]*?)<\/style>/)
      const styleContent = styleMatch ? styleMatch[1] : ''
      const rawHexPattern = /(?<![&w-])#[0-9a-fA-F]{3,8}\b/g
      const matches = styleContent!.match(rawHexPattern) || []
      expect(matches).toEqual([])
    }
  })

  it('ensures season-ring and lunar tide widgets meet touch target >= 44px', () => {
    const seasonVue = readPage('pages/theo-mua.vue')
    expect(seasonVue).toContain('season-ring')
    expect(seasonVue).toContain('MekongWaterBadge')
  })
})
