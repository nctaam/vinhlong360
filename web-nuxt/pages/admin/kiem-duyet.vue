<template>
  <div>
    <div class="admin-head-row">
      <div>
        <h1>Kiểm duyệt</h1>
        <p class="mod-subtitle">Duyệt bài viết cộng đồng (gồm bài bị gắn cờ tự động)</p>
      </div>
      <button type="button" class="admin-refresh" :disabled="loading" @click="fetchQueue()">
        <span :class="{ 'refresh-spin': loading }"><IconLine name="rotate-cw" /></span> Làm mới
      </button>
    </div>

    <!-- Status filter tabs -->
    <div class="mod-tabs" role="tablist" aria-label="Lọc theo trạng thái">
      <button
        v-for="t in STATUS_TABS" :key="t.key" type="button" role="tab"
        class="mod-tab" :class="{ active: status === t.key }" :aria-selected="status === t.key"
        @click="setStatus(t.key)"
      >
        {{ t.label }}
        <span v-if="tabCount(t.key) != null" class="mod-tab-count">{{ tabCount(t.key) }}</span>
      </button>
    </div>

    <!-- Stats row -->
    <div class="stat-grid">
      <div class="stat-card" :class="{ 'status-warn': (modStats.pending || 0) > 0 }">
        <div class="stat-icon si-orange"><IconLine name="clock" /></div>
        <div><div class="stat-value">{{ modStats.pending || 0 }}</div><div class="stat-label">Chờ duyệt</div></div>
      </div>
      <div class="stat-card" :class="{ 'status-error': (modStats.flagged || 0) > 0 }">
        <div class="stat-icon si-danger"><IconLine name="flag" /></div>
        <div><div class="stat-value">{{ modStats.flagged || 0 }}</div><div class="stat-label">Gắn cờ</div></div>
      </div>
      <div class="stat-card status-ok">
        <div class="stat-icon si-green"><IconLine name="check-circle" /></div>
        <div><div class="stat-value">{{ modStats.approved || 0 }}</div><div class="stat-label">Đã duyệt</div></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon si-muted"><IconLine name="x-circle" /></div>
        <div><div class="stat-value">{{ modStats.rejected || 0 }}</div><div class="stat-label">Từ chối</div></div>
      </div>
    </div>

    <div v-if="loading" class="admin-loading" role="status" aria-label="Đang tải nội dung chờ duyệt"><div class="spinner"></div></div>
    <div v-else-if="loadError" class="admin-empty">
      <p>Không tải được hàng đợi kiểm duyệt.</p>
      <button type="button" class="btn btn-secondary" @click="fetchQueue()">Thử lại</button>
    </div>
    <template v-else>
    <!-- Keyboard shortcuts legend -->
    <div class="mod-kbd-legend">
      <span class="mod-kbd-hint">Phím tắt:</span>
      <kbd>j</kbd><kbd>k</kbd> di chuyển
      <kbd>a</kbd> duyệt
      <kbd>r</kbd> từ chối
      <kbd>p</kbd> xem trước
      <span v-if="sessionApproved || sessionRejected" class="mod-session-stats">
        • Phiên này: <b class="mod-session-ok">{{ sessionApproved }}</b> duyệt, <b class="mod-session-rej">{{ sessionRejected }}</b> từ chối
      </span>
    </div>

    <!-- Batch action bar -->
    <div v-if="batchSelected.size" class="bulk-bar">
      <span>Đã chọn {{ batchSelected.size }}</span>
      <input v-model="batchRejectReason" class="mod-batch-reason" type="text" placeholder="Lý do khi từ chối hàng loạt" aria-label="Lý do từ chối hàng loạt" />
      <button type="button" class="btn-success" :disabled="batchBusy" @click="batchAction('approve')">Duyệt tất cả</button>
      <button type="button" class="btn-danger" :disabled="batchBusy" @click="batchAction('reject')">Từ chối tất cả</button>
      <button type="button" class="btn btn-outline btn-sm" @click="batchSelected = new Set()">Bỏ chọn</button>
    </div>

    <!-- Queue table -->
    <div class="admin-table-wrap" role="region" tabindex="0" aria-label="Bảng hàng đợi kiểm duyệt">
    <table class="admin-table" aria-label="Hàng đợi kiểm duyệt">
      <thead>
        <tr>
          <th scope="col" class="admin-th-check"><label class="admin-check-label"><input type="checkbox" :checked="allBatchSelected" @change="toggleBatchAll" aria-label="Chọn tất cả" /></label></th>
          <th scope="col">Tác giả</th>
          <th scope="col">Nội dung</th>
          <th scope="col">Loại</th>
          <th scope="col">Trạng thái<span class="admin-help" data-tip="Chờ duyệt → Đã duyệt (hiện public) hoặc Từ chối (ẩn). Gắn cờ = user báo cáo." tabindex="0" role="img" aria-label="Giải thích trạng thái">?</span></th>
          <th scope="col">Ngày</th>
          <th scope="col">Thao tác</th>
        </tr>
      </thead>
      <tbody>
        <template v-for="(p, idx) in queue" :key="p.id">
          <tr :class="{ 'mod-focused': idx === focusIdx }" @click="focusIdx = idx">
            <td class="admin-td-check"><label class="admin-check-label" @click.stop><input type="checkbox" :checked="batchSelected.has(p.id)" @change="toggleBatch(p.id)" :aria-label="`Chọn bài ${p.id}`" /></label></td>
            <td>
              <div class="mod-author">
                <div class="mod-author-avatar">{{ (p.display_name || p.author || '?')[0] }}</div>
                <span>{{ p.display_name || p.author || p.phone || '—' }}</span>
              </div>
            </td>
            <td class="mod-content-cell">
              <span :class="{ 'mod-content-truncate': !expanded.has(p.id) }">{{ p.content }}</span>
              <button v-if="(p.content || '').length > 90" type="button" class="mod-expand" :aria-expanded="expanded.has(p.id)" @click="toggleExpand(p.id)">
                {{ expanded.has(p.id) ? 'Thu gọn' : 'Xem đầy đủ' }}
              </button>
            </td>
            <td><span class="mod-type-badge">{{ p.post_type }}</span></td>
            <td><span class="mod-badge" :class="badgeOf(p.moderation_status).cls">{{ badgeOf(p.moderation_status).label }}</span></td>
            <td class="admin-td-muted"><time :datetime="p.created_at">{{ formatDate(p.created_at) }}</time></td>
            <td class="admin-actions">
              <button type="button" class="btn btn-ghost btn-sm" @click="openPreview(p)">Xem</button>
              <template v-if="p.moderation_status !== 'approved'">
                <button type="button" class="btn-success" :disabled="acting === p.id" @click="approve(p.id)">
                  <span v-if="acting === p.id" class="mod-btn-spin" aria-hidden="true"></span>{{ acting === p.id ? 'Đang duyệt' : 'Duyệt' }}
                </button>
              </template>
              <button v-if="p.moderation_status !== 'rejected'" type="button" class="btn-danger" :disabled="acting === p.id" @click="startReject(p.id)">Từ chối</button>
            </td>
          </tr>
          <tr v-if="rejectingId === p.id" class="mod-reject-row">
            <td colspan="7">
              <div class="mod-reject-container">
              <div class="mod-reject">
                <span class="mod-reject-label" aria-hidden="true"><IconLine name="alert-triangle" /> Lý do:</span>
                <div class="mod-reason-presets">
                  <button v-for="r in REJECT_PRESETS" :key="r" type="button" class="mod-reason-chip" :class="{ active: rejectReason === r }" :title="REJECT_HINTS[r]" @click="rejectReason = rejectReason === r ? '' : r">{{ r }}</button>
                </div>
                <input
                  v-model="rejectReason" type="text" class="mod-reason-input"
                  placeholder="Hoặc nhập lý do khác…" aria-label="Lý do từ chối" autocomplete="off"
                  @keyup.enter="confirmReject(p.id)" @keyup.esc="cancelReject"
                />
                <button type="button" class="btn-danger" :disabled="acting === p.id" @click="confirmReject(p.id)">
                  <span v-if="acting === p.id" class="mod-btn-spin" aria-hidden="true"></span>{{ acting === p.id ? 'Đang xử lý' : 'Xác nhận từ chối' }}
                </button>
                <button type="button" class="btn-ghost-sm" @click="cancelReject">Huỷ</button>
              </div>
              </div>
            </td>
          </tr>
        </template>
        <tr v-if="!queue.length">
          <td colspan="7">
            <div class="admin-empty-state">
              <div class="admin-empty-state-icon"><IconLine :name="emptyState.icon" /></div>
              <div class="admin-empty-state-text">{{ emptyState.text }}</div>
              <button
                v-if="status !== 'review'" type="button" class="mod-empty-action"
                @click="setStatus('review')"
              >Về hàng đợi cần duyệt <IconLine name="arrow-right" /></button>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
    </div>

    <!-- Load more -->
    <LoadMoreButton v-if="hasMore" :loading="loading" @load="loadMore" />

    <!-- Content preview modal -->
    <Transition name="modal-fade">
    <div v-if="previewPost" ref="modModalRef" class="modal-overlay show" role="dialog" aria-modal="true" aria-label="Xem bài viết" @click.self="previewPost = null">
      <div class="modal admin-modal-md">
        <div class="mod-preview-header">
          <div class="mod-author">
            <div class="mod-author-avatar">{{ (previewPost.display_name || '?')[0] }}</div>
            <div>
              <strong>{{ previewPost.display_name || previewPost.author || '—' }}</strong>
              <div class="mod-preview-meta">{{ previewPost.post_type }} &middot; {{ formatDate(previewPost.created_at) }}</div>
            </div>
          </div>
          <span class="mod-badge" :class="badgeOf(previewPost.moderation_status).cls">{{ badgeOf(previewPost.moderation_status).label }}</span>
        </div>
        <div class="mod-preview-body">{{ previewPost.content }}</div>
        <div v-if="previewImages.length" class="mod-preview-images" data-source-class="user-uploaded">
          <figure v-for="(img, i) in previewImages" :key="img.url || i" class="mod-preview-image">
            <img v-if="img.url" :src="img.url" :alt="img.alt" :aria-describedby="`moderation-image-${i}-disclosure`" loading="lazy" decoding="async" width="200" height="150" @error="(e: Event) => ((e.target as HTMLImageElement).style.opacity = '.15')" />
            <ImageDisclosure :id="`moderation-image-${i}-disclosure`" :descriptor="img" presentation="full" />
          </figure>
        </div>
        <!-- Moderation notes -->
        <div class="mod-notes-section">
          <strong class="mod-notes-title">Ghi chú nội bộ</strong>
          <div v-if="previewPost.moderation_notes?.length" class="mod-notes-list">
            <div v-for="(n, i) in previewPost.moderation_notes" :key="i" class="mod-note-item">
              <span class="mod-note-text">{{ n.text }}</span>
              <time class="mod-note-time" :datetime="n.at">{{ formatDate(n.at) }}</time>
            </div>
          </div>
          <div v-else class="mod-notes-empty">Chưa có ghi chú</div>
          <div class="mod-note-add">
            <input v-model="newNote" type="text" class="mod-note-input" placeholder="Thêm ghi chú…" aria-label="Thêm ghi chú kiểm duyệt" autocomplete="off" @keyup.enter="addNote(previewPost.id)" />
            <button type="button" class="btn btn-sm btn-outline" :disabled="!newNote.trim() || noteSaving" @click="addNote(previewPost.id)">Thêm</button>
          </div>
        </div>
        <div class="mod-preview-actions">
          <button v-if="previewPost.moderation_status !== 'approved'" type="button" class="btn btn-success" @click="approve(previewPost.id); previewPost = null">Duyệt</button>
          <button v-if="previewPost.moderation_status !== 'rejected'" type="button" class="btn btn-danger" @click="startReject(previewPost.id); previewPost = null">Từ chối</button>
          <button type="button" class="btn btn-ghost" @click="previewPost = null">Đóng</button>
        </div>
      </div>
    </div>
    </Transition>

    </template>
  </div>
