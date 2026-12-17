import { clearNuxtData } from '#app'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { defineComponent, h, nextTick } from 'vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import HomePage from '../pages/index.vue'
import TourismPage from '../pages/du-lich.vue'

const apiFetchMock = vi.hoisted(() => vi.fn())
mockNuxtImport('apiFetch', () => apiFetchMock)

const wrappers: Array<{ unmount: () => void }> = []
const NuxtImgStub = defineComponent({
  inheritAttrs: false,
  props: { src: String, alt: String },
  setup(props, { attrs }) {
    return () => h('img', { ...attrs, src: props.src, alt: props.alt })
  },
})

const commonStubs = {
  NuxtImg: NuxtImgStub,
  Breadcrumb: true,
  CountUp: { props: ['value'], template: '<span data-count-up>{{ value }}</span>' },
  EmptyState: { props: ['title', 'message'], template: '<div data-empty-state>{{ title }} {{ message }}<slot name="actions" /></div>' },
  FilterChips: true,
  SkeletonGrid: true,
  SaveButton: true,
  JourneyBar: true,
  JourneyActionRail: { template: '<nav data-journey-action-rail />' },
  SearchAutocomplete: { template: '<div data-home-search />' },
  IconLine: { props: ['name'], template: '<i :data-icon="name" />' },
}

const homeStubs = {
  ...commonStubs,
  HeroIllustration: { template: '<div data-legacy-media-feature="hero-background" />' },
  // Stub CỐ Ý cho component ĐÃ XOÁ (2026-08-27). Nghe vô lý nhưng đây chính là
  // cái bẫy: stub Vue khớp theo TÊN component, nên nếu ai đó thêm lại
  // <EntityFeature>/<StorySpread> vào template thì stub render dấu và khẳng định
  // bên dưới ĐỎ. Gỡ stub đi là khẳng định 'không được render' trở thành vô nghĩa —
  // dấu không bao giờ xuất hiện được nữa nên nó không bắt được gì.
  EntityFeature: { template: '<div data-legacy-media-feature="entity-feature" />' },
  StorySpread: { template: '<div data-legacy-media-feature="story-spread" />' },
  EntityCard: { props: ['entity'], template: '<article data-legacy-entity-card>{{ entity.name }}</article>' },
}

const catalogStubs = {
  ...commonStubs,
  CatalogSpotlight: { template: '<section data-legacy-media-feature="catalog-spotlight" />' },
  CatalogInterstitial: { template: '<section data-catalog-interstitial />' },
  EntityCard: { props: ['entity'], template: '<article data-legacy-entity-card>{{ entity.name }}</article>' },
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
  await clearNuxtData()
})

function homeFixture() {
  return {
    month: 8,
    seasonal_tagline: 'Theo dòng sông, gặp mùa trái chín',
    experiences: [
      {
        id: 'experience-1',
        name: 'Vườn ven sông',
        type: 'experience',
        summary: 'Đi giữa vườn cây.',
        images: ['/img/entities/experience-1.webp'],
        quality: { source_tier: 'official' },
      },
    ],
    products: [
      { id: 'product-1', name: 'Bưởi Năm Roi Bình Minh', type: 'product', summary: 'Đặc sản trái cây.' },
    ],
    upcoming_events: [
      {
        id: 'event-1',
        name: 'Lễ hội sông nước',
        type: 'event',
        days_until: 1,
        attributes: { date_start: '2026-08-10' },
        source_freshness: {
          source_tier: 'official',
          source_title: 'Cổng thông tin Vĩnh Long',
          source_url: 'https://vinhlong.gov.vn',
          updated_at: '2026-08-09T07:00:00+07:00',
          freshness_status: 'fresh',
        },
      },
      {
        id: 'event-2',
        name: 'Đêm đờn ca',
        type: 'event',
        days_until: 4,
        attributes: { date_start: '2026-08-13' },
        source_freshness: {
          source_tier: 'official',
          source_title: 'Cổng thông tin Vĩnh Long',
          source_url: 'https://vinhlong.gov.vn',
          updated_at: '2026-08-09T07:00:00+07:00',
          freshness_status: 'fresh',
        },
      },
    ],
    seasonal: [
      { id: 'season-1', name: 'Chôm chôm Bình Hòa Phước', type: 'product' },
      { id: 'season-2', name: 'Bưởi Năm Roi', type: 'product' },
    ],
    top_dishes: [
      { id: 'dish-1', name: 'Bún nước lèo Trà Vinh', type: 'dish', summary: 'Đặc sản ẩm thực.' },
    ],
    stays: [
      { id: 'stay-1', name: 'Nhà vườn Cù Lao An Bình', type: 'accommodation', summary: 'Nghỉ giữa vườn cây.' },
    ],
    itineraries: [],
    area_counts: { 'long-ho': 1 },
  }
}

function catalogFixture() {
  return {
    entities: [
      {
        id: 'craft-1',
        type: 'craft_village',
        name: 'Làng gốm Mang Thít',
        summary: 'Theo dấu đất và lửa dọc sông Cổ Chiên.',
        area: 'Mang Thít',
        quality: { source_tier: 'official', source_title: 'Cổng thông tin Vĩnh Long', source_url: 'https://vinhlong.gov.vn' },
        source_freshness: { source_tier: 'official', source_title: 'Cổng thông tin Vĩnh Long', source_url: 'https://vinhlong.gov.vn', updated_at: '2026-08-09T07:00:00+07:00', freshness_status: 'fresh' },
      },
      {
        id: 'stay-1',
        type: 'accommodation',
        name: 'Nhà vườn Cù Lao An Bình',
        summary: 'Một điểm nghỉ giữa vườn cây.',
        area: 'Long Hồ',
        images: ['/img/entities/stay-1.webp'],
        quality: { source_tier: 'community' },
        source_freshness: { source_tier: 'community', updated_at: '2026-07-20T07:00:00+07:00', freshness_status: 'aging' },
      },
    ],
    total: 2,
  }
}

