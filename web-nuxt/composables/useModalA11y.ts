/**
 * useModalA11y — shared accessibility behaviour for modals / bottom-sheets.
 *
 * On open:
 *   - remembers the element that had focus (the trigger)
 *   - locks body scroll (document.body.style.overflow = 'hidden')
 *   - moves focus to the first focusable element inside the dialog
 *   - listens for keydown: Escape → close, Tab → trap focus within the dialog
 *     (including the close button), cycling first↔last.
 * On close:
 *   - unlocks body scroll, removes the listener
 *   - restores focus to the trigger element
 *
 * SSR-safe (all document access guarded) and cleans up on unmount. Replaces the
 * per-component ESC/focus handlers that previously duplicated this logic.
 *
 * @param isOpen     reactive open state (the modal's visible/open ref)
 * @param modalRef   template ref pointing at the dialog root element
 * @param options.onClose    called when the user requests close (Escape)
 * @param options.trapFocus  enable Tab focus-trapping (default true)
 * @param options.lockScroll khoá cuộn toàn trang khi mở (mặc định true).
 *   Đặt false cho panel KHÔNG phải modal — thứ nổi ở một góc, không backdrop,
 *   không chặn chuột. Khoá cuộn ở đó tạo ra trạng thái mâu thuẫn: trang vẫn
 *   bấm được bằng chuột nhưng không cuộn được.
 * @param options.inertBackground cô lập gốc ứng dụng (`#__nuxt` gắn `inert`) khi
 *   hộp thoại mở bên ngoài `#__nuxt` (ví dụ `<Teleport to="body">`), mặc định
 *   theo `lockScroll`. Không áp dụng cho panel/drawer nằm bên trong `#__nuxt`.
 */
const activeInertOwners = new Set<symbol>()
let nuxtWasInertBeforeLock = false

export function useModalA11y(
  isOpen: Ref<boolean>,
  modalRef: Ref<HTMLElement | any>,
  options: {
    onClose?: () => void
    // Dạng HÀM là bắt buộc cho bên gọi cần đổi theo viewport: options được
    // destructure đúng một lần lúc setup, nên một giá trị boolean (kể cả lấy
    // từ getter hay ref) sẽ bị chốt ở trạng thái lúc mount và không bao giờ
    // đổi nữa. Hàm được gọi lại ở mỗi lần activate/deactivate.
    trapFocus?: boolean | (() => boolean)
    lockScroll?: boolean | (() => boolean)
    inertBackground?: boolean | (() => boolean)
  } = {},
) {
  const { onClose, trapFocus = true, lockScroll = true, inertBackground = lockScroll } = options
  const wantsTrap = () => (typeof trapFocus === 'function' ? trapFocus() : trapFocus)
  const wantsLock = () => (typeof lockScroll === 'function' ? lockScroll() : lockScroll)
  const wantsInert = () => (typeof inertBackground === 'function' ? inertBackground() : inertBackground)
  const ownerId = Symbol('modal-a11y')
  let triggerEl: HTMLElement | null = null

  function applyBackgroundInert() {
    if (!import.meta.client || !wantsInert() || !isOpen.value) return
    const nuxtRoot = document.getElementById('__nuxt') as (HTMLElement & { inert?: boolean }) | null
    const modalEl = modalRef.value as HTMLElement | null
    if (!nuxtRoot || !modalEl || nuxtRoot.contains(modalEl)) return
    if (activeInertOwners.size === 0) {
      nuxtWasInertBeforeLock = Boolean(nuxtRoot.inert || nuxtRoot.hasAttribute('inert'))
    }
    activeInertOwners.add(ownerId)
    nuxtRoot.inert = true
    nuxtRoot.setAttribute('inert', '')
  }

  function releaseBackgroundInert() {
    if (!import.meta.client || !activeInertOwners.has(ownerId)) return
    activeInertOwners.delete(ownerId)
    if (activeInertOwners.size === 0) {
      const nuxtRoot = document.getElementById('__nuxt') as (HTMLElement & { inert?: boolean }) | null
      if (nuxtRoot && !nuxtWasInertBeforeLock) {
        nuxtRoot.inert = false
        nuxtRoot.removeAttribute('inert')
      }
    }
  }

  const FOCUSABLE =
    'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'

  function focusableEls(): HTMLElement[] {
    const root = modalRef.value as HTMLElement | null
    if (!root || typeof root.querySelectorAll !== 'function') return []
    return (Array.from(root.querySelectorAll(FOCUSABLE)) as HTMLElement[])
      // visible only (offsetParent is null for display:none / detached els)
      .filter(el => el.offsetParent !== null || el === document.activeElement)
  }

  function onKeydown(e: KeyboardEvent) {
    if (e.key === 'Escape') {
      e.stopPropagation()
      onClose?.()
      return
    }
    if (!wantsTrap() || e.key !== 'Tab' || !modalRef.value) return
    const list = focusableEls()
    if (!list.length) {
      // Nothing focusable yet — keep focus inside the dialog root.
      e.preventDefault()
      modalRef.value.focus?.()
      return
    }
    const first = list[0]
    const last = list[list.length - 1]
    const active = document.activeElement as HTMLElement | null
    if (e.shiftKey) {
      if (active === first || !modalRef.value.contains(active)) {
        e.preventDefault()
        last?.focus()
      }
    } else {
      if (active === last || !modalRef.value.contains(active)) {
        e.preventDefault()
        first?.focus()
      }
    }
  }

  function activate() {
    if (!import.meta.client) return
    triggerEl = document.activeElement as HTMLElement
    if (wantsLock()) document.body.style.overflow = 'hidden'
    document.addEventListener('keydown', onKeydown)
    nextTick(() => {
      if (!isOpen.value) return
      applyBackgroundInert()
      if (modalRef.value && !modalRef.value.hasAttribute('tabindex')) {
        modalRef.value.setAttribute('tabindex', '-1')
      }
      const list = focusableEls()
      ;(list[0] ?? modalRef.value)?.focus?.()
    })
  }

  function deactivate(restore = true) {
    if (!import.meta.client) return
    // Gỡ inert TRƯỚC khi trả tiêu điểm vì trình duyệt từ chối focus() bên trong cây inert.
    releaseBackgroundInert()
    // Điều kiện lockScroll phải bọc CẢ vế này, không chỉ vế activate. watch chạy
    // với immediate:true nên deactivate() nổ ngay lúc mount; ghi '' vô điều kiện
    // ở đây sẽ xoá trắng khoá cuộn mà một thành phần khác vừa đặt (panel nạp trễ
    // như LazyChatWidget là đúng trường hợp đó).
    if (wantsLock()) document.body.style.overflow = ''
    document.removeEventListener('keydown', onKeydown)
    if (restore && triggerEl) {
      nextTick(() => triggerEl?.focus?.())
    }
  }

  // immediate: a modal mounted already-open (v-if pattern) sets isOpen=true before
  // the watch is registered, so without immediate the open transition is missed
  // (no scroll-lock, no focus move). Firing immediately covers both mount patterns;
  // for an always-mounted-closed modal the initial call is a harmless deactivate().
  watch(isOpen, (open) => {
    if (open) activate()
    else deactivate()
  }, { immediate: true })

  onUnmounted(() => deactivate(false))
}
