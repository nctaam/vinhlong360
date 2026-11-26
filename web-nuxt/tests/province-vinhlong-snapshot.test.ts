// @vitest-environment node

import { describe, expect, it } from 'vitest'

import {
  PROVINCE_AREA_META,
  PROVINCE_CONFIG,
  PROVINCE_CURRENT_ALIASES,
} from '../utils/provinceConfig'

describe('Vinh Long production province snapshot', () => {
  it('matches canonical Vinh Long metadata and tri-region area set', () => {
    expect(PROVINCE_CONFIG.schemaVersion).toBe(1)
    expect(PROVINCE_CONFIG.identity.slug).toBe('vinhlong360')
    expect(PROVINCE_CONFIG.identity.domain).toBe('vinhlong360.vn')
    expect(PROVINCE_CONFIG.identity.siteUrl).toBe('https://vinhlong360.vn')
    expect(PROVINCE_CONFIG.areas.items).toHaveLength(3)
    expect(PROVINCE_CURRENT_ALIASES.has('vinh-long')).toBe(true)
    expect(PROVINCE_CURRENT_ALIASES.has('ben-tre')).toBe(true)
    expect(PROVINCE_CURRENT_ALIASES.has('tra-vinh')).toBe(true)
    expect(PROVINCE_AREA_META['lien-vung']?.name).toBe('Liên vùng')
  })
})
