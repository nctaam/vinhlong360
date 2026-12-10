<template>
  <Teleport to="body">
    <Transition name="jb-slide">
      <aside v-if="count > 0 && isVisibleOnPage" class="journey-bar" aria-label="Địa điểm đã lưu">
        <NuxtLink to="/da-luu" class="jb-summary" aria-label="Xem danh sách địa điểm đã lưu">
          <svg class="jb-heart" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" fill="var(--save-red)" stroke="var(--save-red)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          <span aria-live="polite" aria-atomic="true"><strong :class="{ 'jb-count-pop': countPop }">{{ count }}</strong> đã lưu</span>
        </NuxtLink>
        <div class="jb-actions">
          <NuxtLink to="/da-luu" class="btn btn-sm btn-ghost jb-link" aria-label="Xem tất cả địa điểm đã lưu">Xem tất cả</NuxtLink>
          <NuxtLink to="/tao-lich-trinh" no-prefetch class="btn btn-sm btn-primary jb-link">Tạo lịch trình</NuxtLink>
        </div>
      </aside>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
const route = useRoute()
const { count } = useFavorites()
const countPop = ref(false)
const prevCount = ref(count.value)
let popTimer: ReturnType<typeof setTimeout> | null = null

const isVisibleOnPage = computed(() => {
  const p = route.path
  return p !== '/da-luu' && p !== '/tao-lich-trinh' && !p.startsWith('/dia-diem/') && !p.startsWith('/admin')
})

function updateBodyState(total: number) {
  if (typeof document !== 'undefined' && document.body) {
    if (total > 0 && isVisibleOnPage.value) {
      document.body.classList.add('has-journey-bar')
    } else {
      document.body.classList.remove('has-journey-bar')
    }
  }
}

onMounted(() => {
  updateBodyState(count.value)
})

watch([count, isVisibleOnPage], ([n]) => {
  updateBodyState(n)
  if (n > prevCount.value) {
    if (popTimer) clearTimeout(popTimer)
    countPop.value = true
    popTimer = setTimeout(() => { countPop.value = false }, 400)
  }
  prevCount.value = n
})

onUnmounted(() => {
  if (popTimer) clearTimeout(popTimer)
  updateBodyState(0)
})
</script>

<style scoped>
.journey-bar {
  position: fixed; bottom: 0; left: 0; right: 0; z-index: var(--z-modal-high);
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-3);
  padding: var(--space-3) var(--space-5) calc(var(--space-3) + env(safe-area-inset-bottom, 0px));
  background: var(--card); border-top: .5px solid var(--line);
  box-shadow: 0 -4px 20px rgba(var(--black-rgb),.08);
}
.jb-summary {
  display: flex; align-items: center; gap: var(--space-2);
  font-size: var(--text-sm); font-weight: var(--weight-medium);
  color: var(--ink); text-decoration: none;
}
.jb-summary:hover { color: var(--color-action-hover); }
.jb-heart { width: 20px; height: 20px; flex-shrink: 0; }
.jb-actions { display: flex; gap: var(--space-2); }

/* Thanh này Teleport thẳng vào body và nằm fixed bottom:0 với z-index 900, tức
   CAO HƠN thanh điều hướng dưới (--z-mobile-nav: 101) và không trừ chiều cao của
   nó — nên trên điện thoại nó phủ KÍN toàn bộ PublicBottomNav, xoá luôn đường
   điều hướng chính của trang.
   Hợp đồng đúng đã có sẵn trong repo ở ContactWidget.vue:253-262: nằm TRÊN thanh
   nav về vị trí, DƯỚI nó về z-index. Dùng lại y hệt, cùng ngưỡng 820px với chỗ
   thanh nav bật (shell.css). */
@media (max-width: 820px) {
  .journey-bar {
    bottom: var(--shell-public-bottom-nav-reserved-height);
    z-index: var(--z-sticky);
  }
  :global(body.has-journey-bar) {
    --scroll-top-bottom: calc(var(--shell-public-bottom-nav-reserved-height) + 128px + env(safe-area-inset-bottom, 0px));
  }
  :global(body.has-journey-bar .scroll-top) {
    bottom: calc(var(--shell-public-bottom-nav-reserved-height) + 128px + env(safe-area-inset-bottom, 0px));
  }
}
@media (max-width: 480px) {
  :global(body.has-journey-bar) {
    --scroll-top-bottom: calc(var(--shell-public-bottom-nav-reserved-height) + 148px + env(safe-area-inset-bottom, 0px));
  }
  :global(body.has-journey-bar .scroll-top) {
    bottom: calc(var(--shell-public-bottom-nav-reserved-height) + 148px + env(safe-area-inset-bottom, 0px));
  }
}

.jb-count-pop { animation: jbPop .35s var(--ease-out-expo); }
@keyframes jbPop { 0% { transform: scale(1); } 40% { transform: scale(1.15); } 100% { transform: scale(1); } }

.jb-slide-enter-active { transition: transform .35s var(--ease-out-expo), opacity .25s var(--ease-out); }
.jb-slide-leave-active { transition: transform .2s var(--ease-out), opacity .15s var(--ease-out); }
.jb-slide-enter-from { transform: translateY(100%); opacity: 0; }
.jb-slide-leave-to { transform: translateY(100%); opacity: 0; }

.dark .journey-bar { background: var(--card); box-shadow: 0 -4px 20px rgba(var(--black-rgb),.25); }

@media (max-width: 480px) {
  .journey-bar { flex-wrap: wrap; padding: var(--space-2) var(--space-3); gap: var(--space-2); }
  .jb-actions { width: 100%; }
  .jb-actions .jb-link { flex: 1; justify-content: center; min-height: 44px; }
}

@media (prefers-reduced-motion: reduce) {
  .jb-count-pop { animation: none; }
  .jb-slide-enter-active, .jb-slide-leave-active { transition: none; }
}
@media (forced-colors: active) {
  .journey-bar { border-top: 2px solid CanvasText; background: Canvas; }
}
</style>