describe('Clean Utility v4.0 public discovery composition', () => {
  it('orders search-first hero and 4 distinct bentre-style domain blocks cleanly without redundant hubs/context strips', async () => {
    apiFetchMock.mockImplementation((url: unknown) => {
      const path = String(url)
      if (path === '/api/homepage') return Promise.resolve(homeFixture())
      if (path.startsWith('/api/entities?')) return Promise.resolve({ entities: [] })
      return Promise.resolve({})
    })

    const wrapper = await mountSuspended(HomePage, { global: { stubs: homeStubs } })
    wrappers.push(wrapper)
    await flushUi()

    const anatomy = wrapper
      .findAll('[data-home-section]')
      .map(node => node.attributes('data-home-section'))

    expect(anatomy).toEqual([
      'editorial-lead',
      'destinations',
      'cuisine',
      'ocop',
      'stays',
    ])
    expect(wrapper.findAll('[data-legacy-media-feature]')).toHaveLength(0)
    expect(wrapper.find('.spot-visual').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="context"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="hubs"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="live-context"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="events-craft"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="utilities"]').exists()).toBe(false)
    expect(wrapper.find('[data-home-section="wards"]').exists()).toBe(false)

    const sectionLinks = wrapper.findAll('.home-section__head a.see-all')
    expect(sectionLinks).toHaveLength(4)
    expect(sectionLinks.every(link => /^\/(?!\/)/.test(link.attributes('href') || ''))).toBe(true)
    expect(wrapper.find('.hero-quick-index').exists()).toBe(false)
  })

  it('keeps degraded homepage data free of fabricated metrics', async () => {
    apiFetchMock.mockImplementation((url: unknown) => {
      const path = String(url)
      if (path === '/api/homepage') return Promise.reject(new Error('homepage unavailable'))
      if (path.startsWith('/api/entities?')) return Promise.resolve({ entities: [] })
      return Promise.resolve({})
    })

    const wrapper = await mountSuspended(HomePage, { global: { stubs: homeStubs } })
    wrappers.push(wrapper)
    await flushUi()

    expect(wrapper.find('[data-home-metric]').exists()).toBe(false)
    expect(wrapper.find('[data-count-up]').exists()).toBe(false)
    expect(wrapper.text()).not.toMatch(/\b5[,.]0\b|\b\d+\s+(lượt xem|đánh giá|thành viên)\b/i)
  })

  it('orders catalog results cleanly using compact sticky controls and uniform contracts', async () => {
    apiFetchMock.mockResolvedValue(catalogFixture())

    const wrapper = await mountSuspended(TourismPage, { global: { stubs: catalogStubs } })
    wrappers.push(wrapper)
    await flushUi()

    expect(wrapper.findAll('[data-catalog-section]').map(node => node.attributes('data-catalog-section'))).toEqual([
      'results',
    ])

    const contracts = wrapper.get('[data-catalog-section="results"]').findAll('[data-entity-contract]')
    expect(contracts).toHaveLength(2)
    expect(contracts.map(item => item.attributes('data-entity-contract')).sort()).toEqual(['entity-row', 'entity-tile'])
    expect(wrapper.find('[data-catalog-interstitial]').exists()).toBe(false)
    expect(wrapper.find('.atlas-hero-stats').exists()).toBe(false)
    expect(wrapper.find('[data-catalog-section="evidence"]').exists()).toBe(false)
  })

  it('hydrates catalog filter from the effective deep-linked type query', async () => {
    const fixture = catalogFixture()
    apiFetchMock.mockImplementation((url: unknown) => {
      const u = new URL(String(url), 'http://localhost')
      const typeParam = u.searchParams.get('type') || ''
      const types = typeParam ? typeParam.split(',') : []
      const entities = types.length === 1
        ? fixture.entities.filter(e => e.type === types[0])
        : fixture.entities
      return Promise.resolve({ entities, total: entities.length })
    })

    const wrapper = await mountSuspended(TourismPage, {
      route: '/du-lich?type=craft_village',
      global: { stubs: catalogStubs },
    })
    wrappers.push(wrapper)
    await flushUi()

    const craftPill = wrapper.findAll('.catalog-cat-pill').find(btn => btn.text().includes('Làng nghề'))!
    expect(craftPill).toBeTruthy()
    expect(craftPill.attributes('aria-pressed')).toBe('true')
    expect(wrapper.find('.catalog-reset-btn').exists()).toBe(true)
    expect(wrapper.get('[data-catalog-section="results"]').text()).toContain('Làng gốm Mang Thít')
    expect(wrapper.get('[data-catalog-section="results"]').text()).not.toContain('Nhà vườn Cù Lao An Bình')
  })

  it('uses vector icons for catalog view toggles instead of glyph buttons', async () => {
    apiFetchMock.mockResolvedValue(catalogFixture())

    const wrapper = await mountSuspended(TourismPage, { global: { stubs: catalogStubs } })
    wrappers.push(wrapper)
    await flushUi()

    for (const button of wrapper.findAll('.vt-btn')) {
      expect(button.text().trim()).toBe('')
      expect(button.find('[data-icon]').exists()).toBe(true)
    }
  })
})
