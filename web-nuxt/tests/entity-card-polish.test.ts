import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('EntityCard Polish', () => {
  const cardsCss = readFileSync(resolve(__dirname, '../assets/css/cards.css'), 'utf8')

  it('applies Clean Utility surface radius and hairline border hover to entity cards', () => {
    expect(cardsCss).toContain('var(--radius-surface)')
    expect(cardsCss).toContain('var(--color-border)')
    expect(cardsCss).toContain('var(--color-action)')
  })
})
