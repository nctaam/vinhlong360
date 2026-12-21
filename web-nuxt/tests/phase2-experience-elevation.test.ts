import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Phase 2 Experience Elevation & Editorial Benchmark Tests', () => {
  const root = resolve(__dirname, '..')
  const indexVue = readFileSync(resolve(root, 'pages/index.vue'), 'utf8')
  const cardsCss = readFileSync(resolve(root, 'assets/css/cards.css'), 'utf8')
  const componentsCss = readFileSync(resolve(root, 'assets/css/components.css'), 'utf8')
  const homeNocturneCss = readFileSync(resolve(root, 'assets/css/home-nocturne.css'), 'utf8')
  const khamPhaVue = readFileSync(resolve(root, 'pages/kham-pha/[interest].vue'), 'utf8')
  const diaDiemVue = readFileSync(resolve(root, 'pages/dia-diem/index.vue'), 'utf8')

  describe('DEF-UX-03: Interactive Map Anchor & Hero Caption Ergonomics', () => {
    it('styles hero caption and nearby link with hover & focus-visible states', () => {
      expect(homeNocturneCss).toMatch(/\.home-hero__caption:hover/)
      expect(homeNocturneCss).toMatch(/\.home-hero__caption:focus-visible/)
      expect(homeNocturneCss).toMatch(/\.home\s+\.hero-nearby:focus-visible/)
    })

    it('links homepage directly to nearby map discovery (/ban-do?near=1) and core domain sections', () => {
      expect(indexVue).toContain('to="/ban-do?near=1"')
      expect(indexVue).toContain('to="/du-lich"')
    })
  })

  describe('DEF-ART-03: Unified 4:3 Photo-First Grid Layout (DESIGN.md v8.0)', () => {
    it('defines uniform responsive .grid and borderless photo-first .card in cards.css', () => {
      expect(cardsCss).toMatch(/\.grid\s*\{[^}]*display:\s*grid;[^}]*grid-template-columns:\s*repeat\(auto-fill,\s*minmax\(260px,\s*1fr\)\);/s)
      expect(cardsCss).toMatch(/\.card\s*\{[^}]*border:\s*0/s)
    })

    it('applies unified grid class to discovery and destination catalog pages', () => {
      const shellVue = readFileSync(resolve(root, 'components/CatalogPageShell.vue'), 'utf8')
      expect(shellVue).toContain("'grid'")
      expect(khamPhaVue).toContain('<CatalogPageShell')
      expect(khamPhaVue).toContain('grid-class="int-grid"')
      expect(diaDiemVue).toContain('<CatalogPageShell')
      expect(diaDiemVue).toContain('dd-grid')
    })
  })

  describe('DEF-ART-05: Mechanical Tactile Haptic Physics', () => {
    it('keeps card:active free of jarring vertical bounce', () => {
      expect(cardsCss).not.toMatch(/\.card:active\s*\{[^}]*transform:\s*translateY\(-1px\)/)
    })
  })

  describe('DEF-A11Y-02: WCAG 2.2 AAA Touch Target Expansion (≥44px)', () => {
    it('expands touch targets for search clear buttons via pseudo-elements', () => {
      expect(componentsCss).toMatch(/\.ac-clear::before,\s*\.ac-remove-recent::before\s*\{[^}]*min-width:\s*44px;\s*min-height:\s*44px;/s)
    })

    it('enforces 44px touch targets on touch devices without hover', () => {
      expect(componentsCss).toMatch(/@media\s*\(hover:\s*none\)\s*\{[\s\S]*?\.ac-clear\s*\{[^}]*min-width:\s*44px;\s*min-height:\s*44px;/)
      expect(componentsCss).toMatch(/@media\s*\(hover:\s*none\)\s*\{[\s\S]*?\.ac-remove-recent\s*\{[^}]*min-width:\s*44px;\s*min-height:\s*44px;/)
    })
  })
})
