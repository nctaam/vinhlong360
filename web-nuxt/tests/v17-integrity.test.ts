import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { sanitizeDisplayProse } from '../composables/useEntityStory'
import { normalizeDetailGraphNodes } from '../composables/useSeoHelpers'
import {
  trimEventEntity,
  trimMapPin,
  trimSearchEntity,
  trimSeasonEntity,
} from '../utils/ssrPayloadTrim'

type SeasonInput = Parameters<typeof trimSeasonEntity>[0]
type EventInput = Parameters<typeof trimEventEntity>[0]

const webRoot = resolve(import.meta.dirname, '..')
const readWeb = (relPath: string) => readFileSync(resolve(webRoot, relPath), 'utf8')

const REQUIRED_IMAGE_DESCRIPTOR_KEYS = [
  'url',
  'alt',
  'source_class',
  'short_label',
  'full_disclosure',
  'disclosure_key',
] as const

const SAMPLE_IMAGE_DESCRIPTOR = {
  url: '/img/places/chua-ang.jpg',
  alt: 'Chùa Âng Vĩnh Long',
  source_class: 'rights-cleared',
  source_kind: 'official',
  short_label: 'Ảnh địa phương',
  full_disclosure: 'Ảnh tư liệu từ Sở Văn hóa Thể thao và Du lịch Vĩnh Long',
  disclosure_key: 'entity-sourced-photo',
  credit: 'Sở VHTTDL Vĩnh Long',
  source_url: 'https://vinhlong360.vn',
  width: 1200,
  height: 900,
  extra_debug_blob: 'should-be-stripped',
}

