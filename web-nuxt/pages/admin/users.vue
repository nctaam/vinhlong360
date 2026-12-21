<template>
  <div class="admin-page-users">
    <div class="admin-head-row">
      <div>
        <h1>Quản lý người dùng</h1>
        <p class="usr-subtitle">{{ subtitle }}</p>
      </div>
      <div class="usr-head-actions">
        <button type="button" class="admin-refresh" :disabled="loading || !displayedUsers.length" @click="exportCSV()">
          <span aria-hidden="true"><IconLine name="download" /></span> Xuất CSV
        </button>
        <button type="button" class="admin-refresh" :disabled="loading" @click="fetchUsers()">
          <span :class="{ 'refresh-spin': loading }" aria-hidden="true"><IconLine name="rotate-cw" /></span> Làm mới
        </button>
      </div>
    </div>

    <div class="admin-toolbar">
      <input v-model="search" class="input" placeholder="Tìm người dùng (SĐT, tên)…" aria-label="Tìm người dùng" @input="debounceFetch" />
      <select v-model="roleFilter" class="usr-filter-select" aria-label="Lọc theo vai trò">
        <option value="all">Tất cả vai trò</option>
        <option value="user">Thành viên</option>
        <option value="moderator">Kiểm duyệt viên</option>
        <option value="admin">Quản trị viên</option>
      </select>
    </div>

    <div v-if="!loading && users.length" class="usr-rolecounts" role="group" aria-label="Số lượng người dùng theo vai trò">
      <button type="button" class="usr-rolecount" :class="{ active: roleFilter === 'user' }" :aria-pressed="roleFilter === 'user'" @click="roleFilter = roleFilter === 'user' ? 'all' : 'user'">
        Thành viên <span class="usr-rolecount-n">{{ roleCounts.user }}</span>
      </button>
      <button type="button" class="usr-rolecount" :class="{ active: roleFilter === 'moderator' }" :aria-pressed="roleFilter === 'moderator'" @click="roleFilter = roleFilter === 'moderator' ? 'all' : 'moderator'">
        Kiểm duyệt viên <span class="usr-rolecount-n">{{ roleCounts.moderator }}</span>
      </button>
      <button type="button" class="usr-rolecount" :class="{ active: roleFilter === 'admin' }" :aria-pressed="roleFilter === 'admin'" @click="roleFilter = roleFilter === 'admin' ? 'all' : 'admin'">
        Quản trị viên <span class="usr-rolecount-n">{{ roleCounts.admin }}</span>
      </button>
    </div>

    <div v-if="loading" class="admin-table-wrap" role="region" tabindex="0" aria-busy="true" aria-label="Đang tải danh sách người dùng">
      <table class="admin-table" aria-label="Danh sách người dùng">
        <thead>
          <tr>
            <th scope="col">Người dùng</th><th scope="col">SĐT</th><th scope="col">Vai trò</th><th scope="col">Trạng thái</th><th scope="col">Ngày tạo</th><th scope="col">Thao tác</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="n in 6" :key="'sk-' + n" class="usr-skeleton-row">
            <td v-for="c in 6" :key="'sk-' + n + '-' + c"><div class="usr-skeleton-line"></div></td>
          </tr>
        </tbody>
      </table>
    </div>
    <template v-else>
      <div class="admin-table-wrap" role="region" tabindex="0" aria-label="Bảng danh sách người dùng">
      <table class="admin-table" aria-label="Danh sách người dùng">
        <thead>
          <tr>
            <th scope="col" :aria-sort="ariaSort('display_name')">
              <button type="button" class="usr-sort-th" :class="sortIndicatorClass('display_name')" @click="toggleSort('display_name')">
                Người dùng <span class="usr-sort-arrow" aria-hidden="true">{{ sortArrow('display_name') }}</span>
              </button>
            </th>
            <th scope="col">SĐT</th>
            <th scope="col" :aria-sort="ariaSort('role')">
              <button type="button" class="usr-sort-th" :class="sortIndicatorClass('role')" @click="toggleSort('role')">
                Vai trò <span class="usr-sort-arrow" aria-hidden="true">{{ sortArrow('role') }}</span>
              </button>
            </th>
            <th scope="col" :aria-sort="ariaSort('is_banned')">
              <button type="button" class="usr-sort-th" :class="sortIndicatorClass('is_banned')" @click="toggleSort('is_banned')">
                Trạng thái <span class="usr-sort-arrow" aria-hidden="true">{{ sortArrow('is_banned') }}</span>
              </button>
            </th>
            <th scope="col" :aria-sort="ariaSort('created_at')">
              <button type="button" class="usr-sort-th" :class="sortIndicatorClass('created_at')" @click="toggleSort('created_at')">
                Ngày tạo <span class="usr-sort-arrow" aria-hidden="true">{{ sortArrow('created_at') }}</span>
              </button>
            </th>
            <th scope="col">Thao tác</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="u in displayedUsers" :key="u.id">
          <tr>
            <td>
              <div class="usr-cell">
                <div class="usr-avatar">{{ (u.display_name || '?')[0] }}</div>
                <strong>{{ u.display_name || '—' }}</strong>
              </div>
            </td>
            <td class="admin-td-muted">{{ u.phone }}</td>
            <td>
              <select :value="u.role" class="usr-role-select" :disabled="acting === u.id" :aria-label="`Chọn vai trò cho ${u.display_name || u.phone}`" @change="requestRoleChange(u.id, ($event.target as HTMLSelectElement).value)">
                <option value="user">Thành viên</option>
                <option value="moderator">Kiểm duyệt viên</option>
                <option value="admin">Quản trị viên</option>
              </select>
            </td>
            <td>
              <span class="usr-status" :class="u.is_banned ? 'usr-banned' : 'usr-active'">
                <span class="usr-status-dot"></span>
                {{ u.is_banned ? 'Bị cấm' : 'Hoạt động' }}
              </span>
            </td>
            <td class="admin-td-muted"><time :datetime="u.created_at">{{ formatDate(u.created_at) }}</time></td>
            <td class="admin-actions">
              <button type="button" class="btn-outline btn-sm" @click="openDetail(u)">Chi tiết</button>
              <button type="button" v-if="u.is_banned" class="btn-success" :disabled="acting === u.id" @click="requestUnban(u.id)">Mở cấm</button>
              <button type="button" v-else class="btn-danger" :disabled="acting === u.id" @click="requestBan(u.id)">Cấm</button>
            </td>
          </tr>
          <tr v-if="confirmingId === u.id" class="usr-confirm-row">
            <td colspan="6">
              <div class="usr-confirm" role="alertdialog" :aria-label="confirmAction === 'role' ? 'Xác nhận đổi vai trò' : confirmAction === 'ban' ? 'Xác nhận cấm người dùng' : 'Xác nhận mở cấm người dùng'">
                <span class="usr-confirm-icon" aria-hidden="true">
                  <IconLine v-if="confirmAction === 'ban'" name="alert-triangle" />
                  <IconLine v-else-if="confirmAction === 'role'" name="shield" />
                  <IconLine v-else name="check" />
                </span>
                <span class="usr-confirm-text">
                  <template v-if="confirmAction === 'role'">Đổi vai trò <strong>{{ u.display_name || u.phone }}</strong> thành <strong>{{ roleLabel(confirmRoleValue) }}</strong>?</template>
                  <template v-else>{{ confirmAction === 'ban' ? 'Cấm' : 'Mở cấm' }} <strong>{{ u.display_name || u.phone }}</strong>?</template>
                </span>
                <div class="usr-confirm-actions">
                  <button type="button" :class="confirmAction === 'ban' ? 'btn-danger' : 'btn-success'" :disabled="acting === u.id" @click="confirmProceed(u.id)">Xác nhận</button>
                  <button type="button" class="usr-confirm-cancel" :disabled="acting === u.id" @click="cancelConfirm()">Huỷ</button>
                </div>
              </div>
            </td>
          </tr>
          </template>
          <tr v-if="!displayedUsers.length">
            <td colspan="6" class="admin-empty-row">
              <div class="admin-empty-state">
                <div class="admin-empty-state-icon" aria-hidden="true"><IconLine name="users" /></div>
                <div class="admin-empty-state-text">{{ users.length ? 'Không có người dùng khớp bộ lọc trên trang này.' : 'Chưa có người dùng nào.' }}</div>
                <div class="admin-empty-state-hint">{{ users.length ? 'Thử đổi bộ lọc vai trò hoặc xóa từ khóa tìm kiếm.' : 'Dùng ô tìm kiếm theo SĐT hoặc tên để bắt đầu.' }}</div>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      </div>

      <nav class="admin-pagination" role="navigation" aria-label="Phân trang">
        <button type="button" :disabled="page <= 1" @click="page--; fetchUsers()"><IconLine name="arrow-left" aria-hidden="true" /> Trước</button>
        <span class="admin-page-info">Trang {{ page }}</span>
        <button type="button" :disabled="!hasNextPage" @click="page++; fetchUsers()">Sau <IconLine name="arrow-right" aria-hidden="true" /></button>
      </nav>
    </template>

    <!-- User detail drawer -->
    <Teleport to="body">
      <div v-if="detailUser" ref="drawerRef" class="ud-overlay admin-page-users" @click.self="detailUser = null">
        <div class="ud-drawer" role="dialog" aria-modal="true" :aria-label="`Chi tiết ${detailUser.display_name || detailUser.phone}`">
          <div class="ud-head">
            <div class="ud-head-user">
              <div class="usr-avatar ud-avatar">{{ (detailUser.display_name || '?')[0] }}</div>
              <div>
                <h2 class="ud-name">{{ detailUser.display_name || '—' }}</h2>
                <span class="ud-phone">{{ detailUser.phone }}</span>
              </div>
            </div>
            <button type="button" class="ud-close" aria-label="Đóng" @click="detailUser = null"><IconLine name="x" aria-hidden="true" /></button>
          </div>
          <div class="ud-body">
            <div class="ud-meta">
              <div class="ud-meta-item">
                <span class="ud-meta-label">Vai trò</span>
                <span :class="['usr-status', detailUser.role === 'admin' ? 'usr-admin-role' : '']">{{ roleLabel(detailUser.role) }}</span>
              </div>
              <div class="ud-meta-item">
                <span class="ud-meta-label">Trạng thái</span>
                <span :class="['usr-status', detailUser.is_banned ? 'usr-banned' : 'usr-active']">
                  <span class="usr-status-dot"></span>
                  {{ detailUser.is_banned ? 'Bị cấm' : 'Hoạt động' }}
                </span>
              </div>
              <div class="ud-meta-item">
                <span class="ud-meta-label">Tham gia</span>
                <span>{{ formatDate(detailUser.created_at) }}</span>
              </div>
              <div v-if="detailProfile?.bio" class="ud-meta-item ud-bio">
                <span class="ud-meta-label">Giới thiệu</span>
                <p>{{ detailProfile.bio }}</p>
              </div>
              <div v-if="detailProfile" class="ud-stats-row">
                <div class="ud-stat"><strong>{{ detailProfile.post_count || 0 }}</strong><span>bài viết</span></div>
                <div class="ud-stat"><strong>{{ detailProfile.review_count || 0 }}</strong><span>đánh giá</span></div>
                <div class="ud-stat"><strong>{{ detailProfile.reputation?.points || 0 }}</strong><span>điểm</span></div>
              </div>
            </div>

            <div class="ud-section">
              <h3>Bài viết gần đây</h3>
              <div v-if="detailPostsLoading" class="ud-loading" role="status" aria-label="Đang tải bài viết"><div class="spinner spinner-sm"></div></div>
              <div v-else-if="!detailPosts.length" class="ud-empty">Chưa có bài viết.</div>
              <div v-else class="ud-post-list">
                <NuxtLink v-for="p in detailPosts" :key="p.id" :to="`/bai-viet/${p.id}`" class="ud-post" target="_blank" rel="noopener" title="Mở trong thẻ mới">
                  <span class="ud-post-type" v-if="p.post_type">{{ p.post_type }}</span>
                  <span class="ud-post-content">{{ (p.content || '').slice(0, 120) }}</span>
                  <time class="ud-post-time" :datetime="p.created_at">{{ formatDate(p.created_at) }}</time>
                </NuxtLink>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import type { Post, User } from '~/types'
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Người dùng - Quản trị' })

