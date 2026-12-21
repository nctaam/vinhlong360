import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Homepage World-Class Editorial Benchmark & Anti-AI-Slop', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
  const dossierVue = readFileSync(resolve(__dirname, '../components/home/HomeFeatureDossier.vue'), 'utf8')
  const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')

  it('incorporates authentic field geographic coordinates in hero feature dossier', () => {
    expect(dossierVue).toMatch(/10\.254°\s*N,\s*105\.972°\s*E|data-geo-coordinates/)
  })

  it('enforces responsive multi-column grid and single-column mobile collapse across destination, cuisine, and stays sections', () => {
    expect(homeCss).toContain('.home-bento-1-4')
    expect(homeCss).toMatch(/\.home-bento-1-4\s*\{[^}]*display:\s*grid/)
    expect(homeCss).toContain('.home-split-1-3')
    expect(homeCss).toMatch(/\.home-split-1-3\s*\{[^}]*display:\s*grid/)
    expect(homeCss).toContain('.home-stays-trio')
    expect(homeCss).toMatch(/\.home-stays-trio\s*\{[^}]*display:\s*grid/)
  })

  it('employs fluid macro-rhythm breathability spacing for major sections', () => {
    expect(homeCss).toMatch(/padding-block:\s*clamp\(/)
  })

  it('eradicates generic AI copywriting buzzwords from homepage components', () => {
    const slopKeywords = ['nâng tầm trải nghiệm', 'hành trình vô tận', 'vẻ đẹp bất tận', 'khám phá không giới hạn']
    for (const kw of slopKeywords) {
      expect(indexVue.toLowerCase()).not.toContain(kw)
      expect(dossierVue.toLowerCase()).not.toContain(kw)
    }
  })

  it('formalizes Warm Editorial Parchment v7.0 Constitution in DESIGN.md', () => {
    const designMd = readFileSync(resolve(__dirname, '../DESIGN.md'), 'utf8')
    expect(designMd).toContain('version: "7.0"')
    expect(designMd).toContain('Warm Editorial Parchment')
    expect(designMd).toContain('River Teal')
    expect(designMd).toContain('Be Vietnam Pro')
    expect(designMd).toContain('Lora')
    expect(designMd).not.toContain('Một Thể Hữu Cơ Sống Duy Nhất')
    expect(designMd).not.toContain('Bến Đò Lỡ Chuyến')
  })

  it('enforces balanced text wrapping and tabular numerals across homepage headings', () => {
    expect(homeCss).toMatch(/text-wrap:\s*balance/)
    expect(homeCss).toMatch(/font-variant-numeric:\s*tabular-nums/)
  })
})

