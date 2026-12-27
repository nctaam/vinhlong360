import { getCurrentInstance, getCurrentScope, onBeforeUnmount, onMounted, onScopeDispose, ref, type Ref } from 'vue'

import {
  DEFAULT_ACCESSIBILITY_PROFILE,
  type AccessibilityDensity,
  type AccessibilityPreferences,
  type AccessibilityProfile,
  type AccessibilityTextScale,
  type AccessibilityTheme,
} from '~/types/accessibility'
import { PROVINCE_STORAGE_PREFIX } from '../utils/provinceConfig'

export const ACCESSIBILITY_STORAGE_KEY = `${PROVINCE_STORAGE_PREFIX}-accessibility-profile`
export const COLOR_MODE_STORAGE_KEY = `${PROVINCE_STORAGE_PREFIX}-color-mode`

type AccessibilityStorage = Pick<Storage, 'getItem' | 'setItem'>
type AccessibilityRoot = Pick<HTMLElement, 'dataset' | 'style'>
type ColorModePreference = { preference: unknown }
type MediaChangeListener = (event: Pick<MediaQueryListEvent, 'matches'>) => void
type MediaQuery = {
  matches: boolean
  addEventListener?: (type: 'change', listener: MediaChangeListener) => void
  removeEventListener?: (type: 'change', listener: MediaChangeListener) => void
  addListener?: (listener: MediaChangeListener) => void
  removeListener?: (listener: MediaChangeListener) => void
}
type MediaMatcher = (query: string) => MediaQuery

export interface AccessibilityProfileOptions {
  storage?: AccessibilityStorage | null
  root?: AccessibilityRoot | null
  colorMode?: ColorModePreference | null
  matchMedia?: MediaMatcher | null
  autoHydrate?: boolean
}

const THEMES = new Set<AccessibilityTheme>(['nocturne', 'parchment'])
const DENSITIES = new Set<AccessibilityDensity>(['comfortable', 'compact'])
const TEXT_SCALES = new Set<AccessibilityTextScale>([1, 1.25, 1.5, 2])
let fallbackProfile: Ref<AccessibilityProfile> | null = null

