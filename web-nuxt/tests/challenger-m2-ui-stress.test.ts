import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { mount } from '@vue/test-utils'
import VernacularGlyph from '../components/VernacularGlyph.vue'
import fs from 'node:fs'
import path from 'node:path'

describe('Adversarial UI Stress Harness — Milestone M2', () => {
  let consoleWarnSpy: any
  let consoleErrorSpy: any

  beforeEach(() => {
    consoleWarnSpy = vi.spyOn(console, 'warn').mockImplementation(() => {})
    consoleErrorSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
  })

  afterEach(() => {
    consoleWarnSpy.mockRestore()
    consoleErrorSpy.mockRestore()
  })

  // ──────────────────────────────────────────────────────────────────────────
  // 1. Vernacular Glyphs: 32 Canonical, SVG Validity, Aliases, Fallback & No Warnings
  // ──────────────────────────────────────────────────────────────────────────
  describe('VernacularGlyph.vue — Stress & SVG Validity', () => {
    const CANONICAL_32_GLYPHS = [
      'mangthit-kiln',
      'mekong-boat-eye',
      'barringtonia-flower',
      'water-lily',
      'three-plank-sampan',
      'conical-hat',
      'rice-husk-smoke',
      'coconut-palm',
      'pottery-wheel',
      'temple-roof',
      'fishing-basket',
      'silt-current',
      'wind-monsoon',
      'elder-glasses',
      'sun-glare',
      'guilloche-pass',
      'wax-seal',
      'green-lotus',
      'field-compass',
      'eoc-routing',
      'ancient-brick',
      'water-coconut',
      'lunar-tide',
      'rambutan-fruit',
      'durian-orchard',
      'tufte-marginalia',
      'ferry-landing',
      'mekong-net',
      'clay-artisan',
      'pagoda-spire',
      'bird-sanctuary',
      'sediment-delta',
    ]

    it('contains exactly 32 canonical glyphs in the test specification', () => {
      expect(CANONICAL_32_GLYPHS.length).toBe(32)
      // Verify all are unique
      const uniqueGlyphs = new Set(CANONICAL_32_GLYPHS)
      expect(uniqueGlyphs.size).toBe(32)
    })

    it('renders valid, well-formed SVG without parser errors or console warnings for all 32 glyphs', () => {
      for (const glyph of CANONICAL_32_GLYPHS) {
        const wrapper = mount(VernacularGlyph, {
          props: { name: glyph },
        })

        const svgEl = wrapper.find('svg')
        expect(svgEl.exists(), `Glyph ${glyph} must render an SVG element`).toBe(true)
        expect(svgEl.classes()).toContain(`glyph--${glyph}`)
        expect(svgEl.attributes('viewBox')).toBe('0 0 24 24')
        expect(svgEl.attributes('fill')).toBe('none')
        expect(svgEl.attributes('stroke')).toBe('currentColor')
        expect(svgEl.attributes('stroke-width')).toBe('1.6')

        // Check XML/SVG validity via DOMParser
        const rawHtml = wrapper.html()
        const parser = new DOMParser()
        const doc = parser.parseFromString(rawHtml, 'image/svg+xml')
        const parseError = doc.querySelector('parsererror')
        expect(parseError, `Glyph ${glyph} produced XML parsererror: ${parseError?.textContent}`).toBeNull()

        // Check that SVG contains valid vector tags
        const vectorChildren = doc.querySelectorAll('path, circle, ellipse, rect, polygon')
        expect(vectorChildren.length, `Glyph ${glyph} must contain vector drawing elements`).toBeGreaterThan(0)

        // Ensure no console warnings/errors occurred
        expect(consoleWarnSpy).not.toHaveBeenCalled()
        expect(consoleErrorSpy).not.toHaveBeenCalled()

        wrapper.unmount()
      }
    })

    it('correctly maps all 28 cultural aliases and synonyms to valid canonical glyphs', () => {
      const aliases: Record<string, string> = {
        'mang-thit-kiln': 'mangthit-kiln',
        'eco-routing': 'eoc-routing',
        'water-coconut-palm': 'water-coconut',
        'ancient-communal-roof': 'temple-roof',
        'communal-house': 'temple-roof',
        'fish-trap-lo': 'fishing-basket',
        'bamboo-fish-trap': 'fishing-basket',
        'water-tide-pulse': 'silt-current',
        'elder-reading': 'elder-glasses',
        'high-glare-sun': 'sun-glare',
        'pocket-pass': 'guilloche-pass',
        'sourcemark-seal': 'wax-seal',
        'provenance-seal': 'wax-seal',
        'sourcemark-stamp': 'wax-seal',
        'lotus-lamp-ao-ba-om': 'green-lotus',
        'lotus-leaf': 'green-lotus',
        'clay-brick': 'ancient-brick',
        'tide-high': 'lunar-tide',
        'tide-low': 'lunar-tide',
        'durian-ri6': 'durian-orchard',
        'field-dossier-scroll': 'tufte-marginalia',
        'monocle-quill': 'tufte-marginalia',
        'ferry-crossing': 'ferry-landing',
        'an-binh-ferry': 'ferry-landing',
        'safe-haven': 'ferry-landing',
        'earthenware-jar': 'clay-artisan',
        'khmer-kbach-ornament': 'pagoda-spire',
        'co-chien-wave': 'sediment-delta',
        'nam-roi-pomelo': 'rambutan-fruit',
      }

      for (const [alias, expectedCanonical] of Object.entries(aliases)) {
        const wrapper = mount(VernacularGlyph, {
          props: { name: alias },
        })

        expect(wrapper.classes()).toContain(`glyph--${expectedCanonical}`)
        const parser = new DOMParser()
        const doc = parser.parseFromString(wrapper.html(), 'image/svg+xml')
        expect(doc.querySelector('parsererror')).toBeNull()
        wrapper.unmount()
      }

      expect(consoleWarnSpy).not.toHaveBeenCalled()
      expect(consoleErrorSpy).not.toHaveBeenCalled()
    })

    it('falls back gracefully to mangthit-kiln on unknown, empty, or whitespace names', () => {
      const invalidInputs = [
        'completely-nonexistent-glyph',
        '',
        '   ',
        '???random#',
      ]

      for (const input of invalidInputs) {
        const wrapper = mount(VernacularGlyph, {
          props: { name: input },
        })

        expect(wrapper.classes()).toContain('glyph--mangthit-kiln')
        expect(wrapper.html()).toContain('M4 21h16')
        const parser = new DOMParser()
        const doc = parser.parseFromString(wrapper.html(), 'image/svg+xml')
        expect(doc.querySelector('parsererror')).toBeNull()
        wrapper.unmount()
      }

      expect(consoleWarnSpy).not.toHaveBeenCalled()
      expect(consoleErrorSpy).not.toHaveBeenCalled()
    })

    it('normalizes uppercase and surrounding whitespace correctly', () => {
      const wrapper = mount(VernacularGlyph, {
        props: { name: '  MANGTHIT-KILN  ' },
      })
      expect(wrapper.classes()).toContain('glyph--mangthit-kiln')
      wrapper.unmount()

      const wrapperAlias = mount(VernacularGlyph, {
        props: { name: '  ECO-ROUTING  ' },
      })
      expect(wrapperAlias.classes()).toContain('glyph--eoc-routing')
      wrapperAlias.unmount()
    })

    it('supports size props (numbers, presets, and string numbers)', () => {
      const presets = [
        { prop: 'sm', expected: '16' },
        { prop: 'md', expected: '24' },
        { prop: 'lg', expected: '32' },
        { prop: 'xl', expected: '48' },
        { prop: 40, expected: '40' },
        { prop: '64', expected: '64' },
        { prop: 'invalid-size', expected: '24' },
      ]

      for (const { prop, expected } of presets) {
        const wrapper = mount(VernacularGlyph, {
          props: { name: 'mangthit-kiln', size: prop as any },
        })
        expect(wrapper.attributes('width')).toBe(expected)
        expect(wrapper.attributes('height')).toBe(expected)
        wrapper.unmount()
      }
    })

    it('supports accent and custom color styling without color debt', () => {
      const accents = ['clay', 'silt', 'culao', 'cochien', 'ink'] as const
      for (const acc of accents) {
        const wrapper = mount(VernacularGlyph, {
          props: { name: 'mangthit-kiln', accent: acc },
        })
        expect(wrapper.classes()).toContain(`glyph--accent-${acc}`)
        wrapper.unmount()
      }

      // 'current' accent produces no extra accent class
      const currentWrapper = mount(VernacularGlyph, {
        props: { name: 'mangthit-kiln', accent: 'current' },
      })
      expect(currentWrapper.classes()).not.toContain('glyph--accent-current')
      currentWrapper.unmount()

      // Color mapping
      const colors = [
        { color: 'clay', expectedStyle: 'color: var(--mangthit-500);' },
        { color: 'silt', expectedStyle: 'color: var(--harvest-600);' },
        { color: 'culao', expectedStyle: 'color: var(--orchard-600);' },
        { color: 'cochien', expectedStyle: 'color: var(--river-600);' },
        { color: 'ink', expectedStyle: 'color: var(--mekong-ink);' },
        { color: 'gold', expectedStyle: 'color: var(--alluvial-gold);' },
      ]
      for (const { color, expectedStyle } of colors) {
        const wrapper = mount(VernacularGlyph, {
          props: { name: 'mangthit-kiln', color },
        })
        expect(wrapper.attributes('style')).toContain(expectedStyle)
        wrapper.unmount()
      }
    })

    it('handles accessibility props (role, aria-label, presentation aria-hidden)', () => {
      const imgWrapper = mount(VernacularGlyph, {
        props: { name: 'mangthit-kiln', role: 'img' },
      })
      expect(imgWrapper.attributes('role')).toBe('img')
      expect(imgWrapper.attributes('aria-label')).toBe('mangthit kiln')
      expect(imgWrapper.attributes('aria-hidden')).toBeUndefined()
      imgWrapper.unmount()

      const presWrapper = mount(VernacularGlyph, {
        props: { name: 'mangthit-kiln', role: 'presentation' },
      })
      expect(presWrapper.attributes('role')).toBe('presentation')
      expect(presWrapper.attributes('aria-hidden')).toBe('true')
      presWrapper.unmount()

      const customAriaWrapper = mount(VernacularGlyph, {
        props: { name: 'mangthit-kiln', ariaLabel: 'Biểu tượng Lò gạch Mang Thít' },
      })
      expect(customAriaWrapper.attributes('aria-label')).toBe('Biểu tượng Lò gạch Mang Thít')
      customAriaWrapper.unmount()
    })
  })
})
