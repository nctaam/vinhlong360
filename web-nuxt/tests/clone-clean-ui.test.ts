import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

import { ACCESSIBILITY_STORAGE_KEY } from '../composables/useAccessibilityProfile'
import {
  SITE_URL,
  buildContactPageSchemaGraph,
  buildDirectorySchemaGraph,
  buildHomeSchemaGraph,
  buildOcopLedgerSchemaGraph,
  buildStayCatalogSchemaGraph,
  buildTourismCatalogSchemaGraph,
} from '../composables/useSeoHelpers'
import {
  PROVINCE_CONFIG,
  PROVINCE_EMERGENCY_HOTLINES,
  PROVINCE_SITE_URL,
  PROVINCE_STORAGE_PREFIX,
} from '../utils/provinceConfig'

const root = resolve(__dirname, '..')
const readSrc = (rel: string) => readFileSync(resolve(root, rel), 'utf8')

describe('Multi-Province Clone Clean UI & Schema Portability Gate', () => {
  it('binds storage keys and site origin strictly to active PROVINCE_CONFIG', () => {
    expect(ACCESSIBILITY_STORAGE_KEY.startsWith(`${PROVINCE_STORAGE_PREFIX}-`)).toBe(true)
    expect(SITE_URL).toBe(PROVINCE_SITE_URL)
  })

  it('emits active province metadata across schema builders with zero legacy bleed on non-VinhLong clones', () => {
    const graphs = [
      buildHomeSchemaGraph({ upcomingEvents: [] }),
      buildDirectorySchemaGraph({ totalWards: PROVINCE_CONFIG.identity.wardCount }),
      buildContactPageSchemaGraph(),
      buildOcopLedgerSchemaGraph({ items: [{ id: 'sp-1', name: 'Đặc sản mẫu', stars: 4 }] }),
      buildTourismCatalogSchemaGraph({ items: [{ id: 'dd-1', name: 'Điểm đến mẫu' }] }),
      buildStayCatalogSchemaGraph({ items: [{ id: 'st-1', name: 'Nhà vườn mẫu', place_name: PROVINCE_CONFIG.identity.provinceName }] }),
    ]

    for (const graph of graphs) {
      const json = JSON.stringify(graph)
      expect(json).toContain(PROVINCE_SITE_URL)
      expect(json).toContain(PROVINCE_CONFIG.identity.provinceName)
    }

    const dirJson = JSON.stringify(graphs[1])
    expect(dirJson).toContain(PROVINCE_CONFIG.identity.isoCode || 'VN')
    expect(JSON.stringify(graphs[4])).toContain(PROVINCE_CONFIG.bounds.spatialBox)
    expect(JSON.stringify(graphs[5])).toContain(PROVINCE_CONFIG.bounds.spatialBox)

    if (PROVINCE_CONFIG.identity.slug !== 'vinhlong360') {
      const forbidden = ['vinhlong360', 'Vĩnh Long', 'VN-49', '+84-270-', 'Bến Tre', 'Trà Vinh']
      for (const graph of graphs) {
        const json = JSON.stringify(graph)
        for (const term of forbidden) {
          expect(json, `Found legacy term "${term}" in cloned JSON-LD`).not.toContain(term)
        }
      }
    }
  })

  it('wires shell, area pages, maps, hotlines and adaptive 2-item home grids from PROVINCE_CONFIG', () => {
    const layoutSrc = readSrc('layouts/default.vue')
    expect(layoutSrc).toContain('PROVINCE_CONFIG.identity.provinceFullName')
    expect(layoutSrc).toContain('PROVINCE_CONFIG.areas.items.map')
    expect(layoutSrc).not.toContain('Tỉnh Vĩnh Long')
    expect(layoutSrc).not.toContain('vinhlong360-current-hour')

    const areaSrc = readSrc('pages/khu-vuc/[area].vue')
    expect(areaSrc).toContain('getProvinceAreaTone')
    expect(areaSrc).toContain('getProvinceAreaRgb')
    expect(areaSrc).toContain('PROVINCE_CANONICAL_AREA_SLUG')

    const mapSrc = readSrc('pages/ban-do.vue')
    expect(mapSrc).toContain('PROVINCE_MAP_CENTER')
    expect(mapSrc).toContain('PROVINCE_CONFIG.bounds.spatialBox')
    expect(mapSrc).not.toContain('9.8 105.8 10.4 106.7')

    const foodSrc = readSrc('pages/am-thuc.vue')
    expect(foodSrc).toContain('PROVINCE_CONFIG.home.culinaryTrail')
    expect(foodSrc).not.toContain('TỈNH VĨNH LONG')

    const culinaryGrid = readSrc('components/home/HomeCulinaryTrail.vue')
    expect(culinaryGrid).toContain(':data-count="SIGNATURE_DISHES.length"')
    expect(culinaryGrid).toContain('[data-count="2"]')

    const staysGrid = readSrc('components/home/HomeRiversideStays.vue')
    expect(staysGrid).toContain(':data-companion-count="companionStays.length"')
    expect(staysGrid).toContain('[data-companion-count="1"]')

    const offlineSrc = readSrc('components/OfflineTerroirPanel.vue')
    expect(offlineSrc).toContain('PROVINCE_EMERGENCY_HOTLINES')
    expect(offlineSrc).not.toContain('0270 3858 200')

    const pocketSrc = readSrc('components/PocketPassModal.vue')
    expect(pocketSrc).toContain('PROVINCE_EMERGENCY_HOTLINES')
    expect(pocketSrc).not.toContain('PASS-VL360-2026')

    expect(PROVINCE_EMERGENCY_HOTLINES.length).toBeGreaterThanOrEqual(3)
  })
})
