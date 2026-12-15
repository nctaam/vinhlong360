<template>
  <div class="admin-shell dense-workbench" data-admin-density="dense-workbench" data-color-system="tri-region-v1">
    <a href="#admin-main" class="skip-link">Chuyển đến nội dung chính</a>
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
          <span class="logo">vinhlong<span class="dot">360</span></span>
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

useModalA11y(mobileSidebarOpen, mobileSidebar, { onClose: closeMobileSidebar })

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
</script>

<style>
.admin-shell { display: flex; min-height: 100vh; min-height: 100dvh; }
.dense-workbench :is(button, [role="button"], input, select, textarea) {
  /* Dense visuals use tighter padding/rows; focusable controls retain a 44px
     keyboard target even when their content is visually compact. */
  min-block-size: var(--admin-control-hit-area);
}
.dense-workbench :is(input, select) {
  line-height: var(--admin-control-visual-height);
  padding-block: calc((var(--admin-control-hit-area) - var(--admin-control-visual-height)) / 2);
}
.dense-workbench input[type="checkbox"]:not(.sr-only) {
  min-inline-size: 24px;
  accent-color: var(--color-action);
}

/* ── Sidebar ── */
.admin-sidebar {
  width: 240px; background: var(--ink); color: var(--text-on-dark, var(--white));
  display: flex; flex-direction: column; flex-shrink: 0;
  border-right: .5px solid rgba(var(--white-rgb),.06);
  position: sticky; top: 0; height: 100vh; height: 100dvh;
  overflow: hidden;
}
.admin-sidebar.collapsed { width: 64px; }

.admin-sidebar-head {
  display: flex; align-items: center; justify-content: space-between;
  padding: var(--space-4) var(--space-4) var(--space-3);
  border-bottom: .5px solid rgba(var(--white-rgb),.08);
}
.admin-brand {
  text-decoration: none; color: var(--text-on-dark, var(--white));
  transition: opacity .3s;
}
.admin-brand:hover { opacity: .8; }
.admin-brand:active { opacity: .6; }
.admin-brand:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 4px; border-radius: calc(var(--radius-control) / 2); }
.admin-brand .logo { font-size: 1.15rem; font-weight: 800; letter-spacing: -.02em; }
.admin-brand .dot { color: var(--color-admin-brand); }
.admin-brand small {
  display: block; font-size: var(--text-2xs); opacity: .45; margin-top: 1px;
  letter-spacing: 2.5px; text-transform: uppercase;
}
.collapsed .admin-brand .logo { font-size: .9rem; }
.collapsed .admin-brand { text-align: center; }

