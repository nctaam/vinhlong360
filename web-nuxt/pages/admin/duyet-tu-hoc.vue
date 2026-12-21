<template>
  <div class="admin-page-duyet-tu-hoc">
    <div class="admin-head-row">
      <div>
        <h1>Duyệt tự học và tiện ích</h1>
        <p class="dth-subtitle">Duyệt mục dữ liệu tự học chờ xác nhận và công cụ dữ liệu</p>
      </div>
      <button type="button" class="admin-refresh" :disabled="loading" @click="loadProvisional()"><span :class="{ 'refresh-spin': loading }"><IconLine name="rotate-cw" /></span> Làm mới</button>
    </div>

    <!-- 1) Provisional review -->
    <div class="dth-section">
      <div class="dth-section-head">
        <h2 class="admin-section-title">Mục tự học chờ duyệt</h2>
        <span v-if="provisional.length" class="dth-count-badge dth-count-warn" role="status" :aria-label="`${provisional.length} mục chờ duyệt`">{{ provisional.length }}</span>
      </div>

      <div v-if="loading" class="admin-loading" role="status" aria-label="Đang tải danh sách tự học"><div class="spinner"></div></div>
      <div v-else-if="loadError" class="admin-empty">
        <p>Không tải được danh sách mục tự học.</p>
        <button type="button" class="btn btn-secondary" @click="loadProvisional()">Thử lại</button>
      </div>
      <template v-else>
        <div v-if="!provisional.length" class="dth-empty">
          <span class="dth-empty-icon"><IconLine name="check-circle" /></span>
          <p>Tất cả mục tự học đã được duyệt.</p>
          <small class="admin-muted">Quay lại kiểm tra sau, hoặc tải nguồn dữ liệu để xem thống kê.</small>
        </div>
        <div v-else class="dth-review-list" role="region" aria-label="Mục tự học chờ duyệt">
          <article
            v-for="{ review: e, imageRows, placeholder } in provisionalRows"
            :key="e.id"
            class="dth-review-card"
            :aria-labelledby="`review-title-${e.id}`"
            :aria-busy="acting === e.id"
          >
            <header class="dth-review-head">
              <div>
                <h3 :id="`review-title-${e.id}`">{{ e.entity.name || e.id }}</h3>
                <code>{{ e.id }}</code>
              </div>
              <div class="dth-review-badges">
                <span v-if="e.entity.type" class="dth-type-badge">{{ e.entity.type }}</span>
                <span
                  v-if="typeof e.entity.confidence === 'number'"
                  class="dth-conf-badge"
                  :class="e.entity.confidence >= 0.7 ? 'dth-conf-high' : 'dth-conf-low'"
                >{{ Math.round(e.entity.confidence * 100) }}%</span>
              </div>
            </header>

            <section v-if="e.entity.summary" class="dth-review-section" aria-label="Tóm tắt đầy đủ">
              <h4>Tóm tắt</h4>
              <p class="dth-summary">{{ e.entity.summary }}</p>
            </section>

            <dl class="dth-field-grid">
              <div>
                <dt>Địa chỉ</dt>
                <dd>{{ e.entity.address || '—' }}</dd>
              </div>
              <div>
                <dt>Khu vực</dt>
                <dd>{{ e.entity.area || '—' }}</dd>
              </div>
              <div>
                <dt>Mã địa bàn</dt>
                <dd>{{ e.entity.placeId || '—' }}</dd>
              </div>
              <div>
                <dt>Thời điểm học</dt>
                <dd>{{ e.entity.learned_at || '—' }}</dd>
              </div>
            </dl>

            <div class="dth-inspection-grid">
              <section class="dth-review-section">
                <h4>Nguồn</h4>
                <pre>{{ formatInspectable(e.entity.source) }}</pre>
              </section>
              <section class="dth-review-section">
                <h4>Tọa độ</h4>
                <pre>{{ formatInspectable(coordinateValue(e.entity)) }}</pre>
              </section>
              <section class="dth-review-section">
                <h4>Thuộc tính</h4>
                <pre>{{ formatInspectable(e.entity.attributes) }}</pre>
              </section>
            </div>

            <section class="dth-review-section" data-self-learning-inspector>
              <h4>Hình ảnh</h4>
              <ul v-if="imageRows.length" class="dth-image-list">
                <li v-for="row in imageRows" :key="`${e.id}-image-${row.index}`" data-provisional-image-row>
                  <template v-if="row.descriptor?.url">
                    <a
                      :href="row.descriptor.url"
                      :aria-describedby="provisionalDisclosureId(e.id, row.index)"
                      target="_blank"
                      rel="noopener noreferrer"
                      data-provisional-image-link
                    >{{ row.descriptor.url }}</a>
                    <ImageDisclosure
                      :id="provisionalDisclosureId(e.id, row.index)"
                      :descriptor="row.descriptor"
                      presentation="full"
                    />
                  </template>
                  <pre v-else>{{ formatInspectable(row.raw) }}</pre>
                </li>
              </ul>
              <span v-else class="dth-image-placeholder">
                <span class="admin-muted">—</span>
                <ImageDisclosure :descriptor="placeholder" presentation="full" />
              </span>
            </section>

            <details class="dth-snapshot" @toggle="onSnapshotToggle(e.id, $event)">
              <summary>Toàn bộ snapshot đã xem xét</summary>
              <pre v-if="expandedSnapshots.has(e.id)">{{ JSON.stringify(e.entity, null, 2) }}</pre>
            </details>

            <footer class="dth-review-actions">
              <button type="button" class="btn-success" :disabled="acting === e.id" @click="approve(e)">
                {{ acting === e.id ? '…' : 'Duyệt' }}
              </button>
              <button type="button" class="btn-danger" :disabled="acting === e.id" @click="reject(e)">Từ chối</button>
            </footer>
          </article>
        </div>
      </template>
    </div>

    <!-- 2) Tiện ích -->
    <div class="dth-section">
      <h2 class="admin-section-title">Tiện ích dữ liệu</h2>
      <div class="dth-tools-grid">
        <button type="button" class="dth-tool-card" :disabled="exporting" @click="exportJson">
          <span v-if="exporting" class="dth-tool-spinner" aria-hidden="true"></span>
          <span v-else class="dth-tool-icon"><IconLine name="archive" /></span>
          <span class="dth-tool-label">{{ exporting ? 'Đang xuất…' : 'Xuất bản sao JSON' }}</span>
          <small>Tải tệp sao lưu dữ liệu (.json)</small>
        </button>
        <button type="button" class="dth-tool-card" :disabled="loadingSources" @click="loadSources">
          <span v-if="loadingSources" class="dth-tool-spinner" aria-hidden="true"></span>
          <span v-else class="dth-tool-icon"><IconLine name="book" /></span>
          <span class="dth-tool-label">{{ loadingSources ? 'Đang tải…' : 'Xem nguồn dữ liệu' }}</span>
          <small>Thống kê theo nguồn</small>
        </button>
      </div>

      <div v-if="sources.length" class="dth-sources">
        <div class="admin-table-wrap" role="region" tabindex="0" aria-label="Bảng đề xuất tự học">
          <table class="admin-table" aria-label="Nguồn dữ liệu tự học">
            <thead><tr><th scope="col">Nguồn</th><th scope="col">Số mục dữ liệu</th><th scope="col">URL mẫu</th></tr></thead>
            <tbody>
              <tr v-for="s in sources" :key="s.title">
                <td><strong>{{ s.title }}</strong></td>
                <td><span class="dth-source-count" :aria-label="`${s.count} mục`">{{ s.count }}</span></td>
                <td class="admin-td-muted"><small>{{ s.sample_url || '—' }}</small></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ImageDescriptor } from '~/types/image'