const { authHeaders, user: currentUser } = useAuth()
const { show: showToast } = useToast()

interface AdminUser extends User {
  role?: 'user' | 'moderator' | 'admin' | string
  is_banned?: boolean
  created_at?: string
}

interface AdminUsersResponse {
  users?: AdminUser[]
  total?: number
  role_counts?: Record<string, number>
}

interface AdminUserProfile extends User {
  reputation?: {
    points?: number
  }
  stats?: {
    posts?: number
    reviews?: number
  }
}

const search = ref('')
const page = ref(1)
const limit = 30
const users = ref<AdminUser[]>([])
const totalUsers = ref(0)
const loading = ref(true)
const acting = ref<string | null>(null)

// ── Inline confirm-before-destructive (replaces native confirm()) ──
const confirmingId = ref<string | null>(null)
const confirmAction = ref<'ban' | 'unban' | 'role' | null>(null)
const confirmRoleValue = ref<string | null>(null)
function isSelf(id: string) { return currentUser.value?.id === id }
function requestBan(id: string) {
  if (isSelf(id)) { showToast('Không thể cấm chính mình', 'error'); return }
  confirmingId.value = id; confirmAction.value = 'ban'
}
function requestUnban(id: string) { confirmingId.value = id; confirmAction.value = 'unban' }
function requestRoleChange(id: string, role: string) {
  if (isSelf(id)) { showToast('Không thể đổi vai trò của chính mình', 'error'); return }
  const current = users.value.find(u => u.id === id)
  if (current?.role === role) return
  confirmingId.value = id; confirmAction.value = 'role'; confirmRoleValue.value = role
}
function cancelConfirm() { confirmingId.value = null; confirmAction.value = null; confirmRoleValue.value = null }
function confirmProceed(id: string) {
  const action = confirmAction.value
  const roleVal = confirmRoleValue.value
  confirmingId.value = null
  confirmAction.value = null
  confirmRoleValue.value = null
  if (action === 'ban') ban(id)
  else if (action === 'unban') unban(id)
  else if (action === 'role' && roleVal) changeRole(id, roleVal)
}

