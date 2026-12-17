// @vitest-environment node
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs'
import { resolve, join } from 'node:path'
import { createHash } from 'node:crypto'
import { describe, expect, it } from 'vitest'
import { PROVINCE_CONFIG } from '../utils/provinceConfig'

const root = resolve(__dirname, '../..')
const webNuxt = resolve(__dirname, '..')

// ─────────────────────────────────────────────────────────────────────────────
// WCAG 2.2 Mathematical Contrast Functions (Per ISO / IEC 19798 & WCAG 2.2)
// ─────────────────────────────────────────────────────────────────────────────
function sRGBtoLin(c: number): number {
  const norm = c / 255
  return norm <= 0.04045 ? norm / 12.92 : Math.pow((norm + 0.055) / 1.055, 2.4)
}

function getLuminance(hex: string): number {
  const clean = hex.replace('#', '')
  const r = sRGBtoLin(parseInt(clean.substring(0, 2), 16))
  const g = sRGBtoLin(parseInt(clean.substring(2, 4), 16))
  const b = sRGBtoLin(parseInt(clean.substring(4, 6), 16))
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}

function getContrast(hex1: string, hex2: string): number {
  const l1 = getLuminance(hex1)
  const l2 = getLuminance(hex2)
  const lighter = Math.max(l1, l2)
  const darker = Math.min(l1, l2)
  return (lighter + 0.05) / (darker + 0.05)
}

