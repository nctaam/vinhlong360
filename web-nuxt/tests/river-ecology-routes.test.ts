import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { PROVINCE_CONFIG } from '../utils/provinceConfig'

function readPage(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('District Terroirs, River Ecology Routes & Directory Hub (Moc 129)', () => {
  describe('Main Directory Hub (pages/dia-diem/index.vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/dia-diem/index.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('<CatalogPageShell')
      expect(readPage('components/CatalogPageShell.vue')).toContain('catalog-sticky-bar')
    })

    it('injects speakable AEO selectors into buildCatalogDirectorySchemaGraph', () => {
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain("buildCatalogDirectorySchemaGraph")
      expect(helperSrc).toContain("'.catalog-aeo-plaque__title'")
      expect(helperSrc).toContain("'.catalog-aeo-plaque__dek'")
    })
  })

  describe('Regional & District Terroir Hub (pages/khu-vuc/[area].vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/khu-vuc/[area].vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('areaEditorial')
    })

    it('defines authoritative terroir digests for all 3 historical regions without hidden FAQPage on area hub', () => {
      const src = readPage('pages/khu-vuc/[area].vue')
      expect(src).not.toContain('buildFaqPageSchema')
      expect(src).not.toContain('areaAeoDigest')
      const digests = JSON.stringify(PROVINCE_CONFIG.seo?.areaAeoDigest ?? {})
      // ben-tre
      expect(digests).toContain('Đặc trưng tự nhiên và văn hóa khu vực Bến Tre (cũ)')
      expect(digests).toContain('Chợ Lách: vùng hoa kiểng Cái Mơn')
      // tra-vinh
      expect(digests).toContain('Đặc trưng tự nhiên và văn hóa khu vực Trà Vinh (cũ)')
      expect(digests).toContain('Quần thể 140+ chùa Khmer cổ kính')
      expect(digests).toContain('Dừa sáp Cầu Kè và biển Ba Động')
      // vinh-long
      expect(digests).toContain('Đặc trưng tự nhiên và văn hóa khu vực Vĩnh Long')
      expect(digests).toContain('Cù lao An Bình và Bình Hòa Phước')
      expect(digests).toContain('Di sản gốm đỏ Mang Thít')
    })

    it('includes speakable selectors in Schema.org LD+JSON graph', () => {
      const src = readPage('pages/khu-vuc/[area].vue')
      expect(src).toContain("'.catalog-head h1'")
      expect(src).toContain("'.catalog-head p'")
      expect(src).toContain("'.page-article h2'")
      expect(src).toContain("'.page-article p'")
    })

    it('respects clean code line ceiling', () => {
      const src = readPage('pages/khu-vuc/[area].vue')
      const lineCount = src.split('\n').length
      expect(lineCount).toBeLessThan(1050)
    })
  })

  describe('River Routes & Transit Hub (pages/tuyen-duong.vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/tuyen-duong.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('buildRoutesCatalogSchemaGraph')
    })

    it('includes speakable selectors in WebPage schema', () => {
      const src = readPage('pages/tuyen-duong.vue')
      expect(src).toContain('buildRoutesCatalogSchemaGraph')
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain("'.catalog-aeo-plaque__title'")
      expect(helperSrc).toContain("'.catalog-aeo-plaque__dek'")
    })
  })

  describe('Design Token & Color Compliance', () => {
    it('has zero raw hex colors across all modified pages', () => {
      const rawHexPattern = /(?<![&w-])#[0-9a-fA-F]{3,8}\b/g
      const files = [
        'pages/dia-diem/index.vue',
        'pages/khu-vuc/[area].vue',
        'pages/tuyen-duong.vue',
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
        'pages/dia-diem/index.vue',
        'pages/khu-vuc/[area].vue',
        'pages/tuyen-duong.vue',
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