</template>

<script setup lang="ts">
import ImageDisclosure from '~/components/ImageDisclosure.vue'
import { describePostImages } from '~/utils/imageDescriptors'
import { isImeComposing } from '~/utils/ime'

definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Kiểm duyệt - Quản trị' })

const { authHeaders } = useAuth()
const { show: showToast } = useToast()

type ModStatus = 'review' | 'pending' | 'flagged' | 'approved' | 'rejected'
const STATUS_TABS = [
  { key: 'review', label: 'Cần duyệt' },
  { key: 'pending', label: 'Chờ duyệt' },
  { key: 'flagged', label: 'Gắn cờ' },
  { key: 'approved', label: 'Đã duyệt' },
  { key: 'rejected', label: 'Từ chối' },
] as const
const BADGES: Record<string, { label: string; cls: string }> = {
  pending: { label: 'Chờ duyệt', cls: 'mb-pending' },
  flagged: { label: 'Gắn cờ', cls: 'mb-flagged' },
  approved: { label: 'Đã duyệt', cls: 'mb-approved' },
  rejected: { label: 'Từ chối', cls: 'mb-rejected' },
}

const REJECT_PRESETS = ['Spam', 'Vi phạm quy tắc', 'Nội dung không phù hợp', 'Quảng cáo', 'Trùng lặp'] as const
const REJECT_HINTS: Record<string, string> = {
  'Spam': 'Link lặp, nội dung vô nghĩa, bot',
  'Vi phạm quy tắc': 'Ngôn ngữ thù ghét, quấy rối, bạo lực',
  'Nội dung không phù hợp': 'Không liên quan du lịch/OCOP/cộng đồng',
  'Quảng cáo': 'Quảng cáo trá hình, tiếp thị lộ liễu',
  'Trùng lặp': 'Đăng lại bài đã có, copy-paste',
}

