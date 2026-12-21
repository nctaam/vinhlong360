// @ts-nocheck
// @vitest-environment node
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { resolve, join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { PROVINCE_CONFIG } from '../utils/provinceConfig'

const webNuxt = resolve(__dirname, '..')

const files = {
  index: resolve(webNuxt, 'pages/index.vue'),
  homeNocturneCss: resolve(webNuxt, 'assets/css/home-nocturne.css'),
  baseCss: resolve(webNuxt, 'assets/css/base.css'),
  variablesCss: resolve(webNuxt, 'assets/css/variables.css'),
}

const indexContent = readFileSync(files.index, 'utf8')
const homeNocturneCss = readFileSync(files.homeNocturneCss, 'utf8')
const baseCss = readFileSync(files.baseCss, 'utf8')
const variablesCss = readFileSync(files.variablesCss, 'utf8')

describe('Challenger M3: Empirical Adversarial Stress Verification Suite', () => {
  // ─── STRESS TEST 1: Touch Targets on Interactive Elements (>= 44x44px) ───
  describe('Stress Test 1: Touch Targets on Interactive Elements (>= 44x44px)', () => {
    it('defines global --touch-min >= 44px in variables.css and enforces it in base.css', () => {
      const match = variablesCss.match(/--touch-min:\s*(\d+)px;/)
      expect(match).not.toBeNull()
      expect(parseInt(match![1], 10)).toBeGreaterThanOrEqual(44)
      expect(baseCss).toContain(':where(a[href], button, [role="button"], input:not([type="hidden"]), select, textarea, summary) { min-height: var(--touch-min); }')
    })

    it('enforces min-height >= 44px on pages/index.vue hero caption, nearby action, and section see-all links', () => {
      const seeAllMatch = homeNocturneCss.match(/\.home-section__head\s+\.see-all\s*\{[\s\S]*?min-height:\s*(\d+)px;/)
      expect(seeAllMatch).not.toBeNull()
      expect(parseInt(seeAllMatch![1], 10)).toBeGreaterThanOrEqual(44)

      const captionMatch = homeNocturneCss.match(/\.home-hero__caption\s*\{[\s\S]*?min-height:\s*(\d+)px;/)
      expect(captionMatch).not.toBeNull()
      expect(parseInt(captionMatch![1], 10)).toBeGreaterThanOrEqual(44)

      const heroNearbyMatch = homeNocturneCss.match(/\.home\s+\.hero-nearby\s*\{[\s\S]*?min-height:\s*(\d+)px;/)
      expect(heroNearbyMatch).not.toBeNull()
      expect(parseInt(heroNearbyMatch![1], 10)).toBeGreaterThanOrEqual(44)
    })
  })

  // ─── STRESS TEST 3: Description Lengths Across All Cards (<= 120 chars / 2 lines) ───
  describe('Stress Test 3: Description Lengths Across All Cards', () => {
    it('verifies curated showcase lead description and satellite summaries in config are <= 120 chars', () => {
      expect(PROVINCE_CONFIG.home.curatedShowcase.lead.desc.length).toBeLessThanOrEqual(120)

      const satSummaries = PROVINCE_CONFIG.home.curatedShowcase.satellites.map(s => s.summary)
      expect(satSummaries.length).toBe(4)
      for (const s of satSummaries) {
        expect(s.length).toBeLessThanOrEqual(120)
      }
    })
  })

  // ─── STRESS TEST 4: Clean Utility Search-First Hero (No Tidal or Pill Clutter) ───
  describe('Stress Test 4: Clean Utility Search-First Hero (No Tidal or Pill Clutter)', () => {
    it('verifies pages/index.vue hero uses Search-First Clean Utility layout without tidal or quick-link pill clutter', () => {
      expect(indexContent).not.toContain('hero-cognitive-chip--tide')
      expect(indexContent).toContain('home-hero__search-wrap')
      expect(indexContent).not.toContain('hero-quick-index')
    })
  })


  // ─── STRESS TEST 6: Prohibited Generic AI Slop Phrases ───
  describe('Stress Test 6: Prohibited Generic AI Slop Phrases', () => {
    const prohibitedPhrases = [
      'nâng tầm trải nghiệm',
      'hành trình vô tận',
      'vẻ đẹp bất tận',
      'khám phá không giới hạn',
      'trải nghiệm phong phú',
      'bứt phá mọi giới hạn',
      'tinh hoa hội tụ',
      'bản giao hưởng',
      'chạm vào cảm xúc',
      'đánh thức mọi giác quan',
    ]

    const components = [
      { name: 'pages/index.vue', content: indexContent },
    ]

    for (const comp of components) {
      it(`verifies ${comp.name} is free of AI slop phrases and sparkles`, () => {
        const lower = comp.content.toLowerCase()
        for (const p of prohibitedPhrases) {
          expect(lower).not.toContain(p)
        }
        expect(comp.content).not.toMatch(/name=["']sparkles?["']|icon-name=["']sparkles?["']|auto_awesome/i)
      })
    }
  })

  // ─── STRESS TEST 7: Zero Audio/Video Autoplay Elements ───
  describe('Stress Test 7: Zero Audio/Video Autoplay Elements', () => {
    it('verifies 0 <audio>, 0 <video>, 0 autoplay, and 0 new Audio() across application source', () => {
      const audioRegex = /<audio\b/i
      const videoRegex = /<video\b/i
      const autoplayRegex = /\bautoplay\b/i
      const newAudioRegex = /new\s+Audio\s*\(/i

      function scan(dir: string): { file: string; type: string }[] {
        let violations: { file: string; type: string }[] = []
        const list = readdirSync(dir)
        for (const item of list) {
          if (['node_modules', '.nuxt', '.output', 'dist', '.git', 'tests', 'scripts'].includes(item)) continue
          const fullPath = join(dir, item)
          const stat = statSync(fullPath)
          if (stat.isDirectory()) {
            violations = violations.concat(scan(fullPath))
          } else if (/\.(vue|ts|js|mjs|html)$/.test(item)) {
            const src = readFileSync(fullPath, 'utf8')
            if (audioRegex.test(src)) violations.push({ file: fullPath, type: '<audio>' })
            if (videoRegex.test(src)) violations.push({ file: fullPath, type: '<video>' })
            if (autoplayRegex.test(src)) violations.push({ file: fullPath, type: 'autoplay' })
            if (newAudioRegex.test(src)) violations.push({ file: fullPath, type: 'new Audio()' })
          }
        }
        return violations
      }

      const violations = scan(webNuxt)
      expect(violations).toEqual([])
    })
  })

  // ─── STRESS TEST 8: Zero Raw Hex Colors (#...) in Newly Edited Components ───
  describe('Stress Test 8: Zero Raw Hex Colors (#...) in Newly Edited Components', () => {
    it('verifies zero raw hex colors across newly edited components', () => {
      const hexPattern = /#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b/g
      const components = [
        { name: 'pages/index.vue', content: indexContent },
      ]

      for (const comp of components) {
        const matches = comp.content.match(hexPattern) || []
        expect(matches, `${comp.name} contains raw hex colors: ${matches.join(', ')}`).toEqual([])
      }
    })
  })
})