.sidebar-toggle {
  background: none; border: none; color: rgba(var(--white-rgb),.5);
  cursor: pointer; padding: var(--space-1); font-size: 1rem;
  min-width: 44px; min-height: 44px;
  display: flex; align-items: center; justify-content: center;
  border-radius: var(--radius-control);
  transition: color .25s, background .25s, transform .35s var(--ease-soft);
}
.sidebar-toggle:hover { color: rgba(var(--white-rgb),.9); background: rgba(var(--white-rgb),.08); }
.sidebar-toggle:active { transform: scale(.88); transition-duration: .08s; }
.sidebar-toggle:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* ── Nav groups ── */
.admin-nav {
  flex: 1; overflow-y: auto; padding: var(--space-3) var(--space-2);
  display: flex; flex-direction: column; gap: var(--space-1);
  scrollbar-width: thin; scrollbar-color: rgba(var(--white-rgb),.08) transparent;
}
.admin-nav::-webkit-scrollbar { width: 4px; }
.admin-nav::-webkit-scrollbar-track { background: transparent; }
.admin-nav::-webkit-scrollbar-thumb { background: rgba(var(--white-rgb),.08); border-radius: calc(var(--radius-control) / 4); }
.admin-nav-group { margin-bottom: var(--space-2); }
.admin-nav-group-label {
  display: block; font-size: var(--text-2xs); font-weight: 600;
  text-transform: uppercase; letter-spacing: 1.5px;
  color: rgba(var(--white-rgb),.3); padding: var(--space-2) var(--space-3) var(--space-1);
  transition: opacity .25s;
}
.admin-nav a {
  display: flex; align-items: center; gap: var(--space-3);
  padding: var(--space-2) var(--space-3); border-radius: var(--radius-control);
  color: rgba(var(--white-rgb),.6); text-decoration: none;
  font-size: .85rem; font-weight: 500;
  min-height: 44px; position: relative;
  transition: background .25s, color .25s, transform .35s var(--ease-soft);
}
.admin-nav a:hover { background: rgba(var(--white-rgb),.08); color: rgba(var(--white-rgb),.95); }
.admin-nav a:active { transform: scale(.97); transition-duration: .08s; }
.admin-nav a:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; }
.admin-nav a.active {
  background: rgba(var(--white-rgb),.14); color: var(--text-on-dark); font-weight: 600;
  border: 1px solid color-mix(in srgb, var(--color-brand) 30%, transparent);
  transition: border-color .2s, background .2s, color .25s;
}
.admin-nav a.nav-sub { padding-left: calc(var(--space-4) + 14px); font-size: .86em; opacity: .92; }
.collapsed .admin-nav a.nav-sub { padding-left: var(--space-2); }
.nav-icon { font-size: 1.05rem; flex-shrink: 0; width: 24px; text-align: center; transition: transform .35s var(--ease-soft); }
.admin-nav a:hover .nav-icon { transform: scale(1.1); }
.nav-text { white-space: nowrap; overflow: hidden; transition: opacity .2s; }
.nav-badge {
  margin-left: auto; min-width: 20px; height: 20px; padding: 0 6px;
  border-radius: var(--radius-control); background: var(--error); color: var(--on-error);
  font-size: var(--text-2xs); font-weight: 700; display: flex; align-items: center; justify-content: center;
  line-height: 1; flex-shrink: 0;
}
.collapsed .nav-badge {
  position: absolute; top: 4px; right: 4px; min-width: 16px; height: 16px;
  padding: 0 4px; font-size: var(--text-2xs);
}
.collapsed .nav-icon { font-size: 1.2rem; }
.collapsed .admin-nav a { justify-content: center; padding: var(--space-2); }
.collapsed .admin-nav a[title]:is(:hover, :focus-visible)::after {
  content: attr(title); position: absolute; left: calc(100% + 8px); top: 50%;
  transform: translateY(-50%); background: rgba(var(--black-rgb),.85); color: var(--text-on-dark);
  padding: var(--space-1) 10px; border-radius: var(--radius-control); font-size: .75rem; font-weight: 600;
  white-space: nowrap; z-index: var(--z-overlay); pointer-events: none;
  animation: tooltipIn .15s var(--ease-out);
}
@keyframes tooltipIn { from { opacity: 0; transform: translateY(-50%) translateX(-4px); } to { opacity: 1; transform: translateY(-50%) translateX(0); } }

/* ── Sidebar footer ── */
.admin-sidebar-footer {
  padding: var(--space-3) var(--space-4);
  border-top: .5px solid rgba(var(--white-rgb),.08);
  display: flex; flex-direction: column; gap: var(--space-3);
}
.admin-user-info { display: flex; align-items: center; gap: var(--space-3); }
.admin-user-avatar {
  width: 32px; height: 32px; min-width: 32px; border-radius: 50%;
  background: var(--color-brand); color: var(--color-on-action);
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: .8rem; flex-shrink: 0;
  transition: transform .35s var(--ease-soft);
}
.admin-user-info:hover .admin-user-avatar { transform: scale(1.08); }
.admin-user-meta { display: flex; flex-direction: column; overflow: hidden; }
.admin-user-name { font-size: .82rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.admin-user-role { font-size: var(--text-2xs); color: rgba(var(--white-rgb),.4); text-transform: uppercase; letter-spacing: 1px; }
.back-link {
  color: rgba(var(--white-rgb),.45); text-decoration: none; font-size: .78rem;
  transition: color .25s, transform .35s var(--ease-soft);
  display: inline-flex; align-items: center; gap: var(--space-2);
  min-height: 36px; padding: var(--space-1) 0;
}
.back-link:hover { color: rgba(var(--white-rgb),.85); transform: translateX(-2px); }
.back-link:active { transform: translateX(0) scale(.95); transition-duration: .08s; }
.back-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: calc(var(--radius-control) / 2); }
.dark-toggle {
  background: none; border: none; cursor: pointer; font-size: 1.1rem;
  padding: var(--space-1) var(--space-2); border-radius: var(--radius-control);
  transition: background .2s;
}
.dark-toggle:hover { background: rgba(var(--white-rgb),.1); }

