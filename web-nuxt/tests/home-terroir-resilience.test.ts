import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Mekong Terroir Resilience & Recovery State Integrity', () => {
  it('elevates degraded recovery state with cultural riverside motif and tactile retry control', () => {
    const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')
    const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
    expect(indexVue).toContain('Đang cập nhật dữ liệu')
    expect(indexVue).toMatch(/refreshHome\(\)/)
    expect(homeCss).toMatch(/\[data-home-section="recovery"\]/)
  })
})

