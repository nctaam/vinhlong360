<template>
  <div class="admin-page-duyet-anh">
    <div class="admin-head-row">
      <div>
        <h1>Duyệt ảnh</h1>
        <p class="img-subtitle">
          Ảnh chờ duyệt từ nguồn thu thập cũ (hệ thống tự động đã dừng). Chỉ ảnh được duyệt mới hiển thị trên trang. Hãy kiểm tra quyền sử dụng, tác giả, nguồn, giấy phép và liên kết gốc trước khi duyệt.
        </p>
      </div>
      <button type="button" class="admin-refresh" :disabled="loading" @click="fetchQueue()">
        <span :class="{ 'refresh-spin': loading }"><IconLine name="rotate-cw" /></span> Làm mới
      </button>
    </div>

    <!-- Status filter tabs -->
    <div class="img-tabs" role="tablist" aria-label="Lọc theo trạng thái">
      <button
        v-for="t in STATUS_TABS" :key="t.key" type="button" role="tab"
        class="img-tab" :class="{ active: status === t.key }" :aria-selected="status === t.key"
        @click="setStatus(t.key)"
      >
        {{ t.label }}
        <span v-if="tabCount(t.key) != null" class="img-tab-count">{{ tabCount(t.key) }}</span>
      </button>
    </div>

    <div v-if="loading" class="admin-loading" role="status" aria-label="Đang tải ảnh chờ duyệt"><div class="spinner"></div></div>
    <div v-else-if="loadError" class="admin-empty">
      <p>Không tải được hàng đợi ảnh.</p>
      <button type="button" class="btn btn-secondary" @click="fetchQueue()">Thử lại</button>
    </div>
    <template v-else>
      <!-- License legend: orient admins on which badges are safe to approve -->
      <div v-if="queue.length" class="img-legend">
        <span class="img-legend-item"><span class="img-legend-dot img-legend-ok" aria-hidden="true"></span> Giấy phép OK (CC0 / CC-BY / công cộng)</span>
        <span class="img-legend-item"><span class="img-legend-dot img-legend-warn" aria-hidden="true"></span> Không rõ: kiểm tra trước khi duyệt</span>
        <span class="admin-help" data-tip="% = độ khớp tên mục dữ liệu với tên ảnh Wikipedia. Dưới 60% thường sai; luôn xem ảnh gốc trước khi duyệt." tabindex="0" role="img" aria-label="Giải thích độ khớp">?</span>
      </div>
      <!-- Card grid: visual review needs the thumbnail front and centre -->
      <div v-if="queue.length" class="img-grid">
        <div v-for="(s, i) in queue" :key="s.id" class="img-card" :class="{ 'img-focused': i === focusIdx }">
          <div class="img-thumb-wrap">
            <!-- Candidate is an external licensed URL (not yet re-hosted) -->
            <img
              :src="s.candidate_url" :alt="`Ứng viên ảnh cho ${s.entity_name || s.entity_id}`"
              class="img-thumb" loading="lazy" decoding="async" referrerpolicy="no-referrer" width="200" height="150"
              @error="onImgError"
            />
            <span class="img-conf" :class="confClass(s.match_confidence)">
              {{ Math.round((s.match_confidence ?? 0) * 100) }}%
            </span>
          </div>
          <div class="img-meta">
            <div class="img-entity">{{ s.entity_name || s.entity_id }}</div>
            <div
              class="img-conf-bar" :class="confClass(s.match_confidence)"
              :title="`Độ khớp tên: ${Math.round((s.match_confidence ?? 0) * 100)}%`"
              role="progressbar" :aria-valuenow="Math.round((s.match_confidence ?? 0) * 100)" aria-valuemin="0" aria-valuemax="100" :aria-label="`Độ khớp tên ${Math.round((s.match_confidence ?? 0) * 100)} phần trăm`"
            >
              <span class="img-conf-fill" :style="{ width: Math.round((s.match_confidence ?? 0) * 100) + '%' }"></span>
            </div>
            <div class="img-row">
              <span class="img-type-badge">{{ s.entity_type || '—' }}</span>
              <span
                v-if="s.license" class="img-lic-badge" :class="{ 'lic-warn': !licenseLooksOk(s.license) }"
                :title="licenseLooksOk(s.license) ? 'Giấy phép cho phép dùng (vẫn nên ghi nguồn nếu là CC-BY).' : 'Giấy phép chưa rõ: xác minh trước khi duyệt.'"
              >
                {{ s.license }}
              </span>
              <span
                v-else class="img-lic-badge lic-warn"
                title="Không có thông tin giấy phép: không nên duyệt khi chưa xác minh nguồn."
              >không rõ giấy phép</span>
            </div>
            <div v-if="s.wp_title" class="img-detail">
              <span class="img-detail-k">Wikipedia:</span> {{ s.wp_title }}
            </div>
            <div v-if="s.author" class="img-detail">
              <span class="img-detail-k">Tác giả:</span> {{ s.author }}
            </div>
            <div class="img-links">
              <a
                v-if="s.entity_id" :href="`/admin/entities?id=${s.entity_id}`" target="_blank"
                rel="noopener" class="img-entity-link"
              >Xem mục dữ liệu <IconLine name="external-link" /></a>
              <a :href="s.candidate_url" target="_blank" rel="noopener nofollow" class="img-src-link">
                Mở ảnh gốc <IconLine name="external-link" />
              </a>
            </div>
            <div v-if="s.status === 'rejected' && s.rejection_reason" class="img-detail img-reject-note">
              Lý do từ chối: {{ s.rejection_reason }}
            </div>
          </div>

          <div v-if="s.status === 'pending'" class="img-actions">
            <button type="button" class="btn-success" :disabled="acting === s.id" @click="approve(s.id)">
              {{ acting === s.id ? '…' : 'Duyệt và gắn ảnh' }}
            </button>
            <button type="button" class="btn-danger" :disabled="acting === s.id" @click="startReject(s.id)">
              Từ chối
            </button>
          </div>
          <div v-else class="img-status-final">
            <span class="img-badge" :class="badgeOf(s.status).cls">{{ badgeOf(s.status).label }}</span>
          </div>

          <div v-if="rejectingId === s.id" class="img-reject">
            <input
              v-model="rejectReason" type="text" class="img-reason-input"
              placeholder="Lý do từ chối (tùy chọn)…" aria-label="Lý do từ chối ảnh"
              @keyup.enter="confirmReject(s.id)" @keyup.esc="cancelReject"
            />
            <div class="img-reject-btns">
              <button type="button" class="btn-danger" :disabled="acting === s.id" @click="confirmReject(s.id)">
                {{ acting === s.id ? '…' : 'Xác nhận' }}
              </button>
              <button type="button" class="btn-ghost-sm" @click="cancelReject">Hủy</button>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="admin-empty-state">
        <div class="admin-empty-state-icon"><IconLine name="image" /></div>
        <div class="admin-empty-state-text">
          {{ status === 'pending' ? 'Không có ứng viên ảnh nào chờ duyệt.' : 'Không có ứng viên nào.' }}
        </div>
        <div class="admin-empty-state-hint">
          {{ status === 'pending' ? 'Tất cả ảnh đã được xử lý. Chuyển tab để xem ảnh đã duyệt hoặc bị từ chối.' : 'Chuyển tab “Chờ duyệt” để xử lý ứng viên mới.' }}
        </div>
      </div>

      <button type="button" v-if="hasMore" class="btn btn-outline img-load-more" :disabled="loading" @click="loadMore">
        Xem thêm
      </button>
    </template>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Duyệt ảnh - Quản trị' })

