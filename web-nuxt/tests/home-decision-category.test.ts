import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Home Utility Strip and Category Tabs', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

  it('contains utility card hover styles and prunes dead category-index shadows', () => {
    expect(homeCss).toContain('.home-utility-card:hover')
    expect(homeCss).not.toContain('--shadow-card-hover')
  })

  it('enforces fast ease-out transitions and reduced-motion guards on utility cards', () => {
    expect(homeCss).toContain('var(--duration-fast) var(--ease-out)')
    expect(homeCss).toContain('@media (prefers-reduced-motion: reduce)')
  })

  it('enforces focus-visible ring and 44px touch targets on utility links and category tabs', () => {
    expect(homeCss).toMatch(/\.home-utility-card:focus-visible/)
    expect(homeCss).toMatch(/\.home-tab:focus-visible/)
    expect(homeCss).toMatch(/\.home-utility-card\s*\{[^}]*min-height:\s*44px/)
  })
})

