<template>
  <div class="admin-page-thong-ke">
    <div class="admin-head-row">
      <div>
        <h1>Thống kê và phân tích</h1>
        <p class="tk-subtitle">Người dùng hỏi gì, dữ liệu còn thiếu ở đâu và chi phí vận hành AI</p>
      </div>
      <div class="tk-head-actions">
        <button type="button" class="btn btn-outline btn-sm" :disabled="loading || !data.popular" @click="exportCSV"><IconLine name="download" /> Xuất CSV</button>
        <button type="button" class="admin-refresh" :disabled="loading" @click="fetchData">
          <span :class="{ 'refresh-spin': loading }"><IconLine name="rotate-cw" /></span> Làm mới
        </button>
      </div>
    </div>

    <!-- Date range filter -->
    <div class="tk-range-chips" role="group" aria-label="Khoảng thời gian">
      <button v-for="r in RANGES" :key="r.days" type="button" class="tk-chip" :class="{ active: rangeDays === r.days }" @click="setRange(r.days)">{{ r.label }}</button>
    </div>

    <!-- Skeleton placeholders while loading (replaces flash of empty spinner) -->
    <div v-if="loading" role="status" aria-label="Đang tải thống kê">
      <div class="tk-skeleton" aria-hidden="true">
        <div class="stat-grid">
          <div v-for="n in 4" :key="'sk-card-' + n" class="tk-sk-card" :style="{ animationDelay: (n * 80) + 'ms' }"></div>
        </div>
        <div class="tk-panels">
          <div v-for="n in 3" :key="'sk-panel-' + n" class="tk-sk-panel" :style="{ animationDelay: (n * 100) + 'ms' }"></div>
        </div>
      </div>
    </div>
    <div v-else-if="loadError" class="admin-empty">
      <p>Không tải được thống kê.</p>
      <button type="button" class="btn btn-secondary" @click="fetchData">Thử lại</button>
    </div>
    <template v-else>

    <!-- Summary cards -->
    <div class="stat-grid">
      <div class="stat-card">
        <div class="stat-icon si-blue"><IconLine name="message" /></div>
        <div class="tk-stat-body">
          <div class="stat-value">{{ data.summary?.total_queries ?? '—' }}</div>
          <div class="stat-label">Tổng truy vấn</div>
        </div>
        <svg v-if="sparkPoints.length > 1" class="tk-spark" viewBox="0 0 80 24" preserveAspectRatio="none" role="img" aria-label="Xu hướng truy vấn 30 ngày"><title>Xu hướng 30 ngày</title><polyline :points="sparkPoints" fill="none" stroke="rgb(var(--blue-rgb))" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /></svg>
      </div>
      <div class="stat-card">
        <div class="stat-icon si-purple"><IconLine name="bulb" /></div>
        <div class="tk-stat-body">
          <div class="stat-value">{{ data.summary?.unique_queries ?? '—' }}</div>
          <div class="stat-label">Truy vấn khác nhau</div>
        </div>
      </div>
      <div class="stat-card" :class="{ 'status-warn': (data.gaps || []).length > 5 }">
        <div class="stat-icon si-orange"><IconLine name="chart" /></div>
        <div class="tk-stat-body">
          <div class="stat-value">{{ (data.gaps || []).length }}</div>
          <div class="stat-label">Khoảng trống dữ liệu</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon si-green"><IconLine name="tag" /></div>
        <div class="tk-stat-body">
          <div class="stat-value">
            {{ costTotal }}
            <span v-if="costScope" class="tk-cost-scope">{{ costScope }}</span>
          </div>
          <div class="stat-label">Chi phí (ước)</div>
        </div>
      </div>
    </div>

    <!-- Three-column panels -->
    <section class="tk-section" aria-label="Phân tích chi tiết">
    <h2 class="tk-section-title">Phân tích chi tiết</h2>
    <div class="tk-panels">
      <section class="tk-panel">
        <div class="tk-panel-head">
          <h3>Câu hỏi phổ biến</h3>
          <span class="tk-count-badge" v-if="(data.popular || []).length">{{ (data.popular || []).length }}</span>
        </div>
        <ol v-if="(data.popular || []).length" class="tk-list">
          <li v-for="(it, i) in data.popular" :key="i">
            <div class="tk-bar-bg" :style="{ width: barPct(it, data.popular) + '%' }"></div>
            <span class="tk-rank">{{ i + 1 }}</span>
            <span class="tk-query">{{ label(it) }}</span>
            <span class="tk-hits">{{ count(it) }}</span>
          </li>
        </ol>
        <div v-else class="tk-empty">
          <span class="tk-empty-icon"><IconLine name="message" /></span>
          <span>Chưa có dữ liệu truy vấn.</span>
        </div>
      </section>

      <section class="tk-panel">
        <div class="tk-panel-head">
          <h3>Chưa có dữ liệu trả lời</h3>
          <span class="tk-count-badge tk-count-warn" v-if="(data.gaps || []).length">{{ (data.gaps || []).length }}</span>
        </div>
        <ol v-if="(data.gaps || []).length" class="tk-list">
          <li v-for="(it, i) in data.gaps" :key="i">
            <div class="tk-bar-bg tk-bar-warn" :style="{ width: barPct(it, data.gaps) + '%' }"></div>
            <span class="tk-rank">{{ i + 1 }}</span>
            <span class="tk-query">{{ label(it) }}</span>
            <span class="tk-hits">{{ count(it) }}</span>
            <NuxtLink :to="`/admin/entities?q=${encodeURIComponent(String(label(it)))}`" class="tk-gap-action" title="Tìm mục dữ liệu" aria-label="Tìm mục dữ liệu"><IconLine name="search" aria-hidden="true" /></NuxtLink>
            <NuxtLink to="/admin/entities?create=1" class="tk-gap-action" title="Tạo mục dữ liệu mới" aria-label="Tạo mục dữ liệu mới"><IconLine name="plus" aria-hidden="true" /></NuxtLink>
          </li>
        </ol>
        <div v-else class="tk-empty tk-empty-ok">
          <span class="tk-empty-icon"><IconLine name="check-circle" /></span>
          <span>Không có khoảng trống dữ liệu.</span>
        </div>
      </section>

      <section class="tk-panel">
        <div class="tk-panel-head">
          <h3>Mục dữ liệu được xem nhiều</h3>
          <span class="tk-count-badge" v-if="(data.top_entities || []).length">{{ (data.top_entities || []).length }}</span>
        </div>
        <ol v-if="(data.top_entities || []).length" class="tk-list">
          <li v-for="(it, i) in data.top_entities" :key="i">
            <div class="tk-bar-bg tk-bar-green" :style="{ width: barPct(it, data.top_entities) + '%' }"></div>
            <span class="tk-rank">{{ i + 1 }}</span>
            <span class="tk-query">{{ it.name || it.id || label(it) }}</span>
            <span class="tk-hits">{{ count(it) }}</span>
          </li>
        </ol>
        <div v-else class="tk-empty">
          <span class="tk-empty-icon"><IconLine name="pin" /></span>
          <span>Chưa có dữ liệu lượt xem.</span>
        </div>
      </section>
    </div>
    </section>

    </template>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Thống kê - Quản trị' })