const { authHeaders } = useAuth()
const { show: showToast } = useToast()

type ImgStatus = 'pending' | 'approved' | 'rejected'
const STATUS_TABS = [
  { key: 'pending', label: 'Chờ duyệt' },
  { key: 'approved', label: 'Đã duyệt' },
  { key: 'rejected', label: 'Từ chối' },
] as const
const BADGES: Record<string, { label: string; cls: string }> = {
  pending: { label: 'Chờ duyệt', cls: 'ib-pending' },
  approved: { label: 'Đã duyệt', cls: 'ib-approved' },
  rejected: { label: 'Từ chối', cls: 'ib-rejected' },
}
const LICENSE_OK = ['cc0', 'public domain', 'cc by', 'cc-by', 'creative commons', 'pdm', 'cc-by-sa']

const queue = ref<any[]>([])
const counts = ref<Record<string, number>>({})
const total = ref(0)
const offset = ref(0)
const limit = 30
const loading = ref(true)
const loadError = ref(false)
const acting = ref<string | null>(null)
const status = ref<ImgStatus>('pending')
const rejectingId = ref<string | null>(null)
const rejectReason = ref('')

const hasMore = computed(() => queue.value.length < total.value)

function badgeOf(s: string) { return BADGES[s] || { label: s, cls: 'ib-pending' } }
function tabCount(key: string): number | null {
  const v = counts.value[key]
  return typeof v === 'number' ? v : null
}
function licenseLooksOk(lic: string): boolean {
  const l = (lic || '').toLowerCase()
  return LICENSE_OK.some(k => l.includes(k))
}
function confClass(c: number | undefined): string {
  const v = c ?? 0
  if (v >= 0.8) return 'conf-high'
  if (v >= 0.6) return 'conf-mid'
  return 'conf-low'
}
function onImgError(ev: Event) {
  const el = ev.target as HTMLImageElement
  el.classList.add('img-broken')
}

