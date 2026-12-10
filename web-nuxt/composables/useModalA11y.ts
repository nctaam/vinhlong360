/**
 * useModalA11y — shared accessibility behaviour for modals / bottom-sheets.
 *
 * On open:
 *   - remembers the element that had focus (the trigger)
 *   - locks body scroll (ref-counted across stacked/concurrent modals)
 *   - isolates `#__nuxt` with `inert` when teleported outside `#__nuxt` (ref-counted)
 *   - moves focus to `initialFocus` (if provided) or the first focusable element inside the dialog
 *   - listens for keydown on the topmost active modal only: Escape → close, Tab → trap focus
 * On close:
 *   - releases inert & scroll lock only when this owner held them and no other live owner remains
 *   - restores focus to the trigger element
 *
 * SSR-safe (all document access guarded) and cleans up on unmount.
 */
interface ActiveOwner {
  id: symbol
  getEl: () => HTMLElement | null
  wasConnected: boolean
}

const activeInertOwners = new Map<symbol, ActiveOwner>()
const activeScrollLockOwners = new Map<symbol, ActiveOwner>()
const activeModalStack: ActiveOwner[] = []
let nuxtWasInertBeforeLock = false
let bodyOverflowBeforeLock = ''

function syncOwnerConnected(owner: ActiveOwner) {
  const el = owner.getEl()
  if (el?.isConnected) owner.wasConnected = true
}

function pruneDetachedOwners(map: Map<symbol, ActiveOwner>, keepId?: symbol) {
  for (const [id, owner] of map.entries()) {
    if (id === keepId) continue
    const el = owner.getEl()
    if (el?.isConnected) {
      owner.wasConnected = true
    } else if (owner.wasConnected) {
      map.delete(id)
    }
  }
}

function pruneDetachedStack(keepId?: symbol) {
  for (let i = activeModalStack.length - 1; i >= 0; i--) {
    const owner = activeModalStack[i]
    if (!owner || owner.id === keepId) continue
    const el = owner.getEl()
    if (el?.isConnected) {
      owner.wasConnected = true
    } else if (owner.wasConnected) {
      activeModalStack.splice(i, 1)
    }
  }
}

function pushStack(owner: ActiveOwner) {
  const idx = activeModalStack.findIndex(o => o.id === owner.id)
  if (idx !== -1) activeModalStack.splice(idx, 1)
  activeModalStack.push(owner)
}

