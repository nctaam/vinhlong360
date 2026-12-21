import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import {
  omitGraphFaq,
  buildTourismCatalogSchemaGraph,
  buildCuisineCatalogSchemaGraph,
  buildOcopLedgerSchemaGraph,
  buildStayCatalogSchemaGraph,
} from '../composables/useSeoHelpers'

function readSource(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('v11 catalog and detail standards', () => {
  it('omitGraphFaq removes FAQPage nodes while preserving core schema nodes', () => {
    const graphs = [
      buildTourismCatalogSchemaGraph({ items: [] }),
      buildCuisineCatalogSchemaGraph({ items: [] }),
      buildOcopLedgerSchemaGraph({ items: [] }),
      buildStayCatalogSchemaGraph({ items: [] }),
    ]

    for (const graph of graphs) {
      const cleaned = omitGraphFaq(graph)
      const types = cleaned['@graph'].map((n: any) => n['@type'])
      expect(types).not.toContain('FAQPage')
      expect(types.length).toBeGreaterThan(0)
      expect(types).toContain('CollectionPage')
    }

    const custom = {
      '@context': 'https://schema.org',
      '@graph': [
        { '@type': 'WebPage', name: 'Sample' },
        { '@type': 'TouristAttraction', name: 'Lò gạch' },
        { '@type': 'FAQPage', mainEntity: [] },
      ],
    }
    const cleanedCustom = omitGraphFaq(custom)
    expect(cleanedCustom['@graph'].map((n: any) => n['@type'])).toEqual([
      'WebPage',
      'TouristAttraction',
    ])
  })

  it('all five catalog pages include an h2 before EntityCard results via CatalogPageShell and omit hidden FAQPage', () => {
    const shell = readSource('components/CatalogPageShell.vue')
    expect(shell).toMatch(/<h2 class="catalog-results-heading(?:\s+sr-only)?">/)
    const catalogPages = [
      'pages/du-lich.vue',
      'pages/dia-diem/index.vue',
      'pages/am-thuc.vue',
      'pages/ocop.vue',
      'pages/luu-tru.vue',
    ]

    for (const relPath of catalogPages) {
      const src = readSource(relPath)
      expect(src, `${relPath} should render results via CatalogPageShell`).toContain('<CatalogPageShell')
      expect(src, `${relPath} should pass results-heading to CatalogPageShell`).toContain('results-heading=')
      expect(src, `${relPath} should call omitGraphFaq(`).toContain('omitGraphFaq(')
    }
  })

  it('detail page omits hidden FAQPage for both fallback and backend JSON-LD and uses clean Vietnamese labels', () => {
    const detail = readSource('pages/dia-diem/[id].vue')
    expect(detail).toContain('omitGraphFaq(graph)')
    expect(detail).toContain('omitGraphFaq(withAdminUnitBreadcrumb(')
    expect(detail).toContain("item?.['@type'] !== 'FAQPage'")
    expect(detail).not.toContain('Tham quan & Tiếp cận')
    expect(detail).not.toContain('Tư liệu & Dấu mốc lịch sử')
    expect(detail).not.toContain('Nguồn dẫn &amp; Tư liệu chính thống')
    expect(detail).not.toContain('Biên tập & kiểm tra trực tiếp')
    expect(detail).toContain('Di chuyển')
    expect(detail).toContain('Tư liệu và dấu mốc lịch sử')
    expect(detail).toContain('Nguồn dẫn và tư liệu')
    expect(detail).toContain('Biên tập và kiểm tra trực tiếp')
  })

  it('am-thuc page avoids ampersands in visible copy', () => {
    const cuisine = readSource('pages/am-thuc.vue')
    expect(cuisine).not.toContain('món &amp; quán')
    expect(cuisine).not.toContain('Đặc sản &amp; OCOP')
    expect(cuisine).toContain('kết quả')
    expect(cuisine).toContain('Đặc sản OCOP')
  })

  it('sticky offsets and bottom focus scroll padding align with v10 header and JourneyBar', () => {
    const catalogCss = readSource('assets/css/catalog.css')
    expect(catalogCss).not.toContain('var(--shell-nav-offset, 68px)')
    expect(catalogCss).toMatch(/top:\s*var\(--shell-nav-offset,\s*var\(--header-h,\s*(?:64|70)px\)\);/)

    const contactWidget = readSource('components/ContactWidget.vue')
    expect(contactWidget).toContain('top: calc(var(--shell-nav-offset, var(--header-h, 70px)) + var(--space-4));')

    const baseCss = readSource('assets/css/base.css')
    expect(baseCss).toContain('scroll-padding-bottom: calc(var(--bottom-dock-offset) + var(--space-8));')
    expect(baseCss).toContain('scroll-margin-bottom: calc(var(--bottom-dock-offset) + var(--space-6));')
  })
})
