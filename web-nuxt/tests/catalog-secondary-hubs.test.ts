import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

function readPage(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('Secondary Discovery Hubs — AEO Plaque & Visual Depth (Moc 125)', () => {
  it('streamlines san-pham.vue with Clean Utility catalog header and FAQ schema (without visible FAQ accordion)', () => {
    const product = readPage('pages/san-pham.vue')
    const helper = readPage('composables/useSeoHelpers.ts')
    expect(product).not.toContain('<CatalogAeoPlaque')
    expect(product).not.toContain('<CatalogFaqAccordion')
    expect(product).toContain('<CatalogPageShell')
    expect(readPage('components/CatalogPageShell.vue')).toContain('catalog-sticky-bar')
    expect(product).toContain('buildProductCatalogSchemaGraph')
    expect(helper).toMatch(/buildProductCatalogSchemaGraph[\s\S]*?\.catalog-aeo-plaque__title/)
    expect(helper).toMatch(/buildProductCatalogSchemaGraph[\s\S]*?\.catalog-aeo-plaque__dek/)
  })

  it('streamlines luu-tru.vue by removing boilerplate CatalogAeoPlaque & visible FAQ while preserving schema', () => {
    const lodging = readPage('pages/luu-tru.vue')
    const helper = readPage('composables/useSeoHelpers.ts')
    expect(lodging).not.toContain('<CatalogAeoPlaque')
    expect(lodging).not.toContain('<CatalogFaqAccordion')
    expect(lodging).toContain('buildStayCatalogSchemaGraph')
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

  it('uses compact Clean Utility month selector and lunar tide badge', () => {
    const seasonVue = readPage('pages/theo-mua.vue')
    expect(seasonVue).toContain('catalog-sticky-bar')
    expect(seasonVue).toContain('MekongWaterBadge')
  })
})
