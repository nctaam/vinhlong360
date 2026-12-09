import { mountSuspended } from '@nuxt/test-utils/runtime'
import { afterEach, describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

import WardTerroirDigest from '../components/ward/WardTerroirDigest.vue'
import { PROVINCE_EMERGENCY_HOTLINES } from '../utils/provinceConfig'

const wrappers: Array<{ unmount: () => void }> = []
afterEach(() => {
  while (wrappers.length) wrappers.pop()!.unmount()
})

async function mountDigest(props: any) {
  const wrapper = await mountSuspended(WardTerroirDigest, {
    props,
    global: { stubs: { IconLine: true } },
  })
  wrappers.push(wrapper)
  return wrapper
}

function readPage(relPath: string): string {
  return readFileSync(resolve(__dirname, '..', relPath), 'utf8')
}

describe('WardTerroirDigest & 24/7 Emergency Directory Ergonomics (Moc 127)', () => {
  describe('WardTerroirDigest component', () => {
    it('renders Cu Lao terroir specialties and island ferry transit advisories for An Binh', async () => {
      const place = {
        id: 'ward-an-binh',
        name: 'Xã An Bình',
        area: 'long-ho',
        attributes: {
          police_phone: '0270 3858 113',
        },
      }

      const wrapper = await mountDigest({ place })
      expect(wrapper.find('[data-ward-terroir-digest]').exists()).toBe(true)
      expect(wrapper.text()).toContain('Chôm chôm Bình Hòa Phước')
      expect(wrapper.text()).toContain('Nhãn xuồng cơm vàng Cù lao')
      expect(wrapper.text()).toContain('Sông nước & Cù lao')
      expect(wrapper.text()).toContain('phà An Bình')
      expect(wrapper.text()).toContain('0270 3858 113')
      expect(wrapper.find('a[href="tel:02703858113"]').exists()).toBe(true)
    })

    it('renders red pottery heritage and Thay Cai canal route advisories for Mang Thit', async () => {
      const place = {
        id: 'ward-nhon-phu',
        name: 'Xã Nhơn Phú',
        area: 'mang-thit',
      }

      const wrapper = await mountDigest({ place })
      expect(wrapper.text()).toContain('Gốm đỏ Di sản Đương đại')
      expect(wrapper.text()).toContain('Dọc Kênh Thầy Cai')
      expect(wrapper.text()).toContain('ĐT 902')
    })

    it('renders Nam Roi Pomelo PGI and My Hoa tofu skin craft for Binh Minh', async () => {
      const place = {
        id: 'ward-my-hoa',
        name: 'Xã Mỹ Hòa',
        area: 'binh-minh',
      }

      const wrapper = await mountDigest({ place })
      expect(wrapper.text()).toContain('Bưởi Năm Roi Hoàng Gia')
      expect(wrapper.text()).toContain('Chỉ dẫn PGI')
      expect(wrapper.text()).toContain('Tàu hũ ky làng nghề Mỹ Hòa')
      expect(wrapper.text()).toContain('Di sản Quốc gia')
      expect(wrapper.text()).toContain('Cầu Cần Thơ')
    })

    it('renders dynamic terroir_anchors, health_phone, and Ben Tre transit advisories', async () => {
      const place = {
        id: 'p-ba-tri',
        name: 'Phường Ba Tri',
        area: 'ben-tre',
        attributes: {
          former_district: 'H. Ba Tri',
          police_phone: '0275 3591 10',
          health_phone: '0275 3592 10',
          terroir_anchors: ['Rượu nếp Phú Lễ', 'Muối Bảo Thạnh', 'Nghêu sò Ba Tri'],
        },
      }
      const wrapper = await mountDigest({ place })
      expect(wrapper.text()).toContain('Rượu nếp Phú Lễ')
      expect(wrapper.text()).toContain('Muối Bảo Thạnh')
      expect(wrapper.text()).toContain('0275 3592 10')
      expect(wrapper.text()).toContain('Dải Cù Lao Xứ Dừa')
    })

    it('resolves post-merger legacyArea to Mang Thit ceramics & DT 902 even when area is vinh-long', async () => {
      const place = {
        id: 'xa-nhon-phu',
        name: 'Xã Nhơn Phú',
        area: 'vinh-long',
        legacyArea: 'Mang Thít',
        attributes: {},
      }
      const wrapper = await mountDigest({ place })
      expect(wrapper.text()).toContain('Gốm đỏ Di sản Đương đại')
      expect(wrapper.text()).toContain('ĐT 902')
    })

    it('falls back to accurate regional specialties for Ben Tre and Tra Vinh wards without terroir_anchors', async () => {
      const bt = await mountDigest({
        place: { id: 'p-ben-tre', name: 'Phường Bến Tre', area: 'ben-tre', legacyArea: 'TP Bến Tre', attributes: {} },
      })
      expect(bt.text()).toContain('Kẹo dừa & Sản phẩm từ dừa')
      expect(bt.text()).not.toContain('Kẹo thèo lèo')

      const tv = await mountDigest({
        place: { id: 'p-tra-vinh', name: 'Phường Trà Vinh', area: 'tra-vinh', legacyArea: 'TP Trà Vinh', attributes: {} },
      })
      expect(tv.text()).toContain('Dừa sáp Cầu Kè')
      expect(tv.text()).not.toContain('Kẹo thèo lèo')
    })
  })

  describe('Integration in pages/xa-phuong/[id].vue', () => {
    it('integrates WardTerroirDigest with place data and respects line ceiling', () => {
      const src = readPage('pages/xa-phuong/[id].vue')
      expect(src).toContain('<WardTerroirDigest :place="data.place"')
      const lineCount = src.split('\n').length
      expect(lineCount).toBeLessThan(1050)
    })
  })

  describe('Integration in pages/danh-ba.vue (24/7 Tourism Rescue)', () => {
    it('renders 24/7 tourism rescue section with vital contact hotlines', () => {
      const src = readPage('pages/danh-ba.vue')
      expect(src).toContain('data-dir-emergency')
      expect(src).toContain('Cứu hộ Du lịch &amp; Đường dây nóng Khẩn cấp 24/7')
      expect(src).toContain('PROVINCE_EMERGENCY_HOTLINES')
      expect(PROVINCE_EMERGENCY_HOTLINES.length).toBeGreaterThanOrEqual(3)
      for (const h of PROVINCE_EMERGENCY_HOTLINES) {
        expect(h.phone.trim().length).toBeGreaterThanOrEqual(3)
      }
    })

    it('provides accessible direct calling links for emergency hotlines', () => {
      const src = readPage('pages/danh-ba.vue')
      expect(src).toContain('data-contact-action="phone"')
      expect(src).toContain('data-contact-surface="directory-emergency"')
      expect(src).toContain(':aria-label="`Gọi trực tiếp ${item.name}: ${item.phone}`"')
    })
  })

  describe('Design Token & Color Compliance', () => {
    it('has zero raw hex colors across all modified and new templates', () => {
      const rawHexPattern = /(?<![&w-])#[0-9a-fA-F]{3,8}\b/g

      const files = [
        'components/ward/WardTerroirDigest.vue',
        'pages/xa-phuong/[id].vue',
        'pages/danh-ba.vue',
      ]

      for (const f of files) {
        const src = readPage(f)
        const styleMatches = [...src.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)]
        for (const m of styleMatches) {
          const hexes = m[1]!.match(rawHexPattern) || []
          expect(hexes, `Found raw hex in ${f}`).toEqual([])
        }
      }
    })
  })
})