// ── Client-side filter + sort (operates on the current page's loaded users) ──
const roleFilter = ref<'all' | 'user' | 'moderator' | 'admin'>('all')
type SortKey = 'display_name' | 'role' | 'is_banned' | 'created_at'
const sortKey = ref<SortKey>('created_at')
const sortDir = ref<'asc' | 'desc'>('desc')

const ROLE_ORDER: Record<string, number> = { user: 0, moderator: 1, admin: 2 }
const ROLE_LABELS: Record<string, string> = { user: 'Thành viên', moderator: 'Kiểm duyệt viên', admin: 'Quản trị viên' }
function roleLabel(role?: string | null) {
  return ROLE_LABELS[role || 'user'] || role || 'Thành viên'
}

const displayedUsers = computed(() => {
  let list = users.value.slice()
  const dir = sortDir.value === 'asc' ? 1 : -1
  const key = sortKey.value
  list.sort((a: any, b: any) => {
    let cmp = 0
    if (key === 'display_name') {
      cmp = String(a.display_name || '').localeCompare(String(b.display_name || ''), 'vi', { sensitivity: 'base' })
    } else if (key === 'role') {
      cmp = (ROLE_ORDER[a.role] ?? 0) - (ROLE_ORDER[b.role] ?? 0)
    } else if (key === 'is_banned') {
      cmp = (a.is_banned ? 1 : 0) - (b.is_banned ? 1 : 0)
    } else if (key === 'created_at') {
      cmp = (new Date(a.created_at || 0).getTime()) - (new Date(b.created_at || 0).getTime())
    }
    return cmp * dir
  })
  return list
})

