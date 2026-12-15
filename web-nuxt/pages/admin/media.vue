<template>
  <div>
    <div class="admin-head-row">
      <div>
        <h1>Thư viện ảnh</h1>
        <p class="media-subtitle">Tất cả hình ảnh từ các địa điểm — lọc ảnh trùng lặp và thiếu nguồn ảnh</p>
      </div>
      <button type="button" class="admin-refresh" :disabled="loading" @click="fetchMedia()">
        <span :class="{ 'refresh-spin': loading }"><IconLine name="rotate-cw" /></span> Làm mới
      </button>
    </div>

    <!-- Stats -->
    <div class="stat-grid" v-if="stats">
      <div class="stat-card">
        <div class="stat-value">{{ stats.total_images }}</div>
        <div class="stat-label">Tổng ảnh</div>
      </div>
      <div class="stat-card" :class="{ 'status-warn': stats.duplicates > 0 }">
        <div class="stat-value">{{ stats.duplicates }}</div>
        <div class="stat-label">URL trùng lặp</div>
      </div>
      <div class="stat-card" :class="{ 'status-warn': stats.missing_credit > 0 }">
        <div class="stat-value">{{ stats.missing_credit }}</div>
        <div class="stat-label">Thiếu nguồn ảnh</div>
      </div>
    </div>

    <!-- Filter tabs -->
    <div class="media-tabs">
      <button v-for="f in FILTERS" :key="f.key" type="button" class="media-tab" :class="{ active: filter === f.key }" @click="setFilter(f.key)">{{ f.label }}</button>
    </div>

    <div v-if="loading" class="media-grid media-skeleton-grid">
      <div v-for="n in 12" :key="n" class="media-card media-skeleton">
        <div class="media-img-wrap media-skeleton-img"></div>
        <div class="media-card-info">
          <span class="media-skeleton-line media-skeleton-line--wide"></span>
          <span class="media-skeleton-line media-skeleton-line--short"></span>
        </div>
      </div>
    </div>
    <div v-else-if="loadError" class="admin-empty-state">
      <div class="admin-empty-state-text">Không tải được thư viện ảnh.</div>
      <button type="button" class="btn btn-secondary" @click="fetchMedia()">Thử lại</button>
    </div>
    <template v-else>

    <div v-if="!items.length" class="admin-empty-state">
      <div class="admin-empty-state-icon"><IconLine name="image" /></div>
      <div class="admin-empty-state-text">Không có ảnh nào{{ filter !== 'all' ? ' với bộ lọc này' : '' }}</div>
    </div>

    <!-- Image grid -->
    <div class="media-grid" data-admin-media-grid>
      <button v-for="{ item, descriptor, itemKey, disclosureId } in mediaRows" :key="itemKey" type="button" class="media-card" data-open-preview :aria-label="`Xem ảnh ${item.entity_name || item.entity_id}`" @click="previewItem = item">
        <div class="media-img-wrap">
          <img
            v-if="descriptor.url"
            :src="descriptor.url"
            :alt="descriptor.alt"
            :aria-describedby="disclosureId"
            width="400"
            height="300"
            loading="lazy"
            decoding="async"
            @error="onImgError"
          />
          <span v-else class="media-placeholder" aria-hidden="true"><IconLine name="image" /></span>
          <span v-if="item.usage_count > 1" class="media-dup-badge" title="Dùng cho nhiều địa điểm">{{ item.usage_count }}x</span>
        </div>
        <div class="media-card-info">
          <span class="media-entity-name">{{ item.entity_name }}</span>
          <span class="media-entity-type">{{ item.entity_type }}</span>
          <ImageDisclosure :id="disclosureId" :descriptor="descriptor" presentation="short" />
          <span v-if="item.credit" class="media-credit">{{ item.credit }}</span>
          <span v-else class="media-no-credit">Thiếu nguồn ảnh</span>
        </div>
      </button>
    </div>

    <!-- Load more -->
    <LoadMoreButton v-if="hasMore" :loading="loadingMore" :remaining="total - items.length" @load="loadMore" />

    </template>

    <!-- Preview modal -->
    <Transition name="modal-fade">
    <div v-if="previewItem" ref="mediaModalRef" class="modal-overlay show" role="dialog" aria-modal="true" :aria-label="`Xem ảnh ${previewItem.entity_name}`" @click.self="previewItem = null">
      <div class="modal admin-modal-lg" data-expanded-preview>
        <div class="media-preview-header">
          <strong>{{ previewItem.entity_name }}</strong>
          <button type="button" class="btn btn-ghost btn-sm" @click="previewItem = null">Đóng</button>
        </div>
        <img
          v-if="previewDescriptor?.url"
          :src="previewDescriptor.url"
          :alt="previewDescriptor.alt"
          :aria-describedby="mediaPreviewDisclosureId"
          class="media-preview-img"
          width="800"
          height="600"
          loading="lazy"
          decoding="async"
          @error="(event: Event) => ((event.target as HTMLImageElement).style.opacity = '.15')"
        />
        <div v-else class="media-preview-placeholder" aria-hidden="true"><IconLine name="image" /></div>
        <ImageDisclosure v-if="previewDescriptor" :id="mediaPreviewDisclosureId" :descriptor="previewDescriptor" presentation="full" />
        <div class="media-preview-meta">
          <div><strong>Địa điểm:</strong> <NuxtLink :to="`/dia-diem/${previewItem.entity_id}`" target="_blank" rel="noopener">{{ previewItem.entity_name }}</NuxtLink> ({{ previewItem.entity_type }})</div>
          <div><strong>Nguồn ảnh:</strong> {{ previewItem.credit || 'Không có' }}</div>
          <div><strong>Giấy phép:</strong> {{ previewItem.license || 'Không rõ' }}</div>
          <div v-if="previewItem.usage_count > 1"><strong>Dùng cho:</strong> {{ previewItem.usage_count }} địa điểm</div>
          <div class="media-preview-url"><strong>URL:</strong> <code>{{ previewDescriptor?.url || formatMediaValue(previewItem?.url) }}</code></div>
        </div>
        <div class="media-preview-actions">
          <NuxtLink :to="`/admin/entities?q=${encodeURIComponent(previewItem.entity_id)}`" class="btn btn-outline btn-sm">Mở địa điểm</NuxtLink>
          <button type="button" class="btn btn-danger btn-sm" :disabled="removing" @click="removeFromEntity(previewItem)">{{ removing ? 'Đang xóa…' : 'Xóa khỏi địa điểm' }}</button>
        </div>
      </div>
    </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { adminRawMediaUrl, describeAdminRawMedia } from '~/utils/adminMediaDescriptors'

definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Thư viện ảnh - Quản trị' })

const { authHeaders } = useAuth()
const { show: showToast } = useToast()
const { confirmDialog } = useConfirm()

const FILTERS = [
  { key: 'all', label: 'Tất cả' },
  { key: 'missing_credit', label: 'Thiếu nguồn ảnh' },
  { key: 'duplicate', label: 'Trùng lặp' },
] as const

interface AdminMediaItem {
  url: unknown
  entity_id: string
  entity_name: string
  entity_type: string
  credit?: string | null
  license?: string | null
  usage_count: number
}

const items = ref<AdminMediaItem[]>([])
const stats = ref<any>(null)
const total = ref(0)
const page = ref(1)
const loading = ref(true)
const loadError = ref(false)
const filter = ref('all')
const previewItem = ref<AdminMediaItem | null>(null)
const mediaModalRef = ref<HTMLElement | null>(null)
const mediaModalOpen = computed(() => !!previewItem.value)
useModalA11y(mediaModalOpen, mediaModalRef, { onClose: () => { previewItem.value = null } })
const removing = ref(false)

function mediaDescriptor(item: AdminMediaItem) {
  return describeAdminRawMedia({
    url: item.url,
    entity_name: item.entity_name,
    credit: item.credit,
  })
}

function mediaToken(value: unknown): string {
  return String(value || 'image').replace(/[^A-Za-z0-9_-]+/g, '-').replace(/^-+|-+$/g, '') || 'image'
}

