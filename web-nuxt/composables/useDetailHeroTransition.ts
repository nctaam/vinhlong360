import { ref, watch, nextTick, onMounted, onUnmounted, type ComputedRef } from 'vue'
import type { Router, RouteLocationNormalizedLoaded } from 'vue-router'
import { normalizeRouteParam } from '~/utils/routePaths'

export type HeroImageRef = HTMLImageElement | { $el?: unknown } | null

type HeroNavigationAttempt = {
  readonly fromFullPath: string
  readonly toFullPath: string
}

export interface UseDetailHeroTransitionOptions {
  router: Router
  route: RouteLocationNormalizedLoaded
  heroImageIdentity: ComputedRef<string>
}

export function useDetailHeroTransition(options: UseDetailHeroTransitionOptions) {
  const { router, route, heroImageIdentity } = options
  const heroLoaded = ref(true)
  const heroImage = ref<HeroImageRef>(null)

  let pendingHeroNavigation: HeroNavigationAttempt | null = null

  function changesHeroRouteIdentity(to: RouteLocationNormalizedLoaded, from: RouteLocationNormalizedLoaded): boolean {
    return to.name !== from.name || normalizeRouteParam(to.params.id) !== normalizeRouteParam(from.params.id)
  }

  const removeHeroNavigationGuard = router.beforeEach((to, from) => {
    if (!changesHeroRouteIdentity(to as any, from as any)) return
    pendingHeroNavigation = { fromFullPath: from.fullPath, toFullPath: to.fullPath }
    heroLoaded.value = false
  })

  const removeHeroNavigationCompletionHook = router.afterEach((to, from, failure) => {
    const pending = pendingHeroNavigation
    if (!pending) return
    const completesPendingNavigation = (
      pending.fromFullPath === from.fullPath && pending.toFullPath === to.fullPath
    ) || to.redirectedFrom?.fullPath === pending.toFullPath
    if (!completesPendingNavigation) return
    pendingHeroNavigation = null
    if (failure || !changesHeroRouteIdentity(to as any, from as any)) void revealHeroImageAfterUpdate()
  })

  onUnmounted(() => {
    removeHeroNavigationGuard()
    removeHeroNavigationCompletionHook()
  })

  function resolveHeroImageElement(event?: Event): HTMLImageElement | null {
    const eventTarget = event?.currentTarget
    if (eventTarget instanceof HTMLImageElement) return eventTarget
    const refTarget = heroImage.value
    if (refTarget instanceof HTMLImageElement) return refTarget
    const el = (refTarget as { $el?: unknown } | null)?.$el
    return el instanceof HTMLImageElement ? el : null
  }

  function revealHeroImage(event?: Event) {
    const image = resolveHeroImageElement(event)
    if (!image?.complete) return
    if (image.naturalWidth <= 0) {
      heroLoaded.value = false
      return
    }
    heroLoaded.value = true
  }

  onMounted(() => {
    revealHeroImage()
  })

  async function revealHeroImageAfterUpdate() {
    await nextTick()
    revealHeroImage()
  }

  // Reset stale route state before Vue reuses the hero, then inspect the committed replacement ref.
  watch(heroImageIdentity, () => {
    heroLoaded.value = false
  }, { flush: 'sync' })

  watch(heroImageIdentity, () => {
    void revealHeroImageAfterUpdate()
  }, { flush: 'post' })

  return {
    heroLoaded,
    heroImage,
    revealHeroImage,
    revealHeroImageAfterUpdate,
  }
}
