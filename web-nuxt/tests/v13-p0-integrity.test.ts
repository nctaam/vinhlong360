import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import type { Entity } from '~/types'
import {
  trimEventEntity,
  trimMapPin,
  trimPlannerEntity,
  trimSeasonEntity,
} from '../utils/ssrPayloadTrim'
import { PROVINCE_CONFIG } from '../utils/provinceConfig'
import { CATALOG_SUB_BUCKETS } from '../utils/catalogTaxonomy'

function readSource(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('v13 P0 integrity and P1 CSS/A11y/token standards', () => {
  it('A1/A2: fixes mobile --bottom-dock-offset specificity and hides Chat FAB on mobile map surface', () => {
    const shellCss = readSource('assets/css/shell.css')
    expect(shellCss).toMatch(/:root\s*\{\s*--bottom-dock-offset:\s*var\(--shell-public-bottom-nav-reserved-height\);/)
    expect(shellCss).not.toContain('.admin-shell {')

    const adminBundle = readSource('public/css/admin-bundle.css')
    expect(adminBundle).toContain('.admin-shell {')
    const adminLayout = readSource('layouts/admin.vue')
    expect(adminLayout).toContain("'/css/admin-bundle.css'")
    expect(adminLayout).not.toContain('assets/css/admin-shell.css')

    const baseCss = readSource('assets/css/base.css')
    expect(baseCss).toContain('body:has(.map-list-surface) .chat-fab')
    expect(baseCss).not.toContain("body:has(.map-list-surface[data-panel='map']) .chat-fab")
  })

  it('A3: guards PostCard author.toLowerCase() against object author payloads', () => {
    const postCard = readSource('components/PostCard.vue')
    expect(postCard).toContain("typeof props.post?.author === 'string'")
    expect(postCard).not.toContain("(props.post?.author || '').toLowerCase()")
  })

  it('A4: /le-hoi avoids nested button inside link (WCAG 4.1.2)', () => {
    const leHoi = readSource('pages/le-hoi.vue')
    expect(leHoi).toContain('<article')
    expect(leHoi).toContain('class="event-row-link"')
    expect(leHoi).not.toMatch(/<NuxtLink[^>]*class="(?:[^"]*\s)?event-row(?:\s[^"]*)?"/)
    expect(leHoi).toMatch(/<article[^>]*class="(?:[^"]*\s)?event-row(?:\s[^"]*)?"/)
  })

  it('A5: all 14 public routes without visible FAQ omit hidden FAQPage JSON-LD', () => {
    const routes = [
      'pages/san-pham.vue',
      'pages/le-hoi.vue',
      'pages/su-kien.vue',
      'pages/theo-mua.vue',
      'pages/tuyen-duong.vue',
      'pages/danh-ba.vue',
      'pages/lich-van-nien.vue',
      'pages/kham-pha/[interest].vue',
      'pages/bang-xep-hang.vue',
      'pages/huong-dan-thanh-vien.vue',
      'pages/chinh-sach-bao-mat.vue',
      'pages/dieu-khoan-su-dung.vue',
      'pages/lich-trinh/[id].vue',
      'pages/xa-phuong/[id].vue',
    ]
    for (const relPath of routes) {
      expect(readSource(relPath), `${relPath} must call omitGraphFaq(`).toContain('omitGraphFaq(')
    }
  })

  it('A6: plannerItemThumb never fabricates nonexistent /img/entities/${id}.webp URLs', () => {
    const planner = readSource('pages/tao-lich-trinh.vue')
    expect(planner).not.toContain('return `/img/entities/${id}.webp`')
    expect(planner).toContain('item?.image_descriptors?.[0]?.url')
  })

  it('A7: 5 heavy SSR routes trim __NUXT_DATA__ payloads via transform', () => {
    expect(readSource('pages/theo-mua.vue')).toContain('trimSeasonEntity')
    expect(readSource('pages/ban-do.vue')).toContain('trimMapPin')
    expect(readSource('pages/le-hoi.vue')).toContain('trimEventEntity')
    expect(readSource('pages/su-kien.vue')).toContain('trimEventEntity')
    expect(readSource('pages/tao-lich-trinh.vue')).toContain('trimPlannerEntity')
  })

  it('B4/B5/B7: heading order, valid place breadcrumb, CORP header, and high-contrast tokens', () => {
    const shell = readSource('components/CatalogPageShell.vue')
    expect(shell).toMatch(/<h2 class="catalog-results-heading(?:\s+sr-only)?">\{\{ resultsHeading \}\}<\/h2>/)
    expect(readSource('pages/san-pham.vue')).toContain('results-heading="Danh sách sản phẩm"')
    expect(readSource('pages/khu-vuc/[area].vue')).toContain('results-heading="Địa điểm tiêu biểu"')
    expect(readSource('pages/dia-diem/[id].vue')).toContain("place: '/danh-ba'")
    expect(readSource('nuxt.config.ts')).toContain("'Cross-Origin-Resource-Policy': 'same-origin'")
    const baseCss = readSource('assets/css/base.css')
    expect(baseCss).toContain('var(--muted-hc-light)')
    expect(baseCss).toContain('var(--muted-hc-dark)')
  })

  it('ssrPayloadTrim: strips bulky prose/history fields while preserving freshness, coords, and compact attributes', () => {
    const raw = {
      id: 'gom-do-mang-thit',
      name: 'Làng gốm Mang Thít',
      type: 'craft_village',
      area: 'vinh-long',
      coordinates: [10.24, 106.01],
      source_freshness: { freshness_status: 'stale', updated_at: '2026-06-01T00:00:00Z' },
      quality: { source_tier: 'official' },
      description: 'Long prose to drop',
      reviews: [{ id: 'r1' }],
      sources: [{ title: 'src' }],
      relationships: [{ to: 'other' }],
      faq: [{ q: 'Q', a: 'A' }],
      image_descriptors: [{ url: '/img/entities/gom.webp', is_placeholder: false }],
      images: ['/img/entities/gom.webp', '/img/entities/gom-2.webp'],
      attributes: {
        opening_hours: '07:00-17:00',
        suggested_duration: 90,
        date_start_iso: '2026-08-20',
        description: 'Bulky attr description',
        history: 'Bulky history',
      },
    }

    for (const trimmed of [
      trimPlannerEntity(raw as unknown as Entity),
      trimEventEntity(raw as unknown as Entity),
      trimMapPin(raw),
    ]) {
      expect(trimmed).not.toHaveProperty('description')
      expect(trimmed).not.toHaveProperty('reviews')
      expect(trimmed).not.toHaveProperty('sources')
      expect(trimmed).not.toHaveProperty('relationships')
      expect(trimmed).not.toHaveProperty('faq')
      expect(trimmed).not.toHaveProperty('images')
      expect(trimmed).toHaveProperty('source_freshness', raw.source_freshness)
      expect(trimmed).toHaveProperty('quality', raw.quality)
      expect(trimmed).toHaveProperty('coordinates', raw.coordinates)
      expect(trimmed.attributes).toEqual({
        opening_hours: '07:00-17:00',
        suggested_duration: 90,
        date_start_iso: '2026-08-20',
      })
    }

    const seasonTrimmed = trimSeasonEntity(raw as unknown as Entity)
    expect(seasonTrimmed).not.toHaveProperty('description')
    expect(seasonTrimmed).not.toHaveProperty('reviews')
    expect(seasonTrimmed).not.toHaveProperty('sources')
    expect(seasonTrimmed).not.toHaveProperty('relationships')
    expect(seasonTrimmed).not.toHaveProperty('faq')
    expect(seasonTrimmed).not.toHaveProperty('images')
    expect(seasonTrimmed).toHaveProperty('id', raw.id)
    expect(seasonTrimmed).toHaveProperty('name', raw.name)
    expect(seasonTrimmed).toHaveProperty('type', raw.type)
    expect(seasonTrimmed).toHaveProperty('area', raw.area)

    const withoutDescriptors = {
      id: 'no-desc',
      name: 'No descriptor',
      type: 'attraction',
      images: ['/img/1.webp', '/img/2.webp'],
    }
    const kept = trimPlannerEntity(withoutDescriptors as unknown as Entity)
    expect(kept.images).toEqual(['/img/1.webp'])
  })

  it('v13 Sprint 2: unifies brand, removes redundant UI/copy, and enforces forced-colors/keyboard a11y', () => {
    expect(PROVINCE_CONFIG.identity.brandName).toBe('Vĩnh Long 360')
    expect(PROVINCE_CONFIG.identity.brandDisplayName).toBe('Vĩnh Long 360')

    const defaultLayout = readSource('layouts/default.vue')
    const navGroupsMatch = defaultLayout.match(/const DEFAULT_NAV_GROUPS[\s\S]*?const navGroups =/)
    expect(navGroupsMatch).not.toBeNull()
    const ocopMatches = navGroupsMatch![0].match(/to:\s*'\/ocop'/g) || []
    expect(ocopMatches.length).toBe(1)

    for (const [typeKey, buckets] of Object.entries(CATALOG_SUB_BUCKETS)) {
      for (const bucket of buckets) {
        expect(bucket.label, `${typeKey}.${bucket.key} must not contain &`).not.toContain('&')
      }
    }

    expect(readSource('components/community/CommunitySidebar.vue')).not.toContain('sidebar-kicker')
    expect(readSource('pages/xa-phuong/[id].vue')).not.toContain('wp-fact-evidence')
    expect(readSource('assets/css/base.css')).toContain('@media (forced-colors: active)')
    expect(readSource('assets/css/events.css')).toContain('@media (forced-colors: active)')

    const lvn = readSource('pages/lich-van-nien.vue')
    expect(lvn).toContain('@keydown.enter.prevent="cell && selectJdn(cell.jdn)"')
    expect(lvn).toContain('@keydown.space.prevent="cell && selectJdn(cell.jdn)"')
  })
})
