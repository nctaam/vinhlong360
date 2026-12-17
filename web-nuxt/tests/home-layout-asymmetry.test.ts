import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Homepage Editorial Layout Asymmetry & Terroir Craft', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

  it('prunes orphaned river divider and enforces responsive desktop layout grids', () => {
    expect(homeCss).not.toContain('home-river-divider')
    expect(homeCss).toContain('.home-bento-1-5')
    expect(homeCss).toContain('.home-split-1-3')
    expect(homeCss).toContain('.home-products-grid')
    expect(homeCss).toContain('.home-stays-lead-grid')
    expect(homeCss).toContain('.home-hub-grid')
  })

  it('preserves clean token discipline without AI SaaS neon purples or cyan', () => {
    expect(homeCss).not.toMatch(/#a855f7|#8b5cf6|#00f0ff/i)
  })
})
