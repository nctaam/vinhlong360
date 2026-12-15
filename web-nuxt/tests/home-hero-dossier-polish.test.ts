import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Home Hero & Utility Strip Clean Utility Polish', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
  const dossierVue = readFileSync(resolve(__dirname, '../components/home/HomeFeatureDossier.vue'), 'utf8')
  const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')

  it('enforces clean search surface and utility card border styling', () => {
    expect(homeCss).toContain('.home .hero-search')
    expect(homeCss).toContain('var(--radius-surface)')
    expect(homeCss).toContain('.home-utility-card')
    expect(dossierVue).toContain('home-feature-dossier')
  })

  it('defines clean category tabs and hero quick links for core discovery domains', () => {
    expect(indexVue).toContain('CATEGORY_TABS')
    expect(indexVue).toContain("key: 'places'")
    expect(indexVue).toContain("key: 'food'")
    expect(indexVue).toContain("key: 'ocop'")
    expect(indexVue).toContain("key: 'stays'")
    expect(indexVue).toContain('HERO_QUICK_LINKS')
  })

  it('exposes the 4 practical utility destinations on the homepage', () => {
    expect(indexVue).toContain('UTILITY_LINKS')
    expect(indexVue).toContain("to: '/ban-do'")
    expect(indexVue).toContain("to: '/lich-trinh'")
    expect(indexVue).toContain("to: '/theo-mua'")
    expect(indexVue).toContain("to: '/danh-ba'")
  })

  it('enforces hover border feedback and reduced-motion guards on utility cards', () => {
    expect(homeCss).toMatch(/\.home-utility-card:hover\s*\{[^}]*border-color:\s*var\(--color-action\)/)
    expect(homeCss).toContain('@media (prefers-reduced-motion: reduce)')
  })
})
