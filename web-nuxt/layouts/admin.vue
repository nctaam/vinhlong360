<template>
  <div class="admin-shell dense-workbench" data-admin-density="dense-workbench" data-color-system="tri-region-v1">
    <a href="#admin-main" class="skip-link">Chuyển đến nội dung chính</a>
    <Teleport to="body" :disabled="!mobileSidebarOpen">
      <div
        class="admin-sidebar-portal"
        :class="mobileSidebarOpen ? 'admin-shell dense-workbench' : undefined"
        :data-color-system="mobileSidebarOpen ? 'tri-region-v1' : undefined"
        :style="mobileSidebarOpen ? 'position:fixed;inset:0;z-index:var(--z-overlay-raised);min-height:0;background:transparent;' : 'display:contents;'"
      >
        <button
          v-if="mobileSidebarOpen"
          type="button"
          class="admin-drawer-backdrop"
          aria-label="Đóng menu quản trị"
          @click="closeMobileSidebar"
        ></button>
        <aside
          id="admin-mobile-drawer"
          ref="mobileSidebar"
          class="admin-sidebar"
          :class="{ collapsed: sidebarCollapsed, 'mobile-open': mobileSidebarOpen }"
          :role="mobileSidebarOpen ? 'dialog' : undefined"
          :aria-modal="mobileSidebarOpen ? 'true' : undefined"
          aria-label="Menu quản trị"
        >
          <div class="admin-sidebar-head">
            <NuxtLink class="admin-brand" to="/admin">
              <span class="logo">Vĩnh Long <span class="dot">360</span></span>
              <small v-if="!sidebarCollapsed || mobileSidebarOpen">Bảng điều khiển</small>
            </NuxtLink>
        <button type="button" class="sidebar-toggle" :aria-label="sidebarCollapsed ? 'Mở rộng menu' : 'Thu gọn menu'" @click="sidebarCollapsed = !sidebarCollapsed">
          <IconLine :name="sidebarCollapsed ? 'panel-left-open' : 'panel-left-close'" />
        </button>
        <button type="button" class="admin-mobile-close" aria-label="Đóng menu quản trị" @click="closeMobileSidebar">
          <IconLine name="x" />
        </button>
      </div>

      <nav class="admin-nav" aria-label="Menu quản trị">
        <div v-for="group in visibleAdminNavGroups" :key="group.id" class="admin-nav-group">
          <span v-if="!sidebarCollapsed || mobileSidebarOpen" class="admin-nav-group-label">{{ group.label }}</span>
          <template v-for="item in group.items" :key="item.id">
            <NuxtLink
              :to="item.to"
              :class="{ active: isNavActive(item) }"
              :title="sidebarCollapsed && !mobileSidebarOpen ? item.label : undefined"
              @click="closeMobileSidebar"
            >
              <IconLine class="nav-icon" :name="item.icon" />
              <span v-if="!sidebarCollapsed || mobileSidebarOpen" class="nav-text">{{ item.label }}</span>
              <span v-if="item.badge && badges[item.badge]" class="nav-badge">{{ badges[item.badge] }}</span>
            </NuxtLink>
            <NuxtLink
              v-for="child in item.children || []"
              :key="child.id"
              class="nav-sub"
              :to="child.to"
              :class="{ active: isNavActive(child) }"
              :title="sidebarCollapsed && !mobileSidebarOpen ? child.label : undefined"
              @click="closeMobileSidebar"
            >
              <IconLine class="nav-icon" :name="child.icon" />
              <span v-if="!sidebarCollapsed || mobileSidebarOpen" class="nav-text">{{ child.label }}</span>
            </NuxtLink>
          </template>
        </div>
      </nav>

      <div v-if="!sidebarCollapsed || mobileSidebarOpen" class="admin-sidebar-footer">
        <div v-if="user" class="admin-user-info">
          <div class="admin-user-avatar">{{ user.display_name?.[0] || 'A' }}</div>
          <div class="admin-user-meta">
            <span class="admin-user-name">{{ user.display_name || 'Quản trị viên' }}</span>
            <span class="admin-user-role">{{ formatAdminRole(user.role) }}</span>
          </div>
        </div>
        <NuxtLink to="/" class="back-link"><IconLine name="arrow-left" /> Về trang chủ</NuxtLink>
        <button type="button" class="dark-toggle" :aria-label="isDark ? 'Chế độ sáng' : 'Chế độ tối'" :title="isDark ? 'Chế độ sáng' : 'Chế độ tối'" @click="toggleDark">
          <IconLine :name="isDark ? 'sun' : 'moon'" />
          <span>{{ isDark ? 'Giao diện sáng' : 'Giao diện tối' }}</span>
        </button>
      </div>
        </aside>
      </div>
    </Teleport>
    <main id="admin-main" class="admin-main" tabindex="-1">
      <div class="admin-topbar">
        <button
          type="button"
          class="admin-mobile-menu"
          :aria-expanded="mobileSidebarOpen"
          aria-controls="admin-mobile-drawer"
          aria-label="Mở menu quản trị"
          @click="openMobileSidebar"
        >
          <IconLine name="menu" />
        </button>
        <nav class="admin-crumbs" aria-label="Đường dẫn">
          <NuxtLink to="/admin" class="admin-crumb-root">Quản trị</NuxtLink>
          <template v-if="currentPageLabel">
            <span class="admin-crumb-sep" aria-hidden="true">&rsaquo;</span>
            <span class="admin-crumb-current" aria-current="page">{{ currentPageLabel }}</span>
          </template>
        </nav>
        <div class="admin-workstream">
          <span>Luồng việc</span>
          <strong>{{ currentWorkstreamLabel }}</strong>
        </div>
        <button type="button" class="admin-command-trigger" aria-label="Mở bảng lệnh" @click="openCommandPalette">
          <IconLine name="search" />
          <span>Tìm nhanh</span>
          <kbd>Ctrl K</kbd>
        </button>
      </div>
      <NuxtErrorBoundary>
        <slot />
        <template #error="{ error, clearError }">
          <div class="admin-error-panel">
            <h1>Trang gặp lỗi</h1>
            <pre class="admin-error-detail">{{ error }}</pre>
            <div class="admin-error-actions">
              <button type="button" class="btn btn-primary" @click="clearError">Thử lại</button>
              <NuxtLink to="/admin" class="btn" @click="clearError">Về Bảng điều khiển</NuxtLink>
            </div>
          </div>
        </template>
      </NuxtErrorBoundary>
    </main>
    <ClientOnly><LazyCommandPalette ref="commandPalette" /></ClientOnly>
    <ClientOnly><LazyToastContainer /></ClientOnly>
    <ClientOnly><LazyConfirmDialog /></ClientOnly>
  </div>
