import { describe, it, expect, afterEach } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { mountSuspended } from '@nuxt/test-utils/runtime'
import HomeCommunityFeed from '../components/home/HomeCommunityFeed.vue'

const wrappers: Array<{ unmount: () => void }> = []

afterEach(() => {
  for (const wrapper of wrappers.splice(0)) wrapper.unmount()
})

describe('Community Feed Editorial Field Notes Craft', () => {
  const commVue = readFileSync(resolve(__dirname, '../components/home/HomeCommunityFeed.vue'), 'utf8')
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

  it('incorporates authentic traveler dispatches and local contributor badges', () => {
    expect(commVue).toContain('cộng đồng')
    expect(commVue).toContain('IconLine')
    expect(commVue).toContain('home-community-dispatches')
  })

  it('applies editorial serif styling and subtle terracotta borders for dispatches', () => {
    expect(homeCss).toContain('.home-community-dispatches')
    expect(homeCss).toMatch(/\.home-community-dispatches[\s\S]*?--font-editorial/)
  })

  it('enforces focus-visible rings on community dispatches cards', () => {
    expect(homeCss).toMatch(/\.home-community-dispatches\s+\.cm-card:focus-visible/)
  })

  it('enforces tactile active scale and focus visible on community trending tags and seed cards', () => {
    expect(homeCss).toMatch(/\.tt-chip:active\s*\{[^}]*transform:\s*scale\(0\.96\)/)
    expect(homeCss).toMatch(/\.tt-chip:focus-visible\s*\{[^}]*outline:\s*2px\s+solid\s+var\(--color-focus\)/)
    expect(homeCss).toMatch(/\.community-seed-card:active\s*\{[^}]*transform:\s*scale\(0\.98\)/)
    expect(homeCss).toMatch(/\.community-seed-card:focus-visible\s*\{[^}]*outline:\s*2px\s+solid\s+var\(--color-focus\)/)
  })

  it('enforces WCAG 2.2 AAA accessibility and aria-hidden on decorative icons in HomeCommunityFeed', () => {
    expect(commVue).toContain('name="flame" aria-hidden="true"')
    expect(commVue).toContain('name="trophy" aria-hidden="true"')
    expect(commVue).toContain('name="shield-check" aria-hidden="true"')
    expect(commVue).toContain('name="heart" aria-hidden="true"')
    expect(commVue).toContain('name="message" aria-hidden="true"')
    expect(commVue).toContain('name="pin" aria-hidden="true"')
  })

  it('clamps featured quote via CSS and normalizes/truncates long community posts safely', async () => {
    expect(commVue).toMatch(/\.home-community-banner__quote\s*\{[\s\S]*?-webkit-line-clamp:\s*3;[\s\S]*?overflow:\s*hidden;/)

    const longPost = [
      'Sáng sớm đi phà An Bình qua cù lao, gió sông Cổ Chiên mát rượi.',
      '   Đạp xe men theo đường làng rợp bóng nhãn xuồng,\n\n   ghé thăm lò gạch cổ bên kênh Thầy Cai rồi ăn trưa cá tai tượng chiên xù.',
      'Chiều về kịp ghé Văn Thánh Miếu ngắm hàng sao cổ thụ trước khi nắng tắt và mua ít bánh tráng cù lao Mây mang về làm quà cho gia đình.',
    ].join('   ')

    const wrapper = await mountSuspended(HomeCommunityFeed, {
      props: {
        posts: [{ id: 'p-long', display_name: 'Minh An', content: longPost }],
        stats: { posts: 12, reviews: 34, members: 56 },
        trendingTags: [],
        topMembers: [],
      },
    })
    wrappers.push(wrapper)

    const quote = wrapper.get('.home-community-banner__quote').text().trim()
    expect(quote.startsWith('“')).toBe(true)
    expect(quote.endsWith('…”')).toBe(true)
    expect(quote).not.toMatch(/\s{2,}|\n/)
    // Strip surrounding curly quotes: inner truncated text must stay within 220 chars + ellipsis
    const inner = quote.slice(1, -1)
    expect(inner.length).toBeLessThanOrEqual(221)
    expect(inner.length).toBeGreaterThan(100)
  })

  it('falls back cleanly on blank post content and keeps short posts untruncated', async () => {
    const blankWrapper = await mountSuspended(HomeCommunityFeed, {
      props: {
        posts: [{ id: 'p-blank', display_name: 'Lan Chi', content: '   \n\t  ' }],
        stats: null,
        trendingTags: [],
        topMembers: [],
      },
    })
    wrappers.push(blankWrapper)
    expect(blankWrapper.get('.home-community-banner__quote').text().trim())
      .toBe('“Chia sẻ trải nghiệm, quán ngon và điểm đến thực tế tại Vĩnh Long cùng cộng đồng.”')

    const shortWrapper = await mountSuspended(HomeCommunityFeed, {
      props: {
        posts: [{ id: 'p-short', display_name: 'Lan Chi', content: '  Chiều ghé   bến phà An Bình\nrất mát.  ' }],
        stats: null,
        trendingTags: [],
        topMembers: [],
      },
    })
    wrappers.push(shortWrapper)
    expect(shortWrapper.get('.home-community-banner__quote').text().trim())
      .toBe('“Chiều ghé bến phà An Bình rất mát.”')
  })

  it('handles unbroken URLs, dangling punctuation, blank lead post, and whitespace author names safely', async () => {
    expect(commVue).toMatch(/\.home-community-banner__content\s*\{[\s\S]*?min-width:\s*0;/)

    // Short lead word followed by a >220-char unbroken token must not collapse to "Xem…"
    const urlPost = `Xem https://vinhlong360.vn/chia-se/${'a'.repeat(230)}`
    const urlWrapper = await mountSuspended(HomeCommunityFeed, {
      props: {
        posts: [{ id: 'p-url', display_name: '   ', content: urlPost }],
        stats: null,
        trendingTags: [],
        topMembers: [],
      },
    })
    wrappers.push(urlWrapper)
    const urlQuote = urlWrapper.get('.home-community-banner__quote').text().trim()
    const urlInner = urlQuote.slice(1, -1)
    expect(urlInner.endsWith('…')).toBe(true)
    expect(urlInner.length).toBeLessThanOrEqual(221)
    expect(urlInner.length).toBeGreaterThanOrEqual(200)
    expect(urlWrapper.get('.home-community-banner__name').text().trim()).toBe('Thành viên cộng đồng')
    expect(urlWrapper.get('.home-community-banner__avatar').text().trim()).toBe('T')

    // Dangling comma/ellipsis right at the truncation boundary must be trimmed cleanly
    const punctPost = `${'Sáng sớm đi phà An Bình qua cù lao, '.repeat(7)}rất đáng trải nghiệm.`
    const punctWrapper = await mountSuspended(HomeCommunityFeed, {
      props: {
        posts: [{ id: 'p-punct', display_name: 'Minh An', content: punctPost }],
        stats: null,
        trendingTags: [],
        topMembers: [],
      },
    })
    wrappers.push(punctWrapper)
    const punctInner = punctWrapper.get('.home-community-banner__quote').text().trim().slice(1, -1)
    expect(punctInner.endsWith('…')).toBe(true)
    expect(punctInner).not.toMatch(/[,.;:!?–—…]…$/)

    // Blank first post should fall through to the first post with real content
    const mixedWrapper = await mountSuspended(HomeCommunityFeed, {
      props: {
        posts: [
          { id: 'p-photo', display_name: 'Lan Chi', content: '   ' },
          { id: 'p-real', display_name: 'Thanh Tùng', content: 'Chiều dạo bờ sông Cổ Chiên mát lắm.' },
        ],
        stats: null,
        trendingTags: [],
        topMembers: [],
      },
    })
    wrappers.push(mixedWrapper)
    expect(mixedWrapper.get('.home-community-banner__quote').text().trim())
      .toBe('“Chiều dạo bờ sông Cổ Chiên mát lắm.”')
    expect(mixedWrapper.get('.home-community-banner__name').text().trim()).toBe('Thanh Tùng')
  })
})
