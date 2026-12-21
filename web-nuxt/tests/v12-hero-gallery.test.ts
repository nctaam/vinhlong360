import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

function readSource(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('v12.1 / v16 simplified homepage hero multi-destination showcase', () => {
  const indexVue = readSource('pages/index.vue')
  const nocturneCss = readSource('assets/css/home-nocturne.css')

  it('keeps minimal 6-slide hero showcase with editorial bar and without topbar chrome or truncated descriptions', () => {
    expect(indexVue).toContain('hero_gallery')
    expect(indexVue).toContain('heroSlides')
    expect(indexVue).toContain('class="home-hero__editorial-bar"')
    expect(indexVue).toContain('class="home-hero__rail"')
    expect(indexVue).toContain('home-hero__tile')
    expect(indexVue).toContain(':aria-pressed="idx === activeHeroIndex"')
    expect(indexVue).toContain('class="home-hero__caption"')
    expect(indexVue).toContain('Di tích, món ngon, đặc sản OCOP và nơi lưu trú khắp 124 xã, phường tỉnh Vĩnh Long.')
    expect(indexVue).not.toContain('home-hero__topbar')
    expect(indexVue).not.toContain('home-hero__nav-btn')
    expect(indexVue).not.toContain('home-hero__caption-desc')
    expect(indexVue).not.toContain('home-hero__tile-place')
  })

  it('enforces large hero stage, seamless editorial bar, horizontal slide selector, and zero raw hex', () => {
    expect(nocturneCss).toContain('min-height: clamp(500px, 64vh, 620px);')
    expect(nocturneCss).toContain('.home-hero__editorial-bar')
    expect(nocturneCss).toContain('.home-hero__rail')
    expect(nocturneCss).toContain('.home-hero__tile')
    expect(nocturneCss).not.toContain('.home-hero__topbar')
    expect(nocturneCss).not.toContain('.home-hero__nav-btn')
    expect(nocturneCss).not.toMatch(/#[0-9a-fA-F]{3,8}\b/)
    expect(indexVue).not.toMatch(/#[0-9a-fA-F]{3,8}\b/)
  })
})
