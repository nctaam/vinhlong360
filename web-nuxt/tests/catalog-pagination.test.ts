import { clearNuxtData } from '#app'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { defineComponent, h, nextTick } from 'vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import CatalogPagination from '../components/CatalogPagination.vue'
import { useCategoryCatalogPagination } from '../composables/useCategoryCatalogPagination'
import { CARD_TYPES } from '../composables/useConstants'
import { CATALOG_SUB_BUCKETS, getSubBucketsForType, resolveBucketSlugs } from '../utils/catalogTaxonomy'

const apiFetchMock = vi.hoisted(() => vi.fn())
mockNuxtImport('apiFetch', () => apiFetchMock)

const wrappers: Array<{ unmount: () => void }> = []

async function flushUi() {
  await new Promise(resolve => setTimeout(resolve, 0))
  await nextTick()
  await new Promise(resolve => setTimeout(resolve, 0))
  await nextTick()
}

beforeEach(() => {
  apiFetchMock.mockReset()
})

afterEach(async () => {
  for (const w of wrappers.splice(0)) w.unmount()
  await clearNuxtData()
})

describe('catalogTaxonomy (11 entity types, Vietnamese labels only)', () => {
  it('covers all 11 CARD_TYPES with clean Vietnamese bucket labels', () => {
    for (const t of CARD_TYPES) {
      const buckets = CATALOG_SUB_BUCKETS[t]
      expect(buckets, `Missing CATALOG_SUB_BUCKETS for ${t}`).toBeTruthy()
      expect(buckets!.length).toBeGreaterThanOrEqual(2)
      for (const b of buckets!) {
        expect(b.label).not.toMatch(/^[a-z0-9_-]+$/)
        expect(b.slugs.length).toBeGreaterThan(0)
      }
    }
  })

  it('aggregates counts per bucket and omits 0-count or unknown raw slugs', () => {
    const opts = getSubBucketsForType('attraction', {
      'pagoda': 5,
      'church': 3,
      'eco-tourism': 4,
      'unknown_english_slug': 99,
    })
    expect(opts.map(o => [o.key, o.count])).toEqual([
      ['tam-linh', 8],
      ['miet-vuon', 4],
    ])
    expect(opts.some(o => o.label.includes('unknown_english_slug'))).toBe(false)
  })

  it('resolves bucket slugs and handles all/unknown cleanly', () => {
    expect(resolveBucketSlugs('craft_village', 'gom-dat')).toContain('pottery')
    expect(resolveBucketSlugs('craft_village', 'all')).toEqual([])
    expect(resolveBucketSlugs('craft_village', 'khong-ton-tai')).toEqual([])
  })
})

describe('CatalogPagination component (12 / 24 toggle + NuxtLink pagination)', () => {
  const NuxtLinkStub = defineComponent({
    props: ['to', 'custom'],
    setup(props, { slots }) {
      return () => {
        const to = props.to as string | { path?: string; query?: Record<string, string> }
        const href = typeof to === 'string'
          ? to
          : `${to?.path || '/'}${to?.query && Object.keys(to.query).length ? `?${new URLSearchParams(to.query).toString()}` : ''}`
        if (props.custom !== undefined) return slots.default?.({ href })
        return h('a', { href }, slots.default?.())
      }
    },
  })

  it('hides completely when total <= 12 on page 1', async () => {
    const wrapper = await mountSuspended(CatalogPagination, {
      props: {
        total: 10,
        currentPage: 1,
        perPage: 24,
        buildPageTo: p => ({ path: '/du-lich', query: p > 1 ? { page: String(p) } : {} }),
      },
      global: { stubs: { IconLine: true, NuxtLink: NuxtLinkStub } },
    })
    wrappers.push(wrapper)
    expect(wrapper.find('nav.catalog-pagination').exists()).toBe(false)
  })

  it('renders 12 / 24 switcher without page buttons when 12 < total <= 24', async () => {
    const wrapper = await mountSuspended(CatalogPagination, {
      props: {
        total: 18,
        currentPage: 1,
        perPage: 24,
        buildPageTo: p => ({ path: '/du-lich', query: p > 1 ? { page: String(p) } : {} }),
      },
      global: { stubs: { IconLine: true, NuxtLink: NuxtLinkStub } },
    })
    wrappers.push(wrapper)
    expect(wrapper.find('nav.catalog-pagination').exists()).toBe(true)
    expect(wrapper.find('.catalog-pagination__list').exists()).toBe(false)

    const btn12 = wrapper.findAll('.catalog-per-page__btn').find(b => b.text().trim() === '12')!
    expect(btn12).toBeTruthy()
    await btn12.trigger('click')
    expect(wrapper.emitted('update:perPage')?.[0]).toEqual([12])
  })

  it('renders real NuxtLinks, aria-current, ellipsis, and emits update:page', async () => {
    const wrapper = await mountSuspended(CatalogPagination, {
      props: {
        total: 240,
        currentPage: 5,
        perPage: 24,
        buildPageTo: p => ({ path: '/dia-diem', query: p > 1 ? { page: String(p) } : {} }),
      },
      global: { stubs: { IconLine: true, NuxtLink: NuxtLinkStub } },
    })
    wrappers.push(wrapper)

    expect(wrapper.get('.catalog-pagination__summary').text()).toContain('Trang 5 / 10')
    expect(wrapper.get('.catalog-pagination__summary').text()).toContain('97–120 / 240')
    expect(wrapper.get('[aria-current="page"]').text().trim()).toBe('5')
    expect(wrapper.findAll('.catalog-page-ellipsis').length).toBeGreaterThanOrEqual(2)

    const page6 = wrapper.get('a[aria-label="Trang 6"]')
    expect(page6.attributes('href')).toContain('page=6')
    await page6.trigger('click')
    expect(wrapper.emitted('update:page')?.[0]).toEqual([6])
  })
})