describe('Wave v17 Integrity — Prose, P0 Fixes, Editorial Hygiene, SSR Payload Trim & SEO', () => {
  it('sanitizeDisplayProse normalizes em-dash/spaced en-dash prose while preserving numeric, time, year, star & weekday ranges', () => {
    expect(sanitizeDisplayProse('Gần 1.000 năm tuổi — chùa Âng cổ kính nhất vùng'))
      .toBe('Gần 1.000 năm tuổi, chùa Âng cổ kính nhất vùng')
    expect(sanitizeDisplayProse('Cù lao An Bình – điểm đến miệt vườn sông Tiền'))
      .toBe('Cù lao An Bình, điểm đến miệt vườn sông Tiền')
    expect(sanitizeDisplayProse('Chùa Âng — di tích quốc gia'))
      .toBe('Chùa Âng: di tích quốc gia')

    // Preserve numeric/time/year/star/weekday ranges intact
    expect(sanitizeDisplayProse('Giai đoạn 1990–2000 và 8:00–17:00 hàng ngày'))
      .toBe('Giai đoạn 1990–2000 và 8:00–17:00 hàng ngày')
    expect(sanitizeDisplayProse('Sản phẩm OCOP 3–5 sao mở cửa T5–T7'))
      .toBe('Sản phẩm OCOP 3–5 sao mở cửa T5–T7')
  })

  it('removes content-visibility: auto from homepage and hides .chat-fab on mobile homepage (<= 820px)', () => {
    const homeVue = readWeb('pages/index.vue')
    const homeCss = readWeb('assets/css/home-nocturne.css')
    expect(homeVue).not.toContain('content-visibility: auto')
    expect(homeCss).not.toContain('content-visibility: auto')

    const baseCss = readWeb('assets/css/base.css')
    expect(baseCss).toMatch(
      /@media\s*\(max-width:\s*820px\)\s*\{[\s\S]*?body:has\(\.home-hero-stage\)\s*\.chat-fab[\s\S]*?body:has\(\.home-section\)\s*\.chat-fab[\s\S]*?display:\s*none/,
    )
  })

  it('hides MapListSurface mobile-only toolbar on desktop (>= 761px)', () => {
    const mapListSurface = readWeb('components/public/MapListSurface.vue')
    expect(mapListSurface).toContain('map-list-surface__toolbar--mobile-only')
    expect(mapListSurface).toMatch(
      /@media\s*\(min-width:\s*761px\)\s*\{[\s\S]*?\.map-list-surface__toolbar--mobile-only[\s\S]*?display:\s*none/,
    )
  })

  it('resolves phuong-* -> p-* 301 aliases and normalizes 404 to not_found in pages/xa-phuong/[id].vue', () => {
    const wardPage = readWeb('pages/xa-phuong/[id].vue')
    expect(wardPage).toContain('function wardAliasCandidates(')
    expect(wardPage).toMatch(/rawId\.startsWith\('phuong-'\)[\s\S]*?`p-\$\{rawId\.slice\(7\)\}`/)
    expect(wardPage).toMatch(/navigateTo\(wardOverviewResult\.value\.redirectTo,\s*\{\s*redirectCode:\s*301/)
    expect(wardPage).toMatch(/status === 404 \? 'not_found'/)
  })

  it('locks Wave v17 copy, link, heading, and hygiene fixes across secondary & editorial pages', () => {
    const ocop = readWeb('pages/ocop.vue')
    expect(ocop).toContain('OCOP 3–5 sao')
    expect(ocop).not.toContain('OCOP 3: 5 sao')

    const daLuu = readWeb('pages/da-luu.vue')
    expect(daLuu).toContain('to="/theo-mua"')
    expect(daLuu).not.toContain('to="/du-lich"')

    const huongDan = readWeb('pages/huong-dan.vue')
    expect(huongDan).not.toMatch(/<h3[\s>]/i)

    const gioiThieu = readWeb('pages/gioi-thieu.vue')
    expect(gioiThieu).not.toContain('drop-cap')

    const lienHe = readWeb('pages/lien-he.vue')
    expect(lienHe).not.toContain('KÊNH ')

    const caiDat = readWeb('pages/cai-dat.vue')
    expect(caiDat).not.toContain('sediment-head')

    const planner = readWeb('pages/tao-lich-trinh.vue')
    expect(planner).toMatch(/useAsyncData<PickerDataCarrier>\('planner-entities'[\s\S]*?server:\s*false/)
  })

  it('preserves R20.10 image descriptor keys and drops redundant payload fields in ssrPayloadTrim helpers', () => {
    const season = trimSeasonEntity({
      id: 'buoi-nam-roi',
      name: 'Bưởi Năm Roi',
      type: 'product',
      area: 'vinh-long',
      card_teaser: 'Đặc sản miệt vườn Bình Minh nức tiếng gần xa',
      source: 'legacy-source-blob',
      season: { months: [1, 2, 12], peak: [12], text: 'Mùa chín rộ dài dòng cần lược bỏ' },
      image_descriptors: [SAMPLE_IMAGE_DESCRIPTOR],
      attributes: {
        heritage_level: 'ocop',
        image_author: 'dup-author',
        image_source: 'dup-source',
        image_type: 'photo',
      },
    } as unknown as SeasonInput) as Record<string, any>

    expect(season.season).toEqual({ months: [1, 2, 12], peak: [12] })
    expect(season.season).not.toHaveProperty('text')
    expect(season).not.toHaveProperty('source')
    expect(season.attributes?.image_author).toBeUndefined()
    for (const key of REQUIRED_IMAGE_DESCRIPTOR_KEYS) {
      expect(season.image_descriptors[0]).toHaveProperty(key)
    }
    expect(season.image_descriptors[0]).not.toHaveProperty('extra_debug_blob')

    const search = trimSearchEntity({
      id: 'chua-ang',
      name: 'Chùa Âng',
      type: 'attraction',
      source: 'should-drop',
      description: 'long body',
      image_descriptors: [SAMPLE_IMAGE_DESCRIPTOR],
      attributes: { address: 'Trà Vinh', raw: 'drop-me', history: 'drop-me' },
    }) as Record<string, any>

    expect(search).not.toHaveProperty('source')
    expect(search).not.toHaveProperty('description')
    expect(search.attributes).toEqual({ address: 'Trà Vinh' })
    for (const key of REQUIRED_IMAGE_DESCRIPTOR_KEYS) {
      expect(search.image_descriptors[0]).toHaveProperty(key)
    }

    const pin = trimMapPin({
      id: 'chua-ang',
      name: 'Chùa Âng',
      type: 'attraction',
      area: 'tra-vinh',
      place_area: 'tra-vinh',
      category_color: '#075562',
      emoji: '🏛️',
      summary: 'redundant summary',
      confidence: 0.9,
      review_count: 0,
      coords_approximate: false,
      source: 'drop-me',
      image_descriptors: [SAMPLE_IMAGE_DESCRIPTOR],
    }) as Record<string, any>

    expect(pin).not.toHaveProperty('category_color')
    expect(pin).not.toHaveProperty('emoji')
    expect(pin).not.toHaveProperty('summary')
    expect(pin).not.toHaveProperty('source')
    expect(pin).not.toHaveProperty('place_area')
    expect(pin).not.toHaveProperty('review_count')
    expect(pin).not.toHaveProperty('coords_approximate')
    for (const key of REQUIRED_IMAGE_DESCRIPTOR_KEYS) {
      expect(pin.image_descriptors[0]).toHaveProperty(key)
    }

    const event = trimEventEntity({
      id: 'ok-om-bok',
      name: 'Lễ hội Ok Om Bok',
      type: 'festival',
      source: 'drop-me',
      sources: ['drop-me-too'],
      image_descriptors: [SAMPLE_IMAGE_DESCRIPTOR],
      attributes: { lunar_date: '15/10', raw: 'drop-me', notes: 'drop-me' },
    } as unknown as EventInput) as Record<string, any>

    expect(event).not.toHaveProperty('source')
    expect(event).not.toHaveProperty('sources')
    expect(event.attributes).toEqual({ lunar_date: '15/10' })
    for (const key of REQUIRED_IMAGE_DESCRIPTOR_KEYS) {
      expect(event.image_descriptors[0]).toHaveProperty(key)
    }
  })

  it('deduplicates detail JSON-LD @id (#entity vs #webpage) and uses /img/og-default.jpg on /ban-do & /tim-kiem', () => {
    const pageUrl = 'https://vinhlong360.vn/dia-diem/chua-ang'
    const normalized = normalizeDetailGraphNodes([
      {
        '@type': 'TouristAttraction',
        '@id': pageUrl,
        name: 'Chùa Âng',
        mainEntityOfPage: { '@type': 'WebPage', '@id': pageUrl },
      },
      {
        '@type': 'TouristAttraction',
        '@id': pageUrl,
        name: 'Duplicate should be dropped',
      },
      {
        '@type': 'WebPage',
        '@id': `${pageUrl}#webpage`,
        url: pageUrl,
      },
    ], pageUrl)

    expect(normalized).toHaveLength(2)
    expect(normalized[0]?.['@id']).toBe(`${pageUrl}#entity`)
    expect(normalized[0]?.mainEntityOfPage).toEqual({ '@id': `${pageUrl}#webpage` })
    expect(normalized[1]?.['@id']).toBe(`${pageUrl}#webpage`)

    const banDo = readWeb('pages/ban-do.vue')
    const timKiem = readWeb('pages/tim-kiem.vue')
    expect(banDo).toContain("'/img/og-default.jpg'")
    expect(timKiem).toContain("'/img/og-default.jpg'")
    expect(banDo).not.toContain('/icons/icon-512.png')
    expect(timKiem).not.toContain('/icons/icon-512.png')
  })
})
