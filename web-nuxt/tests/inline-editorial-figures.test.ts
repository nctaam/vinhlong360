import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { mapInlineEditorialFigures } from '../utils/inlineEditorialFigures'
import type { ImageDescriptor } from '../types/image'

const webRoot = resolve(import.meta.dirname, '..')
const readWeb = (relPath: string) => readFileSync(resolve(webRoot, relPath), 'utf8')

function makeDescriptor(overrides: Partial<ImageDescriptor> = {}): ImageDescriptor {
  return {
    url: '/img/editorial-1.webp',
    alt: 'Đình Long Thanh — góc kiến trúc gỗ cổ truyền',
    source_class: 'rights-cleared',
    source_kind: 'documentary',
    disclosure_key: 'entity-sourced-photo',
    short_label: 'Ảnh tư liệu',
    full_disclosure: 'Ảnh tư liệu đã được kiểm duyệt.',
    credit: 'Ban biên tập',
    source_url: 'https://vinhlong360.vn',
    width: 1200,
    height: 800,
    ...overrides,
  }
}

describe('mapInlineEditorialFigures', () => {
  it('returns an empty map when sectionCount is zero or negative', () => {
    const imgs = [makeDescriptor({ url: '/img/cover.webp' }), makeDescriptor({ url: '/img/inline.webp' })]
    expect(mapInlineEditorialFigures(imgs, 0, 'dinh-long-thanh').size).toBe(0)
    expect(mapInlineEditorialFigures(imgs, -2, 'dinh-long-thanh').size).toBe(0)
  })

  it('skips cover image by default (skipCover: true) for 1-image, 2-image, and 3-image sets', () => {
    const one = [makeDescriptor({ url: '/img/cover.webp', alt: 'Ảnh bìa' })]
    expect(mapInlineEditorialFigures(one, 3, 'entity-1').size).toBe(0)

    const two = [
      makeDescriptor({ url: '/img/cover.webp', alt: 'Ảnh bìa' }),
      makeDescriptor({ url: '/img/fig-1.webp', alt: 'Cổng tam quan — mùa nước nổi' }),
    ]
    const twoMap = mapInlineEditorialFigures(two, 3, 'entity-2')
    expect(twoMap.size).toBe(1)
    expect(twoMap.get(0)).toHaveLength(1)
    expect(twoMap.get(0)?.[0]).toMatchObject({
      galleryIndex: 1,
      sectionIndex: 0,
      disclosureId: 'entity-image-disclosure-entity-2-inline-1',
      caption: 'Cổng tam quan: mùa nước nổi',
    })

    const three = [
      makeDescriptor({ url: '/img/cover.webp', alt: 'Ảnh bìa' }),
      makeDescriptor({ url: '/img/fig-1.webp', alt: 'Ảnh nội dung 1' }),
      makeDescriptor({ url: '/img/fig-2.webp', alt: 'Ảnh nội dung 2' }),
    ]
    const threeMap = mapInlineEditorialFigures(three, 3, 'entity-3')
    expect(threeMap.get(0)?.[0]?.galleryIndex).toBe(1)
    expect(threeMap.get(0)?.[0]?.disclosureId).toBe('entity-image-disclosure-entity-3-inline-1')
    expect(threeMap.get(1)?.[0]?.galleryIndex).toBe(2)
    expect(threeMap.get(1)?.[0]?.disclosureId).toBe('entity-image-disclosure-entity-3-inline-2')
    expect(threeMap.get(2)).toBeUndefined()
  })

  it('filters placeholders, null URLs, and user-uploaded media while keeping original galleryIndex', () => {
    const mixed: ImageDescriptor[] = [
      makeDescriptor({ url: '/img/cover.webp', alt: 'Cover' }),
      makeDescriptor({ url: null, alt: 'Null URL' }),
      makeDescriptor({ url: '/img/placeholder.webp', source_class: 'placeholder', source_kind: 'generated-placeholder', disclosure_key: 'entity-placeholder' }),
      makeDescriptor({ url: '/img/ugc.webp', source_class: 'user-uploaded', source_kind: 'review-ugc', disclosure_key: 'ugc-photo' }),
      makeDescriptor({ url: '/img/valid-editorial.webp', alt: 'Không gian lễ hội' }),
    ]

    const result = mapInlineEditorialFigures(mixed, 2, 'chua-ang')
    expect(result.size).toBe(1)
    const fig = result.get(0)?.[0]
    expect(fig?.galleryIndex).toBe(4)
    expect(fig?.sectionIndex).toBe(0)
    expect(fig?.disclosureId).toBe('entity-image-disclosure-chua-ang-inline-4')
    expect(fig?.caption).toBe('Không gian lễ hội')
  })

  it('caps inline figures at the final section when eligible images outnumber sections', () => {
    const many = [
      makeDescriptor({ url: '/img/cover.webp', alt: 'Cover' }),
      makeDescriptor({ url: '/img/1.webp', alt: 'Hình 1' }),
      makeDescriptor({ url: '/img/2.webp', alt: 'Hình 2' }),
      makeDescriptor({ url: '/img/3.webp', alt: 'Hình 3' }),
    ]

    const result = mapInlineEditorialFigures(many, 2, 'lang-gom')
    expect(result.get(0)?.map(f => f.galleryIndex)).toEqual([1])
    expect(result.get(1)?.map(f => f.galleryIndex)).toEqual([2, 3])
  })

  it('falls back to "Ảnh minh họa" when descriptor alt is empty or whitespace', () => {
    const imgs = [
      makeDescriptor({ url: '/img/cover.webp' }),
      makeDescriptor({ url: '/img/no-alt.webp', alt: '   ' }),
    ]
    const result = mapInlineEditorialFigures(imgs, 1, 'fallback-test')
    expect(result.get(0)?.[0]?.caption).toBe('Ảnh minh họa')
  })

  it('includes index 0 when skipCover is false (ward/commune detail pages)', () => {
    const wardImgs = [
      makeDescriptor({ url: '/img/ward-0.webp', alt: 'Toàn cảnh phường 1' }),
      makeDescriptor({ url: '/img/ward-1.webp', alt: 'Bến tàu du lịch' }),
    ]
    const result = mapInlineEditorialFigures(wardImgs, 3, 'p-long-chau', { skipCover: false })
    expect(result.get(0)?.[0]).toMatchObject({
      galleryIndex: 0,
      sectionIndex: 0,
      disclosureId: 'entity-image-disclosure-p-long-chau-inline-0',
      caption: 'Toàn cảnh phường 1',
    })
    expect(result.get(1)?.[0]).toMatchObject({
      galleryIndex: 1,
      sectionIndex: 1,
      disclosureId: 'entity-image-disclosure-p-long-chau-inline-1',
      caption: 'Bến tàu du lịch',
    })
  })
})

