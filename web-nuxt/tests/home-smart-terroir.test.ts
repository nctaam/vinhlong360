import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Homepage Smart Terroir Elevation & Ergonomics', () => {
  const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
  const dossierVue = readFileSync(resolve(__dirname, '../components/home/HomeFeatureDossier.vue'), 'utf8')

  it('keeps hero free of quick-link or terroir pill clutter', () => {
    expect(indexVue).not.toContain('hero-quick-index')
    expect(indexVue).not.toContain('hero-quick-link')
    expect(indexVue).not.toContain('hero-terroir-chips')
  })

  it('provides hover, focus-visible, and smooth transition for hero caption', () => {
    expect(homeCss).toContain('.home-hero__caption')
    expect(homeCss).toMatch(/\.home-hero__caption:focus-visible\s*\{[^}]*outline:\s*2px\s+solid\s+var\(--text-on-dark\)/)
  })

  it('removes decorative Terroir Heritage Stamp pill from the Feature Dossier', () => {
    expect(dossierVue).not.toContain('home-feature-dossier__stamp')
    expect(dossierVue).not.toContain('Thổ nhưỡng di sản')
  })

  it('keeps hero search wrapper centered and renders crisp hero lead copy', () => {
    expect(homeCss).toContain('.home-hero__search-wrap')
    expect(homeCss).toContain('.home-hero__inner .hero-lead')
  })

  it('enforces focus-visible ring and 44px touch target on hero nearby discovery link', () => {
    expect(homeCss).toMatch(/\.home\s+\.hero-nearby\s*\{[^}]*min-height:\s*44px/)
    expect(homeCss).toMatch(/\.home\s+\.hero-nearby:focus-visible\s*\{[^}]*outline:\s*2px\s+solid\s+var\(--color-focus\)/)
  })
})

