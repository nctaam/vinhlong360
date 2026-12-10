import { mountSuspended } from '@nuxt/test-utils/runtime'
import { describe, expect, it } from 'vitest'
import { defineComponent, h, nextTick, ref } from 'vue'

import { useModalA11y } from '../composables/useModalA11y'

/**
 * useModalA11y KHÔNG có test nào trước đợt này — ba file test hiện có chỉ
 * `mockNuxtImport('useModalA11y', () => () => undefined)`, tức mock nó đi.
 * Đó là vùng mù đúng nghĩa (CLAUDE.md B3), và nó đang khoá cuộn TOÀN TRANG cho
 * cả những thứ không phải modal — ChatWidget là panel 400×520 ở góc, không
 * backdrop, không chặn chuột, nhưng vẫn khoá cuộn cả trang.
 *
 * Test này phủ hành vi khoá cuộn TRƯỚC khi thêm option `lockScroll`, để bản mặc
 * định không đổi được mà không ai biết.
 */
function harness(open: ReturnType<typeof ref<boolean>>, options?: Parameters<typeof useModalA11y>[2]) {
  return defineComponent({
    setup() {
      const el = ref<HTMLElement | null>(null)
      useModalA11y(open as never, el as never, options)
      return () => h('div', { ref: el }, [h('button', 'x')])
    },
  })
}

describe('useModalA11y — khoá cuộn', () => {
  it('mặc định VẪN khoá cuộn khi mở và trả lại khi đóng', async () => {
    document.body.style.overflow = ''
    const open = ref(false)
    await mountSuspended(harness(open))
    await nextTick()

    open.value = true
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')

    open.value = false
    await nextTick()
    expect(document.body.style.overflow).toBe('')
  })

  it('lockScroll: false thì KHÔNG đụng tới cuộn trang, cả lúc mở lẫn lúc đóng', async () => {
    // Vế "lúc đóng" quan trọng ngang vế "lúc mở": deactivate() ghi
    // body.style.overflow = '' VÔ ĐIỀU KIỆN và watch chạy với immediate:true,
    // nên một panel mount trễ có thể xoá trắng khoá cuộn mà thứ khác vừa đặt.
    document.body.style.overflow = 'hidden'
    const open = ref(false)
    await mountSuspended(harness(open, { lockScroll: false }))
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')

    open.value = true
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')

    open.value = false
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')
  })
})

describe('useModalA11y — option dạng hàm', () => {
  it('đọc lại hàm ở MỖI lần mở, không chốt giá trị lúc mount', async () => {
    // Đây là bẫy thật: options được destructure đúng một lần, nên nếu bên gọi
    // truyền boolean lấy từ ref thì giá trị bị đóng băng ở trạng thái lúc mount.
    // ChatWidget cần khoá cuộn ở ≤480px và KHÔNG khoá ở trên đó, mà nó chỉ biết
    // được viewport sau onMounted — tức luôn sau lúc destructure.
    document.body.style.overflow = ''
    const open = ref(false)
    const mobile = ref(false)
    await mountSuspended(harness(open, { lockScroll: () => mobile.value }))
    await nextTick()

    open.value = true
    await nextTick()
    expect(document.body.style.overflow).toBe('')   // desktop: không khoá

    open.value = false
    await nextTick()
    mobile.value = true
    open.value = true
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')  // mobile: khoá

    open.value = false
    await nextTick()
    expect(document.body.style.overflow).toBe('')
  })
})

function teleportedHarness(open: ReturnType<typeof ref<boolean>>, options?: Parameters<typeof useModalA11y>[2]) {
  return defineComponent({
    setup() {
      const el = ref<HTMLElement | null>(null)
      const bodyEl = document.createElement('div')
      bodyEl.setAttribute('tabindex', '-1')
      const closeBtn = document.createElement('button')
      closeBtn.textContent = 'Đóng'
      bodyEl.appendChild(closeBtn)
      document.body.appendChild(bodyEl)
      el.value = bodyEl
      useModalA11y(open as never, el as never, options)
      return () => h('div', { id: 'in-tree-placeholder' })
    },
  })
}

