import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { trimSeasonEntity } from '../utils/ssrPayloadTrim'
type SeasonInput = Parameters<typeof trimSeasonEntity>[0]

const webRoot = resolve(import.meta.dirname, '..')
const repoRoot = resolve(webRoot, '..')

const readWeb = (relPath: string) => readFileSync(resolve(webRoot, relPath), 'utf8')
const readRepo = (relPath: string) => readFileSync(resolve(repoRoot, relPath), 'utf8')

describe('Wave v16 Integrity — DESIGN.md v8.0, Palette, GTM, SSR /theo-mua, Mobile Chat, Photo-First Cards & Curation', () => {
  it('locks DESIGN.md & web-nuxt/DESIGN.md to v8.0 and registers Lora as typography.editorial', () => {
    const rootDesign = readRepo('DESIGN.md')
    const webDesign = readWeb('DESIGN.md')
    expect(rootDesign).toContain('version: "8.0"')
    expect(webDesign).toContain('version: "8.0"')

    const registry = JSON.parse(readRepo('config/ui-token-registry.json'))
    expect(registry.typography?.editorial).toBe('Lora')
  })

  it('enforces Porcelain #FAFAF8 / Obsidian #0A0D0D / Deep River Teal #075562 / Mist Teal #6AC3CC in variables.css', () => {
    const vars = readWeb('assets/css/variables.css')
    expect(vars).toContain('#FAFAF8')
    expect(vars).toContain('#0A0D0D')
    expect(vars).toContain('#075562')
    expect(vars).toContain('#6AC3CC')
  })

  it('configures numeric tagPriority in nuxt.config.ts with gtm-datalayer strictly before gtm-loader', () => {
    const nuxtCfg = readWeb('nuxt.config.ts')
    const dataLayerMatch = nuxtCfg.match(/key:\s*'gtm-datalayer'[\s\S]{0,400}?tagPriority:\s*(\d+)/)
    const loaderMatch = nuxtCfg.match(/key:\s*'gtm-loader'[\s\S]{0,400}?tagPriority:\s*(\d+)/)
    expect(dataLayerMatch, 'gtm-datalayer must have numeric tagPriority').not.toBeNull()
    expect(loaderMatch, 'gtm-loader must have numeric tagPriority').not.toBeNull()
    expect(Number(dataLayerMatch![1])).toBeLessThan(Number(loaderMatch![1]))
  })

  it('keeps /theo-mua SSR payload compact via fields=card and tight trimSeasonEntity allowlist (< 120 KB on full data.json)', () => {
    const theoMua = readWeb('pages/theo-mua.vue')
    expect(theoMua).toContain('fields=card')
    expect(theoMua).toContain('trimSeasonEntity')

    const rawData = JSON.parse(readRepo('web/data.json'))
    const entities: SeasonInput[] = Array.isArray(rawData) ? rawData : (rawData.entities || [])
    expect(entities.length).toBeGreaterThan(100)
    const seasonal = entities.filter((item: any) => item?.season && Array.isArray(item.season.months) && item.season.months.length > 0)
    const sample = seasonal.length > 0 ? seasonal.slice(0, 200) : entities.slice(0, 200)
    const rawBytes = Buffer.byteLength(JSON.stringify(sample), 'utf8')
    const trimmed = sample.map(item => trimSeasonEntity(item))
    const bytes = Buffer.byteLength(JSON.stringify(trimmed), 'utf8')
    expect(bytes).toBeLessThan(120 * 1024)
    expect(bytes).toBeLessThan(rawBytes * 0.4)
    expect(trimmed[0]).not.toHaveProperty('description')
    expect(trimmed[0]).not.toHaveProperty('sources')
    expect(trimmed[0]).not.toHaveProperty('reviews')
  })

  it('hides .chat-fab on mobile calendar views (<= 820px) and exposes "Hỏi đáp Vĩnh Long" launcher in default layout', () => {
    const baseCss = readWeb('assets/css/base.css')
    expect(baseCss).toMatch(/@media\s*\(max-width:\s*820px\)\s*\{[\s\S]*?\.lvn-cal[\s\S]*?\.chat-fab[\s\S]*?display:\s*none/)
    const defaultLayout = readWeb('layouts/default.vue')
    expect(defaultLayout).toContain('Hỏi đáp Vĩnh Long')
  })

  it('keeps EntityCard.vue photo-first (no .card-tag overlay or "Chi tiết →") while preserving sr-only ImageDisclosure & aria-describedby', () => {
    const entityCard = readWeb('components/EntityCard.vue')
    expect(entityCard).not.toContain('class="card-tag"')
    expect(entityCard).not.toContain('Chi tiết →')
    expect(entityCard).toContain('class="sr-only"')
    expect(entityCard).toContain('<ImageDisclosure')
    expect(entityCard).toContain('aria-describedby')
  })

  it('removes drop-cap on detail page, places trust panel after facts, and excludes lo-gach-mang-thit from homepage visual pool', () => {
    const detailCss = readWeb('assets/css/detail.css')
    expect(detailCss).not.toContain('.lead::first-letter')

    const detailVue = readWeb('pages/dia-diem/[id].vue')
    const factsIdx = detailVue.indexOf('data-detail-region="facts"')
    const trustIdx = detailVue.indexOf('data-entity-trust-panel')
    expect(factsIdx).toBeGreaterThan(-1)
    expect(trustIdx).toBeGreaterThan(factsIdx)

    const publicApi = readRepo('agent/public_api.py')
    const excludeBlock = publicApi.match(/_HOMEPAGE_VISUAL_EXCLUDE_IDS\s*=\s*[\s\S]*?\}/)?.[0] || ''
    expect(excludeBlock).toContain('lo-gach-mang-thit')
  })
})
