import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

function readSource(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('v12.1 simplified homepage hero multi-destination showcase', () => {
  const indexVue = readSource('pages/index.vue')
  const nocturneCss = readSource('assets/css/home-nocturne.css')

  it('keeps minimal 6-slide hero showcase without topbar chrome, nav buttons, or truncated descriptions', () => {
    expect(indexVue).toContain('hero_gallery')
    expect(indexVue).toContain('heroSlides')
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

  it('enforces large hero stage, compact horizontal thumbnail strip, mobile scroll-snap, and zero raw hex', () => {
    expect(nocturneCss).toContain('min-height: clamp(460px, 56vh, 540px);')
    expect(nocturneCss).toContain('.home-hero__rail')
    expect(nocturneCss).toContain('.home-hero__tile')
    expect(nocturneCss).toContain('grid-template-columns: repeat(6, minmax(0, 1fr));')
    expect(nocturneCss).toMatch(/\.home-hero__tile\s*\{[\s\S]*?flex-direction:\s*row;/)
    expect(nocturneCss).toMatch(/\.home-hero__tile-media\s*\{[\s\S]*?width:\s*48px;[\s\S]*?height:\s*36px;/)
    expect(nocturneCss).toContain('overflow-x: auto;')
    expect(nocturneCss).not.toContain('.home-hero__topbar')
    expect(nocturneCss).not.toContain('.home-hero__nav-btn')
    expect(nocturneCss).not.toMatch(/#[0-9a-fA-F]{3,8}\b/)
    expect(indexVue).not.toMatch(/#[0-9a-fA-F]{3,8}\b/)
  })
})