describe('useModalA11y — cô lập nền inert (#__nuxt)', () => {
  function setupNuxtRoot() {
    document.getElementById('__nuxt')?.remove()
    const nuxtRoot = document.createElement('div')
    nuxtRoot.id = '__nuxt'
    const trigger = document.createElement('button')
    trigger.textContent = 'Mở modal'
    nuxtRoot.appendChild(trigger)
    document.body.appendChild(nuxtRoot)
    return { nuxtRoot, trigger }
  }

  it('gắn inert lên #__nuxt khi mở modal teleport ngoài #__nuxt và gỡ inert + trả focus khi đóng', async () => {
    const { nuxtRoot, trigger } = setupNuxtRoot()
    trigger.focus()
    expect(document.activeElement).toBe(trigger)

    const open = ref(false)
    await mountSuspended(teleportedHarness(open, { inertBackground: true }))
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(false)

    open.value = true
    await nextTick()
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(true)
    expect(nuxtRoot.inert).toBe(true)

    open.value = false
    await nextTick()
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(false)
    expect(nuxtRoot.inert).toBe(false)
    expect(document.activeElement).toBe(trigger)
    nuxtRoot.remove()
  })

  it('KHÔNG gắn inert lên #__nuxt khi modal nằm bên trong #__nuxt', async () => {
    const { nuxtRoot } = setupNuxtRoot()
    const open = ref(false)
    const inTree = defineComponent({
      setup() {
        const el = ref<HTMLElement | null>(null)
        const box = document.createElement('div')
        box.appendChild(document.createElement('button'))
        nuxtRoot.appendChild(box)
        el.value = box
        useModalA11y(open as never, el as never, { inertBackground: true })
        return () => h('span')
      },
    })
    await mountSuspended(inTree)
    await nextTick()

    open.value = true
    await nextTick()
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(false)
    nuxtRoot.remove()
  })

  it('giữ #__nuxt inert khi mở 2 modal lồng nhau cho đến khi cả hai cùng đóng', async () => {
    const { nuxtRoot } = setupNuxtRoot()
    const open1 = ref(false)
    const open2 = ref(false)
    await mountSuspended(teleportedHarness(open1, { inertBackground: true }))
    await mountSuspended(teleportedHarness(open2, { inertBackground: true }))
    await nextTick()

    open1.value = true
    await nextTick()
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(true)

    open2.value = true
    await nextTick()
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(true)

    open2.value = false
    await nextTick()
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(true)

    open1.value = false
    await nextTick()
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(false)
    nuxtRoot.remove()
  })

  it('lockScroll: false (mặc định inertBackground theo lockScroll) và inertBackground: false KHÔNG chạm #__nuxt', async () => {
    const { nuxtRoot } = setupNuxtRoot()
    const openNoLock = ref(false)
    const openNoInert = ref(false)
    await mountSuspended(teleportedHarness(openNoLock, { lockScroll: false }))
    await mountSuspended(teleportedHarness(openNoInert, { inertBackground: false }))
    await nextTick()

    openNoLock.value = true
    openNoInert.value = true
    await nextTick()
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(false)

    openNoLock.value = false
    openNoInert.value = false
    await nextTick()
    expect(nuxtRoot.hasAttribute('inert')).toBe(false)
    nuxtRoot.remove()
  })
})

describe('useModalA11y — đa modal đồng thời, chồng lớp Escape & initialFocus', () => {
  it('mount/unmount một modal đang đóng KHÔNG được xoá khoá cuộn của modal đang mở', async () => {
    document.body.style.overflow = ''
    const openA = ref(false)
    const openB = ref(false)
    const wA = await mountSuspended(harness(openA))
    await nextTick()

    openA.value = true
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')

    // Mount một modal thứ hai ở trạng thái đóng (immediate:true gọi deactivate)
    const wB = await mountSuspended(harness(openB))
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')

    // Unmount modal đóng cũng không được xoá khoá cuộn của modal A
    wB.unmount()
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')

    openA.value = false
    await nextTick()
    expect(document.body.style.overflow).toBe('')
    wA.unmount()
  })

  it('modal chồng lớp: đóng modal trên vẫn giữ khoá cuộn, và phím Escape chỉ đóng modal trên cùng trước', async () => {
    document.body.style.overflow = ''
    const openA = ref(false)
    const openB = ref(false)
    const closedOrder: string[] = []

    const wA = await mountSuspended(harness(openA, { onClose: () => { closedOrder.push('A'); openA.value = false } }))
    const wB = await mountSuspended(harness(openB, { onClose: () => { closedOrder.push('B'); openB.value = false } }))
    await nextTick()

    openA.value = true
    await nextTick()
    openB.value = true
    await nextTick()
    expect(document.body.style.overflow).toBe('hidden')

    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))
    await nextTick()
    expect(closedOrder).toEqual(['B'])
    expect(openB.value).toBe(false)
    expect(openA.value).toBe(true)
    expect(document.body.style.overflow).toBe('hidden')

    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))
    await nextTick()
    expect(closedOrder).toEqual(['B', 'A'])
    expect(openA.value).toBe(false)
    expect(document.body.style.overflow).toBe('')

    wA.unmount()
    wB.unmount()
  })

  it('initialFocus đặt tiêu điểm vào phần tử chỉ định ngay cả khi mount ở trạng thái đã mở', async () => {
    const open = ref(true)
    let inputElRef: HTMLInputElement | null = null
    const Comp = defineComponent({
      setup() {
        const rootEl = ref<HTMLElement | null>(null)
        const targetInput = ref<HTMLInputElement | null>(null)
        useModalA11y(open as never, rootEl as never, { initialFocus: targetInput })
        return () => h('div', { ref: rootEl }, [
          h('button', { class: 'first-btn' }, 'Đóng'),
          h('input', { ref: (el: any) => { targetInput.value = el; inputElRef = el }, type: 'search' }),
        ])
      },
    })

    const w = await mountSuspended(Comp, { attachTo: document.body })
    await nextTick()
    await nextTick()
    expect(inputElRef).not.toBeNull()
    expect(document.activeElement).toBe(inputElRef)
    w.unmount()
  })
})