const queue = ref<any[]>([])
const modStats = ref<Record<string, number>>({})
const total = ref(0)
const page = ref(1)
const loading = ref(true)
const loadError = ref(false)
const acting = ref<string | null>(null)
const previewPost = ref<any>(null)
const previewImages = computed(() => describePostImages(previewPost.value))
const modModalRef = ref<HTMLElement | null>(null)
const modModalOpen = computed(() => !!previewPost.value)
useModalA11y(modModalOpen, modModalRef, { onClose: () => { previewPost.value = null } })
function openPreview(p: any) { previewPost.value = { ...p, moderation_notes: [...(p.moderation_notes || [])] } }
const status = ref<ModStatus>('review')
const expanded = ref<Set<string>>(new Set())
const rejectingId = ref<string | null>(null)
const rejectReason = ref('')
const batchSelected = ref<Set<string>>(new Set())
const batchBusy = ref(false)
const batchRejectReason = ref('')
const newNote = ref('')
const noteSaving = ref(false)

const allBatchSelected = computed(() => queue.value.length > 0 && queue.value.every(p => batchSelected.value.has(p.id)))
function toggleBatch(id: string) { batchSelected.value.has(id) ? batchSelected.value.delete(id) : batchSelected.value.add(id); batchSelected.value = new Set(batchSelected.value) }
function toggleBatchAll() { if (allBatchSelected.value) { batchSelected.value = new Set() } else { batchSelected.value = new Set(queue.value.map(p => p.id)) } }

