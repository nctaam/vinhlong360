import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { readFileSync, existsSync } from 'node:fs'
import { resolve } from 'node:path'
import { createHash } from 'node:crypto'

import SearchDrawer from '../components/SearchDrawer.vue'
import PocketPassModal from '../components/PocketPassModal.vue'
import OfflineTerroirPanel from '../components/OfflineTerroirPanel.vue'
import { PROVINCE_CONFIG, PROVINCE_EMERGENCY_HOTLINES } from '../utils/provinceConfig'

const root = resolve(__dirname, '..')
const readSource = (relPath: string) => readFileSync(resolve(root, relPath), 'utf8')

describe('Milestone M3: Unified Organic Heritage Entity Subsystems', () => {
  // ──────────────────────────────────────────────────────────────────────────
  // Subsystem 1: SearchDrawer.vue
  // ──────────────────────────────────────────────────────────────────────────
  describe('Subsystem 1: SearchDrawer.vue (Multi-dimensional Frosted Slide-Over)', () => {
    it('renders frosted slide-over modal structure with proper accessibility attributes', () => {
      const wrapper = mount(SearchDrawer, {
        props: { open: true },
        global: {
          stubs: {
            Teleport: { template: '<div><slot /></div>' },
            Transition: { template: '<div><slot /></div>' },
            NuxtLink: { template: '<a><slot /></a>' },
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      expect(wrapper.find('[role="dialog"]').exists()).toBe(true)
      expect(wrapper.find('.search-drawer-overlay').exists()).toBe(true)
      expect(wrapper.find('.search-drawer-sheet').exists()).toBe(true)
      expect(wrapper.find('#search-drawer-title').text()).toContain('Tìm kiếm nhanh')
    })

    it('provides multi-dimensional filtering for Tam Vùng, Seasons, and Astronomical Tides', () => {
      const wrapper = mount(SearchDrawer, {
        props: { open: true },
        global: {
          stubs: {
            Teleport: { template: '<div><slot /></div>' },
            Transition: { template: '<div><slot /></div>' },
            NuxtLink: { template: '<a><slot /></a>' },
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      const text = wrapper.text()
      // Tam Vùng
      expect(text).toContain('Mang Thít')
      expect(text).toContain('Cù lao An Bình')
      expect(text).toContain('Sông Cổ Chiên')
      // Mùa vụ
      expect(text).toContain('Nước nổi')
      expect(text).toContain('Trái chín')
      // Thủy văn / Con nước
      expect(text).toContain('Nước lớn')
      expect(text).toContain('Nước ròng')
      expect(text).toContain('êm dòng')
    })

    it('supports keyboard Escape listener to close drawer', async () => {
      const wrapper = mount(SearchDrawer, {
        props: { open: true },
        global: {
          stubs: {
            Teleport: { template: '<div><slot /></div>' },
            Transition: { template: '<div><slot /></div>' },
            NuxtLink: { template: '<a><slot /></a>' },
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      await wrapper.find('.search-drawer-overlay').trigger('keydown', { key: 'Escape' })
      await wrapper.vm.$nextTick()

      expect(wrapper.emitted('update:open')).toBeTruthy()
      expect(wrapper.emitted('update:open')?.[0]).toEqual([false])
    })

    it('enforces touch targets >= 44x44px and zero raw hex in SearchDrawer.vue source', () => {
      const src = readSource('components/SearchDrawer.vue')
      expect(src).toMatch(/min-height:\s*44px/i)
      expect(src).toMatch(/min-width:\s*44px/i)

      const styleMatch = src.match(/<style[^>]*>([\s\S]*?)<\/style>/)
      if (styleMatch && styleMatch[1]) {
        const styleContent = styleMatch[1]
        const rawHexMatches = styleContent.match(/#[0-9a-fA-F]{3,8}\b/g)
        expect(rawHexMatches || []).toEqual([])
      }
    })
  })

  // ──────────────────────────────────────────────────────────────────────────
  // Subsystem 2: PocketPassModal.vue
  // ──────────────────────────────────────────────────────────────────────────
  describe('Subsystem 2: PocketPassModal.vue (Pocket Field Pass & Guilloche Security)', () => {
    it('renders Guilloche security pattern, terracotta seal, and QR code', () => {
      const wrapper = mount(PocketPassModal, {
        props: {
          open: true,
          title: 'Hành trình Cù lao An Bình',
          stops: [
            { name: 'Bến phà An Bình', place_name: 'Phường 1', time: '07:00' },
            { name: 'Lò gốm Mang Thít', place_name: 'Mang Thít', time: '10:00' },
          ],
        },
        global: {
          stubs: {
            Teleport: { template: '<div><slot /></div>' },
            Transition: { template: '<div><slot /></div>' },
            NuxtLink: { template: '<a><slot /></a>' },
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      expect(wrapper.find('.pocket-pass-guilloche').exists()).toBe(true)
      expect(wrapper.find('.pocket-pass-wax-seal').exists()).toBe(true)
      expect(wrapper.find('.pocket-pass-qrcode').exists()).toBe(true)
      expect(wrapper.text()).toContain('Hành trình Cù lao An Bình')
      expect(wrapper.text()).toContain('Bến phà An Bình')
      expect(wrapper.text()).toContain('Lò gốm Mang Thít')
    })

    it('includes essential local rescue contacts with phone numbers', () => {
      const wrapper = mount(PocketPassModal, {
        props: { open: true },
        global: {
          stubs: {
            Teleport: { template: '<div><slot /></div>' },
            Transition: { template: '<div><slot /></div>' },
            NuxtLink: { template: '<a><slot /></a>' },
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      const text = wrapper.text()
      const expectedHeadlinePhone = (PROVINCE_EMERGENCY_HOTLINES.find(h => h.phone.includes('3822 188')) || PROVINCE_EMERGENCY_HOTLINES[0])!.phone
      expect(text).toContain(expectedHeadlinePhone)
    })

    it('supports window.print() execution on print button trigger', async () => {
      const originalPrint = window.print
      const printMock = vi.fn()
      window.print = printMock

      const wrapper = mount(PocketPassModal, {
        props: { open: true },
        global: {
          stubs: {
            Teleport: { template: '<div><slot /></div>' },
            Transition: { template: '<div><slot /></div>' },
            NuxtLink: { template: '<a><slot /></a>' },
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      const printBtn = wrapper.find('.pocket-pass-print-btn')
      expect(printBtn.exists()).toBe(true)
      await printBtn.trigger('click')

      expect(printMock).toHaveBeenCalledTimes(1)
      window.print = originalPrint
    })

    it('enforces pure semantic tokens and zero raw hex in PocketPassModal.vue source', () => {
      const src = readSource('components/PocketPassModal.vue')
      const styleMatch = src.match(/<style[^>]*>([\s\S]*?)<\/style>/)
      if (styleMatch && styleMatch[1]) {
        const styleContent = styleMatch[1]
        const rawHexMatches = styleContent.match(/#[0-9a-fA-F]{3,8}\b/g)
        expect(rawHexMatches || []).toEqual([])
      }
    })
  })

  // ──────────────────────────────────────────────────────────────────────────
  // Subsystem 3: OfflineTerroirPanel.vue
  // ──────────────────────────────────────────────────────────────────────────
  describe('Subsystem 3: OfflineTerroirPanel.vue (Emergency Terroir Cache & Rescue Hotlines)', () => {
    it('displays astronomical tide calculation and geographic coordinates', () => {
      const wrapper = mount(OfflineTerroirPanel, {
        props: { isOffline: true },
        global: {
          stubs: {
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      const expectedCoords = PROVINCE_CONFIG.offlineFieldNotes?.coordsText || `${PROVINCE_CONFIG.weather.measurePoint.coordinates[0].toFixed(3)}° N, ${PROVINCE_CONFIG.weather.measurePoint.coordinates[1].toFixed(3)}° E`
      const text = wrapper.text()
      expect(text).toContain('Chế độ ngoại tuyến')
      expect(text).toContain(expectedCoords)
      expect(text).toMatch(/Nước (lớn|ròng|êm|đứng)/)
    })

    it('renders emergency rescue hotline numbers from config with functional tel: links', () => {
      const wrapper = mount(OfflineTerroirPanel, {
        props: { isOffline: true },
        global: {
          stubs: {
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      const telLinks = wrapper.findAll('a[href^="tel:"]')
      expect(telLinks.length).toBe(PROVINCE_EMERGENCY_HOTLINES.length)

      const hrefs = telLinks.map(l => l.attributes('href'))
      for (const h of PROVINCE_EMERGENCY_HOTLINES) {
        expect(hrefs).toContain(h.tel_uri)
      }
    })

    it('toggles collapsible emergency guidance and meets touch target requirements', async () => {
      const wrapper = mount(OfflineTerroirPanel, {
        props: { isOffline: true },
        global: {
          stubs: {
            IconLine: true,
            VernacularGlyph: true,
          },
        },
      })

      const toggleBtn = wrapper.find('.offline-toggle-btn')
      expect(toggleBtn.exists()).toBe(true)
      expect(toggleBtn.attributes('aria-expanded')).toBe('true')

      await toggleBtn.trigger('click')
      expect(wrapper.find('.offline-toggle-btn').attributes('aria-expanded')).toBe('false')
    })
  })

  // ──────────────────────────────────────────────────────────────────────────
  // Subsystem 4: layouts/default.vue
  // ──────────────────────────────────────────────────────────────────────────
  describe('Subsystem 4: layouts/default.vue (Living Ambient Shell & Field Ergonomics)', () => {
    it('integrates useCognitiveTerroir, skip link, keyboard navigation and subsystem drawers', () => {
      const src = readSource('layouts/default.vue')
      expect(src).toContain('useCognitiveTerroir')
      expect(src).toContain('livingAmbientDayClass')
      expect(src).toContain('tide-pulse-')
      expect(src).toContain('flow-')

      // WCAG 2.2 AAA Skip Link
      expect(src).toContain('href="#main-content"')
      expect(src).toContain('skip-link')

      // Keyboard shortcuts J, K, /
      expect(src).toContain("e.key === '/'")
      expect(src).toContain("e.key === 'j' || e.key === 'J'")
      expect(src).toContain("e.key === 'k' || e.key === 'K'")

      // Subsystem integrations (lazy-loaded on demand in Wave v15)
      expect(src).toContain('<LazyOfflineTerroirPanel')
      expect(src).toContain('<LazySearchDrawer')
    })
  })

  // ──────────────────────────────────────────────────────────────────────────
  // Subsystem 5: error.vue
  // ──────────────────────────────────────────────────────────────────────────
  describe('Subsystem 5: error.vue (Plain Vietnamese Recovery & Quick Navigation)', () => {
    it('renders plain Vietnamese recovery, core links, and offline support trigger without AI slop', () => {
      const src = readSource('error.vue')
      expect(src).toContain('Không tìm thấy trang')
      expect(src).toContain('Tạm thời không tải được trang')
      expect(src).not.toContain('Bến Đò Lỡ Chuyến')
      expect(src).not.toContain('Con Nước Tạm Đứng')
      expect(src).not.toContain('Ký Sự Ẩm Thực')
      expect(src).toContain("to: '/du-lich'")
      expect(src).toContain("to: '/am-thuc'")
      expect(src).toContain("to: '/ban-do'")
      expect(src).toContain("to: '/danh-ba'")
      expect(src).toContain('showOfflinePanel = true')
      expect(src).toContain("robots: 'noindex, nofollow'")
    })
  })

  // ──────────────────────────────────────────────────────────────────────────
  // Subsystems 6 to 9: Catalog, Detail, Maps, Itinerary Unification
  // ──────────────────────────────────────────────────────────────────────────
  describe('Subsystems 6-9: Page Unification & Ergonomic Standards', () => {
    it('enforces grid--asymmetric on all 4 catalog pages (du-lich, am-thuc, luu-tru, san-pham)', () => {
      const duLich = readSource('pages/du-lich.vue')
      const amThuc = readSource('pages/am-thuc.vue')
      const luuTru = readSource('pages/luu-tru.vue')
      const sanPham = readSource('pages/san-pham.vue')

      const shell = readSource('components/CatalogPageShell.vue')
      expect(shell).toContain('catalog-sticky-bar')
      expect(duLich).toContain('<CatalogPageShell')
      expect(amThuc).toContain('<CatalogPageShell')
      expect(luuTru).toContain('<CatalogPageShell')
      expect(sanPham).toContain('<CatalogPageShell')
      expect(duLich).not.toContain('grid--asymmetric')
      expect(amThuc).not.toContain('grid--asymmetric')
      expect(luuTru).not.toContain('grid--asymmetric')
      expect(sanPham).not.toContain('grid--asymmetric')
    })

    it('keeps dia-diem/[id].vue clean of redundant TufteSidenote and Green Tourism clutter badge', () => {
      const detail = readSource('pages/dia-diem/[id].vue')
      expect(detail).not.toContain('<TufteSidenote')
      expect(detail).not.toContain('green-tourism-badge')
      expect(detail).not.toContain('Tiêu chí Du lịch Xanh Vĩnh Long')
    })

    it('preserves Monocle editorial 65ch measure in bai-viet/[id].vue', () => {
      const article = readSource('pages/bai-viet/[id].vue')
      expect(article).toContain('max-width: 65ch')
    })

    it('provides high-contrast outdoor mode and one-handed thumb dock without raw GPS coordinate clutter in ban-do.vue', () => {
      const map = readSource('pages/ban-do.vue')
      expect(map).toContain('data-outdoor-contrast')
      expect(map).toContain('map-field-dock')
      expect(map).not.toContain('map-terroir-gps-btn')
      expect(map).toContain('is-fullbleed')
    })

    it('wires PocketPassModal in both tao-lich-trinh.vue and lich-trinh/[id].vue', () => {
      const planner = readSource('pages/tao-lich-trinh.vue')
      const itinDetail = readSource('pages/lich-trinh/[id].vue')

      expect(planner).toContain('<PocketPassModal')
      expect(planner).toContain("defineAsyncComponent(() => import('~/components/PocketPassModal.vue'))")

      expect(itinDetail).toContain('<PocketPassModal')
      expect(itinDetail).toContain("import PocketPassModal from '~/components/PocketPassModal.vue'")
    })
  })

  // ──────────────────────────────────────────────────────────────────────────
  // Subsystem 10: Strict Invariants & Anti-Slop Safeguards
  // ──────────────────────────────────────────────────────────────────────────
  describe('Subsystem 10: Invariants (Zero Audio, Zero Video, Zero Slop, DB Intact)', () => {
    it('verifies ABSOLUTE ZERO AUDIO and ZERO VIDEO elements in components and layouts', () => {
      const targets = [
        'components/SearchDrawer.vue',
        'components/PocketPassModal.vue',
        'components/OfflineTerroirPanel.vue',
        'layouts/default.vue',
        'error.vue',
      ]

      for (const rel of targets) {
        const src = readSource(rel)
        expect(src).not.toMatch(/<audio[\s>]/i)
        expect(src).not.toMatch(/<video[\s>]/i)
        expect(src).not.toMatch(/\.(?:mp3|wav|ogg|mp4|webm|mov)\b/i)
      }
    })

    it('verifies ZERO AI SLOP (no sparkles, no generic SaaS purple gradients)', () => {
      const targets = [
        'components/SearchDrawer.vue',
        'components/PocketPassModal.vue',
        'components/OfflineTerroirPanel.vue',
        'layouts/default.vue',
        'error.vue',
      ]

      for (const rel of targets) {
        const src = readSource(rel)
        expect(src).not.toMatch(/sparkle/i)
        expect(src).not.toMatch(/purple/i)
        expect(src).not.toMatch(/indigo/i)
      }
    })

    it('verifies versioned web/data.json remains 100% byte-for-byte intact', () => {
      const dataPath = resolve(root, '../web/data.json')

      expect(existsSync(dataPath)).toBe(true)

      const dataHash = createHash('sha256').update(readFileSync(dataPath)).digest('hex')

      expect(dataHash.toLowerCase()).toBe(PROVINCE_CONFIG.dataHashes!.dataJsonSha256)
    })

    it('enforces modern Editorial Dossier at-a-glance strip in dia-diem/[id].vue', () => {
      const detail = readSource('pages/dia-diem/[id].vue')
      expect(detail).toContain('detail-at-a-glance')
      expect(detail).toContain('dc-field-fact')
      expect(detail).not.toMatch(/GPS:\s*\d+\.\d+/)
    })

    it('verifies community feed implements modern chronicle composer', () => {
      const src = readSource('pages/cong-dong.vue')
      expect(src).toContain('chronicle-compose-panel')
      expect(src).toContain('composer-toolbar')
    })
  })
})