/* ── Topbar breadcrumb ── */
.admin-topbar {
  position: sticky; top: 0; z-index: var(--z-sticky);
  margin: calc(var(--space-6) * -1) calc(var(--space-8) * -1) var(--space-5);
  padding: var(--space-3) var(--space-8);
  background: color-mix(in oklab, var(--bg-alt) 85%, transparent);
  -webkit-backdrop-filter: saturate(1.4) blur(8px);
  backdrop-filter: saturate(1.4) blur(8px);
  border-bottom: .5px solid var(--line);
}
.admin-crumbs { display: flex; align-items: center; gap: var(--space-2); flex-wrap: wrap; font-size: .82rem; }
.admin-crumb-root { color: var(--muted); text-decoration: none; font-weight: 600; transition: color .2s; }
.admin-crumb-root:hover { color: var(--color-action); }
.admin-crumb-root:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: calc(var(--radius-control) / 2); }
.admin-crumb-sep { color: var(--muted); opacity: .5; }
.admin-crumb-current { color: var(--ink); font-weight: 600; }

/* ── Main area ── */
.admin-main {
  flex: 1; padding: var(--space-6) var(--space-8);
  background: var(--bg-alt); overflow-y: auto; min-width: 0;
}
.admin-main h1 { margin: 0 0 var(--space-5); font-size: 1.5rem; font-weight: 700; }

/* ── Stat cards ── */
.stat-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: var(--space-4); margin-bottom: var(--space-8); }
.stat-card {
  display: flex; align-items: center; gap: var(--space-4);
  background: var(--bg); border-radius: var(--radius-surface); padding: var(--space-5);
  box-shadow: 0 1px 3px rgba(var(--black-rgb),.04); border: .5px solid var(--line);
  transition: transform .35s var(--ease-soft), box-shadow .35s var(--ease-standard), border-color .25s;
  position: relative; overflow: hidden;
}
.stat-icon {
  width: 40px; height: 40px; border-radius: var(--radius-control);
  display: flex; align-items: center; justify-content: center;
  font-size: 1.15rem; flex-shrink: 0;
  transition: transform .25s var(--ease-soft);
}
.stat-card:hover { transform: translateY(-3px); box-shadow: 0 6px 20px rgba(var(--black-rgb),.08); border-color: color-mix(in srgb, var(--color-action) 40%, var(--line)); }
.stat-card:active { transform: translateY(-1px) scale(.98); transition-duration: .08s; }
.stat-card .stat-value { font-size: var(--text-2xl); font-weight: 800; color: var(--color-brand); transition: color .3s; font-variant-numeric: tabular-nums; }
.stat-card .stat-label { font-size: .75rem; color: var(--muted); margin-top: var(--space-1); text-transform: uppercase; letter-spacing: .5px; }

/* ── Settings (shared across cai-dat pages) ── */
.cs-back { display: inline-flex; align-items: center; gap: 4px; font-size: .82rem; color: var(--muted); text-decoration: none; transition: color .15s; }
.cs-back:hover { color: var(--color-action); }
.cs-back .cs-back-icon { transition: transform .25s var(--ease-out-expo); }
.cs-back:hover .cs-back-icon { transform: translateX(-2px); }
.cs-subtitle { font-size: .82rem; color: var(--muted); margin-top: var(--space-1); }
.cs-form-wrap { max-width: 640px; }
.cs-skeleton { max-width: 640px; display: flex; flex-direction: column; gap: var(--space-5); }
.cs-skel-row { display: flex; flex-direction: column; gap: var(--space-2); }
.cs-skel-label { width: 120px; height: 14px; border-radius: var(--radius-control); background: var(--line); animation: cs-pulse 1.5s var(--ease-in-out) infinite; }
.cs-skel-input { width: 100%; height: 44px; border-radius: var(--radius-control); background: var(--line); opacity: .5; animation: cs-pulse 1.5s var(--ease-in-out) .15s infinite; }
@keyframes cs-pulse { 0%, 100% { opacity: .4; } 50% { opacity: .7; } }
.cs-fade-enter-active { transition: opacity .3s var(--ease-soft), transform .3s var(--ease-soft); }
.cs-fade-enter-from { opacity: 0; transform: translateY(6px); }
.cs-hint { font-size: .82rem; color: var(--muted); margin-bottom: var(--space-4); max-width: 640px; }
.cs-link { color: var(--color-action); text-decoration: underline; text-underline-offset: 2px; display: inline-flex; align-items: center; min-block-size: 24px; }
@media (pointer: coarse) { .cs-link { min-block-size: 44px; } }
.cs-help { font-size: .84rem; color: var(--muted); margin-bottom: var(--space-5); max-width: 640px; line-height: var(--leading-relaxed); }
.cs-help pre { background: var(--bg-alt); padding: var(--space-3); border-radius: var(--radius-control); overflow-x: auto; font-size: .8rem; margin: var(--space-2) 0; }