describe('useCategoryCatalogPagination composable (SSR, URL sync, clamping, zero warnings)', () => {
  const Host = defineComponent({
    async setup() {
      const state = await useCategoryCatalogPagination({
        key: 'test-cat',
        allowedTypes: ['attraction', 'craft_village'],
      })
      return state
    },
    template: `
      <div>
        <span data-page>{{ page }}</span>
        <span data-limit>{{ perPage }}</span>
        <span data-type>{{ typeFilter }}</span>
        <span data-total>{{ total }}</span>
        <button data-set-12 @click="setPerPage(12)">12</button>
        <button data-set-type @click="setType('craft_village')">craft</button>
        <button data-set-page2 @click="setPage(2)">p2</button>
      </div>
    `,
  })

  it('requests compact card fields + facets and emits no lifecycle warnings', async () => {
    const warnSpy = vi.spyOn(console, 'warn').mockImplementation(() => {})
    try {
      apiFetchMock.mockResolvedValue({
        entities: Array.from({ length: 12 }, (_, i) => ({
          id: `e-${i}`,
          name: `Mục ${i}`,
          type: 'attraction',
        })),
        total: 30,
        facets: {
          total: 30,
          by_type: { attraction: 20, craft_village: 10 },
          by_sub_category: { pagoda: 5 },
          by_type_sub_category: { attraction: { pagoda: 5 } },
        },
      })

      const wrapper = await mountSuspended(Host, { route: '/du-lich' })
      wrappers.push(wrapper)
      await flushUi()

      expect(apiFetchMock).toHaveBeenCalled()
      const calledUrl = String(apiFetchMock.mock.calls[0]?.[0] || '')
      expect(calledUrl).toContain('fields=card')
      expect(calledUrl).toContain('include_facets=1')
      expect(calledUrl).toContain('facet_types=attraction%2Ccraft_village')
      expect(calledUrl).toContain('limit=24')
      expect(calledUrl).toContain('offset=0')

      await wrapper.get('[data-set-page2]').trigger('click')
      await flushUi()
      expect(wrapper.get('[data-page]').text()).toBe('2')

      // Switching perPage resets page to 1 and updates limit=12
      await wrapper.get('[data-set-12]').trigger('click')
      await flushUi()
      expect(wrapper.get('[data-limit]').text()).toBe('12')
      expect(wrapper.get('[data-page]').text()).toBe('1')
      const lastUrl = String(apiFetchMock.mock.calls.at(-1)?.[0] || '')
      expect(lastUrl).toContain('limit=12')
      expect(lastUrl).toContain('offset=0')

      // Ensure no Vue lifecycle warnings occurred
      const lifecycleWarns = warnSpy.mock.calls
        .map(args => args.join(' '))
        .filter(msg => msg.includes('onMounted') || msg.includes('onUnmounted'))
      expect(lifecycleWarns).toEqual([])
    } finally {
      warnSpy.mockRestore()
    }
  })

  it('clamps out-of-range ?page=99 cleanly down to maxPages', async () => {
    apiFetchMock.mockResolvedValue({
      entities: [{ id: 'e-1', name: 'Mục 1', type: 'attraction' }],
      total: 15,
      facets: { total: 15, by_type: { attraction: 15 }, by_sub_category: {} },
    })

    const wrapper = await mountSuspended(Host, { route: '/du-lich?page=99&limit=12' })
    wrappers.push(wrapper)
    await flushUi()

    expect(wrapper.get('[data-limit]').text()).toBe('12')
    expect(wrapper.get('[data-page]').text()).toBe('2')
  })
})