function removeFromStack(id: symbol) {
  const idx = activeModalStack.findIndex(o => o.id === id)
  if (idx !== -1) activeModalStack.splice(idx, 1)
}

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
    initialFocus?: Ref<HTMLElement | null>
  } = {},
) {
  const { onClose, trapFocus = true, lockScroll = true, inertBackground = lockScroll, initialFocus } = options
  const wantsTrap = () => (typeof trapFocus === 'function' ? trapFocus() : trapFocus)
  const wantsLock = () => (typeof lockScroll === 'function' ? lockScroll() : lockScroll)
  const wantsInert = () => (typeof inertBackground === 'function' ? inertBackground() : inertBackground)
  const ownerId = Symbol('modal-a11y')
  const ownerRecord: ActiveOwner = {
    id: ownerId,
    getEl: () => (modalRef.value as HTMLElement | null) ?? null,
    wasConnected: false,
  }
  let triggerEl: HTMLElement | null = null
  let listenerAttached = false
  let hasAppliedFocusForOpen = false

  function acquireScrollLock() {
    if (!import.meta.client || !wantsLock()) return
    pruneDetachedOwners(activeScrollLockOwners, ownerId)
    syncOwnerConnected(ownerRecord)
    if (activeScrollLockOwners.size === 0) {
      bodyOverflowBeforeLock = document.body.style.overflow
    }
    activeScrollLockOwners.set(ownerId, ownerRecord)
    document.body.style.overflow = 'hidden'
  }

  function releaseScrollLock() {
    if (!import.meta.client || !activeScrollLockOwners.has(ownerId)) return
    activeScrollLockOwners.delete(ownerId)
    pruneDetachedOwners(activeScrollLockOwners)
    if (activeScrollLockOwners.size === 0) {
      document.body.style.overflow = bodyOverflowBeforeLock
    }
  }

  function applyBackgroundInert() {
    if (!import.meta.client || !wantsInert() || !isOpen.value) return
    const nuxtRoot = document.getElementById('__nuxt') as (HTMLElement & { inert?: boolean }) | null
    const modalEl = modalRef.value as HTMLElement | null
    if (!nuxtRoot || !modalEl || nuxtRoot.contains(modalEl)) return
    pruneDetachedOwners(activeInertOwners, ownerId)
    syncOwnerConnected(ownerRecord)
    if (activeInertOwners.size === 0) {
      nuxtWasInertBeforeLock = Boolean(nuxtRoot.inert || nuxtRoot.hasAttribute('inert'))
    }
    activeInertOwners.set(ownerId, ownerRecord)
    nuxtRoot.inert = true
    nuxtRoot.setAttribute('inert', '')
  }

  function releaseBackgroundInert() {
    if (!import.meta.client || !activeInertOwners.has(ownerId)) return
    activeInertOwners.delete(ownerId)
    pruneDetachedOwners(activeInertOwners)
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

  function isTopmostModal(): boolean {
    pruneDetachedStack(ownerId)
    const top = activeModalStack[activeModalStack.length - 1]
    return !top || top.id === ownerId
  }

  function onKeydown(e: KeyboardEvent) {
    if (!isTopmostModal()) return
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

  function applyOpenDomEffects() {
    if (!import.meta.client || !isOpen.value) return
    const modalEl = modalRef.value as HTMLElement | null
    if (!modalEl) return
    syncOwnerConnected(ownerRecord)
    applyBackgroundInert()
    if (!modalEl.hasAttribute('tabindex')) {
      modalEl.setAttribute('tabindex', '-1')
    }
    if (hasAppliedFocusForOpen) return
    hasAppliedFocusForOpen = true
    const preferred = initialFocus?.value
    if (preferred && modalEl.contains(preferred) && typeof preferred.focus === 'function') {
      preferred.focus()
      return
    }
    const list = focusableEls()
    ;(list[0] ?? modalEl)?.focus?.()
  }

  function activate() {
    if (!import.meta.client) return
    triggerEl = document.activeElement as HTMLElement
    hasAppliedFocusForOpen = false
    pushStack(ownerRecord)
    acquireScrollLock()
    if (!listenerAttached) {
      document.addEventListener('keydown', onKeydown)
      listenerAttached = true
    }
    nextTick(() => applyOpenDomEffects())
  }

  function deactivate(restore = true) {
    if (!import.meta.client) return
    hasAppliedFocusForOpen = false
    removeFromStack(ownerId)
    // Gỡ inert TRƯỚC khi trả tiêu điểm vì trình duyệt từ chối focus() bên trong cây inert.
    releaseBackgroundInert()
    releaseScrollLock()
    if (listenerAttached) {
      document.removeEventListener('keydown', onKeydown)
      listenerAttached = false
    }
    if (restore && triggerEl) {
      const target = triggerEl
      triggerEl = null
      nextTick(() => target?.focus?.())
    } else {
      triggerEl = null
    }
  }

  // immediate: a modal mounted already-open (v-if pattern) sets isOpen=true before
  // the watch is registered, so without immediate the open transition is missed
  // (no scroll-lock, no focus move). Firing immediately covers both mount patterns;
  // for an always-mounted-closed modal the initial call is a harmless no-op.
  watch(isOpen, (open) => {
    if (open) activate()
    else deactivate()
  }, { immediate: true })

  // Khi modal mount qua <Suspense>/<Teleport>/<Transition>, ref DOM có thể được
  // gắn sau lượt nextTick đầu tiên; theo dõi modalRef ở flush:'post' bảo đảm
  // inert và tiêu điểm ban đầu vẫn được áp dụng ngay khi phần tử xuất hiện.
  watch(modalRef, (el) => {
    if (el && isOpen.value) {
      applyOpenDomEffects()
    }
  }, { flush: 'post' })

  onUnmounted(() => deactivate(false))
}