/* ── Tables ── */
/* overflow: auto + max-height, KHÔNG phải overflow-x một mình.
   Theo spec CSS Overflow, `overflow-x: auto` với `overflow-y: visible` làm
   overflow-y TỰ TÍNH thành auto — nên khung bọc này đã là scrollport của phần tử
   sticky bên trong. Nhưng nó không bị giới hạn chiều cao nên KHÔNG BAO GIỜ cuộn
   dọc, và `th { position: sticky; top: 0 }` (:438) dính vào một scrollport đứng
   yên: hàng tiêu đề trôi khỏi màn hình y hệt như không khai sticky. Đúng với CẢ
   12 bảng admin, tức mọi bảng chủ dự án dùng hàng ngày.
   Cho khung bọc một trần chiều cao thì nó thành scrollport dọc THẬT và sticky ăn
   ngay; cuộn ngang giữ nguyên vì `overflow: auto` phủ cả hai trục.
   --admin-table-max-h để chỉnh được: chrome phía trên bảng (topbar dính + h1 +
   bộ lọc riêng từng trang) không cố định, và trang admin cần đăng nhập nên chưa
   đo được chiều cao thật của từng trang. 16rem là ước lượng có căn cứ (topbar
   ~48px + h1 + một hàng bộ lọc); lệch thì chỉnh đúng một biến này. */
.admin-table-wrap {
  overflow: auto;
  max-height: var(--admin-table-max-h, calc(100dvh - 16rem));
  -webkit-overflow-scrolling: touch;
  border-radius: var(--radius-surface);
  border: .5px solid var(--line);
}
.admin-table-wrap:focus-visible {
  outline: 2px solid var(--color-action);
  outline-offset: 2px;
}
.admin-table { width: 100%; border-collapse: collapse; background: var(--bg); min-width: 600px; }
.dense-workbench .admin-table th {
  text-align: left; padding: var(--space-3) var(--space-4);
  background: var(--bg-alt); font-size: .75rem; font-weight: 600;
  color: var(--muted); border-bottom: .5px solid var(--line);
  text-transform: uppercase; letter-spacing: .5px;
  position: sticky; top: 0; z-index: 2;
  box-shadow: 0 2px 4px rgba(var(--black-rgb),.03);
}
.dense-workbench .admin-table td { min-height: var(--admin-table-row-height); padding: var(--space-2) var(--space-3); border-bottom: .5px solid var(--line); font-size: .88rem; }
.admin-table tbody tr { transition: background .25s var(--ease-standard); }
.admin-table tbody tr:hover td { background: rgba(var(--black-rgb),.02); }
.admin-table tbody tr.row-selected td { background: rgba(var(--color-action-rgb), .06); }
.admin-table tbody tr:last-child td { border-bottom: none; }

/* ── Toolbar ── */
.admin-toolbar { display: flex; gap: var(--space-3); align-items: center; margin-bottom: var(--space-4); flex-wrap: wrap; }
.admin-toolbar .input { flex: 1; min-width: 200px; }