async function batchAction(action: 'approve' | 'reject') {
  if (batchBusy.value || acting.value) return
  const reason = batchRejectReason.value.trim()
  if (action === 'reject' && !reason) {
    showToast('Nhập lý do từ chối hàng loạt', 'error')
    return
  }
  batchBusy.value = true
  try {
    await $fetch('/admin-api/moderation/batch', { method: 'POST', headers: authHeaders(), body: { post_ids: [...batchSelected.value], action, reason } })
    showToast(`${batchSelected.value.size} bài đã ${action === 'approve' ? 'duyệt' : 'từ chối'}`, 'success')
    batchSelected.value = new Set()
    batchRejectReason.value = ''
    fetchQueue()
    fetchStats()
  } catch { showToast('Lỗi duyệt hàng loạt', 'error') } finally {
    batchBusy.value = false
  }
}

const hasMore = computed(() => queue.value.length < total.value)

function badgeOf(s: string) { return BADGES[s] || { label: s, cls: 'mb-pending' } }

const EMPTY_STATES: Record<string, { icon: string; text: string }> = {
  review: { icon: 'shield-check', text: 'Không còn mục nào chờ duyệt.' },
  pending: { icon: 'shield', text: 'Không có bài nào đang chờ duyệt.' },
  flagged: { icon: 'check', text: 'Không có bài nào bị gắn cờ.' },
  approved: { icon: 'file-text', text: 'Chưa có bài viết nào đã duyệt.' },
  rejected: { icon: 'file-text', text: 'Chưa có bài viết nào bị từ chối.' },
}
const emptyState = computed(() => EMPTY_STATES[status.value] || { icon: 'file-text', text: 'Không có bài nào.' })