function mediaItemKey(item: AdminMediaItem, index: number): string {
  return `${mediaToken(item.entity_id)}-${mediaToken(item.url)}-${index}`
}

function mediaDisclosureId(item: AdminMediaItem, index: number): string {
  return `admin-media-card-${mediaToken(item.entity_id)}-${index}-disclosure`
}

const previewDescriptor = computed(() => previewItem.value ? mediaDescriptor(previewItem.value) : null)
const mediaPreviewDisclosureId = computed(() => `admin-media-preview-${mediaToken(previewItem.value?.entity_id)}-disclosure`)
const mediaRows = computed(() => items.value.map((item, index) => ({
  item,
  descriptor: mediaDescriptor(item),
  itemKey: mediaItemKey(item, index),
  disclosureId: mediaDisclosureId(item, index),
})))

function formatMediaValue(value: unknown): string {
  if (typeof value === 'string') return value
  try {
    return JSON.stringify(value)
  } catch {
    return String(value ?? '')
  }
}

const hasMore = computed(() => items.value.length < total.value)

const loadingMore = ref(false)
async function fetchMedia(append = false) {
  if (append) loadingMore.value = true
  else loading.value = true
  if (!append) loadError.value = false
  try {
    const res = await $fetch<any>(`/admin-api/media?page=${page.value}&limit=50&filter=${filter.value}`, { headers: authHeaders() })
    items.value = append ? [...items.value, ...(res.items || [])] : (res.items || [])
    total.value = res.total || 0
    stats.value = res.stats || null
  } catch { if (!append) loadError.value = true; showToast('Không thể tải thư viện ảnh', 'error') }
  loading.value = false
  loadingMore.value = false
}

function setFilter(f: string) {
  if (filter.value === f) return
  filter.value = f
  page.value = 1
  fetchMedia()
}

function loadMore() { if (loadingMore.value) return; page.value++; fetchMedia(true) }

function onImgError(e: Event) {
  const img = e.target as HTMLImageElement
  img.style.opacity = '0.3'
}

async function removeFromEntity(item: AdminMediaItem) {
  const targetUrl = adminRawMediaUrl(item.url)
  if (!item.entity_id || !targetUrl) return
  if (!await confirmDialog('Xóa ảnh này khỏi mục dữ liệu?', { danger: true })) return
  removing.value = true
  try {
    const entity = await $fetch<any>(`/admin-api/entities/${item.entity_id}`, { headers: authHeaders() })
    const images: unknown[] = Array.isArray(entity.images) ? entity.images : []
    const idx = images.findIndex(candidate => adminRawMediaUrl(candidate) === targetUrl)
    if (idx === -1) { showToast('Không tìm thấy ảnh trong mục dữ liệu', 'error'); return }
    await $fetch(`/admin-api/entities/${item.entity_id}/images/${idx}`, { method: 'DELETE', headers: authHeaders() })
    items.value = items.value.filter(candidate => !(adminRawMediaUrl(candidate.url) === targetUrl && candidate.entity_id === item.entity_id))
    total.value = Math.max(0, total.value - 1)
    previewItem.value = null
    showToast('Đã xóa ảnh khỏi mục dữ liệu', 'success')
  } catch { showToast('Lỗi khi xóa ảnh', 'error') } finally {
    removing.value = false
  }
}

onMounted(fetchMedia)
</script>

<style scoped>
.media-subtitle { font-size: .82rem; color: var(--muted); margin-top: 2px; }