</template>

<script setup lang="ts">
import {
  ADMIN_NAV_GROUPS,
  filterAdminNavGroups,
  isAdminNavItemActive,
  resolveAdminPageLabel,
  type AdminBadgeKey,
  type AdminNavItem,
} from '~/utils/adminNavigation'
import { resolveAdminScopes } from '~/utils/adminAccess'

const route = useRoute()
const { user, fetchMe, authFetch } = useAuth()
const { prefs, setPref } = useAdminPrefs()
const mobileSidebarOpen = ref(false)
const mobileSidebar = ref<HTMLElement | null>(null)
const commandPalette = ref<{ open: boolean } | null>(null)

function openMobileSidebar() {
  mobileSidebarOpen.value = true
}

function closeMobileSidebar() {
  mobileSidebarOpen.value = false
}

function openCommandPalette() {
  if (commandPalette.value) commandPalette.value.open = true
}

useModalA11y(mobileSidebarOpen, mobileSidebar, { onClose: closeMobileSidebar, inertBackground: true })

const sidebarCollapsed = computed({
  get: () => prefs.value.sidebarCollapsed,
  set: (v: boolean) => setPref('sidebarCollapsed', v),
})
const badges = ref<Record<string, number>>({ moderation: 0, images: 0, unclassified: 0, provisional: 0, reports: 0 })
const visibleBadgeKeys = computed(() => new Set<AdminBadgeKey>(
  visibleAdminNavGroups.value.flatMap(group => group.items.flatMap(item => item.badge ? [item.badge] : [])),
))

