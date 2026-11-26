// @vitest-environment node
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const root = resolve(process.cwd())
const doc = (rel: string) => readFileSync(resolve(root, rel), 'utf8')

describe('Wave 15 Smart Planner UI, Home Upgrades & Cmd+K Contract', () => {
  const newFiles = [
    'components/planner/PlannerSmartStudio.vue',
    'components/planner/PlannerSmartStopCard.vue',
    'components/planner/PlannerLiveTripBar.vue',
    'components/planner/PlannerSmartInsights.vue',
    'components/planner/PlannerStopPickerModal.vue',
    'components/home/HomeQuickStatsStrip.vue',
  ]

  it('prohibits unauthorized raw hex colors and banned sparkle patterns across new UI components', () => {
    const rawHexRegex = /(?<![&w-])#(?!b95f38\b)[0-9a-fA-F]{3,8}\b/g
    for (const rel of newFiles) {
      const content = doc(rel)
      expect(content).not.toMatch(/name=["']sparkles?["']/)
      const styleMatch = content.match(/<style[^>]*>([\s\S]*?)<\/style>/)
      if (styleMatch?.[1]) {
        const hexes = (styleMatch[1].match(rawHexRegex) || []).filter(h => h !== '#fff' && h !== '#ffffff')
        expect(hexes, `Unauthorized hex in ${rel}`).toEqual([])
      }
    }
  })

  it('unifies /lich-trinh with Builder and Curated Samples tabs plus customize action on ItineraryCard', () => {
    const lichTrinh = doc('pages/lich-trinh/index.vue')
    const itinCard = doc('components/ItineraryCard.vue')
    expect(lichTrinh).toContain('<PlannerSmartStudio')
    expect(lichTrinh).toContain('Tự lập lịch trình')
    expect(lichTrinh).toContain('Lộ trình mẫu')
    expect(lichTrinh).toContain('handleCustomizeItinerary')
    expect(itinCard).toContain('Đưa lên tùy chỉnh')
  })

  it('adds HomeQuickStatsStrip, showcase category tabs, and Cmd+K search shortcut cleanly', () => {
    const indexVue = doc('pages/index.vue')
    const showcase = doc('components/home/HomeCuratedShowcase.vue')
    const layoutVue = doc('layouts/default.vue')
    expect(indexVue).toContain('<HomeQuickStatsStrip')
    expect(showcase).toContain('SHOWCASE_TABS')
    expect(showcase).toContain('selectShowcaseTab')
    expect(layoutVue).toContain('shortcut-hint="⌘K"')
    expect(layoutVue).toContain("e.key.toLowerCase() === 'k'")
  })
})
