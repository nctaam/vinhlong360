import { mountSuspended } from '@nuxt/test-utils/runtime'
import { afterEach, describe, expect, it } from 'vitest'
import { defineComponent, h } from 'vue'
import SearchAutocomplete from '../components/SearchAutocomplete.vue'
import { installActualHomepageStyles } from './helpers/installHomepageStyles'

const wrappers: Array<{ unmount: () => void }> = []
const stylesheets: HTMLStyleElement[] = []

function rgb(value: string): [number, number, number] {
  const shortHex = /^#([0-9a-f]{3})$/i.exec(value.trim())
  if (shortHex) {
    return shortHex[1]!.split('').map(c => Number.parseInt(c + c, 16)) as [number, number, number]
  }
  const hex = /^#([0-9a-f]{6})$/i.exec(value.trim())
  if (hex) {
    const n = Number.parseInt(hex[1]!, 16)
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255]
  }
  const match = /rgba?\(\s*([0-9.]+)[, ]+([0-9.]+)[, ]+([0-9.]+)/.exec(value)
  if (!match) throw new Error(`Expected computed RGB color, received: ${value}`)
  return [Number(match[1]), Number(match[2]), Number(match[3])]
}

function luminance(color: [number, number, number]) {
  const channels = color.map((channel) => {
    const normalized = channel / 255
    return normalized <= .04045 ? normalized / 12.92 : ((normalized + .055) / 1.055) ** 2.4
  })
  return .2126 * channels[0]! + .7152 * channels[1]! + .0722 * channels[2]!
}

function contrast(foreground: [number, number, number], background: [number, number, number]) {
  const a = luminance(foreground)
  const b = luminance(background)
  return (Math.max(a, b) + .05) / (Math.min(a, b) + .05)
}

function cascadeFixture(tokens: Record<string, string>) {
  return defineComponent({
    setup: () => () => h('main', {
      class: 'home',
      'data-home-pilot': 'clean-utility-v4',
      'data-color-system': 'tri-region-v1',
      'data-page-recipe': 'homepage',
      style: tokens,
    }, [
      h('section', { class: 'home-hero', 'data-test-hero': '' }, [
        h('div', { class: 'home-hero-stage' }, [
          h('div', { class: 'home-hero__inner' }, [
            h('div', { class: 'home-hero__content' }, [
              h('h1', 'Tra cứu du lịch, ẩm thực và đặc sản Vĩnh Long'),
              h('p', { class: 'hero-lead' }, 'Điểm đến, món ngon, sản phẩm OCOP, bản đồ và lịch trình tại 124 xã, phường tỉnh Vĩnh Long.'),
              h('div', { class: 'home-hero__search-island' }, [
                h(SearchAutocomplete, {
                  class: 'hero-search hero-ac',
                  'data-home-search': '',
                  'data-color-role': 'action-primary',
                }),
                h('a', { class: 'hero-nearby', href: '#nearby' }, 'Gần bạn'),
              ]),
            ]),
          ]),
        ]),
      ]),
      h('section', { class: 'home-section' }, [
        h('div', { class: 'home-section__head' }, [
          h('h2', 'Điểm đến và Di tích'),
          h('a', { class: 'see-all', href: '/du-lich' }, 'Xem tất cả'),
        ]),
        h('div', { class: 'home-bento-1-4' }, [
          h('article', { class: 'card' }, [
            h('div', { class: 'card-b' }, [
              h('h3', { class: 'card-name' }, 'Chùa Âng'),
              h('p', { class: 'summary' }, 'Di tích kiến trúc Khmer tại Phường Nguyệt Hóa.'),
            ]),
          ]),
        ]),
      ]),
    ]),
  })
}

async function mountCascade(tokens: Record<string, string>) {
  stylesheets.push(await installActualHomepageStyles({ srgbFallback: true }))
  const wrapper = await mountSuspended(cascadeFixture(tokens), { attachTo: document.body })
  wrappers.push(wrapper)
  return wrapper
}

afterEach(() => {
  for (const wrapper of wrappers.splice(0)) wrapper.unmount()
  for (const stylesheet of stylesheets.splice(0)) stylesheet.remove()
  document.documentElement.classList.remove('dark', 'light')
  localStorage.clear()
})