const { authHeaders } = useAuth()
const { show: showToast } = useToast()

interface AnalyticsDatum {
  query?: string
  q?: string
  name?: string
  id?: string
  count?: number
  hits?: number
  n?: number
}

interface AnalyticsOverview {
  summary?: {
    total_queries?: number
    unique_queries?: number
  }
  popular?: AnalyticsDatum[]
  gaps?: AnalyticsDatum[]
  top_entities?: AnalyticsDatum[]
  daily?: Array<{ queries?: number }>
  costs?: {
    available?: boolean
    total_cost?: number | string
    total?: number | string
    monthly?: { spent?: number | string }
    daily?: { spent?: number | string }
  }
}

const data = ref<AnalyticsOverview>({})
const loading = ref(true)
const loadError = ref(false)

const RANGES = [
  { days: 7, label: '7 ngày' },
  { days: 30, label: '30 ngày' },
  { days: 90, label: '90 ngày' },
  { days: 0, label: 'Tất cả' },
] as const
const rangeDays = ref(0)

function setRange(days: number) {
  rangeDays.value = days
  fetchData()
}

const sparkPoints = computed(() => {
  const daily = (data.value.daily || []).toReversed()
  if (daily.length < 2) return ''
  const vals = daily.map(d => d.queries || 0)
  const max = Math.max(...vals, 1)
  const w = 80, h = 24
  return vals.map((v, i) => `${((i / (vals.length - 1)) * w).toFixed(1)},${(h - (v / max) * (h - 2) - 1).toFixed(1)}`).join(' ')
})

function label(it: AnalyticsDatum) { return it.query ?? it.q ?? it.name ?? String(it) }
function count(it: AnalyticsDatum) { return it.count ?? it.hits ?? it.n ?? '' }
function barPct(it: AnalyticsDatum, list?: AnalyticsDatum[]) {
  const arr = list || []
  const max = Math.max(...arr.map(x => Number(count(x)) || 0), 1)
  return Math.round(((Number(count(it)) || 0) / max) * 100)
}

const costTotal = computed(() => {
  const c = data.value.costs || {}
  if (c.available === false) return '—'
  const v = c.total_cost ?? c.total ?? c.monthly?.spent ?? c.daily?.spent
  return v != null ? (typeof v === 'number' ? v.toLocaleString('vi-VN') : v) : '—'
})

// Scope label for the cost card — derived from which field supplied the value (no extra backend data)
const costScope = computed(() => {
  const c = data.value.costs || {}
  if (c.available === false) return ''
  if (c.total_cost != null || c.total != null) return ''
  if ((c.monthly as Record<string, unknown>)?.spent != null) return 'tháng'
  if ((c.daily as Record<string, unknown>)?.spent != null) return 'ngày'
  return ''
})

async function fetchData() {
  loading.value = true
  loadError.value = false
  try {
    const params = rangeDays.value ? `?days=${rangeDays.value}` : ''
    data.value = await $fetch<AnalyticsOverview>(`/admin-api/analytics-overview${params}`, { headers: authHeaders() })
  } catch (e: unknown) {
    loadError.value = true
    showToast(getErrorDetail(e, 'Không thể tải thống kê'), 'error')
  } finally {
    loading.value = false
  }
}

function exportCSV() {
  const rows: string[][] = [['Danh mục', 'Truy vấn/Mục dữ liệu', 'Lượt']]
  for (const it of data.value.popular || [])
    rows.push(['Phổ biến', String(label(it)), String(count(it))])
  for (const it of data.value.gaps || [])
    rows.push(['Khoảng trống dữ liệu', String(label(it)), String(count(it))])
  for (const it of data.value.top_entities || [])
    rows.push(['Mục dữ liệu', String(label(it)), String(count(it))])
  const csv = rows.map(r => r.map(c => `"${c.replace(/"/g, '""')}"`).join(',')).join('\n')
  downloadBlob(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' }), `analytics-${new Date().toISOString().slice(0, 10)}.csv`)
}

onMounted(fetchData)
</script>
