import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Home Hero & Visual Hub Strip Clean Utility Polish', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
  const dossierVue = readFileSync(resolve(__dirname, '../components/home/HomeFeatureDossier.vue'), 'utf8')
  const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')

  it('enforces clean search surface and hub card border styling', () => {
    expect(homeCss).toContain('.home .hero-search')
    expect(homeCss).toContain('var(--radius-surface)')
    expect(homeCss).toContain('.home-hub-card')
    expect(dossierVue).toContain('home-feature-dossier')
  })

  it('renders 4 independent homepage domain sections and hero quick links without tab switching', () => {
    expect(indexVue).toContain('data-home-section="destinations"')
    expect(indexVue).toContain('data-home-section="cuisine"')
    expect(indexVue).toContain('data-home-section="ocop"')
    expect(indexVue).toContain('data-home-section="stays"')
    expect(indexVue).toContain('HERO_QUICK_LINKS')
    expect(indexVue).not.toContain('CATEGORY_TABS')
    expect(indexVue).not.toContain('role="tablist"')
  })

  it('exposes the 4 hero quick-index utility destinations and removes redundant bottom strips', () => {
    expect(indexVue).toContain("to: '/ban-do?near=1'")
    expect(indexVue).toContain("to: '/theo-mua'")
    expect(indexVue).toContain("to: '/ocop'")
    expect(indexVue).toContain("to: '/danh-ba'")
    expect(indexVue).not.toContain('home-utilities')
    expect(indexVue).not.toContain('home-wards')
    expect(indexVue).not.toContain('home-events-craft')
  })

  it('enforces hover border feedback and reduced-motion guards on hub cards', () => {
    expect(homeCss).toMatch(/\.home-hub-card:hover\s*\{[^}]*border-color:\s*var\(--color-action\)/)
    expect(homeCss).toContain('@media (prefers-reduced-motion: reduce)')
  })
})