const serverRoleCounts = ref<Record<string, number>>({})
const roleCounts = computed(() => {
  if (Object.keys(serverRoleCounts.value).length) {
    return { user: serverRoleCounts.value.user || 0, moderator: serverRoleCounts.value.moderator || 0, admin: serverRoleCounts.value.admin || 0 }
  }
  const c = { user: 0, moderator: 0, admin: 0 }
  for (const u of users.value) {
    const r = ((u as any).role || 'user') as keyof typeof c
    if (r in c) c[r]++
    else c.user++
  }
  return c
})

const subtitle = computed(() => {
  if (!users.value.length && !totalUsers.value) return ''
  const total = users.value.length
  const start = total ? (page.value - 1) * limit + 1 : 0
  const end = (page.value - 1) * limit + total
  const grandTotal = totalUsers.value || total
  return `${start}–${end} / ${grandTotal} người dùng`
})

const hasNextPage = computed(() => page.value * limit < totalUsers.value)

function toggleSort(key: SortKey) {
  if (sortKey.value === key) {
    sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortKey.value = key
    sortDir.value = 'asc'
  }
}
function sortArrow(key: SortKey) {
  if (sortKey.value !== key) return ''
  return sortDir.value === 'asc' ? '↑' : '↓'
}
function sortIndicatorClass(key: SortKey) {
  return { 'usr-sort-active': sortKey.value === key }
}
function ariaSort(key: SortKey): 'ascending' | 'descending' | 'none' {
  if (sortKey.value !== key) return 'none'
  return sortDir.value === 'asc' ? 'ascending' : 'descending'
}

let debounceTimer: ReturnType<typeof setTimeout> | null = null
function debounceFetch() {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => fetchUsers(true), 300)
}
onUnmounted(() => { if (debounceTimer) clearTimeout(debounceTimer) })
watch(roleFilter, () => fetchUsers(true))

