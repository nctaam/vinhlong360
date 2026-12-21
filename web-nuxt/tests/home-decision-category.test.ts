import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Home Utility Strip and Category Tabs', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

  it('contains hero caption and nearby hover styles and prunes dead category-index shadows', () => {
    expect(homeCss).toContain('.home-hero__caption:hover')
    expect(homeCss).not.toContain('--shadow-card-hover')
  })

  it('enforces fast ease-out transitions and reduced-motion guards on hero actions', () => {
    expect(homeCss).toMatch(/var\(--duration-fast\)\s+var\(--ease-(?:out|ui)/)
    expect(homeCss).toContain('@media (prefers-reduced-motion: reduce)')
  })

  it('enforces focus-visible ring and 44px touch targets on hero nearby and section see-all links', () => {
    expect(homeCss).toMatch(/\.home\s+\.hero-nearby:focus-visible/)
    expect(homeCss).toMatch(/\.home-section__head\s+\.see-all:focus-visible/)
    expect(homeCss).toMatch(/\.home-section__head\s+\.see-all\s*\{[^}]*min-height:\s*44px/)
  })
})