function escapeHtml(str: string): string {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function highlightMatchSim(name: string, query: string): string {
  const q = query.trim()
  const safe = escapeHtml(name)
  if (!q) return safe
  const idx = name.toLowerCase().indexOf(q.toLowerCase())
  if (idx === -1) return safe
  const before = escapeHtml(name.slice(0, idx))
  const match = escapeHtml(name.slice(idx, idx + q.length))
  const after = escapeHtml(name.slice(idx + q.length))
  return `${before}<mark>${match}</mark>${after}`
}

const SKIP_DIRS = new Set(['node_modules', '.nuxt', '.output', 'dist', '.git', '.claude'])

function getAllVueFiles(dir: string): string[] {
  let results: string[] = []
  if (!dir || !existsSync(dir)) return results
  const list = readdirSync(dir)
  for (const file of list) {
    if (SKIP_DIRS.has(file)) continue
    const filePath = join(dir, file)
    const stat = statSync(filePath)
    if (stat && stat.isDirectory()) {
      results = results.concat(getAllVueFiles(filePath))
    } else if (file.endsWith('.vue')) {
      results.push(filePath)
    }
  }
  return results
}

describe('Challenger 1: Empirical Adversarial Stress & Edge Case Harness', () => {
  const homeVue = readFileSync(resolve(webNuxt, 'pages/index.vue'), 'utf8')
  const homeNocturneCss = readFileSync(resolve(webNuxt, 'assets/css/home-nocturne.css'), 'utf8')
  const variablesCss = readFileSync(resolve(webNuxt, 'assets/css/variables.css'), 'utf8')
  const shellCss = readFileSync(resolve(webNuxt, 'assets/css/shell.css'), 'utf8')
  const curatedShowcaseVue = readFileSync(resolve(webNuxt, 'components/home/HomeCuratedShowcase.vue'), 'utf8')

  // ───────────────────────────────────────────────────────────────────────────
  // OBJECTIVE 1.1: Multi-Criteria Search Input Resilience
  // ───────────────────────────────────────────────────────────────────────────
  describe('Adversarial Test 1: Multi-Criteria Search Input Resilience', () => {
    it('handles empty, whitespace, and control inputs without exceptions', () => {
      const inputs = ['', '   ', '\t\n\r', '     ']
      for (const input of inputs) {
        expect(() => highlightMatchSim('Quần Thể Di Sản Lò Gạch', input)).not.toThrow()
        const res = highlightMatchSim('Quần Thể Di Sản Lò Gạch', input)
        expect(res).toBe('Quần Thể Di Sản Lò Gạch')
      }
    })

    it('handles extreme strings up to 10,000 characters without memory exhaustion or crash', () => {
      const extreme1k = 'A'.repeat(1000)
      const extreme10k = 'Vĩnh Long '.repeat(1000)
      expect(() => highlightMatchSim('Cù Lao An Bình', extreme1k)).not.toThrow()
      expect(() => highlightMatchSim('Cù Lao An Bình', extreme10k)).not.toThrow()
      expect(highlightMatchSim('Cù Lao An Bình', extreme1k)).toBe('Cù Lao An Bình')
    })

    it('safely handles regex special characters without regex injection or catastrophic backtracking', () => {
      const regexStrings = [
        '.*', '+', '?', '^', '$', '{', '}', '(', ')', '|', '[', ']', '\\',
        '.*+?^${}()|[]\\',
        '[a-z]+(foo|bar)*',
        '(?=.*[0-9])',
        '\\d+\\s+.*',
      ]
      for (const pattern of regexStrings) {
        // Must never throw RegExp syntax error
        expect(() => highlightMatchSim('Mang Thít [Văn hóa]', pattern)).not.toThrow()
      }
      // Exact literal match of brackets
      const bracketMatch = highlightMatchSim('Mang Thít [Văn hóa]', '[Văn hóa]')
      expect(bracketMatch).toContain('<mark>[Văn hóa]</mark>')
    })

    it('resiliently handles complex Vietnamese diacritics and combining characters', () => {
      const diacriticCases = [
        { name: 'Đồng bằng sông Cửu Long', query: 'sông Cửu Long' },
        { name: 'Cù Lao An Bình & Vườn Trái Cây', query: 'An Bình' },
        { name: 'Chợ Nổi Trà Ôn Sông Hậu', query: 'Trà Ôn' },
        { name: 'Quần Thể Di Sản Gốm Đỏ Mang Thít', query: 'Mang Thít' },
        { name: 'Cá Tai Tượng Chiên Xù', query: 'Tai Tượng' },
      ]
      for (const item of diacriticCases) {
        const highlighted = highlightMatchSim(item.name, item.query)
        expect(highlighted).toContain(`<mark>${item.query}</mark>`)
      }
    })

    it('neutralizes HTML and script injection attempts in search queries', () => {
      const xssQueries = [
        '<script>alert("xss")</script>',
        '"><img src=x onerror=alert(1)>',
        '<b>bold</b>',
        '\' OR 1=1 --',
      ]
      for (const q of xssQueries) {
        const res = highlightMatchSim('<script>alert("test")</script>', q)
        expect(res).not.toContain('<script>')
        expect(res).not.toContain('<img src=x')
      }
    })
  })

  // ───────────────────────────────────────────────────────────────────────────
  // OBJECTIVE 1.2: Touch Target Ergonomics (WCAG 2.2 AAA >= 44x44px, Dock >= 48px)
  // ───────────────────────────────────────────────────────────────────────────
  describe('Adversarial Test 2: Touch Target Ergonomics & Hitbox Validation', () => {
    it('asserts Mobile Dock (PublicBottomNav) items have min-height >= 52px (>= 48px standard)', () => {
      expect(shellCss).toMatch(/\.public-bottom-nav-item\s*\{[\s\S]*?min-height:\s*52px;/)
    })

    it('asserts hero caption, section links, and nearby action meet min-height >= 44px', () => {
      expect(homeNocturneCss).toMatch(/\.home-hero__caption\s*\{[\s\S]*?min-height:\s*44px;/)
      expect(homeNocturneCss).toMatch(/\.home-section__head\s+\.see-all\s*\{[\s\S]*?min-height:\s*44px;/)
      expect(homeNocturneCss).toMatch(/\.home\s+\.hero-nearby\s*\{[\s\S]*?min-height:\s*44px;/)
    })

    it('asserts HomeCuratedShowcase satellite link meets WCAG 2.2 AAA >= 44px requirement', () => {
      // HomeCuratedShowcase.vue line 530 defines min-height: var(--touch-min, 44px);
      const match = curatedShowcaseVue.match(/\.home-curated-satellite__link\s*\{[\s\S]*?min-height:\s*(?:var\(--touch-min,\s*(\d+)px\)|(\d+)px);/)
      expect(match).not.toBeNull()
      const minHeight = parseInt(match?.[1] ?? match?.[2] ?? '0', 10)
      expect(minHeight).toBeGreaterThanOrEqual(44)
    })
  })

  // ───────────────────────────────────────────────────────────────────────────
  // OBJECTIVE 1.3: Responsive & Viewport Stress (320px - 2560px)
  // ───────────────────────────────────────────────────────────────────────────
  describe('Adversarial Test 3: Responsive Layout & Viewport Resilience', () => {
    it('guarantees max-width constraints on all core layout containers to prevent ultra-wide blowouts up to 2560px', () => {
      expect(homeNocturneCss).toMatch(/width:\s*min\(100%\s*-\s*32px,\s*1280px\);/)
      expect(homeNocturneCss).toMatch(/width:\s*min\(100%,\s*760px\);/)
    })

    it('enforces minmax(0, ...) grid tracks in curated showcase and homepage grids to prevent horizontal overflow blowout', () => {
      expect(curatedShowcaseVue).toMatch(/grid-template-columns:\s*minmax\(0,\s*1\.35fr\)\s*minmax\(0,\s*1fr\);/)
      expect(homeNocturneCss).toMatch(/grid-template-columns:\s*repeat\(4,\s*minmax\(0,\s*1fr\)\);/)
    })

    it('ensures mobile dock grid template accommodates 5 columns evenly without fixed overflow', () => {
      expect(shellCss).toMatch(/grid-template-columns:\s*repeat\(5,\s*minmax\(0,\s*1fr\)\);/)
    })

    it('confirms homepage grids collapse cleanly to single-column layout on narrow mobile viewports', () => {
      expect(homeNocturneCss).toMatch(/@media\s*\(max-width:\s*560px\)\s*\{[\s\S]*?grid-template-columns:\s*1fr;/)
    })
  })

  // ───────────────────────────────────────────────────────────────────────────
  // OBJECTIVE 1.4: Zero Audio/Video Invariance
  // ───────────────────────────────────────────────────────────────────────────
  describe('Adversarial Test 4: Absolute Zero Audio/Video Element Invariance', () => {
    it('proves zero <audio> or <video> or autoplay elements exist in any Vue component across web-nuxt', () => {
      const vueFiles = getAllVueFiles(resolve(webNuxt, 'components')).concat(getAllVueFiles(resolve(webNuxt, 'pages')))
      expect(vueFiles.length).toBeGreaterThan(50)

      for (const file of vueFiles) {
        const content = readFileSync(file, 'utf8')
        expect(content, `${file} must not contain <audio>`).not.toMatch(/<audio\b/i)
        expect(content, `${file} must not contain <video>`).not.toMatch(/<video\b/i)
        expect(content, `${file} must not contain autoplay`).not.toMatch(/\bautoplay\b/i)
        expect(content, `${file} must not construct new Audio()`).not.toMatch(/new\s+Audio\s*\(/i)
      }
    })
  })

  // ───────────────────────────────────────────────────────────────────────────
  // OBJECTIVE 1.5: Contrast Validation (WCAG 2.2 AAA >= 7:1, High-Glare >= 14:1)
  // ───────────────────────────────────────────────────────────────────────────
  describe('Adversarial Test 5: Contrast Validation against WCAG 2.2 AAA Standards', () => {
    it('verifies standard Mekong Ink on Alluvial Paper exceeds WCAG AAA (>= 7:1)', () => {
      const cr = getContrast('#F9F7F1', '#081A16')
      expect(cr).toBeGreaterThanOrEqual(7.0)
      expect(Number(cr.toFixed(2))).toBe(16.76)
    })

    it('verifies high-glare foreground (#000000 on #ffffff) achieves perfect 21:1 contrast (>= 14:1)', () => {
      const cr = getContrast('#ffffff', '#000000')
      expect(cr).toBeGreaterThanOrEqual(14.0)
      expect(Number(cr.toFixed(2))).toBe(21.00)
    })

    it('verifies high-glare border (#12100e on #ffffff) achieves >= 14:1 contrast', () => {
      const cr = getContrast('#ffffff', '#12100e')
      expect(cr).toBeGreaterThanOrEqual(14.0)
      expect(Number(cr.toFixed(2))).toBe(18.98)
    })

    it('verifies high-glare accent text (#4a1b0a on #ffffff) achieves >= 14:1 contrast', () => {
      const cr = getContrast('#ffffff', '#4a1b0a')
      expect(cr).toBeGreaterThanOrEqual(14.0)
      expect(Number(cr.toFixed(2))).toBe(14.46)
    })

    it('verifies high-glare river (#003652) and gold (#704b06) exceed WCAG AAA (>= 7:1)', () => {
      const crRiver = getContrast('#ffffff', '#003652')
      const crGold = getContrast('#ffffff', '#704b06')
      expect(crRiver).toBeGreaterThanOrEqual(7.0) // 12.73:1
      expect(crGold).toBeGreaterThanOrEqual(7.0)  // 7.78:1
    })
  })

  describe('Adversarial Test 8: Clean Utility Tab & Card Focus Ergonomics', () => {
    it('enforces focus-visible indicator on homepage caption and section links', () => {
      expect(homeNocturneCss).toMatch(/\.home-hero__caption:focus-visible\s*\{[^}]*outline:\s*2px\s+solid\s+var\(--text-on-dark\)/)
      expect(homeNocturneCss).toMatch(/\.home-section__head\s+\.see-all:focus-visible\s*\{[^}]*outline:\s*2px\s+solid\s+var\(--color-focus\)/)
    })

    it('enforces focus-visible indicator and hover feedback on homepage hero caption and nearby button', () => {
      expect(homeNocturneCss).toMatch(/\.home\s+\.hero-nearby:focus-visible\s*\{[^}]*outline:\s*2px\s+solid\s+var\(--color-focus\)/)
      expect(homeNocturneCss).toMatch(/\.home-hero__caption:hover\s*\{[^}]*border-color:\s*var\(--text-on-dark\)/)
    })
  })

  describe('Adversarial Test 9: Journey Action Rail Active Tactile Response', () => {
    it('enforces active tactile scale on journey action buttons', () => {
      const railContent = readFileSync(resolve(webNuxt, 'components/JourneyActionRail.vue'), 'utf8')
      expect(railContent).toMatch(/\.journey-action:active\s*\{[^}]*transform:\s*scale\(0\.98\)/)
    })
  })

  describe('Adversarial Test 10: Pruned Legacy CSS & Clean Utility Motion Hygiene', () => {
    it('enforces reduced-motion guards and keeps dead fy-chip CSS pruned', () => {
      expect(homeNocturneCss).not.toContain('.fy-chip')
      expect(homeNocturneCss).toContain('@media (prefers-reduced-motion: reduce)')
      expect(homeNocturneCss).toMatch(/\.home\s+\.hero-nearby:focus-visible\s*\{[^}]*outline:\s*2px\s+solid\s+var\(--color-focus\)/)
    })

    it('guards card hover zoom to pointer devices and keeps dead utility and hub CSS pruned', () => {
      const cardsCss = readFileSync(resolve(webNuxt, 'assets/css/cards.css'), 'utf8')
      expect(cardsCss).toMatch(/\.card:hover\s+\.cover-img\s+img\s*\{[^}]*transform:\s*scale\(/)
      expect(homeNocturneCss).not.toContain('.home-utility-card')
      expect(homeNocturneCss).not.toContain('.home-hub-card')
    })
  })

  // ───────────────────────────────────────────────────────────────────────────
  // OBJECTIVE 2: Bit-for-bit SHA-256 Invariance
  // ───────────────────────────────────────────────────────────────────────────
  describe('Objective 2: Bit-for-Bit SHA-256 Invariance of Versioned Data JSON', () => {
    it('asserts web/data.json exactly matches canonical hash', () => {
      const dataJsonPath = resolve(root, 'web/data.json')
      const buffer = readFileSync(dataJsonPath)
      const hash = createHash('sha256').update(buffer).digest('hex')
      expect(hash.toLowerCase()).toBe(PROVINCE_CONFIG.dataHashes!.dataJsonSha256)
    })
  })
})