async function fetchQueue(append = false) {
  loading.value = true
  if (!append) loadError.value = false
  try {
    const q = await $fetch<any>(
      `/admin-api/image-suggestions?status=${status.value}&limit=${limit}&offset=${offset.value}`,
      { headers: authHeaders() },
    )
    const items = q.suggestions || []
    queue.value = append ? [...queue.value, ...items] : items
    total.value = q.total ?? items.length
    if (q.counts) counts.value = q.counts
  } catch {
    if (!append) loadError.value = true
    showToast('Không thể tải hàng đợi ảnh', 'error')
  } finally {
    loading.value = false
  }
}

function setStatus(s: ImgStatus) {
  if (status.value === s) return
  status.value = s
  offset.value = 0
  rejectingId.value = null
  fetchQueue()
}

function loadMore() { offset.value += limit; fetchQueue(true) }

async function approve(id: string) {
  if (acting.value) return
  acting.value = id
  try {
    await $fetch(`/admin-api/image-suggestions/${id}/approve`, { method: 'POST', headers: authHeaders() })
    showToast('Đã duyệt và gắn ảnh vào mục dữ liệu', 'success')
    await refresh()
  } catch (e: unknown) {
    showToast(getErrorDetail(e, 'Lỗi khi duyệt ảnh'), 'error')
  } finally {
    acting.value = null
  }
}

function startReject(id: string) { rejectingId.value = id; rejectReason.value = '' }
function cancelReject() { rejectingId.value = null; rejectReason.value = '' }

async function confirmReject(id: string) {
  if (acting.value) return
  acting.value = id
  try {
    await $fetch(`/admin-api/image-suggestions/${id}/reject`, {
      method: 'POST', headers: authHeaders(),
      body: { reason: rejectReason.value.trim() || undefined },
    })
    showToast('Đã từ chối ứng viên ảnh', 'success')
    rejectingId.value = null
    rejectReason.value = ''
    await refresh()
  } catch (e: unknown) {
    showToast(getErrorDetail(e, 'Lỗi khi từ chối'), 'error')
  } finally {
    acting.value = null
  }
}

// Reload from the top so counts + list stay consistent after an action.
async function refresh() {
  offset.value = 0
  await fetchQueue()
}

const focusIdx = ref(-1)
const focusedItem = computed(() => queue.value[focusIdx.value] || null)

function onKeydown(e: KeyboardEvent) {
  if ((e.target as HTMLElement)?.tagName === 'INPUT' || (e.target as HTMLElement)?.tagName === 'TEXTAREA') return
  if (e.key === 'j') { focusIdx.value = Math.min(focusIdx.value + 1, queue.value.length - 1); e.preventDefault(); nextTick(() => document.querySelector('.img-focused')?.scrollIntoView({ block: 'nearest' })) }
  else if (e.key === 'k') { focusIdx.value = Math.max(focusIdx.value - 1, 0); e.preventDefault(); nextTick(() => document.querySelector('.img-focused')?.scrollIntoView({ block: 'nearest' })) }
  else if (e.key === 'a' && focusedItem.value && focusedItem.value.status !== 'approved') { approve(focusedItem.value.id); e.preventDefault() }
  else if (e.key === 'r' && focusedItem.value && focusedItem.value.status !== 'rejected') { startReject(focusedItem.value.id); e.preventDefault() }
}

onMounted(() => {
  fetchQueue()
  window.addEventListener('keydown', onKeydown)
})
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>