function tabCount(key: string): number | null {
  if (key === 'review') return (modStats.value.pending || 0) + (modStats.value.flagged || 0)
  const v = modStats.value[key]
  return typeof v === 'number' ? v : null
}

async function fetchQueue(append = false) {
  loading.value = true
  if (!append) loadError.value = false
  try {
    const [q, s] = await Promise.all([
      $fetch<any>(`/admin-api/moderation/queue?status=${status.value}&page=${page.value}&limit=20`, { headers: authHeaders() }),
      page.value === 1 ? $fetch<any>('/admin-api/moderation/stats', { headers: authHeaders() }) : Promise.resolve(null),
    ])
    const posts = q.posts || q || []
    queue.value = append ? [...queue.value, ...posts] : posts
    total.value = q.total ?? posts.length
    if (s) modStats.value = s.counts || s || {}
  } catch {
    if (!append) loadError.value = true
    showToast('Không thể tải hàng đợi kiểm duyệt', 'error')
  } finally {
    loading.value = false
  }
}

function setStatus(s: ModStatus) {
  if (status.value === s) return
  status.value = s
  page.value = 1
  expanded.value = new Set()
  rejectingId.value = null
  fetchQueue()
}

function loadMore() { page.value++; fetchQueue(true) }

function toggleExpand(id: string) {
  const n = new Set(expanded.value)
  n.has(id) ? n.delete(id) : n.add(id)
  expanded.value = n
}

async function approve(id: string) {
  if (acting.value || batchBusy.value) return
  acting.value = id
  try {
    await $fetch(`/admin-api/moderation/${id}/approve`, { method: 'POST', headers: authHeaders() })
    showToast('Đã duyệt bài viết', 'success')
    sessionApproved.value++
    removeFromQueue(id)
    fetchStats()
  } catch (e: unknown) {
    showToast(getErrorDetail(e, 'Lỗi khi duyệt'), 'error')
  } finally {
    acting.value = null
  }
}

function startReject(id: string) { rejectingId.value = id; rejectReason.value = '' }
function cancelReject() { rejectingId.value = null; rejectReason.value = '' }

async function confirmReject(id: string) {
  if (acting.value || batchBusy.value) return
  acting.value = id
  try {
    await $fetch(`/admin-api/moderation/${id}/reject`, {
      method: 'POST', headers: authHeaders(),
      body: { reason: rejectReason.value.trim() || undefined },
    })
    showToast('Đã từ chối bài viết', 'success')
    rejectingId.value = null
    rejectReason.value = ''
    sessionRejected.value++
    removeFromQueue(id)
    fetchStats()
  } catch (e: unknown) {
    showToast(getErrorDetail(e, 'Lỗi khi từ chối'), 'error')
  } finally {
    acting.value = null
  }
}

const sessionApproved = ref(0)
const sessionRejected = ref(0)

function removeFromQueue(id: string) {
  const idx = queue.value.findIndex(p => p.id === id)
  if (idx === -1) return
  queue.value.splice(idx, 1)
  total.value = Math.max(0, total.value - 1)
  batchSelected.value.delete(id)
  batchSelected.value = new Set(batchSelected.value)
  if (focusIdx.value >= queue.value.length) focusIdx.value = queue.value.length - 1
}

async function fetchStats() {
  try {
    const s = await $fetch<any>('/admin-api/moderation/stats', { headers: authHeaders() })
    modStats.value = s.counts || s || {}
  } catch { /* ignore */ }
}

const formatDate = formatDateVN

const focusIdx = ref(-1)
const focusedPost = computed(() => queue.value[focusIdx.value] || null)

function onKeydown(e: KeyboardEvent) {
  if (isImeComposing(e)) return
  if ((e.target as HTMLElement)?.tagName === 'INPUT' || (e.target as HTMLElement)?.tagName === 'TEXTAREA') return
  if (e.key === 'j') { focusIdx.value = Math.min(focusIdx.value + 1, queue.value.length - 1); e.preventDefault(); nextTick(() => document.querySelector('.mod-focused')?.scrollIntoView({ block: 'nearest' })) }
  else if (e.key === 'k') { focusIdx.value = Math.max(focusIdx.value - 1, 0); e.preventDefault(); nextTick(() => document.querySelector('.mod-focused')?.scrollIntoView({ block: 'nearest' })) }
  else if (e.key === 'a' && focusedPost.value && focusedPost.value.moderation_status !== 'approved') { approve(focusedPost.value.id); e.preventDefault() }
  else if (e.key === 'r' && focusedPost.value && focusedPost.value.moderation_status !== 'rejected') { startReject(focusedPost.value.id); e.preventDefault() }
  else if ((e.key === 'p' || e.key === 'Enter') && focusedPost.value && !previewPost.value) { openPreview(focusedPost.value); e.preventDefault() }
  else if (e.key === 'Escape' && previewPost.value) { previewPost.value = null; e.preventDefault() }
}

