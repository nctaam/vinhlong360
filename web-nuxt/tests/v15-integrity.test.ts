// @vitest-environment node
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { buildSeoMeta } from '../composables/useSeoHelpers'

const webRoot = resolve(__dirname, '..')
const repoRoot = resolve(webRoot, '..')

function readWeb(relPath: string): string {
  return readFileSync(resolve(webRoot, relPath), 'utf8')
}

function readRepo(relPath: string): string {
  return readFileSync(resolve(repoRoot, relPath), 'utf8')
}

describe('Wave v15 Integrity — Security, LCP, SEO, A11y & Catalog Architecture', () => {
  it('CSP connect-src allows OpenMap tiles & OSRM router and orders gtm-datalayer before gtm-loader', () => {
    const cfg = readWeb('nuxt.config.ts')
    expect(cfg).toContain('https://maptiles.openmap.vn')
    expect(cfg).toContain('https://router.project-osrm.org')
    expect(cfg).toMatch(/connect-src[^"]*https:\/\/maptiles\.openmap\.vn[^"]*https:\/\/router\.project-osrm\.org/)

    const dataLayerIdx = cfg.indexOf("key: 'gtm-datalayer'")
    const loaderIdx = cfg.indexOf("key: 'gtm-loader'")
    expect(dataLayerIdx).toBeGreaterThan(-1)
    expect(loaderIdx).toBeGreaterThan(-1)
    expect(dataLayerIdx).toBeLessThan(loaderIdx)
  })

  it('nginx.conf and nginx-ssl.conf enforce /media/ static block, /_nuxt/ security headers, and /sw.js no-cache', () => {
    for (const file of ['nginx.conf', 'nginx-ssl.conf']) {
      const conf = readRepo(file)

      const mediaMatch = conf.match(/location\s+\^~\s+\/media\/\s*\{([\s\S]*?)\}/)
      expect(mediaMatch, `${file} must declare location ^~ /media/`).toBeTruthy()
      expect(mediaMatch![1]).toContain('alias /var/www/html/media/;')
      expect(mediaMatch![1]).toContain('X-Content-Type-Options')
      expect(mediaMatch![1]).toContain('Cross-Origin-Resource-Policy')

      const nuxtMatch = conf.match(/location\s+\^~\s+\/_nuxt\/\s*\{([\s\S]*?)\}/)
      expect(nuxtMatch, `${file} must declare location ^~ /_nuxt/`).toBeTruthy()
      expect(nuxtMatch![1]).toContain('X-Content-Type-Options')
      expect(nuxtMatch![1]).toContain('Cross-Origin-Resource-Policy')
      expect(nuxtMatch![1]).toContain('try_files $uri @node;')

      const swMatch = conf.match(/location\s+=\s+\/sw\.js\s*\{([\s\S]*?)\}/)
      expect(swMatch, `${file} must declare location = /sw.js`).toBeTruthy()
      expect(swMatch![1]).toContain('Cache-Control "no-cache"')
      expect(swMatch![1]).toContain('proxy_hide_header Cache-Control;')

      if (file === 'nginx-ssl.conf') {
        expect(mediaMatch![1]).toContain('Strict-Transport-Security')
        expect(nuxtMatch![1]).toContain('Strict-Transport-Security')
      }
    }
  })

  it('P0 LCP /dia-diem/[id]: useDetailHeroTransition initializes heroLoaded = ref(true) and page preloads hero with fetchpriority=high', () => {
    const transition = readWeb('composables/useDetailHeroTransition.ts')
    expect(transition).toContain('const heroLoaded = ref(true)')

    const detail = readWeb('pages/dia-diem/[id].vue')
    expect(detail).toMatch(/rel:\s*'preload',\s*as:\s*'image'[\s\S]*?fetchpriority:\s*'high'/)
    expect(detail).toContain('fetchpriority="high"')
  })

  it('P0 FAQPage: 0 hidden FAQPage or buildFaqPageSchema on pages/khu-vuc/[area].vue and pages/huong-dan.vue', () => {
    for (const rel of ['pages/khu-vuc/[area].vue', 'pages/huong-dan.vue']) {
      const src = readWeb(rel)
      const withoutLineComments = src.replace(/^\s*\/\/.*$/gm, '')
      expect(withoutLineComments, `${rel} must not emit FAQPage`).not.toContain('FAQPage')
      expect(src, `${rel} must not call buildFaqPageSchema`).not.toContain('buildFaqPageSchema')
    }
    expect(readWeb('pages/huong-dan.vue')).toContain('omitGraphFaq(')
  })

  it('P0/P1 inert & Teleport: default mobile drawer, nguoi-dung modal, ChatWidget and admin mobile sidebar teleport to body without direct body.style.overflow mutation', () => {
    const defaultLayout = readWeb('layouts/default.vue')
    expect(defaultLayout).toContain('<Teleport to="body">')
    expect(defaultLayout).toContain('useModalA11y')
    expect(defaultLayout).toContain('role="dialog"')
    expect(defaultLayout).toContain('aria-modal="true"')
    expect(defaultLayout).not.toContain('body.style.overflow')

    expect(readWeb('pages/nguoi-dung/[id].vue')).toContain('<Teleport to="body">')
    expect(readWeb('components/ChatWidget.vue')).toMatch(/<Teleport\s+to="body"/)
    expect(readWeb('layouts/admin.vue')).toMatch(/<Teleport\s+to="body"/)
  })

  it('P1 UI/Dark/Mobile: disabled primary contrast, zero .header-divider, block .result-meta, responsive 7-col lunar grid, and mounted broken-avatar check', () => {
    const componentsCss = readWeb('assets/css/components.css')
    const disabledMatch = componentsCss.match(/\.btn-primary:disabled\s*\{([^}]*)\}/)
    expect(disabledMatch, '.btn-primary:disabled rule must exist').toBeTruthy()
    expect(disabledMatch![1]).toMatch(/opacity:\s*1\b/)
    expect(disabledMatch![1]).not.toMatch(/#[0-9a-fA-F]{3,8}\b/)

    expect(readWeb('layouts/default.vue')).not.toContain('header-divider')

    const eventsCss = readWeb('assets/css/events.css')
    const metaMatch = eventsCss.match(/\.events-page\s+\.result-meta\s*\{([^}]*)\}/)
    expect(metaMatch, '.events-page .result-meta rule must exist').toBeTruthy()
    expect(metaMatch![1]).toMatch(/display:\s*block\b/)

    const lvn = readWeb('pages/lich-van-nien.vue')
    expect(lvn).toMatch(/repeat\(7,\s*minmax\(0,\s*1fr\)\)/)
    expect(lvn).not.toContain('min-width: 336px')

    const avatar = readWeb('components/AvatarPlaceholder.vue')
    expect(avatar).toContain('el.complete && el.naturalWidth === 0')
    expect(avatar).toContain('onMounted(')
  })

  it('Rule 1A: press/documentary sourced photos emit "Ảnh tư liệu" on dia-diem/[id].vue and EntityCard.vue', () => {
    for (const rel of ['pages/dia-diem/[id].vue', 'components/EntityCard.vue']) {
      const src = readWeb(rel)
      expect(src, `${rel} must define PRESS_IMAGE_TYPES`).toContain('PRESS_IMAGE_TYPES')
      expect(src, `${rel} must render Ảnh tư liệu short_label`).toContain("short_label: 'Ảnh tư liệu'")
    }
  })

  it('CatalogPageShell.vue is used by all 8 catalog routes and exposes accessible structure', () => {
    const shell = readWeb('components/CatalogPageShell.vue')
    expect(shell).toContain('<Breadcrumb :items="breadcrumbs" :json-ld="true" />')
    expect(shell).toMatch(/<h2 class="catalog-results-heading(?:\s+sr-only)?">\{\{ resultsHeading \}\}<\/h2>/)
    expect(shell).toContain('class="afl-clear-all"')
    expect(shell).toContain('<CatalogPagination')

    const eightCatalogPages = [
      'pages/du-lich.vue',
      'pages/dia-diem/index.vue',
      'pages/am-thuc.vue',
      'pages/san-pham.vue',
      'pages/ocop.vue',
      'pages/luu-tru.vue',
      'pages/kham-pha/[interest].vue',
      'pages/khu-vuc/[area].vue',
    ]
    for (const page of eightCatalogPages) {
      expect(readWeb(page), `${page} must use CatalogPageShell`).toContain('<CatalogPageShell')
    }
  })

  it('SEO 2026: plugins/seo-twitter-defaults.ts populates twitter:title/twitter:description, buildSeoMeta fills defaults, and 0 PROVINCE_FULL_NAME.toLowerCase() in useSeoHelpers.ts', () => {
    const plugin = readWeb('plugins/seo-twitter-defaults.ts')
    expect(plugin).toContain("'tags:afterResolve'")
    expect(plugin).toContain("name === 'twitter:title'")
    expect(plugin).toContain("name === 'twitter:description'")
    expect(plugin).toContain('twitterTitleTag.props.content = resolvedTitle')
    expect(plugin).toContain('twitterDescTag.props.content = resolvedDesc')

    const seoHelpers = readWeb('composables/useSeoHelpers.ts')
    expect(seoHelpers).toContain('const PROVINCE_INLINE_NAME = `tỉnh ${PROVINCE_NAME}`')
    expect(seoHelpers).not.toContain('${PROVINCE_FULL_NAME.toLowerCase()}')

    const meta = buildSeoMeta({
      title: 'Lò gốm Mang Thít | Vĩnh Long 360',
      description: 'Di sản gạch gốm đỏ ven sông Cổ Chiên.',
    })
    expect(meta.twitterTitle).toBe('Lò gốm Mang Thít | Vĩnh Long 360')
    expect(meta.twitterDescription).toBe('Di sản gạch gốm đỏ ven sông Cổ Chiên.')

    const overridden = buildSeoMeta({
      title: 'Trang A',
      ogTitle: 'OG Trang A',
      twitterTitle: 'Twitter Riêng',
      description: 'Mô tả A',
      ogDescription: 'OG Mô tả A',
    })
    expect(overridden.twitterTitle).toBe('Twitter Riêng')
    expect(overridden.twitterDescription).toBe('OG Mô tả A')
  })
})