describe('Homepage Clean Utility computed color cascade', () => {
  it.each([
    {
      theme: 'light',
      canvas: [250, 250, 248] as [number, number, number],
      heroStageBg: [1, 62, 72] as [number, number, number],
      surface: [255, 255, 255] as [number, number, number],
      heroText: [255, 255, 255] as [number, number, number],
      text: [18, 22, 22] as [number, number, number],
      muted: [76, 83, 83] as [number, number, number],
    },
    {
      theme: 'dark',
      canvas: [10, 13, 13] as [number, number, number],
      heroStageBg: [1, 62, 72] as [number, number, number],
      surface: [19, 23, 23] as [number, number, number],
      heroText: [255, 255, 255] as [number, number, number],
      text: [240, 242, 242] as [number, number, number],
      muted: [171, 179, 179] as [number, number, number],
    },
  ])('keeps rendered hero and section heading text AA/AAA on $theme surfaces', async ({ theme, canvas, heroStageBg, surface, heroText, text }) => {
    document.documentElement.classList.add(theme)
    const wrapper = await mountCascade({})

    const mainStyle = getComputedStyle(wrapper.get<HTMLElement>('main.home').element)
    const stageStyle = getComputedStyle(wrapper.get<HTMLElement>('.home-hero-stage').element)
    const islandStyle = getComputedStyle(wrapper.get<HTMLElement>('.home-hero__search-island').element)
    const h1Style = getComputedStyle(wrapper.get<HTMLElement>('h1').element)
    const sectionH2Style = getComputedStyle(wrapper.get<HTMLElement>('.home-section__head h2').element)
    const leadStyle = getComputedStyle(wrapper.get<HTMLElement>('.hero-lead').element)

    expect(rgb(mainStyle.backgroundColor)).toEqual(canvas)
    expect(rgb(stageStyle.backgroundColor)).toEqual(heroStageBg)
    expect(rgb(islandStyle.backgroundColor)).toEqual(surface)
    expect(rgb(h1Style.color)).toEqual(heroText)
    expect(rgb(sectionH2Style.color)).toEqual(text)
    expect(contrast(rgb(h1Style.color), rgb(stageStyle.backgroundColor))).toBeGreaterThanOrEqual(7)
    expect(contrast(rgb(sectionH2Style.color), canvas)).toBeGreaterThanOrEqual(7)
    expect(contrast(rgb(leadStyle.color), rgb(stageStyle.backgroundColor))).toBeGreaterThanOrEqual(7)
  })

  it.each([
    {
      theme: 'light',
      surface: [255, 255, 255] as [number, number, number],
      action: [7, 85, 98] as [number, number, number],
      onAction: [255, 255, 255] as [number, number, number],
    },
    {
      theme: 'dark',
      surface: [19, 23, 23] as [number, number, number],
      action: [106, 195, 204] as [number, number, number],
      onAction: [10, 13, 13] as [number, number, number],
    },
  ])('keeps active hero search, River Teal links, and nearby action high-contrast in $theme', async ({ theme, surface, action, onAction }) => {
    document.documentElement.classList.add(theme)
    const wrapper = await mountCascade({})

    const island = wrapper.get<HTMLElement>('.home-hero__search-island').element
    const input = wrapper.get<HTMLInputElement>('[data-home-search] input').element
    input.focus()
    expect(document.activeElement).toBe(input)
    const islandStyle = getComputedStyle(island)
    expect(rgb(islandStyle.backgroundColor)).toEqual(surface)
    expect(contrast(onAction, action)).toBeGreaterThanOrEqual(4.5)

    expect(['', 'none']).toContain(getComputedStyle(wrapper.get<HTMLElement>('.hero-nearby').element).textShadow)

    const seeAllStyle = getComputedStyle(wrapper.get<HTMLElement>('.see-all').element)
    expect(rgb(seeAllStyle.color)).toEqual(action)

    const nearby = wrapper.get<HTMLElement>('.hero-nearby').element
    nearby.focus()
    expect(document.activeElement).toBe(nearby)
    expect(rgb(getComputedStyle(nearby).color)).toEqual(action)
  })
})
