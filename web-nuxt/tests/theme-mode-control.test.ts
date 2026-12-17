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
  it('offers explicit Light-first Parchment and Nocturne choices', async () => {
    const wrapper = await mountSuspended(ThemeModeControl, { attachTo: document.body })
    wrappers.push(wrapper)
    const control = wrapper.get('[data-theme-control]')
    expect(control.attributes('aria-label')).toBe('Chọn giao diện')
    expect(wrapper.get('button[data-theme-mode="light"]').text()).toContain('Giao diện sáng')
    expect(wrapper.get('button[data-theme-mode="dark"]').text()).toContain('Giao diện tối')
    expect(wrapper.findAll('button')).toHaveLength(2)
    expect(wrapper.get('button[data-theme-mode="light"]').attributes('aria-pressed')).toBe('true')
    expect(document.documentElement.dataset.theme).toBe('parchment')
  })

  it('uses Light-first Parchment as the deterministic fallback for unsupported values', async () => {
    colorMode.value = 'unknown'
    colorMode.preference = 'unknown'
    const wrapper = await mountSuspended(ThemeModeControl)
    wrappers.push(wrapper)
    expect(wrapper.get('button[data-theme-mode="light"]').attributes('aria-pressed')).toBe('true')
    expect(wrapper.get('button[data-theme-mode="dark"]').attributes('aria-pressed')).toBe('false')
    expect(document.documentElement.dataset.theme).toBe('parchment')
  })

  it('persists the selected mode through the accessibility profile and keeps focus', async () => {
    const wrapper = await mountSuspended(ThemeModeControl, { attachTo: document.body })
    wrappers.push(wrapper)
    const dark = wrapper.get<HTMLButtonElement>('button[aria-label="Giao diện tối"]')
    await dark.trigger('click')
    expect(colorMode.preference).toBe('dark')
    expect(document.documentElement.dataset.theme).toBe('nocturne')
    expect(JSON.parse(localStorage.getItem(ACCESSIBILITY_STORAGE_KEY) || '{}')).toMatchObject({ theme: 'nocturne' })
    expect(document.activeElement).toBe(dark.element)
  })

  it('hydrates the explicit Nocturne choice even when legacy color-mode storage disagrees', async () => {
    localStorage.setItem(ACCESSIBILITY_STORAGE_KEY, JSON.stringify({
      theme: 'nocturne',
      density: 'comfortable',
      textScale: 1,
    }))
    localStorage.setItem(`${PROVINCE_STORAGE_PREFIX}-color-mode`, 'light')
    const wrapper = await mountSuspended(ThemeModeControl, { attachTo: document.body })
    wrappers.push(wrapper)

    expect(colorMode.preference).toBe('dark')
    expect(document.documentElement.dataset.theme).toBe('nocturne')
    expect(wrapper.get('button[data-theme-mode="dark"]').attributes('aria-pressed')).toBe('true')
    expect(wrapper.get('button[data-theme-mode="light"]').attributes('aria-pressed')).toBe('false')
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

    await wrapper.get('button[data-theme-mode="dark"]').trigger('click')

    expect(settingsConsumer?.profile.value.theme).toBe('nocturne')
    expect(wrapper.get('[data-settings-theme]').attributes('data-settings-theme')).toBe('nocturne')
  })
})
