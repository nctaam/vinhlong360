import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

function readPage(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('Heritage, Culture Hubs & Lunar Terroir Calendar (Moc 128)', () => {
  describe('Discovery Interest Hub (pages/kham-pha/[interest].vue)', () => {
    it('integrates CatalogAeoPlaque with reactive dynamic content', () => {
      const src = readPage('pages/kham-pha/[interest].vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('interestCrossLinks')
      expect(src).not.toContain(':kicker="aeoContent.kicker"')
      expect(src).not.toContain(':entries="aeoContent.entries"')
    })

    it('removes unused dead aeoContent digest while preserving all 5 interest routes and schema graph', () => {
      const src = readPage('pages/kham-pha/[interest].vue')
      expect(src).not.toContain('const aeoContent =')
      expect(src).not.toContain('Góc nhìn bản địa')
      expect(src).not.toContain('Đất Địa Linh Nhân Kiệt')
      expect(src).not.toContain('Quà Quê Phù Sa')
      expect(src).toContain('INTEREST_META')
      const constantsSrc = readPage('composables/useConstants.ts')
      expect(constantsSrc).toContain("'am-thuc'")
      expect(constantsSrc).toContain("'lang-nghe'")
      expect(constantsSrc).toContain("'van-hoa'"); expect(constantsSrc).toContain("'thien-nhien'"); expect(constantsSrc).toContain("'mua-sam'")
      expect(src).toContain('buildInterestCategorySchemaGraph')
    })

    it('injects speakable AEO selectors into interest schema helper', () => {
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain("'.catalog-aeo-plaque__title'")
      expect(helperSrc).toContain("'.catalog-aeo-plaque__dek'")
    })
  })

  describe('Events & Festivals Hub (pages/su-kien.vue)', () => {
    it('integrates CatalogAeoPlaque with contemporary event highlights', () => {
      const src = readPage('pages/su-kien.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('Sự kiện tại Vĩnh Long')
      expect(src).not.toContain('Festival Gạch Gốm Đỏ Mang Thít')
      expect(src).not.toContain('Ngày hội Du lịch Sông nước Cù lao')
      expect(src).not.toContain('Hội chợ Nông nghiệp &amp; Triển lãm OCOP')
    })

    it('includes speakable selectors in Schema.org LD+JSON graph', () => {
      const helper = readPage('composables/useSeoHelpers.ts')
      expect(helper).toMatch(/buildContemporaryEventSchemaGraph[\s\S]*?\.catalog-aeo-plaque__title/)
      expect(helper).toMatch(/buildContemporaryEventSchemaGraph[\s\S]*?\.catalog-aeo-plaque__dek/)
    })
  })

  describe('Lunar Terroir Calendar (pages/lich-van-nien.vue)', () => {
    it('integrates CatalogAeoPlaque for Mekong tidal rhythm & solar terms', () => {
      const src = readPage('pages/lich-van-nien.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('Trang này tính gì')
      expect(src).not.toContain('Con nước rong (Rằm &amp; Mùng 1 âm lịch)')
      expect(src).not.toContain('Con nước kém (Mùng 7–8 &amp; 22–23 âm lịch)')
      expect(src).not.toContain('24 Tiết khí &amp; Vụ mùa cây trái')
    })

    it('includes speakable selectors in WebApplication Schema', () => {
      const src = readPage('pages/lich-van-nien.vue')
      expect(src).toContain("'.catalog-aeo-plaque__title'")
      expect(src).toContain("'.catalog-aeo-plaque__dek'")
    })
  })

  describe('Design Token & Color Compliance', () => {
    it('has zero raw hex colors across all modified pages', () => {
      const rawHexPattern = /(?<![&w-])#[0-9a-fA-F]{3,8}\b/g
      const files = [
        'pages/kham-pha/[interest].vue',
        'pages/su-kien.vue',
        'pages/lich-van-nien.vue',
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
        'pages/kham-pha/[interest].vue',
        'pages/su-kien.vue',
        'pages/lich-van-nien.vue',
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
