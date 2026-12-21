import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('UI Tokens - Elevation & Tactile Depth (DESIGN.md v8.0)', () => {
  const css = readFileSync(resolve(__dirname, '../assets/css/variables.css'), 'utf8')
  const darkCss = readFileSync(resolve(__dirname, '../assets/css/dark-overrides.css'), 'utf8')

  it('defines canonical elevation and 4-tier semantic radius tokens in variables.css', () => {
    expect(css).toContain('--shadow-sm:')
    expect(css).toContain('--shadow-lg:')
    expect(css).toContain('--radius-control:')
    expect(css).toContain('--radius-surface:')
    expect(css).toContain('--radius-sheet:')
    expect(css).toContain('--radius-pill:')
  })

  it('keeps dark-overrides.css free of deprecated card-shadow aliases', () => {
    expect(darkCss).not.toContain('--shadow-card-ambient:')
    expect(darkCss).not.toContain('--shadow-card-hover:')
  })
})
