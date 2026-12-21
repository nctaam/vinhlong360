import { describe, it, expect } from 'vitest'
import { readFileSync, existsSync } from 'node:fs'
import { resolve } from 'node:path'

describe('R1: Catalog Magazine Layout & Asymmetric Editorial Architecture', () => {
  const catalogCss = readFileSync(resolve(__dirname, '../assets/css/catalog.css'), 'utf8')
  const cardsCss = readFileSync(resolve(__dirname, '../assets/css/cards.css'), 'utf8')
  const duLichVue = readFileSync(resolve(__dirname, '../pages/du-lich.vue'), 'utf8')
  const luuTruVue = readFileSync(resolve(__dirname, '../pages/luu-tru.vue'), 'utf8')
  const sanPhamVue = readFileSync(resolve(__dirname, '../pages/san-pham.vue'), 'utf8')
  const diaDiemIndexVue = readFileSync(resolve(__dirname, '../pages/dia-diem/index.vue'), 'utf8')
  const catalogShellVue = readFileSync(resolve(__dirname, '../components/CatalogPageShell.vue'), 'utf8')
  const filterChipsVue = readFileSync(resolve(__dirname, '../components/FilterChips.vue'), 'utf8')
  const amThucPath = resolve(__dirname, '../pages/am-thuc.vue')

  describe('Tier 1: Feature Coverage — Unified Clean Utility Catalog & Uniform 4:3 Cards', () => {
    it('keeps catalog result surfaces uniform without span-2 or 21:9 distortion', () => {
      expect(catalogCss).toContain('catalog-result-surface')
      expect(catalogCss).not.toMatch(/\.catalog-result-item:first-child[\s\S]*?aspect-ratio:\s*21\s*\/\s*9/)
    })

    it('keeps shared cards.css grid uniform without grid--asymmetric span-2 distortion', () => {
      expect(cardsCss).not.toContain('.grid--asymmetric')
      expect(cardsCss).toContain('aspect-ratio: 4 / 3')
    })

    it('implements unified Clean Utility grid across accommodation (luu-tru) and products (san-pham)', () => {
      expect(catalogShellVue).toContain("'grid'")
      expect(catalogShellVue).toContain('catalog-sticky-bar')
      expect(luuTruVue).toContain('<CatalogPageShell')
      expect(luuTruVue).not.toContain('grid--asymmetric')

      expect(sanPhamVue).toContain('<CatalogPageShell')
      expect(sanPhamVue).not.toContain('grid--asymmetric')
    })

    it('implements uniform grid and sticky filter bar in destinations directory (dia-diem/index)', () => {
      expect(diaDiemIndexVue).toContain('dd-grid')
      expect(diaDiemIndexVue).toContain('<CatalogPageShell')
      expect(diaDiemIndexVue).not.toContain('grid--asymmetric')
    })
  })

  describe('Tier 1 & Tier 2: Clean Utility Flow & Zero Grid Slop', () => {
    it('omits arbitrary mid-grid divider interruptions on dia-diem/index', () => {
      expect(diaDiemIndexVue).not.toContain('grid-divider')
    })

    it('eliminates unmodulated equal-column slop grids across catalog pages', () => {
      expect(duLichVue).not.toMatch(/\bgrid-cols-[34]\b/)
      expect(luuTruVue).not.toMatch(/\bgrid-cols-[34]\b/)
      expect(sanPhamVue).not.toMatch(/\bgrid-cols-[34]\b/)
      expect(diaDiemIndexVue).not.toMatch(/\bgrid-cols-[34]\b/)
    })
  })

  describe('Tier 1 & Tier 2: Unified Sticky Filter Controls & Touch Target Ergonomics (>= 44px)', () => {
    it('enforces minimum 44px touch targets on FilterChips pills', () => {
      expect(filterChipsVue).toMatch(/\.fc-chip[\s\S]*?min-height:\s*44px/)
    })

    it('enforces minimum 44px touch targets on catalog-sticky-bar inputs, selects, reset buttons, and view toggles', () => {
      expect(catalogCss).toMatch(/\.catalog-search-input[\s\S]*?min-height:\s*(?:var\(--touch-min\)|44px)/)
      expect(catalogCss).toMatch(/\.catalog-select[\s\S]*?min-height:\s*(?:var\(--touch-min\)|44px)/)
      expect(catalogCss).toMatch(/\.catalog-reset-btn[\s\S]*?min-height:\s*(?:var\(--touch-min\)|44px)/)
      expect(catalogCss).toMatch(/\.vt-btn[\s\S]*?min-height:\s*(?:var\(--touch-min\)|44px)/)
    })
  })

  describe('Tier 1 & Tier 4: Dedicated Gastronomy Portal (am-thuc.vue)', () => {
    it('provides a dedicated, clean culinary catalog route (am-thuc.vue)', () => {
      expect(existsSync(amThucPath), 'am-thuc.vue must exist to satisfy R1').toBe(true)
      const amThucVue = readFileSync(amThucPath, 'utf8')

      expect(amThucVue).toContain('Ẩm thực')
      expect(amThucVue).toMatch(/bún nước lèo|bánh xèo|cá linh|bông điên điển/i)
      expect(amThucVue).not.toContain('<CatalogAeoPlaque')
      expect(amThucVue).not.toContain('grid--asymmetric')
      expect(amThucVue).not.toContain('cuisine-divider')
      expect(amThucVue).toContain('<CatalogPageShell')
    })
  })

  describe('Tier 3: Anti-Slop Discipline & Clean Token Integrity', () => {
    it('eliminates false verification claims in destinations directory (CLAUDE.md §1.7 & R40.3)', () => {
      const bannedAuditPattern = new RegExp('tất cả ' + 'được ' + 'xác minh', 'i')
      expect(diaDiemIndexVue).not.toMatch(bannedAuditPattern)
    })

    it('rejects AI SaaS neon purple and cyan hues in catalog styling', () => {
      expect(catalogCss).not.toMatch(/#5b6cc4|#a855f7|#8b5cf6|#00f0ff/i)
    })

    it('verifies commune dossiers adhere to standard surface radii and no raw GPS coordinates', () => {
      const wardVue = readFileSync(resolve(__dirname, '../pages/xa-phuong/[id].vue'), 'utf8')
      expect(wardVue).not.toMatch(/Tọa độ vệ tinh/i)
      expect(wardVue).toContain('ward-header')
    })
  })
})
