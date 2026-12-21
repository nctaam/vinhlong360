import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

function readPage(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('Guide, Member Guide, About, and Contact Hubs (Moc 132)', () => {
  describe('Contact Page (pages/lien-he.vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/lien-he.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('Dữ liệu cá nhân')
    })

    it('injects speakable AEO selectors into buildContactPageSchemaGraph', () => {
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain('buildContactPageSchemaGraph')
      expect(helperSrc).toMatch(/buildContactPageSchemaGraph[\s\S]*?'.catalog-aeo-plaque__title'[\s\S]*?'.catalog-aeo-plaque__dek'/)
    })
  })

  describe('About Page (pages/gioi-thieu.vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/gioi-thieu.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('Tiếp nhận hiệu đính')
    })

    it('injects speakable AEO selectors into buildAboutPageSchemaGraph', () => {
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain('buildAboutPageSchemaGraph')
      expect(helperSrc).toMatch(/buildAboutPageSchemaGraph[\s\S]*?'.catalog-aeo-plaque__title'[\s\S]*?'.catalog-aeo-plaque__dek'/)
    })
  })

  describe('User Guide Page (pages/huong-dan.vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque or hidden FAQPage schema', () => {
      const src = readPage('pages/huong-dan.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).not.toContain('guideAeoEntries')
      expect(src).toContain('omitGraphFaq(')
    })

    it('injects speakable AEO selectors into buildGuideSchemaGraph', () => {
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain('buildGuideSchemaGraph')
      expect(helperSrc).toMatch(/buildGuideSchemaGraph[\s\S]*?'.catalog-aeo-plaque__title'[\s\S]*?'.catalog-aeo-plaque__dek'/)
    })
  })

  describe('Member Reputation Guide Page (pages/huong-dan-thanh-vien.vue)', () => {
    it('stays streamlined without boilerplate CatalogAeoPlaque', () => {
      const src = readPage('pages/huong-dan-thanh-vien.vue')
      expect(src).not.toContain('<CatalogAeoPlaque')
      expect(src).toContain('Người đóng góp')
    })

    it('injects speakable AEO selectors into buildMemberGuideSchemaGraph', () => {
      const helperSrc = readPage('composables/useSeoHelpers.ts')
      expect(helperSrc).toContain('buildMemberGuideSchemaGraph')
      expect(helperSrc).toMatch(/buildMemberGuideSchemaGraph[\s\S]*?'.catalog-aeo-plaque__title'[\s\S]*?'.catalog-aeo-plaque__dek'/)
    })
  })

  describe('Design System & Tone of Voice Guardrails', () => {
    const pages = [
      'pages/lien-he.vue',
      'pages/gioi-thieu.vue',
      'pages/huong-dan.vue',
      'pages/huong-dan-thanh-vien.vue',
    ]

    for (const page of pages) {
      it(`${page} respects purpose-based radius and has no raw hex debt`, () => {
        const src = readPage(page)
        const styleMatch = src.match(/<style[^>]*>([\s\S]*?)<\/style>/)
        if (styleMatch) {
          const style = styleMatch[1]
          expect(style).not.toMatch(/--radius-(?:xs|sm|md|lg|xl)\b/)
        }
      })
    }
  })
})