describe('inline editorial figure contracts on detail pages', () => {
  const entityDetailVue = readWeb('pages/dia-diem/[id].vue')
  const wardDetailVue = readWeb('pages/xa-phuong/[id].vue')
  const detailCss = readWeb('assets/css/detail.css')

  it('wires structured R20.10 inline figures and unclipped rich prose on pages/dia-diem/[id].vue', () => {
    expect(entityDetailVue).toContain("import { mapInlineEditorialFigures } from '~/utils/inlineEditorialFigures'")
    expect(entityDetailVue).toContain('data-inline-editorial-figure')
    expect(entityDetailVue).toContain(':aria-describedby="fig.disclosureId"')
    expect(entityDetailVue).toContain('<ImageDisclosure')
    expect(entityDetailVue).toContain(':id="fig.disclosureId"')
    expect(entityDetailVue).toContain('openCoverLightbox(fig.galleryIndex)')
    expect(entityDetailVue).toContain('isDescCollapsible')
    expect(entityDetailVue).toContain(':class="{ expanded: descExpanded || !isDescCollapsible }"')
    expect(entityDetailVue).toContain('v-if="isDescCollapsible"')
    expect(entityDetailVue).toMatch(/desc-toggle-icon[\s\S]*?<IconLine\s+name="chevron-down"/)
    expect(entityDetailVue).toContain('{ skipCover: true }')
  })

  it('wires structured R20.10 inline figures and LazyImageLightbox on pages/xa-phuong/[id].vue', () => {
    expect(wardDetailVue).toContain("import { mapInlineEditorialFigures } from '~/utils/inlineEditorialFigures'")
    expect(wardDetailVue).toContain('data-inline-editorial-figure')
    expect(wardDetailVue).toContain(':aria-describedby="fig.disclosureId"')
    expect(wardDetailVue).toContain('<ImageDisclosure')
    expect(wardDetailVue).toContain(':id="fig.disclosureId"')
    expect(wardDetailVue).toContain('openWardLightbox(fig.galleryIndex)')
    expect(wardDetailVue).toContain('<LazyImageLightbox')
    expect(wardDetailVue).toContain(':images="wardImageDescriptors"')
    expect(wardDetailVue).toContain(':start-index="wardLightboxIndex"')
    expect(wardDetailVue).toContain('{ skipCover: false }')
  })

  it('styles inline editorial figures cleanly with 3/2 ratio, flat border, and reduced motion', () => {
    expect(detailCss).toMatch(/\.desc-inline-figure\s*\{[^}]*box-shadow:\s*none;/s)
    expect(detailCss).toMatch(/\.desc-inline-figure__img\s*\{[^}]*aspect-ratio:\s*3\s*\/\s*2;/s)
    expect(detailCss).toMatch(/prefers-reduced-motion:\s*reduce[\s\S]*?\.desc-inline-figure__trigger:hover\s+\.desc-inline-figure__img\s*\{[^}]*transform:\s*none;/s)
  })
})
