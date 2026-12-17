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
                h('a', { class: 'hero-nearby', href: '#nearby' }, 'Tìm quanh tôi'),
              ]),
              h('nav', { class: 'hero-quick-index' }, [
                h('a', { class: 'hero-quick-link', href: '/dia-diem' }, 'Điểm đến'),
              ]),
            ]),
          ]),
        ]),
      ]),
      h('section', { class: 'home-section home-utilities' }, [
        h('div', { class: 'home-tabs', role: 'tablist' }, [
          h('button', { type: 'button', role: 'tab', class: 'home-tab active', 'aria-selected': 'true' }, 'Điểm đến'),
          h('button', { type: 'button', role: 'tab', class: 'home-tab', 'aria-selected': 'false' }, 'Ẩm thực'),
        ]),
        h('nav', { class: 'home-utility-grid' }, [
          h('a', { class: 'home-utility-card', href: '/ban-do' }, [
            h('div', { class: 'home-utility-card__body' }, [
              h('h3', 'Bản đồ'),
              h('p', 'Tìm điểm đến theo khu vực.'),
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
      canvas: [250, 247, 240] as [number, number, number],
      heroStageBg: [0, 67, 78] as [number, number, number],
      surface: [255, 255, 255] as [number, number, number],
      heroText: [255, 255, 255] as [number, number, number],
      text: [28, 25, 23] as [number, number, number],
      muted: [87, 83, 78] as [number, number, number],
    },
    {
      theme: 'dark',
      canvas: [13, 17, 16] as [number, number, number],
      heroStageBg: [0, 67, 78] as [number, number, number],
      surface: [20, 25, 24] as [number, number, number],
      heroText: [255, 255, 255] as [number, number, number],
      text: [241, 244, 243] as [number, number, number],
      muted: [163, 174, 172] as [number, number, number],
    },
  ])('keeps rendered hero and utility text AA/AAA on $theme surfaces', async ({ theme, canvas, heroStageBg, surface, heroText, text, muted }) => {
    document.documentElement.classList.add(theme)
    const wrapper = await mountCascade({})

    const mainStyle = getComputedStyle(wrapper.get<HTMLElement>('main.home').element)
    const stageStyle = getComputedStyle(wrapper.get<HTMLElement>('.home-hero-stage').element)
    const islandStyle = getComputedStyle(wrapper.get<HTMLElement>('.home-hero__search-island').element)
    const h1Style = getComputedStyle(wrapper.get<HTMLElement>('h1').element)
    const utilityCardStyle = getComputedStyle(wrapper.get<HTMLElement>('.home-utility-card').element)
    const utilityHeadingStyle = getComputedStyle(wrapper.get<HTMLElement>('.home-utility-card h3').element)
    const utilityCopyStyle = getComputedStyle(wrapper.get<HTMLElement>('.home-utility-card p').element)

    expect(rgb(mainStyle.backgroundColor)).toEqual(canvas)
    expect(rgb(stageStyle.backgroundColor)).toEqual(heroStageBg)
    expect(rgb(islandStyle.backgroundColor)).toEqual(surface)
    expect(rgb(h1Style.color)).toEqual(heroText)
    expect(rgb(utilityCardStyle.backgroundColor)).toEqual(surface)
    expect(rgb(utilityHeadingStyle.color)).toEqual(text)
    expect(rgb(utilityCopyStyle.color)).toEqual(muted)
    expect(contrast(rgb(h1Style.color), rgb(stageStyle.backgroundColor))).toBeGreaterThanOrEqual(7)
    expect(contrast(rgb(utilityHeadingStyle.color), rgb(utilityCardStyle.backgroundColor))).toBeGreaterThanOrEqual(7)
    expect(contrast(rgb(utilityCopyStyle.color), rgb(utilityCardStyle.backgroundColor))).toBeGreaterThanOrEqual(4.5)
  })

  it.each([
    {
      theme: 'light',
      surface: [255, 255, 255] as [number, number, number],
      action: [3, 90, 105] as [number, number, number],
      onAction: [255, 255, 255] as [number, number, number],
    },
    {
      theme: 'dark',
      surface: [20, 25, 24] as [number, number, number],
      action: [94, 177, 192] as [number, number, number],
      onAction: [13, 17, 16] as [number, number, number],
    },
  ])('keeps active hero search, River Teal tab, and nearby link high-contrast in $theme', async ({ theme, surface, action, onAction }) => {
    document.documentElement.classList.add(theme)
    const wrapper = await mountCascade({})

    const search = wrapper.get<HTMLElement>('[data-home-search]').element
    const input = wrapper.get<HTMLInputElement>('[data-home-search] input').element
    input.focus()
    expect(document.activeElement).toBe(input)
    const searchStyle = getComputedStyle(search)
    expect(rgb(searchStyle.backgroundColor)).toEqual(surface)
    expect(contrast(onAction, action)).toBeGreaterThanOrEqual(4.5)

    expect(['', 'none']).toContain(getComputedStyle(wrapper.get<HTMLElement>('.hero-nearby').element).textShadow)

    const activeTabStyle = getComputedStyle(wrapper.get<HTMLElement>('.home-tab.active').element)
    expect(rgb(activeTabStyle.backgroundColor)).toEqual(action)
    expect(rgb(activeTabStyle.color)).toEqual(onAction)
    expect(contrast(rgb(activeTabStyle.color), rgb(activeTabStyle.backgroundColor))).toBeGreaterThanOrEqual(4.5)

    const nearby = wrapper.get<HTMLElement>('.hero-nearby').element
    nearby.focus()
    expect(document.activeElement).toBe(nearby)
    expect(rgb(getComputedStyle(nearby).color)).toEqual(action)
  })
})