/* Skeleton loading */
@keyframes media-shimmer {
  0% { background-position: -200px 0; }
  100% { background-position: 200px 0; }
}
.media-skeleton-img {
  aspect-ratio: 4/3; border-radius: var(--radius-surface);
  background: linear-gradient(90deg, rgba(var(--black-rgb),.06) 25%, rgba(var(--black-rgb),.1) 50%, rgba(var(--black-rgb),.06) 75%);
  background-size: 400px 100%;
  animation: media-shimmer 1.4s ease infinite;
}
.media-skeleton-line {
  display: block; height: 10px; border-radius: calc(var(--radius-control) / 2); margin-top: 6px;
  background: linear-gradient(90deg, rgba(var(--black-rgb),.06) 25%, rgba(var(--black-rgb),.1) 50%, rgba(var(--black-rgb),.06) 75%);
  background-size: 400px 100%;
  animation: media-shimmer 1.4s ease infinite;
}
.dark .media-skeleton-img,
.dark .media-skeleton-line {
  background: linear-gradient(90deg, rgba(var(--white-rgb),.06) 25%, rgba(var(--white-rgb),.1) 50%, rgba(var(--white-rgb),.06) 75%);
  background-size: 400px 100%;
}
.media-tabs { display: flex; gap: var(--space-2); margin-bottom: var(--space-5); }
.media-tab {
  padding: 7px 14px; border-radius: var(--radius-full); border: .5px solid var(--line);
  background: var(--bg); color: var(--muted); font-size: .82rem; font-weight: 500; cursor: pointer;
  transition: background .2s, color .2s;
}
.media-tab:hover { border-color: var(--color-action); color: var(--ink); }
.media-tab:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.media-tab.active { background: var(--color-action); color: var(--color-on-action, var(--white)); border-color: var(--color-action); }

.media-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: var(--space-3);
}
.media-card {
  background: var(--card, var(--bg)); border: 1px solid var(--line); border-radius: var(--radius-surface);
  overflow: hidden; cursor: pointer; transition: box-shadow .2s, transform .15s;
  padding: 0; font: inherit; text-align: left; color: inherit;
}
.media-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }
.media-card:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.media-img-wrap { position: relative; aspect-ratio: 4/3; background: var(--bg-alt); overflow: hidden; }
.media-img-wrap img { width: 100%; height: 100%; object-fit: cover; }
.media-placeholder,
.media-preview-placeholder { display: grid; place-items: center; width: 100%; min-height: 100%; color: var(--muted); font-size: 2rem; }
.media-dup-badge {
  position: absolute; top: 6px; right: 6px; padding: 2px 8px; border-radius: var(--radius-full);
  background: rgba(var(--warning-rgb),.9); color: var(--text-on-dark, var(--white)); font-size: .7rem; font-weight: 700;
}
.media-card-info { padding: var(--space-2) 10px; display: flex; flex-direction: column; gap: 2px; }
.media-entity-name { font-weight: 600; font-size: .82rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.media-entity-type { font-size: .72rem; color: var(--muted); text-transform: uppercase; }
.media-credit { font-size: .72rem; color: var(--color-brand); }
.media-no-credit { font-size: .72rem; color: var(--warning); font-style: italic; }


.media-preview-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: var(--space-3); }
.media-preview-img { width: 100%; height: auto; max-height: 60vh; max-height: 60dvh; object-fit: contain; border-radius: var(--radius-control); background: var(--bg-alt); margin-bottom: var(--space-3); }
.media-preview-meta { font-size: .85rem; line-height: 1.8; }
.media-preview-meta a { display: inline-flex; align-items: center; min-height: 24px; }
@media (pointer: coarse) {
  .media-preview-meta a { min-height: 44px; }
}
.media-preview-url { word-break: break-all; }
.media-preview-url code { font-size: .75rem; background: var(--bg-alt); padding: 2px 6px; border-radius: calc(var(--radius-control) / 2); }
.media-preview-actions { display: flex; gap: var(--space-2); margin-top: var(--space-3); padding-top: var(--space-3); border-top: .5px solid var(--line); }

.stat-card.status-warn {
  border-color: color-mix(in srgb, var(--warning) 40%, var(--line));
  background: color-mix(in srgb, var(--warning) 4%, var(--bg));
}
.dark .media-card { background: var(--card); border-color: rgba(var(--white-rgb),.06); }
.dark .media-tab { background: var(--card); border-color: rgba(var(--white-rgb),.06); }
.media-skeleton-line--wide { width: 70%; }
.media-skeleton-line--short { width: 40%; }
@media (max-width: 640px) { .media-grid { grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); } }
@media (prefers-reduced-motion: reduce) { .media-card:hover { transform: none; } .media-skeleton-img, .media-skeleton-line { animation: none; } }
</style>
