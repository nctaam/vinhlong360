import { describe, expect, it } from 'vitest'
import { existsSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Phase 1 Remediation Audit Verification', () => {
  const root = resolve(process.cwd())

  describe('DEF-UX-01: Hero Quick Links Route Resolution', () => {
    it('ensures hero quick links navigate to live canonical routes without dead 404 routes like /kham-pha?q=', () => {
      const indexVue = readFileSync(resolve(root, 'pages/index.vue'), 'utf8')
      expect(indexVue).not.toContain('/kham-pha?q=')
      expect(indexVue).not.toContain('HERO_QUICK_LINKS')
      expect(indexVue).toContain('to="/ban-do?near=1"')
      expect(indexVue).toContain('to="/du-lich"')
      expect(indexVue).toContain('to="/am-thuc"')
      expect(indexVue).toContain('to="/ocop"')
      expect(indexVue).toContain('to="/luu-tru"')
    })
  })

  describe('DEF-ART-01: Orphan CatalogInterstitial removed in Wave v16', () => {
    it('confirms orphaned CatalogInterstitial.vue has been removed', () => {
      expect(existsSync(resolve(root, 'components/CatalogInterstitial.vue'))).toBe(false)
    })
  })

  describe('DEF-A11Y-01: Keyboard Accessibility on Search Autocomplete Remove Button', () => {
    it('equips ac-remove-recent with both click and keydown handlers for full keyboard control', () => {
      const searchVue = readFileSync(resolve(root, 'components/SearchAutocomplete.vue'), 'utf8')
      expect(searchVue).toContain('@click.stop="removeRecent(i)"')
      expect(searchVue).toContain('@keydown.enter.stop.prevent="removeRecent(i)"')
      expect(searchVue).toContain('@keydown.space.stop.prevent="removeRecent(i)"')
    })
  })

  describe('DEF-UX-02: Route Disambiguation and Canonical 301 Redirects', () => {
    it('redirects /events, /map, and /explore to canonical Vietnamese pages and frees backend proxy', () => {
      const nuxtConfig = readFileSync(resolve(root, 'nuxt.config.ts'), 'utf8')
      expect(nuxtConfig).toContain("'/api/events/**': { proxy:")
      expect(nuxtConfig).toMatch(/'\/events':\s*\{\s*redirect:\s*\{\s*to:\s*'\/su-kien',\s*statusCode:\s*301\s*\}\s*\}/)
      expect(nuxtConfig).toMatch(/'\/map':\s*\{\s*redirect:\s*\{\s*to:\s*'\/ban-do',\s*statusCode:\s*301\s*\}\s*\}/)
      expect(nuxtConfig).toMatch(/'\/explore':\s*\{\s*redirect:\s*\{\s*to:\s*'\/du-lich',\s*statusCode:\s*301\s*\}\s*\}/)
    })
  })

  describe('DEF-UX-04 & DEF-UX-05: SourceMark Evidence Chain on Detail & Clean OCOP EntityCards', () => {
    it('equips entity detail page with SourceMark and FreshnessLine provenance components', () => {
      const detailVue = readFileSync(resolve(root, 'pages/dia-diem/[id].vue'), 'utf8')
      expect(detailVue).toContain('<SourceMark')
      expect(detailVue).toContain('<FreshnessLine')
    })

    it('renders unified EntityCard across pages/ocop.vue while keeping detailed SourceMark in detail view', () => {
      const ocopVue = readFileSync(resolve(root, 'pages/ocop.vue'), 'utf8')
      const entityCardMatches = ocopVue.match(/<EntityCard[^>]*>/g) || []
      expect(entityCardMatches.length).toBeGreaterThanOrEqual(1)
    })
  })
})
