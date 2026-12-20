import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

function readSource(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('v12 homepage hero multi-destination showcase', () => {
  const indexVue = readSource('pages/index.vue')
  const nocturneCss = readSource('assets/css/home-nocturne.css')

  it('exposes multi-slide hero gallery wired to backend hero_gallery with accessible controls', () => {
    expect(indexVue).toContain('hero_gallery')
    expect(indexVue).toContain('heroSlides')
    expect(indexVue).toContain('class="home-hero__rail"')
    expect(indexVue).toContain('home-hero__tile')
    expect(indexVue).toContain(':aria-pressed="idx === activeHeroIndex"')
    expect(indexVue).toContain('home-hero__nav-btn')
    expect(indexVue).toContain('aria-label="Điểm đến trước"')
    expect(indexVue).toContain('aria-label="Điểm đến tiếp theo"')
    expect(indexVue).toContain('class="home-hero__caption"')
    expect(indexVue).toContain('Di tích, món ngon, đặc sản OCOP và nơi lưu trú khắp 124 xã, phường tỉnh Vĩnh Long.')
  })

  it('enforces taller layered hero stage, 6-tile rail, touch targets, mobile scroll-snap, and zero raw hex', () => {
    expect(nocturneCss).toContain('min-height: clamp(520px, 68vh, 640px);')
    expect(nocturneCss).toContain('.home-hero__rail')
    expect(nocturneCss).toContain('.home-hero__tile')
    expect(nocturneCss).toContain('grid-template-columns: repeat(6, minmax(0, 1fr));')
    expect(nocturneCss).toMatch(/\.home-hero__nav-btn\s*\{[\s\S]*?min-height:\s*44px;/)
    expect(nocturneCss).toMatch(/\.home-hero__tile\s*\{[\s\S]*?min-height:\s*44px;/)
    expect(nocturneCss).toContain('overflow-x: auto;')
    expect(nocturneCss).not.toMatch(/#[0-9a-fA-F]{3,8}\b/)
    expect(indexVue).not.toMatch(/#[0-9a-fA-F]{3,8}\b/)
  })
})