async function fetchUsers(reset = false) {
  if (reset) page.value = 1
  loading.value = true
  try {
    const params = new URLSearchParams({ limit: String(limit), page: String(page.value) })
    if (search.value) params.set('search', search.value)
    if (roleFilter.value !== 'all') params.set('role_filter', roleFilter.value)
    const res = await $fetch<AdminUsersResponse | AdminUser[]>(`/admin-api/users?${params}`, { headers: authHeaders() })
    users.value = Array.isArray(res) ? res : (res.users || [])
    totalUsers.value = Array.isArray(res) ? users.value.length : (res.total ?? users.value.length)
    if (!Array.isArray(res) && res.role_counts) serverRoleCounts.value = res.role_counts
  } catch {
    showToast('Không thể tải danh sách user', 'error')
  } finally {
    loading.value = false
  }
}

async function ban(id: string) {
  if (acting.value) return
  acting.value = id
  try {
    await $fetch(`/admin-api/users/${id}/ban`, { method: 'POST', headers: authHeaders() })
    showToast('Đã cấm user', 'success')
    await fetchUsers()
  } catch (e: unknown) {
    showToast(getErrorDetail(e, 'Lỗi khi cấm user'), 'error')
  } finally {
    acting.value = null
  }
}

async function unban(id: string) {
  if (acting.value) return
  acting.value = id
  try {
    await $fetch(`/admin-api/users/${id}/unban`, { method: 'POST', headers: authHeaders() })
    showToast('Đã mở cấm user', 'success')
    await fetchUsers()
  } catch (e: unknown) {
    showToast(getErrorDetail(e, 'Lỗi khi mở cấm user'), 'error')
  } finally {
    acting.value = null
  }
}

async function changeRole(id: string, role: string) {
  if (acting.value) return
  acting.value = id
  try {
    await $fetch(`/admin-api/users/${id}/role`, { method: 'POST', headers: authHeaders(), query: { role } })
    const u = users.value.find((u: any) => u.id === id)
    if (u) (u as any).role = role
    showToast(`Đã đổi role thành ${role}`, 'success')
  } catch (e: unknown) {
    showToast(getErrorDetail(e, 'Lỗi khi đổi role'), 'error')
  } finally {
    acting.value = null
  }
}

const formatDate = formatDateVN

function csvCell(v: unknown) {
  let s = String(v ?? '')
  if (/^[=+\-@\t\r]/.test(s)) s = `'${s}`
  return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s
}
function exportCSV() {
  const header = ['ID', 'Tên', 'SĐT', 'Role', 'Trạng thái', 'Ngày tạo']
  const rows = displayedUsers.value.map((u: any) => [
    u.id,
    u.display_name || '',
    u.phone || '',
    u.role || 'user',
    u.is_banned ? 'Bị cấm' : 'Hoạt động',
    formatDate(u.created_at),
  ].map(csvCell).join(','))
  const csv = '﻿' + [header.map(csvCell).join(','), ...rows].join('\n')
  downloadBlob(new Blob([csv], { type: 'text/csv;charset=utf-8' }), `users-trang-${page.value}.csv`)
}

// ── User detail drawer ──
const detailUser = ref<AdminUser | null>(null)
const drawerRef = ref<HTMLElement | null>(null)
const drawerOpen = computed(() => !!detailUser.value)
useModalA11y(drawerOpen, drawerRef, { onClose: () => { detailUser.value = null } })
const detailProfile = ref<AdminUserProfile | null>(null)
const detailPosts = ref<Post[]>([])
const detailPostsLoading = ref(false)

async function openDetail(u: AdminUser) {
  detailUser.value = u
  detailProfile.value = null
  detailPosts.value = []
  detailPostsLoading.value = true
  try {
    const [profileRes, postsRes] = await Promise.all([
      $fetch<{ user?: AdminUserProfile } | AdminUserProfile>(`/api/users/${u.id}`, { headers: authHeaders() }).catch(() => null),
      $fetch<{ posts?: Post[] }>(`/api/users/${u.id}/posts?limit=10`, { headers: authHeaders() }).catch(() => null),
    ])
    if (profileRes) {
      const p = ((profileRes as { user?: AdminUserProfile }).user || profileRes) as AdminUserProfile
      detailProfile.value = {
        ...p,
        post_count: p.stats?.posts ?? p.post_count ?? 0,
        review_count: p.stats?.reviews ?? p.review_count ?? 0,
      }
    }
    detailPosts.value = postsRes?.posts || []
  } finally { detailPostsLoading.value = false }
}

onMounted(() => fetchUsers())
</script>
