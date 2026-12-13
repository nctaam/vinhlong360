import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('OCOP Ledger & AEO Plaque Visual Polish', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
  const catalogCss = readFileSync(resolve(__dirname, '../assets/css/catalog.css'), 'utf8')
  const ocopVue = readFileSync(resolve(__dirname, '../pages/ocop.vue'), 'utf8')

  it('keeps catalog AEO plaque styles while dead homepage OCOP ledger CSS is pruned', () => {
    expect(homeCss).not.toContain('home-ocop__frame')
    expect(catalogCss).toContain('catalog-aeo-plaque')
  })

  it('keeps pages/ocop.vue and home-nocturne.css free of decorative wax seal and homepage tier bloat', () => {
    expect(ocopVue).not.toContain('.wax-seal')
    expect(homeCss).not.toContain('.home-ocop__tier')
  })
})