async function addNote(postId: string) {
  const text = newNote.value.trim()
  if (!text) return
  noteSaving.value = true
  try {
    await $fetch(`/admin-api/moderation/${postId}/note`, { method: 'POST', headers: authHeaders(), body: { note: text } })
    if (previewPost.value) {
      if (!previewPost.value.moderation_notes) previewPost.value.moderation_notes = []
      previewPost.value.moderation_notes.push({ text, at: new Date().toISOString() })
    }
    const q = queue.value.find(p => p.id === postId)
    if (q) {
      if (!q.moderation_notes) q.moderation_notes = []
      q.moderation_notes.push({ text, at: new Date().toISOString() })
    }
    newNote.value = ''
    showToast('Đã thêm ghi chú', 'success')
  } catch { showToast('Lỗi thêm ghi chú', 'error') }
  noteSaving.value = false
}

onMounted(() => {
  fetchQueue()
  window.addEventListener('keydown', onKeydown)
})
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<style scoped>
.mod-subtitle { font-size: .82rem; color: var(--muted); margin-top: 2px; }
.refresh-spin { display: inline-block; animation: admin-spin .6s linear infinite; }

/* ── Keyboard shortcuts ── */
.mod-kbd-legend {
  display: flex; align-items: center; gap: .5rem; font-size: .75rem; color: var(--muted);
  margin-bottom: var(--space-3); flex-wrap: wrap;
}
.mod-kbd-hint { font-weight: 600; }
.mod-kbd-legend kbd {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 22px; height: 22px; padding: 0 5px; border-radius: calc(var(--radius-control) / 2);
  background: var(--bg-alt); border: 1px solid var(--line); font-size: .7rem;
  font-family: var(--font-mono); font-weight: 600;
}
.mod-session-stats { margin-left: auto; font-size: .72rem; }
.mod-session-ok { color: var(--color-success); }
.mod-session-rej { color: var(--error); }
.mod-focused td { background: rgba(var(--color-action-rgb),.06) !important; }
.mod-focused td:first-child { border-left: 3px solid var(--color-action); }

/* ── Status tabs ── */
.mod-tabs { display: flex; flex-wrap: wrap; gap: var(--space-2); margin-bottom: var(--space-5); }
.mod-tab {
  display: inline-flex; align-items: center; gap: 6px; min-height: 44px;
  padding: 7px 14px; border-radius: var(--radius-full); border: .5px solid var(--line);
  background: var(--bg); color: var(--muted); font-size: .82rem; font-weight: 500; cursor: pointer;
  transition: background .2s, color .2s, border-color .2s, transform .15s var(--ease-soft);
}
.mod-tab:hover { border-color: var(--color-action); color: var(--ink); }
.mod-tab:active { transform: scale(.97); }
.mod-tab.active { background: var(--color-action); color: var(--text-on-dark); border-color: var(--color-action); }
.mod-tab:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.mod-tab-count { font-size: .72rem; font-weight: 700; padding: 0 6px; border-radius: var(--radius-full); background: var(--line); color: var(--muted); }
.mod-tab.active .mod-tab-count { background: rgba(var(--white-rgb),.2); color: var(--text-on-dark); }

/* Urgency accent for queue cards with pending/flagged items (dashboard-at-a-glance) */
.stat-card.status-warn {
  border-color: color-mix(in srgb, var(--warning) 40%, var(--line));
  background: color-mix(in srgb, var(--warning) 4%, var(--bg));
}
.stat-card.status-error {
  border-color: color-mix(in srgb, var(--error) 40%, var(--line));
  background: color-mix(in srgb, var(--error) 4%, var(--bg));
}
.stat-card.status-warn .stat-icon,
.stat-card.status-error .stat-icon { font-size: 1.3rem; font-weight: 700; }

