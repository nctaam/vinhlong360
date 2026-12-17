import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Typography Anti-Slop & Editorial Constitution Verification', () => {
  const root = resolve(__dirname, '..')
  const nuxtConfig = readFileSync(resolve(root, 'nuxt.config.ts'), 'utf8')
  const variablesCss = readFileSync(resolve(root, 'assets/css/variables.css'), 'utf8')

  it('declares Be Vietnam Pro and Lora in @nuxt/fonts configuration and omits Fraunces', () => {
    expect(nuxtConfig).toMatch(/\{\s*name:\s*'Be Vietnam Pro',\s*provider:\s*'google'\s*\}/)
    expect(nuxtConfig).toMatch(/\{\s*name:\s*'Lora',\s*provider:\s*'google'/)
    expect(nuxtConfig).not.toContain("'Fraunces'")
  })

  it('enforces dual-font Lora + Be Vietnam Pro tokens in variables.css (DESIGN.md v6.0)', () => {
    expect(variablesCss).toMatch(/--font-sans:\s*'Be Vietnam Pro'/)
    expect(variablesCss).toMatch(/--font-serif:\s*'Lora'/)
    expect(variablesCss).toMatch(/--font-editorial:\s*var\(--font-serif\)/)
  })

  it('strictly bans Times New Roman from typography variables', () => {
    expect(variablesCss).not.toContain('Times New Roman')
  })
})