async function loadBadges() {
  if (!visibleBadgeKeys.value.size) return
  try {
    const data = await authFetch<Record<string, number>>('/admin-api/badge-counts')
    for (const key of visibleBadgeKeys.value) badges.value[key] = data[key] || 0
  } catch { /* ignore */ }
}

const ADMIN_ROLE_LABELS: Record<string, string> = {
  superadmin: 'Quản trị cấp cao',
  admin: 'Quản trị viên',
  editor: 'Biên tập viên',
  moderator: 'Kiểm duyệt viên',
  operator: 'Điều phối viên',
}

function formatAdminRole(role?: string | null): string {
  const key = String(role || '').trim().toLowerCase()
  return ADMIN_ROLE_LABELS[key] || 'Quản trị viên'
}

const currentKind = computed(() => {
  const value = route.query.kind
  return Array.isArray(value) ? value[0] || '' : String(value || '')
})
const currentPageLabel = computed(() => resolveAdminPageLabel(route.path, currentKind.value))
const adminScopes = computed(() => resolveAdminScopes(user.value))
const visibleAdminNavGroups = computed(() => filterAdminNavGroups(ADMIN_NAV_GROUPS, adminScopes.value))

function isNavActive(item: AdminNavItem) {
  return isAdminNavItemActive(item, route.path, currentKind.value)
}

const currentWorkstreamLabel = computed(() => {
  const activeGroup = visibleAdminNavGroups.value.find(group => group.items.some(item =>
    isNavActive(item) || item.children?.some(child => isNavActive(child)),
  ))
  return activeGroup?.label || 'Tổng quan'
})

const isDark = ref(false)
function applyAdminColorScheme(dark: boolean) {
  document.documentElement.classList.toggle('dark', dark)
  document.documentElement.classList.toggle('light', !dark)
  document.documentElement.setAttribute('data-theme', dark ? 'nocturne' : 'parchment')
  const meta = document.querySelector('meta[name="color-scheme"]')
  if (meta) meta.setAttribute('content', dark ? 'dark' : 'light')
}
function toggleDark() {
  isDark.value = !isDark.value
  applyAdminColorScheme(isDark.value)
  try { localStorage.setItem('theme', isDark.value ? 'dark' : 'light') } catch {}
}
function onAdminThemeStorage(e: StorageEvent) {
  if (e.key !== 'theme') return
  const dark = e.newValue === 'dark'
  isDark.value = dark
  applyAdminColorScheme(dark)
}

let badgeInterval: ReturnType<typeof setInterval> | undefined
function refreshBadgesWhenVisible() { if (!document.hidden) loadBadges() }
onMounted(async () => {
  if (!user.value) await fetchMe()
  isDark.value = document.documentElement.classList.contains('dark')
  applyAdminColorScheme(isDark.value)
  window.addEventListener('storage', onAdminThemeStorage)
  loadBadges()
  badgeInterval = setInterval(refreshBadgesWhenVisible, 60_000)
  document.addEventListener('visibilitychange', refreshBadgesWhenVisible)
})
watch(() => route.fullPath, () => {
  closeMobileSidebar()
})
onUnmounted(() => {
  if (badgeInterval) clearInterval(badgeInterval)
  window.removeEventListener('storage', onAdminThemeStorage)
  document.removeEventListener('visibilitychange', refreshBadgesWhenVisible)
})

useSeoMeta({
  robots: 'noindex, nofollow',
})

useHead({
  link: [{ key: 'admin-bundle-css', rel: 'stylesheet', href: '/css/admin-bundle.css' }],
})
</script>