import { describeEntityImages, describeEntityPlaceholder, normalizeEntityEditorialUpload } from '~/utils/imageDescriptors'

definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Duyệt tự học - Quản trị' })
const { authHeaders } = useAuth()
const { show: showToast } = useToast()
const { confirmDialog } = useConfirm()

interface DataSourceSummary {
  title: string
  count: number
  sample_url?: string
}

interface ProvisionalEntitySnapshot extends Record<string, unknown> {
  id: string
  name?: string
  type?: string
  summary?: string
  confidence?: number
  source?: unknown
  coordinates?: unknown
  coords?: unknown
  images?: unknown
  attributes?: unknown
  address?: string
  area?: string
  placeId?: string
  learned_at?: string
}

interface ProvisionalReview {
  id: string
  review_token: string
  entity: ProvisionalEntitySnapshot
}

interface ProvisionalListResponse {
  provisional?: ProvisionalReview[]
}

const provisional = ref<ProvisionalReview[]>([])
const sources = ref<DataSourceSummary[]>([])
const exporting = ref(false)
const loading = ref(true)
const loadError = ref(false)
const acting = ref<string | null>(null)
const loadingSources = ref(false)
const expandedSnapshots = ref(new Set<string>())
const provisionalRows = computed(() => provisional.value.map(review => ({
  review,
  imageRows: provisionalImageRows(review.entity),
  placeholder: describeEntityPlaceholder(review.entity),
})))

