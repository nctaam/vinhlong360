import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Home Hero & Visual Hub Strip Clean Utility Polish', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
  const dossierVue = readFileSync(resolve(__dirname, '../components/home/HomeFeatureDossier.vue'), 'utf8')
  const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')

  it('enforces clean search surface and hero caption border styling', () => {
    expect(homeCss).toContain('.home .hero-search')
    expect(homeCss).toContain('var(--radius-surface)')
    expect(homeCss).toContain('.home-hero__caption')
    expect(homeCss).not.toContain('.home-hub-card')
    expect(homeCss).not.toContain('.hero-quick-link')
    expect(dossierVue).toContain('home-feature-dossier')
  })

  it('renders 4 independent homepage domain sections cleanly without tabs or quick-link pills', () => {
    expect(indexVue).toContain('data-home-section="destinations"')
    expect(indexVue).toContain('data-home-section="cuisine"')
    expect(indexVue).toContain('data-home-section="ocop"')
    expect(indexVue).toContain('data-home-section="stays"')
    expect(indexVue).not.toContain('HERO_QUICK_LINKS')
    expect(indexVue).not.toContain('CATEGORY_TABS')
    expect(indexVue).not.toContain('role="tablist"')
  })

  it('exposes nearby discovery link on hero and removes redundant strips', () => {
    expect(indexVue).toContain('to="/ban-do?near=1"')
    expect(indexVue).not.toContain('hero-quick-index')
    expect(indexVue).not.toContain('home-utilities')
    expect(indexVue).not.toContain('home-wards')
    expect(indexVue).not.toContain('home-events-craft')
    expect(indexVue).not.toContain('home-hubs')
  })

  it('enforces hover border feedback and reduced-motion guards on hero caption', () => {
    expect(homeCss).toMatch(/\.home-hero__caption:hover\s*\{[^}]*border-color:\s*var\(--text-on-dark\)/)
    expect(homeCss).toContain('@media (prefers-reduced-motion: reduce)')
  })
})
