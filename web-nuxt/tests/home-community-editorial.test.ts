import { describe, it, expect } from 'vitest'
import { existsSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Community Feed Editorial Field Notes Craft', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

  it('pruned orphaned HomeCommunityFeed component in Wave v16', () => {
    expect(existsSync(resolve(__dirname, '../components/home/HomeCommunityFeed.vue'))).toBe(false)
  })

  it('uses clean utility sans typography and subtle hairline borders on homepage sections', () => {
    expect(homeCss).toContain('var(--font-sans)')
    expect(homeCss).toContain('var(--color-border)')
  })

  it('enforces focus-visible rings on homepage interactive hero caption and section links', () => {
    expect(homeCss).toMatch(/\.home-hero__caption:focus-visible/)
    expect(homeCss).toMatch(/\.home-section__head\s+\.see-all:focus-visible/)
  })

  it('prunes legacy community seed card CSS and uses clean utility border-radius tokens', () => {
    expect(homeCss).not.toContain('.community-seed-card')
    expect(homeCss).toContain('var(--radius-surface)')
    expect(homeCss).toContain('outline: 2px solid var(--color-focus)')
  })
})
