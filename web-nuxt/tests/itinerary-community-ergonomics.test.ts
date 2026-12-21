import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

function readPage(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('Itinerary, Community Ergonomics & Hall of Honor (Moc 130)', () => {
  describe('Community Hall of Honor (pages/bang-xep-hang.vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/bang-xep-hang.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('Thành viên tích cực')
    })

    it('injects speakable AEO selectors into buildLeaderboardSchemaGraph', () => {
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain('buildLeaderboardSchemaGraph')
      expect(helperSrc).toContain("'.catalog-aeo-plaque__title'")
      expect(helperSrc).toContain("'.catalog-aeo-plaque__dek'")
    })
  })

  describe('Itinerary Detail Hub (pages/lich-trinh/[id].vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/lich-trinh/[id].vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('<PocketPassModal')
    })

    it('injects speakable AEO selectors into buildItineraryDetailSchemaGraph', () => {
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain('buildItineraryDetailSchemaGraph')
      expect(helperSrc).toContain("'.catalog-aeo-plaque__title'")
      expect(helperSrc).toContain("'.catalog-aeo-plaque__dek'")
    })

    it('respects clean code line ceiling', () => {
      const src = readPage('pages/lich-trinh/[id].vue')
      const lineCount = src.split('\n').length
      expect(lineCount).toBeLessThan(1500)
    })

    it('provides pocket travel pass modal in lich-trinh/[id].vue without duplicate inline pass card', () => {
      const src = readPage('pages/lich-trinh/[id].vue')
      expect(src).toContain('<PocketPassModal')
      expect(src).toContain('btn-export-pass')
      expect(src).not.toContain('pocket-pass-card')
    })
  })

  describe('Shared Itinerary Hub (pages/lich-trinh-chia-se/[id].vue)', () => {
    it('focuses immediately on shared stops and actions without generic plaques', () => {
      const src = readPage('pages/lich-trinh-chia-se/[id].vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('class="sp-header"')
      expect(src).toContain('class="sp-stops"')
      expect(src).toContain('class="sp-actions"')
    })

    it('includes direct itinerary speakable selectors in planSchema', () => {
      const src = readPage('pages/lich-trinh-chia-se/[id].vue')
      expect(src).toContain("'.sp-title'")
      expect(src).toContain("'.sp-meta'")
      expect(src).toContain("'.sp-stops'")
      expect(src).not.toMatch(/planSchema[\s\S]*?'.catalog-aeo-plaque__title'/)
    })
  })

  describe('Itinerary Catalog Hub (pages/lich-trinh/index.vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/lich-trinh/index.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
    })

    it('includes speakable selectors in itineraryCollectionSchema', () => {
      const src = readPage('pages/lich-trinh/index.vue')
      expect(src).toContain("'.catalog-aeo-plaque__title'")
      expect(src).toContain("'.catalog-aeo-plaque__dek'")
    })
  })

  describe('Planner Wizard Ergonomics (pages/tao-lich-trinh.vue)', () => {
    it('provides 3-step mobile wizard stepper in tao-lich-trinh.vue', () => {
      const src = readPage('pages/tao-lich-trinh.vue')
      expect(src).toContain('planner-wizard-step')
      expect(src).toContain('activeStep')
      expect(src).toContain('btn-wizard-next')
    })
  })

  describe('Design Token & Color Compliance', () => {
    it('has zero raw hex colors across all modified pages', () => {
      const rawHexPattern = /(?<![&w-])#[0-9a-fA-F]{3,8}\b/g
      const files = [
        'pages/bang-xep-hang.vue',
        'pages/lich-trinh/[id].vue',
        'pages/lich-trinh-chia-se/[id].vue',
        'pages/lich-trinh/index.vue',
      ]

      for (const f of files) {
        const src = readPage(f)
        const styleMatches = [...src.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)]
        for (const m of styleMatches) {
          const hexes = m[1]!.match(rawHexPattern) || []
          expect(hexes, `Found raw hex in ${f}`).toEqual([])
        }
      }
    })

    it('complies with R30.8 purpose-based radius tokens', () => {
      const legacyRadiusPattern = /var\(--radius-(xs|sm|md|lg|xl)\)/g
      const files = [
        'pages/bang-xep-hang.vue',
        'pages/lich-trinh/[id].vue',
        'pages/lich-trinh-chia-se/[id].vue',
        'pages/lich-trinh/index.vue',
      ]

      for (const f of files) {
        const src = readPage(f)
        const styleMatches = [...src.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)]
        for (const m of styleMatches) {
          const legacyRadii = m[1]!.match(legacyRadiusPattern) || []
          expect(legacyRadii, `Found legacy radius token in ${f}`).toEqual([])
        }
      }
    })
  })
})