/* ── Author cell ── */
.mod-author { display: flex; align-items: center; gap: var(--space-3); }
.mod-author-avatar { width: 32px; height: 32px; border-radius: 50%; background: rgba(var(--blue-rgb),.1); color: var(--info); display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: .76rem; flex-shrink: 0; text-transform: uppercase; }
.mod-author > span { font-weight: 600; color: var(--ink); }

/* ── Content cell ── */
.mod-content-cell { max-width: 420px; }
.mod-content-truncate { display: -webkit-box; -webkit-line-clamp: 2; line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.mod-expand { display: inline-block; margin-top: var(--space-1); background: none; border: none; padding: 0; color: var(--color-action); font-size: .76rem; font-weight: 600; cursor: pointer; }
.mod-expand:hover { text-decoration: underline; }
.mod-expand:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: calc(var(--radius-control) / 2); }

/* Keyboard affordance: highlight the row whose action button is focused (mirrors tr:hover) */
.admin-table tbody tr:focus-within td { background: rgba(var(--black-rgb),.04); }
.dark .admin-table tbody tr:focus-within td { background: rgba(var(--white-rgb),.05); }

/* ── Type + status badges ── */
.mod-type-badge { display: inline-block; padding: 2px 8px; border-radius: var(--radius-full); font-size: .72rem; font-weight: 600; background: rgba(var(--gray-rgb),.08); color: var(--muted); }
.mod-badge { display: inline-block; padding: 2px 9px; border-radius: var(--radius-full); font-size: .72rem; font-weight: 700; white-space: nowrap; }
.mb-pending { background: rgba(var(--warning-rgb),.12); color: var(--warning); }
.mb-flagged { background: rgba(var(--danger-rgb),.13); color: var(--error); }
.mb-approved { background: rgba(var(--color-success-rgb),.12); color: var(--success); }
.mb-rejected { background: rgba(var(--gray-rgb),.15); color: var(--muted); }

/* ── Reject reason inline ── */
.mod-reject-row td { background: rgba(var(--danger-rgb),.04); }
.mod-reject-container { background: var(--bg); border: 1px solid rgba(var(--danger-rgb),.2); border-radius: var(--radius-control); padding: var(--space-3); margin: var(--space-2) 0; }
.mod-reject-label { font-size: .8rem; font-weight: 600; color: var(--error); white-space: nowrap; flex-shrink: 0; }
.mod-reject { display: flex; gap: var(--space-2); align-items: center; flex-wrap: wrap; }

/* Inline action spinner (reuses global admin-spin keyframe) */
.mod-btn-spin { display: inline-block; width: 12px; height: 12px; margin-right: 6px; vertical-align: -1px; border: 2px solid currentColor; border-top-color: transparent; border-radius: 50%; animation: admin-spin .6s linear infinite; }
.mod-reason-presets { display: flex; flex-wrap: wrap; gap: var(--space-1); width: 100%; }
.mod-reason-chip {
  padding: var(--space-1) 10px; border-radius: var(--radius-full); border: .5px solid var(--line);
  background: var(--bg); font-size: .76rem; font-weight: 500; color: var(--muted);
  cursor: pointer; transition: background .15s, color .15s, border-color .15s;
}
.mod-reason-chip:hover { border-color: var(--error); color: var(--error); }
.mod-reason-chip.active { background: rgba(var(--danger-rgb),.12); border-color: var(--error); color: var(--error); font-weight: 600; }
.mod-reason-input { flex: 1; min-width: 200px; padding: 9px var(--space-3); border: .5px solid var(--line); border-radius: var(--radius-control); font-size: .85rem; background: var(--bg); color: var(--ink); min-height: 40px; }
.mod-reason-input:focus { outline: none; border-color: var(--error); box-shadow: 0 0 0 3px rgba(var(--danger-rgb),.1); }
.mod-reason-input:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.mod-batch-reason {
  flex: 1;
  min-width: 220px;
  padding: 8px 12px;
  border: .5px solid var(--line);
  border-radius: var(--radius-control);
  background: var(--bg);
  color: var(--ink);
  font-size: .84rem;
}
.mod-batch-reason:focus {
  outline: none;
  border-color: var(--error);
  box-shadow: 0 0 0 3px rgba(var(--danger-rgb),.1);
}
.mod-batch-reason:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.btn-ghost-sm { background: none; border: none; color: var(--muted); font-size: .82rem; cursor: pointer; padding: var(--space-2) var(--space-3); border-radius: var(--radius-control); }
.btn-ghost-sm:hover { background: var(--bg-alt); color: var(--ink); }

