import { clearNuxtData } from '#app'
import { mountSuspended } from '@nuxt/test-utils/runtime'
import { defineComponent, h, nextTick } from 'vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import HomePage from '../pages/index.vue'
import { installActualHomepageStyles } from './helpers/installHomepageStyles'

const apiFetchMock = vi.hoisted(() => vi.fn())
vi.mock('../utils/apiFetch', () => ({ apiFetch: apiFetchMock }))

const wrappers: Array<{ unmount: () => void }> = []
const stylesheets: HTMLStyleElement[] = []
const NuxtImgStub = defineComponent({
  inheritAttrs: false,
  props: { src: { type: String, required: true }, alt: { type: String, required: true } },
  setup(props, { attrs }) {
    return () => h('img', { ...attrs, src: props.src, alt: props.alt })
  },
})
const EmptyStateStub = defineComponent({
  props: { title: String, message: String },
  template: '<div data-empty-state><strong>{{ title }}</strong><span>{{ message }}</span><slot name="actions" /></div>',
})
const pageStubs = {
  NuxtImg: NuxtImgStub,
  EmptyState: EmptyStateStub,
  EntityCard: { props: ['entity'], template: '<article data-entity-card>{{ entity.name }}</article>' },
  // Stub CỐ Ý cho component ĐÃ XOÁ (2026-08-27). Nghe vô lý nhưng đây chính là
  // cái bẫy: stub Vue khớp theo TÊN component, nên nếu ai đó thêm lại
  // <EntityFeature>/<StorySpread> vào template thì stub render dấu và khẳng định
  // bên dưới ĐỎ. Gỡ stub đi là khẳng định 'không được render' trở thành vô nghĩa —
  // dấu không bao giờ xuất hiện được nữa nên nó không bắt được gì.
  EntityFeature: { template: '<section data-existing-entity-feature />' },
  StorySpread: { template: '<section data-existing-story-spread />' },
  HeroIllustration: true,
  IconLine: true,
  JourneyActionRail: true,
  SearchAutocomplete: { template: '<div data-home-search />' },
  SkeletonGrid: true,
}

async function flushUi() {
  await new Promise(resolve => setTimeout(resolve, 0))
  await nextTick()
  await new Promise(resolve => setTimeout(resolve, 0))
  await nextTick()
}

beforeEach(() => {
  apiFetchMock.mockReset()
  localStorage.clear()
})
afterEach(async () => {
  for (const wrapper of wrappers.splice(0)) wrapper.unmount()
  for (const stylesheet of stylesheets.splice(0)) stylesheet.remove()
  await clearNuxtData()
  document.documentElement.classList.remove('dark', 'light')
})

function homeFixture() {
  return {
    month: 8,
    seasonal_tagline: 'Theo dòng sông, gặp mùa trái chín',
    experiences: [
      { id: 'experience-1', name: 'Vườn ven sông', type: 'experience', summary: 'Đi giữa vườn cây.', images: ['/img/entities/experience-1.webp'], quality: undefined as { source_tier?: string } | undefined },
      { id: 'experience-2', name: 'Làng nghề gốm', type: 'experience', summary: 'Nghe chuyện người thợ.', images: ['/img/entities/experience-2.webp'], quality: undefined as { source_tier?: string } | undefined },
    ],
    products: [{ id: 'product-1', name: 'Gốm đỏ Mang Thít', type: 'product', summary: 'Một câu chuyện vật liệu.' }],
    upcoming_events: [
      { id: 'event-1', name: 'Lễ hội sông nước', days_until: 1, attributes: { date_start: '2026-08-01' } },
      { id: 'event-2', name: 'Đêm đờn ca', days_until: 4, attributes: { date_start: '2026-08-04' } },
    ],
    seasonal: [
      { id: 'season-1', name: 'Chôm chôm Bình Hòa Phước', type: 'product' },
      { id: 'season-2', name: 'Bưởi Năm Roi', type: 'product' },
    ],
    top_dishes: [
      { id: 'dish-1', name: 'Cá tai tượng chiên xù', attributes: { rating: 4.8, review_count: 12 } },
      { id: 'dish-2', name: 'Bánh xèo hến', attributes: { rating: 4.6, review_count: 8 } },
    ],
    stays: [
      { id: 'stay-1', name: 'Homestay Út Trinh', type: 'accommodation', summary: 'Nghỉ giữa vườn cây.' },
    ],
    itineraries: [{ id: 'plan-1', title: 'Một ngày ven sông' }],
    area_counts: { 'long-ho': 2, 'mang-thit': 1 },
  }
}

type Rgba = [number, number, number, number]

