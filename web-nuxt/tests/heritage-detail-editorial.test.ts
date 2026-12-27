import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('R2: Heritage Detail & Editorial Monocle Craftsmanship', () => {
  const detailCss = readFileSync(resolve(__dirname, '../assets/css/detail.css'), 'utf8')
  const variablesCss = readFileSync(resolve(__dirname, '../assets/css/variables.css'), 'utf8')
  const detailVue = readFileSync(resolve(__dirname, '../pages/dia-diem/[id].vue'), 'utf8')
  const aeoSummaryVue = readFileSync(resolve(__dirname, '../components/DetailAeoSummary.vue'), 'utf8')

  describe('Tier 1 & Tier 3: Unified Typography — Be Vietnam Pro (DESIGN.md v4.0)', () => {
    it('uses unified font token (--font-editorial / var(--font-sans)) on headings and lead copy', () => {
      expect(detailCss).toMatch(/\.desc-heading\s*\{[^}]*font-family:\s*var\(--font-editorial\)/)
      expect(detailCss).toMatch(/\.desc-subheading\s*\{[^}]*font-family:\s*var\(--font-editorial\)/)
    })

    it('uses unified editorial font on hero title and omits drop-cap on lead openings (v8.0)', () => {
      expect(detailCss).toMatch(/\.detail-cover\s+h1\s*\{[^}]*font-family:\s*var\(--font-editorial\)/)
      expect(detailCss).not.toMatch(/\.detail-main\s+\.lead::first-letter/)
    })

    it('guarantees --font-editorial maps to var(--font-serif) (Lora) alongside Be Vietnam Pro sans', () => {
      expect(variablesCss).toMatch(/--font-sans:\s*'Be Vietnam Pro'/)
      expect(variablesCss).toMatch(/--font-serif:\s*'Lora'/)
      expect(variablesCss).toMatch(/--font-editorial:\s*var\(--font-serif\)/)
    })
  })

  describe('Tier 1 & Tier 2: Reading Column Measure (65-70ch Ergonomics)', () => {
    it('defines standard reading measure token within optimal 64-70ch range', () => {
      expect(variablesCss).toMatch(/--measure-read:\s*(?:64|65|68)ch/)
    })

    it('constrains entity description and extra content to --measure-read or 64-66ch', () => {
      expect(detailCss).toMatch(/\.entity-description\s*\{[^}]*max-width:\s*(?:var\(--measure-read\)|(?:64|66)ch)/)
      expect(detailCss).toMatch(/\.extra-content\s*\{[^}]*max-width:\s*(?:var\(--measure-read\)|(?:64|66)ch)/)
      expect(detailCss).toMatch(/\.detail-main\s+\.lead(?:\s*,\s*\.lead)?\s*\{[^}]*max-width:\s*(?:var\(--measure-read\)|(?:64|66)ch)/)
    })
  })

  describe('Tier 1 & Tier 3: AEO Provenance Plaque (#c99446 Gold Phù Sa Border)', () => {
    it('verifies that --alluvial-gold token resolves to #c99446 Phù Sa Cổ Chiên', () => {
      expect(variablesCss).toMatch(/--alluvial-gold:\s*#c99446/i)
    })

    it('enforces Clean Utility border and surface background on AEO Plaque', () => {
      expect(aeoSummaryVue).toMatch(/border:\s*1px\s+solid\s+var\(--color-border\)/)
      expect(aeoSummaryVue).toMatch(/background:\s*var\(--color-surface\)/)
    })

    it('supports Nocturne dark mode with Clean Utility surface token', () => {
      expect(aeoSummaryVue).toMatch(/\.dark\s+\.detail-aeo-summary\s*\{[\s\S]*?background:\s*var\(--color-surface\)/)
    })
  })

  describe('Tier 1 & Tier 3: Source Provenance & Anti-AI-Slop Governance', () => {
    it('keeps source provenance cleanly consolidated in sidebar without duplicate top-of-article bars', () => {
      expect(detailVue).toContain('<LazySourceTrustDrawer')
      expect(detailVue).toContain('<SourceMark')
      expect(detailVue).not.toContain('article-sourcemark-bar')
      expect(detailVue).not.toContain('<DetailAeoSummary')
      expect(detailVue).not.toContain('green-tourism-badge')
    })

    it('strictly avoids unverified claims in article and sidebar per CLAUDE.md §1.7', () => {
      // CẤM: Banned claim check without attributes.verifiedAt timestamp
      const unverifiedTagPattern = new RegExp('>\\s*' + 'đã ' + 'xác minh' + '\\s*<', 'i')
      expect(detailVue).not.toMatch(unverifiedTagPattern)
    })
  })

  describe('Tier 1 & Tier 2: Anti-Synthetic Data Integrity & Graceful Collapse', () => {
    it('eliminates fabricated placeholder strings in DetailAeoSummary', () => {
      // Rejects previous synthetic fallback clichés
      expect(aeoSummaryVue).not.toContain('Buổi sáng dịu mát 7h30')
      expect(aeoSummaryVue).not.toContain('Đường nhựa ô tô vào tận nơi')
      expect(aeoSummaryVue).not.toContain('Nên xin phép trước khi chụp ảnh thợ lò gốm')
    })

    it('gracefully collapses empty AEO fields using v-if conditions', () => {
      expect(aeoSummaryVue).toMatch(/v-if="goldenHour"/)
      expect(aeoSummaryVue).toMatch(/v-if="transitInfo"/)
      expect(aeoSummaryVue).toMatch(/v-if="durationAndCost"/)
      expect(aeoSummaryVue).toMatch(/v-if="localTip"/)
    })
  })
})
