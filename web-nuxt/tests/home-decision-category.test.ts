import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Home Decision Ledger and Category Index', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

  it('contains decision ledger hover styles and prunes dead category-index shadows', () => {
    expect(homeCss).toContain('.home-decision-ledger__link:hover')
    expect(homeCss).not.toContain('--shadow-card-hover')
  })

  it('enforces haptic active feedback and spring snap transitions on interactive ledger elements', () => {
    expect(homeCss).toContain('.home-decision-ledger__link:active')
    expect(homeCss).toContain('transform: scale(0.98)')
    expect(homeCss).toContain('cubic-bezier(0.16, 1, 0.3, 1)')
  })

  it('enforces focus-visible ring and tactile ergonomics on utility and decision links', () => {
    expect(homeCss).toMatch(/\.home-decision-ledger__link:focus-visible/)
  })
})

