<template>
  <div class="notif-bell" v-if="isLoggedIn">
    <button type="button" ref="triggerRef" class="notif-trigger" @click="toggle" :aria-label="unreadCount > 0 ? `${unreadCount} thông báo chưa đọc` : 'Thông báo'" :aria-expanded="open">
      <IconLine name="bell" aria-hidden="true" />
      <span v-if="unreadCount > 0" class="notif-badge">{{ unreadCount > 9 ? '9+' : unreadCount }}</span>
    </button>

    <Transition name="notif-drop">
      <div v-if="open" class="notif-dropdown notif-dropdown-editorial" role="region" aria-label="Thông báo" @keydown="onDropdownKeydown">
        <div class="notif-header">
          <div class="notif-header-text">
            <span class="notif-eyebrow">Tài khoản của bạn</span>
            <strong class="notif-title">Thông báo</strong>
          </div>
          <button type="button" v-if="unreadCount > 0" class="notif-mark-read" @click="doMarkRead">Đọc tất cả</button>
        </div>
        <span class="notif-rule" aria-hidden="true"></span>
        <div class="notif-list">
          <button type="button"
            v-for="n in notifications"
            :key="n.id"
            :class="['notif-item', { unread: !n.is_read }]"
            @click="goToNotif(n)"
          >
            <IconLine :name="notifIcon(n)" class="notif-item-icon" />
            <div class="notif-item-content">
              <div class="notif-item-title">{{ n.title }}</div>
              <div v-if="n.body" class="notif-item-body">{{ n.body }}</div>
              <time class="notif-item-time" :datetime="n.created_at">{{ timeAgo(n.created_at) }}</time>
            </div>
            <span v-if="!n.is_read" class="notif-unread-dot"></span>
          </button>
          <div v-if="loading && !notifications.length" class="notif-loading" role="status" aria-label="Đang tải thông báo">
            <div class="spinner spinner-sm"></div>
            <span class="notif-loading-text">Đang tải thông báo…</span>
          </div>
          <div v-else-if="fetchError && !notifications.length" class="notif-error" role="alert">
            <span class="notif-error-icon" aria-hidden="true"><IconLine name="alert-triangle" /></span>
            <p>Không thể tải thông báo</p>
            <button type="button" class="notif-retry" :disabled="retrying" @click="retryFetch"><IconLine name="repeat" aria-hidden="true" /> {{ retrying ? 'Đang thử…' : 'Thử lại' }}</button>
          </div>
          <div v-else-if="!notifications.length" class="notif-empty">
            <IconLine name="bell" class="notif-empty-icon" />
            <p>Chưa có thông báo</p>
          </div>
        </div>
        <NuxtLink to="/thong-bao" class="notif-see-all" aria-label="Xem tất cả thông báo" @click="open = false">Xem tất cả</NuxtLink>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import type { Notification } from '~/types'
const { isLoggedIn } = useAuth()
const { notifications, unreadCount, loading, fetchError, fetchNotifications, markAllRead, markRead, startPolling, stopPolling } = useNotifications()

const open = ref(false)
const retrying = ref(false)
const triggerRef = ref<HTMLButtonElement>()
const { onMenuKeydown: onDropdownKeydown } = useDropdown(open, '.notif-bell', { itemSelector: '.notif-item', triggerRef })

function toggle() {
  open.value = !open.value
}

async function retryFetch() {
  retrying.value = true
  await fetchNotifications()
  setTimeout(() => { retrying.value = false }, 3000)
}

function doMarkRead() {
  markAllRead()
}

function notifIcon(n: Notification): string {
  if (n.type === 'like' || n.type === 'reaction') return 'heart'
  if (n.type === 'comment' || n.type === 'comment_reply' || n.type === 'question_answer') return 'message'
  if (n.type === 'follow') return 'user'
  if (n.type === 'mention') return 'megaphone'
  if (n.type === 'repost') return 'repeat'
  if (n.type === 'achievement') return 'award'
  if (n.type === 'security_alert') return 'shield-check'
  if (n.type === 'moderation') return 'flag'
  if (n.type === 'claim_approved' || n.type === 'claim_rejected') return 'clipboard-check'
  if (n.type === 'event_reminder') return 'calendar'
  if (n.type === 'digest') return 'file-text'
  return 'bell'
}

function goToNotif(n: Notification) {
  open.value = false
  if (!n.is_read) markRead(n.id)
  const target = notificationTargetPath(n)
  if (target) navigateTo(target)
}

const { timeAgo } = useTimeAgo()

onMounted(() => startPolling())
onUnmounted(() => stopPolling())
</script>

<style scoped>
/* ── Editorial masthead (visual reskin only — polling/keydown/item logic untouched) ── */
.notif-dropdown-editorial .notif-header { border-bottom: none; padding-bottom: var(--space-2); }
.notif-header-text { min-width: 0; }
.notif-eyebrow {
  display: block; margin-bottom: 2px;
  font-family: var(--font-sans); font-size: var(--text-2xs); font-weight: 700;
  letter-spacing: .12em; text-transform: uppercase; color: var(--muted);
}
.notif-title {
  font-family: var(--font-editorial); font-weight: 600; letter-spacing: -.01em;
  font-size: var(--text-base);
}
.notif-rule {
  display: block; height: 2px; border-radius: 2px;
  margin: 0 var(--space-4) var(--space-2);
  background: linear-gradient(90deg, var(--color-material-river) 0%, var(--color-material-amber) 52%, var(--color-material-clay) 100%);
}
.dark .notif-rule { background: linear-gradient(90deg, var(--river-legacy-dark) 0%, var(--amber-500) 52%, var(--clay-400) 100%); }
.notif-see-all { display: block; text-align: center; padding: var(--space-3); border-top: .5px solid var(--line); font-size: var(--text-sm); font-weight: var(--weight-semibold); color: var(--color-action); text-decoration: none; }
.notif-see-all:hover { background: var(--bg-alt); }
.notif-error { text-align: center; padding: var(--space-5); color: var(--muted); font-size: .88rem; display: flex; flex-direction: column; align-items: center; gap: var(--space-2); }
.notif-error-icon { font-size: 1.5rem; }
.notif-error p { margin: 0; }
.notif-retry {
  min-height: 44px; padding: var(--space-2) var(--space-4);
  border: .5px solid var(--line); border-radius: var(--radius-pill, 999px);
  background: var(--card); color: var(--ink); cursor: pointer;
  font-size: var(--text-sm); font-weight: var(--weight-semibold);
  transition: background .25s var(--ease-out), transform .25s var(--ease-out-expo), border-color .25s var(--ease-out);
}
.notif-retry:hover { background: var(--bg-alt); border-color: var(--ink); }
.notif-retry:active { transform: scale(.96); transition-duration: .08s; }
.notif-retry:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.notif-loading-text { font-size: var(--text-xs); color: var(--muted); margin-top: var(--space-1); }
/* dark overrides for .notif-retry in dark-overrides.css */
@media (max-width: 600px) {
  .notif-dropdown { max-height: 60vh; max-height: 60dvh; overscroll-behavior: contain; }
  .notif-list { max-height: calc(60vh - 80px); max-height: calc(60dvh - 80px); overflow-y: auto; overscroll-behavior: contain; }
}
@media (prefers-reduced-motion: reduce) {
  .notif-retry { transition: none; }
  .notif-retry:active { transform: none; }
}
@media (forced-colors: active) {
  .notif-retry { border: 1px solid ButtonText; background: Canvas; }
  .notif-see-all { border-top: 1px solid CanvasText; }
}
</style>
