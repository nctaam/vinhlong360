import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Mekong Terroir Resilience & Recovery State Integrity', () => {
  it('elevates degraded recovery state with clean utility fallback and retry control', () => {
    const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')
    expect(indexVue).toContain('Không thể tải dữ liệu')
    expect(indexVue).toMatch(/refreshHome\(\)/)
    expect(indexVue).toContain('data-home-section="recovery"')
  })
})

