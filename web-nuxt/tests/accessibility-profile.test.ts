import { mountSuspended } from '@nuxt/test-utils/runtime'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent, h, nextTick } from 'vue'

import {
  ACCESSIBILITY_STORAGE_KEY,
  applyAccessibilityProfile,
  readAccessibilityPreferences,
  resolveAccessibilityProfile,
  useAccessibilityProfile,
} from '../composables/useAccessibilityProfile'

function mediaQuery(matches = false) {
  let current = matches
  const listeners = new Set<(event: MediaQueryListEvent) => void>()
  return {
    get matches() {
      return current
    },
    addEventListener: vi.fn((_type: 'change', listener: (event: MediaQueryListEvent) => void) => listeners.add(listener)),
    removeEventListener: vi.fn((_type: 'change', listener: (event: MediaQueryListEvent) => void) => listeners.delete(listener)),
    setMatches(next: boolean) {
      current = next
      for (const listener of listeners) listener({ matches: next } as MediaQueryListEvent)
    },
  }
}

describe('public accessibility profile', () => {
  beforeEach(() => {
    localStorage.clear()
    document.documentElement.removeAttribute('data-density')
    document.documentElement.removeAttribute('data-reduced-motion')
    document.documentElement.removeAttribute('data-high-contrast')
    document.documentElement.removeAttribute('data-keyboard-first')
    document.documentElement.style.removeProperty('--a11y-text-scale')
  })

  it('disables ambient motion when reduced motion is requested', () => {
    const profile = resolveAccessibilityProfile({ reducedMotion: true, textScale: 2 })

    expect(profile.reducedMotion).toBe(true)
    expect(profile.textScale).toBe(2)
  })

  it('keeps Light-first Parchment unless the user explicitly selects Nocturne', () => {
    expect(resolveAccessibilityProfile({ theme: 'system', hour: 12 } as never).theme).toBe('parchment')
    expect(resolveAccessibilityProfile({ theme: 'nocturne' }).theme).toBe('nocturne')
  })

  it('persists only user-selected theme, density and text scale', () => {
    const colorMode = { preference: 'light' }
    const accessibility = useAccessibilityProfile({
      storage: localStorage,
      root: document.documentElement,
      colorMode,
      autoHydrate: false,
    })

    accessibility.setProfile({
      theme: 'nocturne',
      density: 'compact',
      textScale: 2,
      reducedMotion: true,
      highContrast: true,
      keyboardFirst: true,
    })

    expect(readAccessibilityPreferences(localStorage)).toEqual({
      theme: 'nocturne',
      density: 'compact',
      textScale: 2,
    })
    expect(colorMode.preference).toBe('dark')
    expect(document.documentElement.dataset.theme).toBe('nocturne')
    expect(document.documentElement.dataset.density).toBe('compact')
    expect(document.documentElement.style.getPropertyValue('--a11y-text-scale')).toBe('2')
  })

  it('combines persisted choices with live accessibility media preferences', () => {
    localStorage.setItem(ACCESSIBILITY_STORAGE_KEY, JSON.stringify({
      theme: 'parchment',
      density: 'compact',
      textScale: 1.5,
      reducedMotion: false,
    }))
    const matches = vi.fn((query: string) => ({
      matches: query === '(prefers-reduced-motion: reduce)' || query === '(prefers-contrast: more)',
    }))
    const accessibility = useAccessibilityProfile({
      storage: localStorage,
      root: document.documentElement,
      matchMedia: matches,
      autoHydrate: false,
    })

    accessibility.hydrate()

    expect(accessibility.profile.value).toMatchObject({
      theme: 'parchment',
      density: 'compact',
      textScale: 1.5,
      reducedMotion: true,
      highContrast: true,
    })
    expect(matches).toHaveBeenCalledWith('(prefers-reduced-motion: reduce)')
    expect(matches).toHaveBeenCalledWith('(prefers-contrast: more)')
  })

  it('updates and releases OS media preference listeners after hydration', async () => {
    const reducedMotion = mediaQuery(false)
    const highContrast = mediaQuery(false)
    const matchMedia = vi.fn((query: string) => query === '(prefers-reduced-motion: reduce)' ? reducedMotion : highContrast)
    let accessibility: ReturnType<typeof useAccessibilityProfile> | undefined
    const Harness = defineComponent({
      setup() {
        accessibility = useAccessibilityProfile({
          storage: localStorage,
          root: document.documentElement,
          matchMedia,
        })
        return () => h('div')
      },
    })
    const wrapper = await mountSuspended(Harness)
    try {
      reducedMotion.setMatches(true)
      highContrast.setMatches(true)
      await nextTick()
      expect(accessibility!.profile.value).toMatchObject({ reducedMotion: true, highContrast: true })

      wrapper.unmount()
      reducedMotion.setMatches(false)
      highContrast.setMatches(false)
      await nextTick()
      expect(accessibility!.profile.value).toMatchObject({ reducedMotion: true, highContrast: true })
    } finally {
      if (wrapper.exists()) wrapper.unmount()
    }
  })

  it('applies profile state through semantic document attributes', () => {
    applyAccessibilityProfile(resolveAccessibilityProfile({
      reducedMotion: true,
      highContrast: true,
      keyboardFirst: true,
      textScale: 1.25,
    }), document.documentElement)

    expect(document.documentElement.dataset.reducedMotion).toBe('true')
    expect(document.documentElement.dataset.highContrast).toBe('true')
    expect(document.documentElement.dataset.keyboardFirst).toBe('true')
    expect(document.documentElement.style.getPropertyValue('--a11y-text-scale')).toBe('1.25')
  })
})