function rgba(value: string): Rgba {
  if (value === 'transparent') return [0, 0, 0, 0]
  const shortHex = /^#([0-9a-f]{3})$/i.exec(value.trim())
  if (shortHex) {
    const [r, g, b] = shortHex[1]!.split('').map(c => Number.parseInt(c + c, 16))
    return [r!, g!, b!, 1]
  }
  const hex = /^#([0-9a-f]{6})$/i.exec(value.trim())
  if (hex) {
    const number = Number.parseInt(hex[1]!, 16)
    return [(number >> 16) & 255, (number >> 8) & 255, number & 255, 1]
  }
  const match = /rgba?\(\s*([0-9.]+)[, ]+([0-9.]+)[, ]+([0-9.]+)(?:\s*[,/]\s*([0-9.]+))?/.exec(value)
  if (!match) throw new Error(`Expected computed RGB(A) color, received: ${value}`)
  return [Number(match[1]), Number(match[2]), Number(match[3]), match[4] === undefined ? 1 : Number(match[4])]
}

function composite(foreground: Rgba, background: Rgba): Rgba {
  const alpha = foreground[3] + background[3] * (1 - foreground[3])
  if (alpha === 0) return [0, 0, 0, 0]
  return [
    (foreground[0] * foreground[3] + background[0] * background[3] * (1 - foreground[3])) / alpha,
    (foreground[1] * foreground[3] + background[1] * background[3] * (1 - foreground[3])) / alpha,
    (foreground[2] * foreground[3] + background[2] * background[3] * (1 - foreground[3])) / alpha,
    alpha,
  ]
}

function luminance(color: Rgba) {
  const channels = color.slice(0, 3).map((channel) => {
    const normalized = channel / 255
    return normalized <= .04045 ? normalized / 12.92 : ((normalized + .055) / 1.055) ** 2.4
  })
  return .2126 * channels[0]! + .7152 * channels[1]! + .0722 * channels[2]!
}

function contrast(foreground: Rgba, background: Rgba) {
  const a = luminance(foreground)
  const b = luminance(background)
  return (Math.max(a, b) + .05) / (Math.min(a, b) + .05)
}

describe('homepage Search-First Clean Utility v4', () => {
  function mockHomepageApi(
    homepageFactory: () => Promise<unknown> = () => Promise.resolve(homeFixture()),
    staysFactory: () => Promise<unknown> = () => Promise.resolve({ entities: [{ id: 'stay-1', name: 'Homestay Út Trinh', type: 'accommodation' }] }),
  ) {
    apiFetchMock.mockImplementation((url: unknown) => {
      const path = String(url)
      if (path === '/api/homepage') return homepageFactory()
      if (path.startsWith('/api/entities?type=accommodation')) return staysFactory()
      return Promise.resolve({})
    })
  }

  it('does not preload obsolete fixed hero artwork ahead of user interaction', async () => {
    mockHomepageApi()
    const wrapper = await mountSuspended(HomePage, { global: { stubs: pageStubs } })
    wrappers.push(wrapper)
    await flushUi()

    const preloadedImages = [...document.head.querySelectorAll('link[rel="preload"][as="image"]')]
      .map(link => link.getAttribute('href'))
    expect(preloadedImages).not.toContain('/img/hero-mobile.webp')
    expect(preloadedImages).not.toContain('/img/hero.webp')
  })

  it.each([
    { theme: 'light', canvas: [250, 247, 240, 1] as Rgba, heroBg: [0, 67, 78, 1] as Rgba, islandBg: [255, 255, 255, 1] as Rgba, heroText: [255, 255, 255, 1] as Rgba, action: [3, 90, 105, 1] as Rgba },
    { theme: 'dark', canvas: [13, 17, 16, 1] as Rgba, heroBg: [0, 67, 78, 1] as Rgba, islandBg: [20, 25, 24, 1] as Rgba, heroText: [255, 255, 255, 1] as Rgba, action: [103, 186, 201, 1] as Rgba },
  ])('renders Search-First hero copy cleanly with WCAG AAA contrast in $theme', async ({ theme, canvas, heroBg, islandBg, heroText, action }) => {
    document.documentElement.classList.add(theme)
    stylesheets.push(await installActualHomepageStyles({ srgbFallback: true }))
    mockHomepageApi()

    const wrapper = await mountSuspended(HomePage, { global: { stubs: pageStubs }, attachTo: document.body })
    wrappers.push(wrapper)
    await flushUi()

    const root = wrapper.get<HTMLElement>('[data-home-pilot="clean-utility-v4"]')
    const heroStage = wrapper.get<HTMLElement>('.home-hero-stage')
    const searchIsland = wrapper.get<HTMLElement>('.home-hero__search-island')
    const title = wrapper.get<HTMLElement>('.home-hero__inner h1')
    const subtitle = wrapper.get<HTMLElement>('.hero-lead')
    const nearby = wrapper.get<HTMLElement>('.hero-nearby')
    const rootBackground = rgba(getComputedStyle(root.element).backgroundColor)
    const stageBackground = rgba(getComputedStyle(heroStage.element).backgroundColor)
    const islandBackground = rgba(getComputedStyle(searchIsland.element).backgroundColor)

    expect(title.text()).toContain('Cẩm nang du lịch và đặc sản Vĩnh Long')
    expect(subtitle.text()).toContain('Thông tin 124 xã, phường:')
    expect(rootBackground).toEqual(canvas)
    expect(stageBackground).toEqual(heroBg)
    expect(islandBackground).toEqual(islandBg)
    expect(rgba(getComputedStyle(title.element).color)).toEqual(heroText)
    expect(rgba(getComputedStyle(nearby.element).color)).toEqual(action)
    expect(contrast(rgba(getComputedStyle(title.element).color), stageBackground)).toBeGreaterThanOrEqual(7)
    expect(contrast(rgba(getComputedStyle(nearby.element).color), islandBackground)).toBeGreaterThanOrEqual(4.5)
  })

  it('renders 4 independent homepage sections for Điểm đến, Ẩm thực, Đặc sản OCOP, and Lưu trú without tab switching', async () => {
    mockHomepageApi()
    const wrapper = await mountSuspended(HomePage, { global: { stubs: pageStubs } })
    wrappers.push(wrapper)
    await flushUi()

    expect(wrapper.find('[role="tablist"]').exists()).toBe(false)
    expect(wrapper.get('[data-home-section="destinations"]').text()).toContain('Vườn ven sông')
    expect(wrapper.get('[data-home-section="cuisine"]').text()).toContain('Cá tai tượng chiên xù')
    expect(wrapper.get('[data-home-section="ocop"]').text()).toContain('Gốm đỏ Mang Thít')
    expect(wrapper.get('[data-home-section="stays"]').text()).toContain('Homestay Út Trinh')
  })

  it('keeps navigation and retry available when the homepage request fails', async () => {
    mockHomepageApi(
      () => Promise.reject(new Error('homepage unavailable')),
      () => Promise.resolve({ entities: [] }),
    )

    const wrapper = await mountSuspended(HomePage, { global: { stubs: pageStubs } })
    wrappers.push(wrapper)
    await flushUi()

    expect(wrapper.get('.hero-search')).toBeTruthy()
    expect(wrapper.get('[data-empty-state]').text()).toContain('Đang cập nhật dữ liệu')
    expect(wrapper.get('[data-empty-state] button').text()).toBe('Tải lại')
    expect(wrapper.find('.hero-quick-index').exists()).toBe(false)
    expect(wrapper.get('.hero-nearby').attributes('href')).toBe('/ban-do?near=1')
  })

  it('shows homepage empty state recovery action when catalog lists are empty', async () => {
    mockHomepageApi(
      () => Promise.resolve({
        month: 8,
        seasonal: [],
        experiences: [],
        products: [],
        top_dishes: [],
        stays: [],
        itineraries: [],
        upcoming_events: [],
        area_counts: {},
      }),
      () => Promise.resolve({ entities: [] }),
    )

    const wrapper = await mountSuspended(HomePage, { global: { stubs: pageStubs } })
    wrappers.push(wrapper)
    await flushUi()

    expect(wrapper.get('[data-empty-state]').text()).toContain('Đang cập nhật dữ liệu')
    expect(wrapper.get('[data-empty-state] a[href="/du-lich"]').text()).toContain('Khám phá điểm đến')
  })

  it('renders 4-block structure without legacy EntityFeature, StorySpread, AEO plaque, hubs, or community blocks', async () => {
    mockHomepageApi()
    const wrapper = await mountSuspended(HomePage, { global: { stubs: pageStubs } })
    wrappers.push(wrapper)
    await flushUi()

    expect(wrapper.find('[data-existing-entity-feature]').exists()).toBe(false)
    expect(wrapper.find('[data-existing-story-spread]').exists()).toBe(false)
    expect(wrapper.find('[data-home-aeo-plaque]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="context"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="hubs"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="community"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="for-you"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="live-context"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="events-craft"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="utilities"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="wards"]').exists()).toBe(false)
    expect(wrapper.findAll('.home-hub-card')).toHaveLength(0)
  })

  it('preserves the stable 5-section order across dark and light modes', async () => {
    mockHomepageApi()

    document.documentElement.classList.add('dark')
    const wrapper = await mountSuspended(HomePage, { global: { stubs: pageStubs } })
    wrappers.push(wrapper)
    await flushUi()

    const sectionOrder = () => wrapper
      .findAll('[data-home-section]')
      .map(node => node.attributes('data-home-section'))

    const darkOrder = sectionOrder()
    document.documentElement.classList.replace('dark', 'light')
    await nextTick()
    expect(sectionOrder()).toEqual(darkOrder)
    expect(darkOrder).toEqual([
      'editorial-lead',
      'destinations',
      'cuisine',
      'ocop',
      'stays',
    ])
  })

  it('keeps index.vue free of duplicate hero h1 and hero-sub typography styles', async () => {
    const fs = await import('node:fs')
    const content = fs.readFileSync('pages/index.vue', 'utf-8')
    expect(content).not.toContain('.home .hero h1 {')
    expect(content).not.toContain('.home .hero-sub {')
  })
})