function sharedProfileState(): Ref<AccessibilityProfile> {
  try {
    return useState<AccessibilityProfile>(ACCESSIBILITY_STORAGE_KEY, () => ({ ...DEFAULT_ACCESSIBILITY_PROFILE }))
  } catch {
    // Direct unit tests may call the composable without a Nuxt app context.
    fallbackProfile ??= ref({ ...DEFAULT_ACCESSIBILITY_PROFILE })
    return fallbackProfile
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return !!value && typeof value === 'object' && !Array.isArray(value)
}

function theme(value: unknown): AccessibilityTheme {
  return THEMES.has(value as AccessibilityTheme) ? value as AccessibilityTheme : DEFAULT_ACCESSIBILITY_PROFILE.theme
}

function density(value: unknown): AccessibilityDensity {
  return DENSITIES.has(value as AccessibilityDensity) ? value as AccessibilityDensity : DEFAULT_ACCESSIBILITY_PROFILE.density
}

function textScale(value: unknown): AccessibilityTextScale {
  return TEXT_SCALES.has(value as AccessibilityTextScale) ? value as AccessibilityTextScale : DEFAULT_ACCESSIBILITY_PROFILE.textScale
}

export function resolveAccessibilityProfile(input: Partial<AccessibilityProfile> | Record<string, unknown> = {}): AccessibilityProfile {
  return {
    theme: theme(input.theme),
    density: density(input.density),
    textScale: textScale(input.textScale),
    reducedMotion: input.reducedMotion === true,
    highContrast: input.highContrast === true,
    keyboardFirst: input.keyboardFirst === true,
  }
}

export function readAccessibilityPreferences(storage: AccessibilityStorage | null | undefined): AccessibilityPreferences {
  if (!storage) return { theme: 'parchment', density: 'comfortable', textScale: 1 }
  try {
    const parsed = JSON.parse(storage.getItem(ACCESSIBILITY_STORAGE_KEY) || 'null')
    const value = isRecord(parsed) ? parsed : {}
    const storedMode = storage.getItem(COLOR_MODE_STORAGE_KEY)
    let resolvedTheme: AccessibilityTheme
    if (storedMode === 'dark') {
      resolvedTheme = 'nocturne'
    } else if (storedMode === 'light') {
      resolvedTheme = 'parchment'
    } else if (storedMode === null) {
      resolvedTheme = theme(value.theme)
      storage.setItem(COLOR_MODE_STORAGE_KEY, resolvedTheme === 'nocturne' ? 'dark' : 'light')
    } else {
      resolvedTheme = 'parchment'
    }
    return { theme: resolvedTheme, density: density(value.density), textScale: textScale(value.textScale) }
  } catch {
    return { theme: 'parchment', density: 'comfortable', textScale: 1 }
  }
}

export function persistAccessibilityPreferences(profile: AccessibilityProfile, storage: AccessibilityStorage | null | undefined): void {
  if (!storage) return
  try {
    // Theme is owned exclusively by COLOR_MODE_STORAGE_KEY (@nuxtjs/color-mode).
    // Do not write `theme` back into the accessibility profile JSON.
    const serialized = JSON.stringify({
      density: profile.density,
      textScale: profile.textScale,
    })
    if (storage.getItem(ACCESSIBILITY_STORAGE_KEY) !== serialized) {
      storage.setItem(ACCESSIBILITY_STORAGE_KEY, serialized)
    }
  } catch {
    // Storage failures must never block the public task.
  }
}

function setDatasetIfChanged(dataset: DOMStringMap, key: string, value: string): void {
  if (dataset[key] !== value) dataset[key] = value
}

export function applyAccessibilityProfile(profile: AccessibilityProfile, root: AccessibilityRoot | null | undefined): void {
  if (!root) return
  setDatasetIfChanged(root.dataset, 'theme', profile.theme)
  setDatasetIfChanged(root.dataset, 'density', profile.density)
  setDatasetIfChanged(root.dataset, 'reducedMotion', String(profile.reducedMotion))
  setDatasetIfChanged(root.dataset, 'highContrast', String(profile.highContrast))
  setDatasetIfChanged(root.dataset, 'keyboardFirst', String(profile.keyboardFirst))
  root.style.setProperty('--a11y-text-scale', String(profile.textScale))
  root.style.setProperty('--a11y-text-scale-percent', `${profile.textScale * 100}%`)
  const doc = (root as { ownerDocument?: Document | null }).ownerDocument ?? (typeof document !== 'undefined' ? document : null)
  const schemeMeta = doc?.querySelector?.('meta[name="color-scheme"]')
  if (schemeMeta) {
    const targetScheme = profile.theme === 'parchment' ? 'light' : 'dark'
    if (schemeMeta.getAttribute('content') !== targetScheme) {
      schemeMeta.setAttribute('content', targetScheme)
    }
  }
}

function browserStorage(): AccessibilityStorage | null {
  try {
    return typeof localStorage === 'undefined' ? null : localStorage
  } catch {
    return null
  }
}

function browserRoot(): AccessibilityRoot | null {
  return typeof document === 'undefined' ? null : document.documentElement
}

function browserMatchMedia(): MediaMatcher | null {
  return typeof window === 'undefined' || typeof window.matchMedia !== 'function'
    ? null
    : window.matchMedia.bind(window)
}

export function useAccessibilityProfile(options: AccessibilityProfileOptions = {}) {
  const profile = sharedProfileState()
  const storage = options.storage === undefined ? browserStorage() : options.storage
  const root = options.root === undefined ? browserRoot() : options.root
  const matchMedia = options.matchMedia === undefined ? browserMatchMedia() : options.matchMedia
  let removeMediaListeners: (() => void) | undefined

  function syncTheme(next: AccessibilityTheme, persistColorMode = false) {
    const mode = next === 'parchment' ? 'light' : 'dark'
    if (options.colorMode) options.colorMode.preference = mode
    if (persistColorMode && storage) {
      try {
        if (storage.getItem(COLOR_MODE_STORAGE_KEY) !== mode) {
          storage.setItem(COLOR_MODE_STORAGE_KEY, mode)
        }
      } catch {
        // Storage failures must never block the public task.
      }
    }
  }

  function applyProfile(next: AccessibilityProfile, syncColorMode = false, persistColorMode = false) {
    profile.value = next
    if (syncColorMode) syncTheme(profile.value.theme, persistColorMode)
    applyAccessibilityProfile(profile.value, root)
    return profile.value
  }

  function subscribeToMediaPreferences(reducedMotion: MediaQuery | undefined, highContrast: MediaQuery | undefined) {
    removeMediaListeners?.()
    if (!reducedMotion && !highContrast) return

    const syncMediaPreferences: MediaChangeListener = () => {
      applyProfile(resolveAccessibilityProfile({
        ...profile.value,
        reducedMotion: reducedMotion?.matches === true,
        highContrast: highContrast?.matches === true,
      }))
    }
    const cleanup = [reducedMotion, highContrast].flatMap((media) => {
      if (!media) return []
      if (media.addEventListener && media.removeEventListener) {
        media.addEventListener('change', syncMediaPreferences)
        return [() => media.removeEventListener?.('change', syncMediaPreferences)]
      }
      if (media.addListener && media.removeListener) {
        media.addListener(syncMediaPreferences)
        return [() => media.removeListener?.(syncMediaPreferences)]
      }
      return []
    })
    removeMediaListeners = () => {
      cleanup.forEach(remove => remove())
      removeMediaListeners = undefined
    }
  }

  function hydrate() {
    const selected = readAccessibilityPreferences(storage)
    const reducedMotion = matchMedia?.('(prefers-reduced-motion: reduce)')
    const highContrast = matchMedia?.('(prefers-contrast: more)')
    applyProfile(resolveAccessibilityProfile({
      ...selected,
      reducedMotion: reducedMotion?.matches === true,
      highContrast: highContrast?.matches === true,
    }), true, false)
    subscribeToMediaPreferences(reducedMotion, highContrast)
    return profile.value
  }

  function setProfile(values: Partial<AccessibilityProfile>) {
    const hasThemeChange = values.theme !== undefined
    applyProfile(resolveAccessibilityProfile({ ...profile.value, ...values }), hasThemeChange, hasThemeChange)
    persistAccessibilityPreferences(profile.value, storage)
    return profile.value
  }

  if (options.autoHydrate !== false && getCurrentInstance()) onMounted(hydrate)
  if (getCurrentInstance()) onBeforeUnmount(() => removeMediaListeners?.())
  if (getCurrentScope()) onScopeDispose(() => removeMediaListeners?.())

  return { profile, hydrate, setProfile }
}
