import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('National OCOP Gold Book Craft & Security Texture', () => {
  const ocopVue = readFileSync(resolve(__dirname, '../pages/ocop.vue'), 'utf8')

  it('eliminates decorative guilloche overlay and skeuomorphic wax seal in favor of minimalist typography', () => {
    expect(ocopVue).not.toContain('guilloche-texture')
    expect(ocopVue).not.toContain('wax-seal')
    expect(ocopVue).not.toContain('.guilloche-texture')
    expect(ocopVue).not.toContain('.wax-seal')
  })

  it('uses unified Clean Utility sticky filter bar with accessible star-rank selector', () => {
    const shellVue = readFileSync(resolve(__dirname, '../components/CatalogPageShell.vue'), 'utf8')
    expect(ocopVue).toContain('<CatalogPageShell')
    expect(shellVue).toContain('catalog-sticky-bar')
    expect(ocopVue).toContain('ocopMinStar')
    expect(ocopVue).not.toContain('class="block reveal star-jump"')
  })

  it('strictly prohibits raw star emojis in the OCOP template', () => {
    expect(ocopVue).not.toMatch(/[⭐★☆]/)
    expect(ocopVue).toContain('starFilterOptions')
  })
})
