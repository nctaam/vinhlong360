import { clearNuxtData } from '#app'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { defineComponent, h, nextTick } from 'vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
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
const stubs = {
  NuxtImg: NuxtImgStub,
  Breadcrumb: true,
  CountUp: { props: ['value'], template: '<span>{{ value }}</span>' },
  FilterChips: {
    props: ['filters', 'modelValue'],
    emits: ['update:modelValue'],
    template: '<div data-filter-chips><button v-for="filter in filters" :key="filter.key" type="button" :data-filter-key="filter.key" @click="$emit(\'update:modelValue\', [filter.key])">{{ filter.label }}</button></div>',
  },
  EmptyState: true,
  SkeletonGrid: true,
  SaveButton: true,
  ImageDisclosure: true,
  JourneyBar: true,
  IconLine: { props: ['name'], template: '<i :data-icon="name" />' },
}

async function flushUi() {
  await new Promise(resolve => setTimeout(resolve, 0))
  await nextTick()
  await new Promise(resolve => setTimeout(resolve, 0))
}

beforeEach(() => apiFetchMock.mockReset())
afterEach(async () => {
  for (const wrapper of wrappers.splice(0)) wrapper.unmount()
  await clearNuxtData()
})

describe('Discovery Clean Utility catalog behavior (du-lich)', () => {
  it('filters tourism entities cleanly via unified sticky bar without Spotlight, Interstitial, or card SourceMark clutter', async () => {
    const items = [
      {
        id: 'craft-1',
        type: 'craft_village',
        name: 'Làng gốm',
        summary: 'Một làng nghề ven sông với câu chuyện dài về đất, lửa và những gia đình còn giữ lò gốm đỏ.',
        quality: { source_tier: 'official' },
      },
      { id: 'exp-1', type: 'experience', name: 'Nhà vườn', quality: { source_tier: 'verified' } },
    ]
    apiFetchMock.mockImplementation((url: unknown) => {
      const u = new URL(String(url), 'http://localhost')
      const typeParam = u.searchParams.get('type') || ''
      const types = typeParam ? typeParam.split(',') : []
      const filtered = types.length === 1 ? items.filter(e => e.type === types[0]) : items
      return Promise.resolve({ entities: filtered, total: filtered.length })
    })

    const wrapper = await mountSuspended(TourismPage, { global: { stubs } })
    wrappers.push(wrapper)
    await flushUi()

    expect(wrapper.get('.catalog-head h1').text()).toContain('Du lịch Vĩnh Long')
    expect(wrapper.find('.cspot').exists()).toBe(false)
    expect(wrapper.find('.catalog-interstitial').exists()).toBe(false)
    expect(wrapper.find('[data-catalog-section="evidence"]').exists()).toBe(false)
    expect(wrapper.text()).not.toContain('Chưa rõ nguồn')
    expect(wrapper.text()).not.toContain('Đã xác minh')
    expect(wrapper.get('.catalog-result-count').text()).toContain('2 kết quả')

    const expPill = wrapper.findAll('.catalog-cat-pill').find(btn => btn.text().includes('Trải nghiệm'))!
    expect(expPill).toBeTruthy()
    await expPill.trigger('click')
    await flushUi()
    expect(wrapper.get('.catalog-result-count').text()).toContain('1 kết quả')
    expect(wrapper.text()).toContain('Nhà vườn')
    expect(wrapper.text()).not.toContain('Làng gốm')

    await wrapper.get('.catalog-reset-btn').trigger('click')
    await flushUi()
    expect(wrapper.get('.catalog-result-count').text()).toContain('2 kết quả')
  })

  it('keeps the unfiltered discovery state accessible with view-mode toggle', async () => {
    apiFetchMock.mockResolvedValue({ entities: [], total: 0 })
    const wrapper = await mountSuspended(TourismPage, { global: { stubs } })
    wrappers.push(wrapper)
    await flushUi()

    const listBtn = wrapper.get('button[aria-label="Dạng danh sách"]')
    await listBtn.trigger('click')
    await nextTick()
    expect(listBtn.attributes('aria-pressed')).toBe('true')
  })
})