/* ── Actions ── */
.admin-actions { display: flex; gap: var(--space-2); }
.dense-workbench .admin-actions button {
  padding: 6px var(--space-3); font-size: .8rem; border-radius: var(--radius-control);
  border: .5px solid var(--line); background: var(--bg); cursor: pointer;
  transition: background .25s, color .25s, border-color .25s, transform .35s var(--ease-soft), box-shadow .25s;
  font-weight: 500; min-width: var(--admin-control-hit-area); min-height: var(--admin-control-hit-area);
  line-height: var(--admin-control-visual-height);
  padding-block: calc((var(--admin-control-hit-area) - var(--admin-control-visual-height)) / 2);
}
.admin-actions button:hover { background: var(--bg-alt); }
.admin-actions button:active { transform: scale(.95); transition-duration: .08s; }
.admin-actions button:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.dense-workbench .admin-actions .btn-danger {
  background: var(--card);
  color: color-mix(in srgb, var(--error) 76%, var(--ink));
  border-color: var(--error);
}
.dense-workbench .admin-actions .btn-danger:hover { background: var(--error); color: var(--on-error); box-shadow: 0 2px 8px rgba(var(--danger-rgb),.2); }
.admin-actions .btn-success { color: var(--color-action); border-color: var(--color-action); }
.admin-actions .btn-success:hover { background: var(--color-action); color: var(--color-on-action, var(--white)); box-shadow: 0 2px 8px rgba(var(--color-action-rgb),.2); }

/* ── Pagination ── */
.admin-pagination { display: flex; gap: var(--space-2); justify-content: center; margin-top: var(--space-4); }
.dense-workbench .admin-pagination button {
  padding: var(--space-2) var(--space-4); border: .5px solid var(--line);
  border-radius: var(--radius-control); background: var(--bg); cursor: pointer;
  font-size: .85rem; font-weight: 500; min-height: var(--admin-control-hit-area);
  line-height: var(--admin-control-visual-height);
  padding-block: calc((var(--admin-control-hit-area) - var(--admin-control-visual-height)) / 2);
  transition: background .25s, color .25s, border-color .25s, transform .35s var(--ease-soft), box-shadow .25s;
}
.admin-pagination button:hover:not(:disabled) { border-color: var(--color-action); color: var(--color-action); transform: translateY(-1px); }
.admin-pagination button:active:not(:disabled) { transform: scale(.95); transition-duration: .08s; }
.admin-pagination button:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.admin-pagination button:disabled { opacity: var(--opacity-disabled); cursor: default; }
.admin-pagination button.active { background: var(--color-action); color: var(--color-on-action, var(--white)); border-color: var(--color-action); box-shadow: 0 2px 8px rgba(var(--color-action-rgb),.2); }

/* ── Shared utilities ── */
.admin-loading { display: flex; align-items: center; justify-content: center; padding: var(--space-10); }
.admin-loading .spinner {
  width: 28px; height: 28px;
  border: 2.5px solid var(--line); border-top-color: var(--color-action);
  border-radius: 50%; animation: admin-spin .6s linear infinite;
}
@keyframes admin-spin { to { transform: rotate(360deg); } }

.dense-workbench .admin-refresh {
  background: none; border: .5px solid var(--line); border-radius: var(--radius-control);
  padding: var(--space-1) var(--space-3); cursor: pointer; font-size: .82rem;
  color: var(--muted); font-weight: 500; min-height: var(--admin-control-hit-area);
  line-height: var(--admin-control-visual-height);
  padding-block: calc((var(--admin-control-hit-area) - var(--admin-control-visual-height)) / 2);
  transition: border-color .25s, color .25s, background .25s, transform .35s var(--ease-soft);
}
.admin-refresh:hover { border-color: var(--color-action); color: var(--color-action); background: rgba(var(--color-action-rgb),.04); }
.admin-refresh:active { transform: scale(.95); transition-duration: .08s; }
.admin-refresh:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.admin-refresh:disabled { opacity: var(--opacity-disabled); cursor: default; }
.refresh-spin { display: inline-block; animation: admin-spin .6s linear infinite; }