async function loadProvisional(preserveCurrent = false) {
  if (!preserveCurrent) {
    loading.value = true
    loadError.value = false
  }
  try {
    const r = await $fetch<ProvisionalListResponse>('/admin-api/provisional', { headers: authHeaders() })
    provisional.value = r.provisional || []
  } catch {
    if (!preserveCurrent) loadError.value = true
    showToast('Không thể tải danh sách mục tự học', 'error')
  } finally {
    if (!preserveCurrent) loading.value = false
  }
}
async function approve(e: ProvisionalReview) {
  const name = e.entity.name || e.id
  if (!await confirmDialog(`Duyệt "${name}" vào hệ thống?`)) return
  acting.value = e.id
  try {
    await $fetch(`/admin-api/provisional/${e.id}/approve`, {
      method: 'POST',
      headers: authHeaders(),
      body: { review_token: e.review_token },
    })
    provisional.value = provisional.value.filter(x => x.id !== e.id)
    showToast(`Đã duyệt ${name}`, 'success')
  } catch (err: unknown) {
    if (getStatusCode(err) === 409 && getErrorDetail(err) === 'stale_review') {
      showToast('Dữ liệu đã thay đổi. Vui lòng xem lại bản chụp dữ liệu mới trước khi duyệt.', 'error')
      await loadProvisional(true)
    } else {
      showToast(getErrorDetail(err, 'Duyệt lỗi'), 'error')
    }
  } finally {
    acting.value = null
  }
}
async function reject(e: ProvisionalReview) {
  const name = e.entity.name || e.id
  if (!await confirmDialog(`Từ chối + xóa "${name}"?`, { danger: true })) return
  acting.value = e.id
  try {
    await $fetch(`/admin-api/provisional/${e.id}/reject`, { method: 'POST', headers: authHeaders() })
    provisional.value = provisional.value.filter(x => x.id !== e.id)
    showToast('Đã từ chối', 'success')
  } catch (err: unknown) { showToast(getErrorDetail(err, 'Từ chối lỗi'), 'error') }
  acting.value = null
}

function formatInspectable(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—'
  if (typeof value === 'string') return value
  try {
    return JSON.stringify(value, null, 2)
  } catch {
    return String(value)
  }
}

function coordinateValue(entity: ProvisionalEntitySnapshot): unknown {
  return entity.coordinates ?? entity.coords
}

function imageValues(value: unknown): unknown[] {
  if (value === null || value === undefined) return []
  return Array.isArray(value) ? value : [value]
}

function provisionalImageDescriptor(entity: ProvisionalEntitySnapshot, value: unknown): Readonly<ImageDescriptor> | null {
  const described = value && typeof value === 'object' && !Array.isArray(value)
    ? describeEntityImages({ ...entity, image_descriptor: value })[0]
    : describeEntityImages({ ...entity, images: [value] })[0]
  if (!described) return null
  try {
    return normalizeEntityEditorialUpload(described)
  } catch {
    return null
  }
}

function provisionalImageRows(entity: ProvisionalEntitySnapshot) {
  return imageValues(entity.images).map((raw, index) => ({
    raw,
    index,
    descriptor: provisionalImageDescriptor(entity, raw),
  }))
}

function provisionalDisclosureId(entityId: string, index: number): string {
  const token = entityId.replace(/[^A-Za-z0-9_-]+/g, '-').replace(/^-+|-+$/g, '') || 'entity'
  return `admin-provisional-${token}-${index}-disclosure`
}

function onSnapshotToggle(entityId: string, event: Event) {
  const next = new Set(expandedSnapshots.value)
  if ((event.currentTarget as HTMLDetailsElement).open) next.add(entityId)
  else next.delete(entityId)
  expandedSnapshots.value = next
}

async function loadSources() {
  loadingSources.value = true
  try {
    const r = await $fetch<{ sources?: Record<string, Omit<DataSourceSummary, 'title'>> }>('/admin-api/sources', { headers: authHeaders() })
    sources.value = Object.entries(r.sources || {})
      .map(([title, v]) => ({ title, count: Number(v.count) || 0, sample_url: v.sample_url }))
      .sort((a, b) => b.count - a.count)
  } catch { showToast('Tải nguồn lỗi', 'error') }
  loadingSources.value = false
}

async function exportJson() {
  exporting.value = true
  try {
    const data = await $fetch<Record<string, unknown>>('/admin-api/export', { method: 'POST', headers: authHeaders() })
    downloadBlob(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }), `vinhlong360-export-${new Date().toISOString().slice(0, 10)}.json`)
  } catch { showToast('Xuất dữ liệu lỗi', 'error') }
  exporting.value = false
}

onMounted(loadProvisional)
</script>
