import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { defineComponent, h } from 'vue'
import ThemeModeControl from '../components/shell/ThemeModeControl.vue'
import { ACCESSIBILITY_STORAGE_KEY, useAccessibilityProfile } from '../composables/useAccessibilityProfile'
import { PROVINCE_STORAGE_PREFIX } from '../utils/provinceConfig'

const colorMode = vi.hoisted(() => ({ value: 'light' as unknown, preference: 'light' as unknown }))
mockNuxtImport('useColorMode', () => () => colorMode)
const wrappers: Array<{ unmount: () => void }> = []

afterEach(() => {
  for (const wrapper of wrappers.splice(0)) wrapper.unmount()
  colorMode.value = 'light'
  colorMode.preference = 'light'
  localStorage.clear()
  document.documentElement.classList.remove('light', 'dark')
  delete document.documentElement.dataset.theme
})

describe('public theme mode control', () => {
  it('offers explicit Light-first Parchment and Nocturne toggle button', async () => {
    const wrapper = await mountSuspended(ThemeModeControl, { attachTo: document.body })
    wrappers.push(wrapper)
    const toggle = wrapper.get('button[data-theme-toggle]')
    expect(wrapper.findAll('button')).toHaveLength(1)
    expect(toggle.attributes('data-theme-mode')).toBe('light')
    expect(toggle.attributes('aria-pressed')).toBe('false')
    expect(toggle.attributes('aria-label')).toBe('Chuyển sang giao diện tối')
    expect(document.documentElement.dataset.theme).toBe('parchment')
  })

  it('uses Light-first Parchment as the deterministic fallback for unsupported values', async () => {
    colorMode.value = 'unknown'
    colorMode.preference = 'unknown'
    const wrapper = await mountSuspended(ThemeModeControl)
    wrappers.push(wrapper)
    const toggle = wrapper.get('button[data-theme-toggle]')
    expect(toggle.attributes('data-theme-mode')).toBe('light')
    expect(toggle.attributes('aria-pressed')).toBe('false')
    expect(document.documentElement.dataset.theme).toBe('parchment')
  })

  it('persists the selected mode through the accessibility profile and keeps focus', async () => {
    const wrapper = await mountSuspended(ThemeModeControl, { attachTo: document.body })
    wrappers.push(wrapper)
    const toggle = wrapper.get<HTMLButtonElement>('button[data-theme-toggle]')
    toggle.element.focus()
    await toggle.trigger('click')
    expect(colorMode.preference).toBe('dark')
    expect(document.documentElement.dataset.theme).toBe('nocturne')
    expect(toggle.attributes('data-theme-mode')).toBe('dark')
    expect(toggle.attributes('aria-pressed')).toBe('true')
    expect(toggle.attributes('aria-label')).toBe('Chuyển sang giao diện sáng')
    expect(localStorage.getItem(`${PROVINCE_STORAGE_PREFIX}-color-mode`)).toBe('dark')
    expect(JSON.parse(localStorage.getItem(ACCESSIBILITY_STORAGE_KEY) || '{}')).not.toHaveProperty('theme')
    expect(document.activeElement).toBe(toggle.element)
  })

  it('treats color-mode storage as the single source of truth when legacy profile storage disagrees', async () => {
    localStorage.setItem(ACCESSIBILITY_STORAGE_KEY, JSON.stringify({
      theme: 'nocturne',
      density: 'comfortable',
      textScale: 1,
    }))
    localStorage.setItem(`${PROVINCE_STORAGE_PREFIX}-color-mode`, 'light')
    const wrapper = await mountSuspended(ThemeModeControl, { attachTo: document.body })
    wrappers.push(wrapper)

    expect(colorMode.preference).toBe('light')
    expect(document.documentElement.dataset.theme).toBe('parchment')
    const toggle = wrapper.get('button[data-theme-toggle]')
    expect(toggle.attributes('data-theme-mode')).toBe('light')
    expect(toggle.attributes('aria-pressed')).toBe('false')
  })

  it('migrates legacy Nocturne profile preference when color-mode storage is unset', async () => {
    localStorage.setItem(ACCESSIBILITY_STORAGE_KEY, JSON.stringify({
      theme: 'nocturne',
      density: 'comfortable',
      textScale: 1,
    }))
    const wrapper = await mountSuspended(ThemeModeControl, { attachTo: document.body })
    wrappers.push(wrapper)

    expect(colorMode.preference).toBe('dark')
    expect(document.documentElement.dataset.theme).toBe('nocturne')
    expect(localStorage.getItem(`${PROVINCE_STORAGE_PREFIX}-color-mode`)).toBe('dark')
  })

  it('shares the selected profile with a second mounted consumer without remounting', async () => {
    let settingsConsumer: ReturnType<typeof useAccessibilityProfile> | undefined
    const SettingsConsumer = defineComponent({
      setup() {
        settingsConsumer = useAccessibilityProfile({ colorMode: { preference: 'light' }, autoHydrate: false })
        return () => h('output', { 'data-settings-theme': settingsConsumer?.profile.value.theme })
      },
    })
    const Harness = defineComponent({
      setup: () => () => h('div', [h(ThemeModeControl), h(SettingsConsumer)]),
    })
    const wrapper = await mountSuspended(Harness, { attachTo: document.body })
    wrappers.push(wrapper)

    await wrapper.get('button[data-theme-toggle]').trigger('click')

    expect(settingsConsumer?.profile.value.theme).toBe('nocturne')
    expect(wrapper.get('[data-settings-theme]').attributes('data-settings-theme')).toBe('nocturne')
  })
})