.admin-head-row { display: flex; align-items: center; justify-content: space-between; gap: var(--space-3); margin-bottom: var(--space-5); padding: var(--space-4) var(--space-5); background: var(--card); border: 1px solid var(--line); border-radius: var(--radius-surface); }
.admin-head-row h1 { margin: 0; font-size: var(--text-xl); }
.admin-head-row p { margin: var(--space-1) 0 0; color: var(--muted); font-size: var(--text-sm); }
.dark .admin-head-row { background: var(--card); border-color: var(--line); }
.admin-muted { color: var(--muted); }
.admin-td-muted { font-size: .82rem; color: var(--muted); }
.admin-td-id { font-size: .75rem; color: var(--muted); max-width: 120px; overflow: hidden; text-overflow: ellipsis; font-family: var(--font-mono); }
.admin-td-truncate { max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.admin-empty-row { text-align: center; padding: var(--space-8); color: var(--muted); font-size: .9rem; }
.admin-empty-state { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: var(--space-12); gap: var(--space-4); color: var(--muted); text-align: center; }
.admin-empty-state-icon { font-size: 3rem; opacity: .4; line-height: 1; }
.admin-empty-state-text { font-size: .9rem; }
.admin-empty-state-hint { font-size: .8rem; color: var(--muted); }
.admin-section-title { font-size: 1.1rem; font-weight: 600; margin-bottom: var(--space-3); }
.admin-section-block { margin-bottom: var(--space-6); }
.admin-btn-group { display: flex; gap: var(--space-3); flex-wrap: wrap; }
.admin-form-col { display: flex; flex-direction: column; gap: var(--space-3); margin-top: var(--space-4); }
.admin-modal-actions { display: flex; gap: var(--space-3); justify-content: flex-end; margin-top: var(--space-4); }
.admin-modal-md { max-width: 600px; }
.dense-workbench .admin-select-inline {
  padding-block: calc((var(--admin-control-hit-area) - var(--admin-control-visual-height)) / 2);
  padding-inline: var(--space-2);
  min-height: var(--admin-control-hit-area);
  line-height: var(--admin-control-visual-height);
  font-size: .82rem;
}
.admin-select-filter { flex: 0 0 160px; }
.admin-page-info { padding: var(--space-2) var(--space-3); font-size: .85rem; color: var(--muted); }
.admin-textarea { resize: vertical; }
.admin-code { font-family: var(--font-mono); font-size: var(--text-xs); }
.admin-th-check,
.admin-td-check { width: 44px; text-align: center; }
.dense-workbench .admin-table th.admin-th-check,
.dense-workbench .admin-table td.admin-td-check { width: 44px; padding: 0; text-align: center; }
.admin-check-label {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 44px;
  min-height: 44px;
  cursor: pointer;
  vertical-align: middle;
}
.admin-check-label input[type="checkbox"] {
  width: 18px;
  height: 18px;
  min-width: 18px;
  min-height: 18px;
  margin: 0;
  cursor: pointer;
  accent-color: var(--color-action);
}
.admin-check-label input[type="checkbox"]:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.admin-label { font-weight: 600; font-size: .88rem; }
.admin-inline-add { display: flex; gap: var(--space-2); margin-top: var(--space-2); }
.admin-type-stat .stat-value { font-size: 1.3rem; }
.admin-triage-box {
  margin-top: var(--space-3); padding: var(--space-4); border: .5px solid var(--line);
  border-radius: var(--radius-control); white-space: pre-wrap; font-size: .88rem;
  background: var(--bg); line-height: 1.6;
}
.admin-trigger-result { margin-top: var(--space-3); font-size: .88rem; color: var(--muted); }
.admin-cost-note { font-size: .82rem; margin-top: var(--space-2); color: var(--muted); }
.admin-sub-value { font-size: 1rem; }
.admin-link-plain { text-decoration: none; color: inherit; }
.admin-simple-table { width: 100%; border-collapse: collapse; }
.admin-simple-table th, .admin-simple-table td { text-align: left; padding: var(--space-2) var(--space-3); border-bottom: .5px solid var(--line); vertical-align: top; }

/* ── Status badges ── */
.status-active { color: var(--color-action); }
.status-banned { color: var(--error); }
.status-pending { color: var(--warning); }
.status-resolved { color: var(--color-action); }
.status-dismissed { color: var(--muted); }
.status-warn .stat-value { color: var(--warning); }
.status-ok .stat-value { color: var(--color-action); }
.status-error .stat-value { color: var(--error); }

/* ── Dark mode ── */
.dark .admin-sidebar { background: var(--bg); border-right-color: rgba(var(--white-rgb),.08); }
.dark .admin-nav-group-label { color: var(--muted); }
.dark .admin-nav a { color: rgba(var(--white-rgb),.65); }
.dark .admin-nav a:hover { color: var(--ink); background: rgba(var(--white-rgb),.12); }
.dark .admin-nav a.active { background: rgba(var(--white-rgb),.14); color: var(--ink); border: 1px solid color-mix(in srgb, var(--color-brand) 40%, transparent); }
.dark .admin-table th { background: rgba(var(--white-rgb),.03); box-shadow: 0 2px 4px rgba(var(--black-rgb),.03); }
.dark .admin-empty-state-hint { color: var(--muted); }
.dark .admin-topbar { background: color-mix(in oklab, var(--bg) 85%, transparent); border-bottom-color: rgba(var(--white-rgb),.08); }
.dark .admin-main { background: var(--bg); }
.dark .stat-card { background: var(--card); border-color: rgba(var(--white-rgb),.06); }
.dark .stat-card:hover { box-shadow: 0 4px 16px rgba(var(--black-rgb),.3); }
.dark .admin-table { background: var(--card); }
.dark .admin-table tbody tr:hover td { background: rgba(var(--white-rgb),.03); }
.dark .admin-table tbody tr.row-selected td { background: rgba(var(--color-action-rgb), .1); }
.dark .admin-table-wrap { border-color: rgba(var(--white-rgb),.06); }
.dark .admin-actions button { background: var(--card); border-color: rgba(var(--white-rgb),.08); color: var(--ink); }
.dark .admin-actions button:hover { background: rgba(var(--white-rgb),.06); }
.dark .dense-workbench .admin-actions .btn-danger { background: var(--card); color: var(--error); border-color: var(--error); }
.dark .dense-workbench .admin-actions .btn-danger:hover { background: var(--error); color: var(--on-error); }
.dark .admin-refresh { border-color: rgba(var(--white-rgb),.08); }
.dark .admin-refresh:hover { border-color: var(--color-action); color: var(--color-action); }
.dark .admin-pagination button { background: var(--card); border-color: rgba(var(--white-rgb),.08); color: var(--ink); }
.dark .admin-triage-box { background: var(--card); border-color: rgba(var(--white-rgb),.06); }
.dark .admin-simple-table th, .dark .admin-simple-table td { border-bottom-color: rgba(var(--white-rgb),.06); }
.dark .admin-simple-table tr:hover td { background: rgba(var(--white-rgb),.03); }
.dark .cs-help pre { background: var(--card); }

/* ── Reduced motion ── */
@media (prefers-reduced-motion: reduce) {
  .admin-sidebar { transition: none; }
  .admin-nav a:hover { transform: none; }
  .admin-nav a:active { transform: none; }
  .stat-card:hover { transform: none; }
  .stat-card:active { transform: none; }
  .admin-actions button:active { transform: none; }
  .admin-pagination button:hover:not(:disabled) { transform: none; }
  .admin-pagination button:active:not(:disabled) { transform: none; }
  .admin-refresh:active { transform: none; }
  .admin-loading .spinner, .refresh-spin { animation: none; }
  .sidebar-toggle:active { transform: none; }
  .back-link:hover { transform: none; }
  .admin-nav a:hover .nav-icon { transform: none; }
  .admin-user-info:hover .admin-user-avatar { transform: none; }
  .collapsed .admin-nav a[title]:is(:hover, :focus-visible)::after { animation: none; }
  .cs-skel-label, .cs-skel-input { animation: none; }
  .cs-fade-enter-active { transition: none; }
}

/* ── Mobile ── */
@media (max-width: 768px) {
  .admin-shell { flex-direction: column; }
  .admin-sidebar {
    width: 100% !important; height: auto; flex-direction: row; padding: 0;
    align-items: center; flex-wrap: wrap; position: sticky; top: 0; z-index: var(--z-sticky);
  }
  .admin-sidebar-head { border-bottom: none; padding: var(--space-3) var(--space-4); }
  .admin-brand small { display: none; }
  .admin-nav {
    flex-direction: row; flex-wrap: nowrap; gap: var(--space-1);
    overflow-x: auto; padding: 0 var(--space-3) var(--space-2);
    -webkit-overflow-scrolling: touch;
    scroll-snap-type: x proximity;
    /* --mask-opaque: khớp cả giá trị lẫn NGHĨA — đây đúng là màu che của mask. */
    mask-image: linear-gradient(to right, var(--mask-opaque) 90%, transparent);
    -webkit-mask-image: linear-gradient(to right, var(--mask-opaque) 90%, transparent);
  }
  .admin-nav:hover, .admin-nav:focus-within { mask-image: none; -webkit-mask-image: none; }
  .admin-nav-group { display: contents; }
  .admin-nav-group-label { display: none; }
  .admin-nav a { padding: var(--space-2) var(--space-3); font-size: .78rem; white-space: nowrap; scroll-snap-align: start; min-height: 44px; }
  .nav-text { display: inline !important; }
  .admin-nav a.active { box-shadow: none; background: rgba(var(--white-rgb),.15); }
  .admin-sidebar-footer { display: none; }
  .nav-sub { display: none; }
  .admin-main { padding: var(--space-4); }
  .admin-topbar { margin: calc(var(--space-4) * -1) calc(var(--space-4) * -1) var(--space-4); padding: var(--space-3) var(--space-4); }
  .stat-grid { grid-template-columns: repeat(2, 1fr); }
  .admin-table { font-size: .82rem; }
  .admin-table th, .admin-table td { padding: var(--space-2) var(--space-3); }
  .admin-toolbar .input { min-width: 140px; }
  .sidebar-toggle { display: none; }
  .collapsed .admin-nav a[title]:hover::after { display: none; }
}

/* ── Toast / feedback (shared across admin pages) ── */
.admin-toast {
  position: fixed; bottom: var(--space-4); right: var(--space-4);
  z-index: var(--z-toast); padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-control); background: var(--bg, var(--white));
  border: 1px solid var(--line); box-shadow: var(--shadow-lg);
  font-size: .88rem; color: var(--ink);
  animation: toastIn .25s var(--ease-out);
}
.admin-toast.success { border-color: var(--color-success); background: color-mix(in srgb, var(--color-success) 8%, var(--bg, var(--white))); }
.admin-toast.error { border-color: var(--error); background: color-mix(in srgb, var(--error) 8%, var(--bg, var(--white))); }
.admin-toast.warning { border-color: var(--warning); background: color-mix(in srgb, var(--warning) 8%, var(--bg, var(--white))); }
@keyframes toastIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
.dark .admin-toast { background: var(--card); border-color: rgba(var(--white-rgb),.08); }
@media (prefers-reduced-motion: reduce) {
  .admin-toast { animation: none; }
}
/* ── Help tooltip ── */
.admin-help {
  display: inline-flex; align-items: center; justify-content: center;
  width: 16px; height: 16px; border-radius: 50%;
  background: rgba(var(--gray-rgb),.12); color: var(--muted);
  font-size: var(--text-2xs); font-weight: 700; cursor: help;
  position: relative; vertical-align: middle; margin-left: var(--space-1);
}
.admin-help::after {
  content: attr(data-tip); position: absolute; bottom: calc(100% + 6px); left: 50%;
  transform: translateX(-50%); padding: 6px 10px; border-radius: var(--radius-control);
  background: var(--ink); color: var(--text-on-dark); font-size: .72rem; font-weight: 400;
  pointer-events: none; opacity: 0; transition: opacity .15s;
  z-index: var(--z-sticky); max-width: 260px; white-space: normal; overflow-wrap: break-word; line-height: 1.4;
}
.admin-help:hover::after, .admin-help:focus::after { opacity: 1; }
.admin-help:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
@media (pointer: coarse) {
  .admin-help {
    width: 44px; height: 44px; min-width: 44px; min-height: 44px;
    border: 13px solid transparent; background-clip: padding-box;
    box-sizing: border-box; margin: -13px 0 -13px -9px;
  }
}

.admin-error-panel {
  max-width: 600px; margin: 3rem auto; padding: 2rem;
  background: var(--surface); border: 1px solid var(--danger);
  border-radius: var(--radius-sheet); text-align: center;
}
.admin-error-panel h2 { color: var(--danger); margin: 0 0 1rem; }
.admin-error-detail {
  text-align: left; font-size: .8rem; max-height: 200px; overflow: auto;
  /* `--surface-alt` KHÔNG tồn tại: nó xuất hiện đúng một lần trong toàn frontend
     và là lần DÙNG, không phải lần khai. Custom property không khai + không dự
     phòng = invalid-at-computed-value-time, nên ô lỗi này mất hẳn nền. Token
     đúng là `--bg-alt` — chính file này đã dùng nó 4 chỗ khác, và nó có giá trị
     ở CẢ hai chế độ (sáng `--sand-200`, tối `--color-surface-raised`). */
  background: var(--bg-alt); padding: .75rem; border-radius: var(--radius);
  margin-bottom: 1.5rem; white-space: pre-wrap; overflow-wrap: break-word;
}
.admin-error-actions { display: flex; gap: .75rem; justify-content: center; }
</style>
