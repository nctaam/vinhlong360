import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { createLaunchRawArtifactPlugin } from './build/launchRawArtifactPlugin'

const provinceConfigPath = process.env.PROVINCE_CONFIG_FILE
  ? resolve(process.env.PROVINCE_CONFIG_FILE)
  : fileURLToPath(new URL('../config/province.config.json', import.meta.url))
const provinceConfig = JSON.parse(readFileSync(provinceConfigPath, 'utf8'))
const provinceIdentity = provinceConfig.identity
const provinceSiteUrl: string = provinceIdentity.siteUrl
const provinceOgImage = provinceIdentity.ogImagePath.startsWith('http')
  ? provinceIdentity.ogImagePath
  : `${provinceSiteUrl}${provinceIdentity.ogImagePath}`
const provinceStoragePrefix: string = provinceIdentity.storagePrefix

const apiBase = process.env.API_BASE || 'http://localhost:8360'
const siteNoindex = process.env.NUXT_PUBLIC_SITE_NOINDEX !== 'false'
const itineraryScheduleV2 = process.env.NUXT_PUBLIC_ITINERARY_SCHEDULE_V2 === '1'
const publicTelemetryEnabled = process.env.NUXT_PUBLIC_TELEMETRY_ENABLED === '1'
const publicTelemetryEndpoint = process.env.NUXT_PUBLIC_TELEMETRY_ENDPOINT || '/feedback/public-telemetry'
const gtmId = (process.env.NUXT_PUBLIC_GTM_ID ?? 'GTM-NWXP8RCD').trim()

