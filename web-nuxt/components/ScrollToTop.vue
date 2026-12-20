<template>
  <Transition name="fade">
    <button type="button" v-show="visible" class="scroll-top" aria-label="Lên đầu trang" @click="scrollUp">
      <IconLine name="chevron-up" class="scroll-top-icon" aria-hidden="true" />
    </button>
  </Transition>
</template>

<script setup lang="ts">
const visible = ref(false)

function onScroll() {
  visible.value = window.scrollY > 400
}

function scrollUp() {
  window.scrollTo({ top: 0, behavior: 'smooth' })
  setTimeout(() => {
    document.getElementById('main-content')?.focus({ preventScroll: true })
  }, 500)
}

onMounted(() => window.addEventListener('scroll', onScroll, { passive: true }))
onUnmounted(() => window.removeEventListener('scroll', onScroll))
</script>

<style scoped>
.scroll-top {
  position: fixed;
  bottom: var(--scroll-top-bottom, calc(var(--bottom-dock-offset, 0px) + 76px + env(safe-area-inset-bottom, 0px)));
  right: calc(var(--space-6) + 2px + env(safe-area-inset-right));
  z-index: var(--z-floating);
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: .5px solid var(--line);
  background: var(--glass-bg-heavy);
  backdrop-filter: var(--glass);
  -webkit-backdrop-filter: var(--glass);
  box-shadow: var(--shadow-sm);
  color: var(--color-brand);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform .35s var(--ease-out-expo), box-shadow .35s var(--ease-out-expo), color .3s var(--ease-out);
}
.scroll-top-icon { font-size: 1.25rem; flex-shrink: 0; }
/* Quiet at rest; on interaction only, the icon warms from clay toward amber —
   a one-pixel nod to the river→amber→clay motif, not a loud rebrand of a
   utility control that lives on every page. */
.scroll-top:hover { transform: translateY(-3px); box-shadow: var(--shadow-md); color: var(--color-material-amber); }
.scroll-top:active { transform: scale(.9); transition-duration: .08s; }
.scroll-top:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 3px; }
.fade-enter-active, .fade-leave-active { transition: opacity .3s var(--ease-out-expo), transform .3s var(--ease-out-expo); }
.fade-enter-from { opacity: 0; transform: translateY(8px) scale(.9); }
.fade-leave-to { opacity: 0; transform: translateY(4px) scale(.95); }

/* Reduced motion */
@media (prefers-reduced-motion: reduce) {
  .scroll-top:hover { transform: none; }
  .scroll-top:active { transform: none; }
  .fade-enter-active, .fade-leave-active { transition: opacity .15s; }
  .fade-enter-from, .fade-leave-to { transform: none; }
}
@media (forced-colors: active) {
  .scroll-top { border: 1px solid ButtonText; background: Canvas; }
}
@media (max-width: 820px) {
  .scroll-top {
    bottom: var(--scroll-top-bottom, calc(var(--bottom-dock-offset, var(--shell-public-bottom-nav-reserved-height)) + 72px));
    right: calc(var(--space-4) + 2px + env(safe-area-inset-right));
  }
}
</style>