.mod-empty-action {
  background: none; border: .5px solid var(--line); border-radius: var(--radius-control);
  padding: 7px 14px; font-size: .82rem; font-weight: 500; color: var(--color-action);
  cursor: pointer; min-height: 44px;
  transition: border-color .25s, background .25s, transform .15s var(--ease-soft);
}
.mod-empty-action:hover { border-color: var(--color-action); background: rgba(var(--color-action-rgb),.04); }
.mod-empty-action:active { transform: scale(.96); }
.mod-empty-action:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .mod-empty-action:active { transform: none; } }

@media (prefers-reduced-motion: reduce) {
  .stat-card:hover .stat-icon { transform: none; }
  .mod-tab:active { transform: none; }
  .mod-btn-spin { animation: none; }
}
.dark .mod-author-avatar { background: rgba(var(--blue-rgb),.15); }
.dark .mod-type-badge { background: rgba(var(--white-rgb),.06); }
.dark .mod-tab.active .mod-tab-count { background: rgba(var(--white-rgb),.2); color: var(--text-on-dark); }
.mod-preview-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: var(--space-4); }
.mod-preview-meta { font-size: .78rem; color: var(--muted); }
.mod-preview-body { white-space: pre-wrap; line-height: 1.7; margin-bottom: var(--space-4); }
.mod-preview-images { display: flex; gap: var(--space-2); flex-wrap: wrap; margin-bottom: var(--space-4); }
.mod-preview-image { width: 200px; margin: 0; display: flex; flex-direction: column; gap: var(--space-2); }
.mod-preview-images img { width: 200px; max-width: 100%; max-height: 200px; border-radius: var(--radius-control); object-fit: cover; }
.mod-preview-actions { display: flex; gap: var(--space-2); justify-content: flex-end; }
.mod-notes-section { border-top: 1px solid var(--line); padding-top: var(--space-3); margin-bottom: var(--space-4); }
.mod-notes-title { font-size: .82rem; display: block; margin-bottom: var(--space-2); }
.mod-notes-list { display: flex; flex-direction: column; gap: 6px; margin-bottom: var(--space-2); }
.mod-note-item { display: flex; justify-content: space-between; align-items: baseline; gap: var(--space-3); padding: 6px 10px; background: var(--bg-alt); border-radius: var(--radius-control); font-size: .82rem; }
.mod-note-text { flex: 1; }
.mod-note-time { font-size: .72rem; color: var(--muted); white-space: nowrap; }
.mod-notes-empty { font-size: .78rem; color: var(--muted); font-style: italic; margin-bottom: var(--space-2); }
.mod-note-add { display: flex; gap: var(--space-2); }
.mod-note-input { flex: 1; padding: 7px 12px; border: .5px solid var(--line); border-radius: var(--radius-control); font-size: .82rem; background: var(--bg); color: var(--ink); }
.mod-note-input:focus { outline: none; border-color: var(--color-action); box-shadow: 0 0 0 3px rgba(var(--color-action-rgb),.1); }
.mod-note-input:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

@media (max-width: 520px) {
  .mod-tabs { gap: var(--space-1); }
  .mod-tab { padding: 6px 10px; font-size: .75rem; min-height: 40px; }
}

/* Sàn 16px cho ô nhập trên thiết bị cảm ứng. Khối sàn chung ở
   base.css dùng bộ chọn TRẦN (input/select/textarea, độ đặc hiệu
   0,0,1) nên mọi quy tắc theo lớp — kể cả quy tắc ngay trên — đều
   thắng nó. Dưới 16px thì iOS Safari tự phóng to khi chạm vào ô và
   không tự thu lại. max() giữ nguyên ý định cỡ chữ ở màn hình chuột. */
@media (pointer: coarse) {
  .mod-tab { min-height: 44px; }
  .mod-reason-input { font-size: max(16px, .85rem); min-height: 44px; }
  .mod-note-input { font-size: max(16px, .82rem); min-height: 44px; }
}
</style>
