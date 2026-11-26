import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { nextTick } from 'vue'
import ChatWidget from '../components/ChatWidget.vue'
import { PROVINCE_CONFIG } from '../utils/provinceConfig'

mockNuxtImport('useRoute', () => () => ({ name: 'home', path: '/' }))
mockNuxtImport('useSiteSettings', () => () => ({ get: (_key: string, fallback: unknown) => fallback }))
mockNuxtImport('useFeature', () => () => ({ enabled: () => true }))
mockNuxtImport('useModalA11y', () => () => undefined)
mockNuxtImport('useAuth', () => () => ({
  authHeaders: () => ({}),
  fetchMe: vi.fn(),
  user: { value: null },
}))

async function flushUi() {
  for (let i = 0; i < 4; i++) {
    await new Promise(resolveFn => setTimeout(resolveFn, 0))
    await nextTick()
  }
}

describe('ChatWidget UX: province-aware starter chips & accessible copy button', () => {
  const fetchMock = vi.fn()
  const writeTextMock = vi.fn()

  beforeEach(() => {
    fetchMock.mockReset()
    writeTextMock.mockReset().mockResolvedValue(undefined)
    vi.stubGlobal('fetch', fetchMock)
    Object.defineProperty(globalThis.navigator, 'clipboard', {
      value: { writeText: writeTextMock },
      configurable: true,
    })
    sessionStorage.clear()
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('never fires /chat/stream on mount or panel open and shows province-aware starter chips', async () => {
    const wrapper = await mountSuspended(ChatWidget, {
      global: { stubs: { ClientOnly: false, IconLine: true } },
    })

    expect(fetchMock).not.toHaveBeenCalled()

    await wrapper.get('.chat-fab').trigger('click')
    await flushUi()

    expect(fetchMock).not.toHaveBeenCalled()
    expect(wrapper.find('.chat-panel').classes()).toContain('show')

    const chips = wrapper.findAll('.csuggestions button')
    expect(chips.length).toBeGreaterThanOrEqual(2)
    expect(chips.some(c => c.text().includes(PROVINCE_CONFIG.identity.provinceName))).toBe(true)
  })

  it('hides starter chips while streaming, sends prompt on chip click, and copies assistant answer cleanly', async () => {
    const streamGate: { release?: () => void } = {}
    fetchMock.mockImplementationOnce(() => Promise.resolve(new Response(new ReadableStream({
      start(controller) {
        const encoder = new TextEncoder()
        controller.enqueue(encoder.encode(`data: ${JSON.stringify({ type: 'text', content: 'Gợi ý **điểm đến** nổi bật.' })}\n\n`))
        streamGate.release = () => {
          controller.enqueue(encoder.encode(`data: ${JSON.stringify({ type: 'done', message_id: 'srv-1' })}\n\n`))
          controller.close()
        }
      },
    }), { status: 200, headers: { 'Content-Type': 'text/event-stream' } })))

    const wrapper = await mountSuspended(ChatWidget, {
      global: { stubs: { ClientOnly: false, IconLine: true } },
    })
    await wrapper.get('.chat-fab').trigger('click')

    const starterChip = wrapper.findAll('.csuggestions button')[0]!
    const promptText = starterChip.text()
    await starterChip.trigger('click')
    await flushUi()

    expect(fetchMock).toHaveBeenCalledTimes(1)
    expect(fetchMock.mock.calls[0]?.[0]).toBe('/chat/stream')
    expect(JSON.parse(String(fetchMock.mock.calls[0]?.[1]?.body)).message).toBe(promptText)
    // Starter chips remain hidden during active streaming
    expect(wrapper.findAll('.csuggestions button')).toHaveLength(0)

    streamGate.release?.()
    await flushUi()

    const copyBtn = wrapper.get('.cmsg-copy')
    expect(copyBtn.attributes('aria-label')).toBe('Sao chép câu trả lời')
    await copyBtn.trigger('click')
    await flushUi()

    expect(writeTextMock).toHaveBeenCalledWith('Gợi ý **điểm đến** nổi bật.')
    expect(copyBtn.attributes('aria-label')).toBe('Đã sao chép câu trả lời')
    expect(copyBtn.text()).toContain('Đã sao chép')
    expect(wrapper.get('.chat-live-status').text()).toContain('Đã sao chép')
  })

  it('contains zero hardcoded old-province literals in ChatWidget.vue', () => {
    const src = readFileSync(resolve(import.meta.dirname, '..', 'components/ChatWidget.vue'), 'utf8')
    expect(src).not.toContain('Hỏi về Vĩnh Long')
    expect(src).not.toContain('Đi Bến Tre')
    expect(src).not.toContain('Đường đến cù lao An Bình')
  })
})
