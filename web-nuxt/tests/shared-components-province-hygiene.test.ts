// @vitest-environment node
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const appRoot = resolve(import.meta.dirname, '..')

const PARAMETERIZED_COMPONENTS = [
  'components/AISearchAssist.vue',
  'components/AuthModal.vue',
  'components/SearchDrawer.vue',
  'components/cases/CorrectionIntakeForm.vue',
  'components/community/CommunitySidebar.vue',
  'components/community/CommunityAlmanacMasthead.vue',
]

describe('Wave 10B: shared UI components province-config hygiene', () => {
  it.each(PARAMETERIZED_COMPONENTS)('%s imports PROVINCE_CONFIG', (relPath) => {
    const src = readFileSync(resolve(appRoot, relPath), 'utf8')
    expect(src).toContain('PROVINCE_CONFIG')
  })

  it('AISearchAssist uses PROVINCE_CONFIG in query prompt without hardcoded Vĩnh Long', () => {
    const src = readFileSync(resolve(appRoot, 'components/AISearchAssist.vue'), 'utf8')
    expect(src).not.toContain('Vĩnh Long')
  })

  it('AuthModal uses PROVINCE_CONFIG brand tokens instead of Vinhlong360/vinhlong360', () => {
    const src = readFileSync(resolve(appRoot, 'components/AuthModal.vue'), 'utf8')
    expect(src).not.toContain('Vinhlong360')
    expect(src).not.toContain('vinhlong360')
  })

  it('CorrectionIntakeForm uses PROVINCE_CONFIG brand token cleanly', () => {
    const src = readFileSync(resolve(appRoot, 'components/cases/CorrectionIntakeForm.vue'), 'utf8')
    expect(src).not.toContain('vinhlong360')
  })

  it('CommunitySidebar & CommunityAlmanacMasthead use PROVINCE_CONFIG tokens cleanly', () => {
    const sidebar = readFileSync(resolve(appRoot, 'components/community/CommunitySidebar.vue'), 'utf8')
    const masthead = readFileSync(resolve(appRoot, 'components/community/CommunityAlmanacMasthead.vue'), 'utf8')
    expect(sidebar).not.toContain('vinhlong360')
    expect(sidebar).not.toContain('Vĩnh Long')
    expect(masthead).not.toContain('vinhlong360')
    expect(masthead).not.toContain('VĨNH LONG')
  })

  it('SearchDrawer replaces Toàn tỉnh Vĩnh Long with PROVINCE_CONFIG.identity.provinceName', () => {
    const src = readFileSync(resolve(appRoot, 'components/SearchDrawer.vue'), 'utf8')
    expect(src).not.toContain('Toàn tỉnh Vĩnh Long')
  })
})