export default defineNuxtConfig({
  compatibilityDate: '2025-05-15',

  alias: {
    '#launch-config': fileURLToPath(new URL('../config', import.meta.url)),
    '#privacy-policy': fileURLToPath(new URL('../config/privacy-policy.json', import.meta.url)),
    '#province-config': provinceConfigPath,
    // Nitro giữ nguyên specifier '.mjs' tương đối và resolve từ vị trí bundle,
    // nên import tương đối từ server/ đi lạc thư mục. Alias tuyệt đối tránh việc đó.
    '#launch-validators': fileURLToPath(new URL('./utils/launchArtifactValidators.mjs', import.meta.url)),
  },

  ssr: true,

  modules: ['@nuxt/fonts', '@nuxt/image', '@nuxtjs/color-mode'],

  // Public theme is explicit: Light-first (parchment) by default, Dark (nocturne) only by user choice.
  colorMode: { classSuffix: '', preference: 'light', fallback: 'light', storageKey: `${provinceStoragePrefix}-color-mode` },

  // Self-host fonts (bỏ Google CDN) — Lora (tiêu đề/biên tập) + Be Vietnam Pro (UI/nội dung).
  fonts: {
    defaults: { weights: [400, 500, 600, 700], styles: ['normal'], subsets: ['vietnamese', 'latin', 'latin-ext'] },
    families: [
      { name: 'Be Vietnam Pro', provider: 'google' },
      { name: 'Lora', provider: 'google', weights: [500, 600, 700] },
    ],
  },

  // Ảnh: provider weserv (miễn phí, transcode WebP off-VPS) — KHÔNG dùng IPX
  // (VPS 1GB/1CPU không kham transcode remote-image server-side; xem docs/design-system-plan.md).
  image: {
    provider: 'weserv',
    weserv: { baseURL: 'https://images.weserv.nl' },
    format: ['webp'],
    quality: 72,
    screens: { sm: 360, md: 480, lg: 720, xl: 960 },
  },

  css: [
    // fonts.css (tự-host Fraunces) ĐÃ GỠ khỏi đây: @nuxt/fonts nay khai Fraunces
    // tường minh và cũng tự-host (phục vụ từ /_fonts/, không gọi CDN Google lúc
    // chạy), nên giữ hai nguồn chỉ tạo trùng lặp và một preload sai đích.
    '~/assets/css/variables.css',
    '~/assets/css/base.css',
    '~/assets/css/shell.css',
    '~/assets/css/components.css',
    '~/assets/css/cards.css',
    // detail.css KHÔNG global: chỉ 3 trang chi tiết (dia-diem/xa-phuong/lich-trinh) dùng
    // → import qua <style src> trong 3 page đó (bỏ ~35KB khỏi entry.css mọi trang).
    // detail-shared.css = phần dùng-chung (breadcrumb/highlights/lightbox/map) GIỮ global.
    '~/assets/css/detail-shared.css',
    '~/assets/css/catalog.css',
    '~/assets/css/tri-region-color.css',
    '~/assets/css/editorial.css',   // drop-cap / pull-quote / editorial-body — small (6.4KB), site-wide editorial typography
    // events.css KHÔNG global: chỉ le-hoi.vue + su-kien.vue dùng (xem <style src> trong 2 page đó)
    // → bỏ ~10.5KB khỏi entry.css mọi trang. Verify usage: scratch/analyze_css.py.
    '~/assets/css/dark-overrides.css',
  ],

  app: {
    pageTransition: { name: 'page', mode: 'out-in' },
    head: {
      htmlAttrs: { lang: 'vi' },
      charset: 'utf-8',
      viewport: 'width=device-width, initial-scale=1, viewport-fit=cover',
      title: provinceIdentity.seoTitle,
      meta: [
        { name: 'description', content: provinceIdentity.seoDescription },
        { property: 'og:title', content: provinceIdentity.seoTitle },
        { property: 'og:description', content: provinceIdentity.ogDescription },
        { name: 'theme-color', content: '#075562', media: '(prefers-color-scheme: light)' },
        { name: 'theme-color', content: '#0A0D0D', media: '(prefers-color-scheme: dark)' },
        { name: 'color-scheme', content: 'light dark' },
        { name: 'format-detection', content: 'telephone=no' },
        { name: 'mobile-web-app-capable', content: 'yes' },
        { name: 'apple-mobile-web-app-capable', content: 'yes' },
        { name: 'apple-mobile-web-app-status-bar-style', content: 'black-translucent' },
        { name: 'apple-mobile-web-app-title', content: provinceIdentity.brandDisplayName },
        { property: 'og:site_name', content: provinceIdentity.brandName },
        { property: 'og:locale', content: 'vi_VN' },
        { property: 'og:type', content: 'website' },
        { property: 'og:image', content: provinceOgImage },
        { property: 'og:image:alt', content: provinceIdentity.seoTitle },
        { property: 'og:image:width', content: '1200' },
        { property: 'og:image:height', content: '630' },
        { name: 'twitter:card', content: 'summary_large_image' },
        { name: 'twitter:site', content: provinceIdentity.twitterHandle },
        { name: 'twitter:title', content: provinceIdentity.seoTitle },
        { name: 'twitter:description', content: provinceIdentity.ogDescription },
        { name: 'twitter:image', content: provinceOgImage },
        { name: 'googlebot', content: 'max-image-preview:large, max-snippet:-1, max-video-preview:-1' },
        { name: 'geo.region', content: provinceIdentity.isoCode || 'VN-49' },
        { name: 'geo.placename', content: `${provinceIdentity.provinceName}, Việt Nam` },
        { name: 'geo.position', content: `${provinceConfig.areas.items[0]?.lat ?? 10.2537};${provinceConfig.areas.items[0]?.lon ?? 105.9722}` },
        { name: 'ICBM', content: `${provinceConfig.areas.items[0]?.lat ?? 10.2537}, ${provinceConfig.areas.items[0]?.lon ?? 105.9722}` },
      ],
      link: [
        // Preload the editorial-serif subsets the masthead (LCP element on every page) actually
        // uses — Vietnamese headings need latin (base glyphs) + vietnamese (accents). Without this
        // the browser only discovers the @font-face after CSS parse, so the serif h1 renders in the
        // Palatino fallback then swaps (FOUT flash + metric shift). Only these 2 of the 6 subsets
        // (skip latin-ext + italic — not above-the-fold on load). `crossorigin` required for the
        // preload to match the woff2 fetch. Files are stable /fonts/*.woff2 (self-host, not hashed).
        // Hai preload /fonts/fraunces-*.woff2 ĐÃ GỠ: chúng trỏ vào bản tự-host THUA
        // cascade, nên trình duyệt tải 45,2 kB ở ưu tiên cao nhất rồi vẽ chữ bằng
        // bản /_fonts/. Chống nháy chữ nay do chính @nuxt/fonts lo, bằng họ
        // fallback có khớp metric ("Fraunces Fallback: Times New Roman"/Georgia/
        // Noto Serif — đo được trên document.fonts), đúng cơ chế chống CLS.
        { rel: 'canonical', href: `${provinceSiteUrl}/` },
        { rel: 'preconnect', href: provinceSiteUrl },
        { rel: 'dns-prefetch', href: `//${provinceIdentity.domain}` },
        { rel: 'preconnect', href: 'https://images.weserv.nl' },
        { rel: 'dns-prefetch', href: 'https://maptiles.openmap.vn' },
        ...(gtmId ? [{ rel: 'dns-prefetch' as const, href: 'https://www.googletagmanager.com' }] : []),
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' },
        { rel: 'manifest', href: '/manifest.json' },
        { rel: 'apple-touch-icon', sizes: '180x180', href: '/apple-touch-icon.png' },
        { rel: 'alternate', type: 'text/plain', title: 'LLMs Knowledge Summary', href: `${provinceSiteUrl}/llms.txt` },
        { rel: 'alternate', type: 'text/plain', title: 'LLMs Full Knowledge Base', href: `${provinceSiteUrl}/llms-full.txt` },
      ],
      script: [
        { innerHTML: `try{var d=document.documentElement,p=JSON.parse(localStorage.getItem('${provinceStoragePrefix}-accessibility-profile')||'null')||{},s=[1,1.25,1.5,2].includes(p.textScale)?p.textScale:1,n=p.density==='compact'?'compact':'comfortable',m=localStorage.getItem('${provinceStoragePrefix}-color-mode');if(m===null){m=p.theme==='nocturne'?'dark':'light';localStorage.setItem('${provinceStoragePrefix}-color-mode',m)}else if(m!=='dark'&&m!=='light'){m='light'}var t=m==='dark'?'nocturne':'parchment';d.classList.remove('light','dark');d.classList.add(m);d.dataset.theme=t;d.dataset.density=n;d.style.setProperty('--a11y-text-scale',String(s));d.style.setProperty('--a11y-text-scale-percent',(s*100)+'%');var cm=document.querySelector('meta[name="color-scheme"]');if(cm)cm.setAttribute('content',m);if(localStorage.getItem('${provinceStoragePrefix}_elder_mode')==='true'){d.setAttribute('data-reading-mode','elder');d.setAttribute('data-elder-mode','true')}if(localStorage.getItem('${provinceStoragePrefix}_high_glare')==='true'){d.setAttribute('data-outdoor-contrast','high')}if(localStorage.getItem('${provinceStoragePrefix}_eco_mode')==='true'){d.setAttribute('data-eco-mode','true');d.dataset.ecoMode='true'}}catch(_){ }`, tagPosition: 'head' },
        // Add `js` to <html> BEFORE first paint so the JS-gated .reveal rule
        // (html.js .reveal { opacity:0 }) only ever hides content when JS is
        // present — no flash-of-hidden, and full visibility when JS is off/slow.
        { innerHTML: "document.documentElement.classList.add('js')", tagPosition: 'head' },
        ...(gtmId ? [
          {
            key: 'gtm-datalayer',
            innerHTML: "window.dataLayer = window.dataLayer || []; window.dataLayer.push({'gtm.start': new Date().getTime(), event: 'gtm.js'}); function gtag(){dataLayer.push(arguments);} gtag('js', new Date());",
            tagPosition: 'head' as const,
            tagPriority: 61,
          },
          {
            key: 'gtm-loader',
            src: `https://www.googletagmanager.com/gtm.js?id=${encodeURIComponent(gtmId)}`,
            async: true,
            tagPosition: 'head' as const,
            tagPriority: 62,
          },
        ] : []),
        { innerHTML: "if('serviceWorker' in navigator&&location.protocol==='https:'&&!['localhost','127.0.0.1','::1'].includes(location.hostname)){window.addEventListener('load',function(){navigator.serviceWorker.register('/sw.js')})}", type: 'text/javascript' },
        {
          key: 'site-website-jsonld',
          type: 'application/ld+json',
          innerHTML: JSON.stringify({
            '@context': 'https://schema.org',
            '@type': 'WebSite',
            '@id': `${provinceSiteUrl}/#website`,
            'name': provinceIdentity.brandDisplayName,
            'alternateName': provinceIdentity.alternateName,
            'url': provinceSiteUrl,
            'inLanguage': 'vi-VN',
            'description': provinceIdentity.jsonLdDescription,
            'potentialAction': {
              '@type': 'SearchAction',
              'target': {
                '@type': 'EntryPoint',
                'urlTemplate': `${provinceSiteUrl}/tim-kiem?q={search_term_string}`,
              },
              'query-input': 'required name=search_term_string',
            },
            'publisher': {
              '@type': 'Organization',
              '@id': `${provinceSiteUrl}/#organization`,
              'name': provinceIdentity.brandDisplayName,
              'url': provinceSiteUrl,
            },
          }),
        },
      ],
    },
  },

  runtimeConfig: {
    // Backend origins are server-only. Browser requests stay relative and go
    // through the exclusive Nginx ingress, so this value is never serialized
    // into the public runtime payload.
    apiBase,
    public: {
      // Nhánh public được serialize xuống trình duyệt trên mọi trang, nên không
      // đặt khoá thật làm giá trị mặc định ở đây. Bản đồ chỉ sử dụng nền vector
      // OpenMap.vn (xem composables/useNDAMap.ts).
      ndaMapKey: process.env.NUXT_PUBLIC_NDA_MAP_KEY || process.env.NDA_MAP_KEY || '',
      // Legacy launch switch remains closed by default. HTML robots metadata and
      // headers are now derived from the request-local launch safety decision.
      siteNoindex,
      itineraryScheduleV2,
      publicTelemetryEnabled,
      publicTelemetryEndpoint,
      // Support hours for phone-assisted corrections. Empty means the intake
      // page simply does not offer the phone lane — no fake availability.
      caseAssistedHours: process.env.NUXT_PUBLIC_CASE_ASSISTED_HOURS || '',
    },
  },

  routeRules: {
    '/admin/**': { ssr: false },
    '/api/v1/terroir/**': { proxy: false as any },
    '/api/**': { proxy: `${apiBase}/api/**` },
    '/auth/**': { proxy: `${apiBase}/auth/**` },
    '/chat': { proxy: `${apiBase}/chat` },
    '/chat/**': { proxy: `${apiBase}/chat/**` },
    '/seo/**': { proxy: `${apiBase}/seo/**` },
    '/feedback': { proxy: `${apiBase}/feedback` },
    '/feedback/**': { proxy: `${apiBase}/feedback/**` },
    '/weather': { proxy: `${apiBase}/weather` },
    '/weather/**': { proxy: `${apiBase}/weather/**` },
    '/admin-api/**': { proxy: `${apiBase}/admin/**` },
    '/health': { proxy: `${apiBase}/health` },
    '/health/**': { proxy: `${apiBase}/health/**` },
    '/reload': { proxy: `${apiBase}/reload` },
    '/recommend': { proxy: `${apiBase}/recommend` },
    '/freshness/**': { proxy: `${apiBase}/freshness/**` },
    '/api/events/**': { proxy: `${apiBase}/events/**` },
    '/events': { redirect: { to: '/su-kien', statusCode: 301 } },
    '/map': { redirect: { to: '/ban-do', statusCode: 301 } },
    '/explore': { redirect: { to: '/du-lich', statusCode: 301 } },
    '/kham-pha': { redirect: { to: '/du-lich', statusCode: 301 } },
    '/kham-pha/am-thuc': { redirect: { to: '/am-thuc', statusCode: 301 } },
  },

  vue: {
    compilerOptions: {
      isCustomElement: (tag) => tag === 'search',
    },
  },

  experimental: {
    viewTransition: true,
    defaults: {
      nuxtLink: {
        // Mặc định của Nuxt là prefetch mọi link vừa lọt viewport, nên trang chủ
        // kéo sẵn JS/CSS của hàng chục route khác. Với người dùng 3G/4G ở nông thôn
        // đó là băng thông trả cho thứ họ chưa bấm. Chuyển sang prefetch khi có
        // ý định thật (hover/focus) — vẫn kịp trước cú click, không tải mù.
        prefetch: true,
        prefetchOn: { visibility: false, interaction: true },
      },
    },
  },

  vite: {
    build: {
      // Wave v16: enable per-route CSS code splitting so `/` only ships critical
      // shared + homepage CSS while keeping total *.css gz strictly under R30.7 (<= 187 KiB).
      cssCodeSplit: true,
    },
    // MapLibre is loaded as same-origin split ESM assets by maplibre-loader;
    // keep the package out of Nuxt's client graph (ARCH-006/D01).
    optimizeDeps: {
      exclude: ['maplibre-gl'],
    },
    // Diagnostic-only: build with HYDRATION_DEBUG=1 to make the PROD bundle log the exact
    // node + server/client diff for hydration mismatches (off by default → no prod cost).
    define: {
      __VUE_PROD_HYDRATION_MISMATCH_DETAILS__: process.env.HYDRATION_DEBUG === '1' ? 'true' : 'false',
      ...(process.env.VITEST ? {} : { 'import.meta.test': 'false' }),
    },
  },

  devServer: {
    port: 3000,
  },

  nitro: {
    compressPublicAssets: true,
    rollupConfig: {
      output: { sourcemapExcludeSources: true },
      plugins: [createLaunchRawArtifactPlugin(fileURLToPath(new URL('..', import.meta.url)))],
    },
    routeRules: {
      '/_nuxt/**': { headers: { 'cache-control': 'public, max-age=31536000, immutable' } },
      '/img/**': { headers: { 'cache-control': 'public, max-age=604800, immutable' } },
      '/icons/**': { headers: { 'cache-control': 'public, max-age=604800, immutable' } },
      '/manifest.json': { headers: { 'cache-control': 'public, max-age=86400, immutable' } },
      // Every URL in MapLibre's split graph is stable. Revalidate the complete
      // graph so a deploy cannot mix main, shared, worker, loader, or CSS versions.
      '/maplibre-gl-loader.mjs': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/maplibre-gl.mjs': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/maplibre-gl-shared.mjs': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/maplibre-gl-worker.mjs': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/maplibre-gl.css': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/**': {
        headers: {
          'X-Content-Type-Options': 'nosniff',
          'X-Frame-Options': 'SAMEORIGIN',
          'Referrer-Policy': 'strict-origin-when-cross-origin',
          'Permissions-Policy': 'geolocation=(self), microphone=(), camera=(), payment=()',
          'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
          'Cross-Origin-Opener-Policy': 'same-origin',
          'Cross-Origin-Resource-Policy': 'same-origin',
          'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https:; font-src 'self' data:; connect-src 'self' https://maptiles.openmap.vn https://router.project-osrm.org https://www.google-analytics.com https://region1.google-analytics.com https://www.googletagmanager.com; worker-src 'self' blob:; object-src 'none'; base-uri 'self'; frame-ancestors 'self'; form-action 'self'; frame-src 'none'; manifest-src 'self'; upgrade-insecure-requests;",
        },
      },
    },
  },
})
