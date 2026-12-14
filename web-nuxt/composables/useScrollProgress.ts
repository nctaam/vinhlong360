export interface UseScrollProgressOptions {
  cssDriven?: boolean
}

export function useScrollProgress(options: UseScrollProgressOptions = {}) {
  const progress = ref(0)
  // Keep SSR and initial client hydration identical (false), then promote to
  // CSS scroll-driven animation after mount when supported.
  const isCssDriven = ref(false)

  let rafId = 0
  let listening = false

  function update() {
    const docHeight = document.documentElement.scrollHeight - window.innerHeight
    progress.value = docHeight > 0 ? Math.min(1, window.scrollY / docHeight) : 0
    rafId = 0
  }

  function onScroll() {
    if (!rafId) rafId = requestAnimationFrame(update)
  }

  onMounted(() => {
    const supportsCssScroll = Boolean(
      options.cssDriven
      && typeof CSS !== 'undefined'
      && typeof CSS.supports === 'function'
      && CSS.supports('animation-timeline', 'scroll()'),
    )
    if (supportsCssScroll) {
      isCssDriven.value = true
      return
    }
    listening = true
    window.addEventListener('scroll', onScroll, { passive: true })
    update()
  })

  onUnmounted(() => {
    if (listening) window.removeEventListener('scroll', onScroll)
    if (rafId) cancelAnimationFrame(rafId)
  })

  return { progress, isCssDriven }
}
