<template>
  <div class="admin-page-ai">
    <div class="admin-head-row">
      <div>
        <h1>Trợ lý tri thức AI</h1>
        <p class="ai-subtitle">Giám sát mô hình ngôn ngữ, bộ nhớ đệm, chi phí và các phân hệ</p>
      </div>
      <button type="button" class="admin-refresh" :disabled="refreshing" @click="refreshAll"><span :class="{ 'refresh-spin': refreshing }" aria-hidden="true"><IconLine name="rotate-cw" /></span> Làm mới</button>
    </div>

    <div v-if="!health && !healthError" class="admin-loading" role="status" aria-label="Đang tải trạng thái trợ lý AI"><div class="spinner"></div></div>
    <div v-else-if="!health && healthError" class="admin-empty">
      <p>Không kết nối được trợ lý tri thức AI.</p>
      <button type="button" class="btn btn-secondary" @click="refreshAll">Thử lại</button>
    </div>
    <template v-else>

    <!-- Health Status -->
    <div class="stat-grid">
      <div class="stat-card">
        <div class="stat-icon" :style="{ background: statusBg, color: statusColor }" aria-hidden="true"><IconLine name="zap" /></div>
        <div>
          <div class="stat-value" :style="{ color: statusColor }">{{ health?.status || '—' }}</div>
          <div class="stat-label">Trạng thái</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon si-blue" aria-hidden="true"><IconLine name="send" /></div>
        <div>
          <div class="stat-value">{{ health?.version || '—' }}</div>
          <div class="stat-label">Phiên bản</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon si-purple" aria-hidden="true"><IconLine name="cpu" /></div>
        <div>
          <div class="stat-value ai-model-val">{{ health?.model || health?.llm_api || '—' }}</div>
          <div class="stat-label">Mô hình AI</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon si-orange" aria-hidden="true"><IconLine name="clock" /></div>
        <div>
          <div class="stat-value">{{ uptime }}</div>
          <div class="stat-label">Thời gian chạy</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon si-green" aria-hidden="true"><IconLine name="globe" /></div>
        <div>
          <div class="stat-value">{{ health?.entities || '—' }}</div>
          <div class="stat-label">Mục tri thức</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon si-teal" aria-hidden="true"><IconLine name="database" /></div>
        <div>
          <div class="stat-value">{{ health?.memory_mb || '—' }} MB</div>
          <div class="stat-label">Bộ nhớ</div>
        </div>
      </div>
    </div>

    <!-- Cache Stats -->
    <div v-if="health?.cache" class="ai-section">
      <h2 class="admin-section-title">Bộ nhớ đệm</h2>
      <div class="ai-cache-row">
        <div class="ai-ring-wrap">
          <svg class="ai-ring" viewBox="0 0 80 80" aria-hidden="true">
            <circle cx="40" cy="40" r="32" fill="none" stroke="var(--line)" stroke-width="8" opacity=".15" />
            <circle cx="40" cy="40" r="32" fill="none"
              :stroke="hitRate >= 70 ? 'rgb(var(--success-rgb))' : hitRate >= 40 ? 'rgb(var(--color-warning-rgb))' : 'var(--cat-dish-accent)'"
              stroke-width="8" stroke-linecap="round"
              :stroke-dasharray="`${hitRate * 2.01} 201`"
              stroke-dashoffset="50.3"
              class="ai-ring-fill"
            />
          </svg>
          <div class="ai-ring-center">
            <span class="ai-ring-val" :style="{ color: hitRate >= 70 ? 'var(--success)' : hitRate >= 40 ? 'var(--warning)' : 'var(--danger)' }">{{ hitRate }}%</span>
            <span class="ai-ring-lbl">tỉ lệ trúng</span>
          </div>
        </div>
        <div class="ai-metrics ai-metrics-col">
          <div class="ai-metric">
            <span class="ai-metric-val">{{ health.cache.size || 0 }}</span>
            <span class="ai-metric-lbl">Mục lưu</span>
          </div>
          <div class="ai-metric">
            <span class="ai-metric-val ai-metric-val--success">{{ health.cache.hits || 0 }}</span>
            <span class="ai-metric-lbl">Trúng đệm</span>
          </div>
          <div class="ai-metric">
            <span class="ai-metric-val ai-metric-val--danger">{{ health.cache.misses || 0 }}</span>
            <span class="ai-metric-lbl">Trượt đệm</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Data Quality -->
    <div v-if="health?.data_quality" class="ai-section">
      <h2 class="admin-section-title">Chất lượng dữ liệu</h2>
      <div class="ai-dq-row">
        <div class="ai-dq-bar-wrap">
          <div class="ai-dq-bar-label">
            <span>Độ phủ dữ liệu</span>
            <span class="ai-dq-bar-pct" :style="{ color: dataQualityCoverage >= 80 ? 'var(--success)' : 'var(--warning)' }">{{ dataQualityCoverage }}%</span>
          </div>
          <div class="ai-dq-track">
            <div class="ai-dq-fill" :style="{ width: dataQualityCoverage + '%', background: dataQualityCoverage >= 80 ? 'var(--success)' : 'var(--warning)' }"></div>
          </div>
        </div>
        <div class="ai-metric">
          <span class="ai-metric-val">{{ missingSummary }}</span>
          <span class="ai-metric-lbl">Thiếu tóm tắt</span>
        </div>
      </div>
    </div>

    <!-- Response Times -->
    <div v-if="health?.response_times" class="ai-section">
      <h2 class="admin-section-title">Thời gian phản hồi</h2>
      <div class="ai-metrics">
        <div class="ai-metric">
          <span class="ai-metric-val" :style="{ color: rtColor(health.response_times.avg_ms) }">
            <span class="ai-rt-dot" :style="{ background: rtColor(health.response_times.avg_ms) }" aria-hidden="true"></span>{{ health.response_times.avg_ms || 0 }}<small>ms</small>
          </span>
          <span class="ai-metric-lbl">Trung bình</span>
        </div>
        <div class="ai-metric">
          <span class="ai-metric-val" :style="{ color: rtColor(health.response_times.p95_ms) }">
            <span class="ai-rt-dot" :style="{ background: rtColor(health.response_times.p95_ms) }" aria-hidden="true"></span>{{ health.response_times.p95_ms || 0 }}<small>ms</small>
          </span>
          <span class="ai-metric-lbl">P95</span>
        </div>
        <div class="ai-metric">
          <span class="ai-metric-val">{{ health.response_times.total || 0 }}</span>
          <span class="ai-metric-lbl">Tổng lượt gọi</span>
        </div>
      </div>
    </div>

    <!-- Errors -->
    <div v-if="health?.errors" class="ai-section">
      <h2 class="admin-section-title">Lỗi hệ thống</h2>
      <div class="ai-metrics">
        <div class="ai-metric">
          <span class="ai-metric-val" :style="{ color: (health.errors.total || 0) > 0 ? 'var(--danger)' : 'var(--success)' }">{{ health.errors.total || 0 }}</span>
          <span class="ai-metric-lbl">Tổng lỗi</span>
        </div>
        <div class="ai-metric">
          <span class="ai-metric-val">{{ health.errors.recent || 0 }}</span>
          <span class="ai-metric-lbl">Gần đây (1h)</span>
        </div>
      </div>
    </div>

    <!-- Subsystems -->
    <div class="ai-section">
      <h2 class="admin-section-title">Phân hệ hoạt động</h2>
      <div class="ai-subsys-grid">
        <div v-for="(val, key) in subsystems" :key="key" class="ai-subsys" :class="val ? 'ai-subsys-on' : 'ai-subsys-off'" :title="`${key}: ${val ? 'đang hoạt động' : 'ngừng hoạt động'}`">
          <span class="ai-subsys-dot" aria-hidden="true"></span>
          <span>{{ key }}</span>
          <span class="sr-only"> — {{ val ? 'đang hoạt động' : 'ngừng hoạt động' }}</span>
        </div>
      </div>
    </div>

    <!-- Cost & Budget -->
    <div class="ai-section">
      <h2 class="admin-section-title">Chi phí & ngân sách</h2>
      <div class="ai-metrics" v-if="cost" aria-live="polite">
        <div class="ai-metric">
          <span class="ai-metric-val">{{ cost.llm?.available ? '$' + (cost.llm.total_cost_usd || 0).toFixed(4) : '—' }}</span>
          <span class="ai-metric-lbl">Tổng chi phí AI</span>
        </div>
        <div class="ai-metric" :class="{ 'ai-near-cap': agentNearCap }" :title="agentNearCap ? 'Ngân sách sắp chạm hạn mức ngày' : undefined">
          <span class="ai-metric-val">{{ cost.agent_budget?.enabled ? `${cost.agent_budget.used_today}/${cost.agent_budget.cap_per_day}` : 'TẮT' }}</span>
          <span class="ai-metric-lbl">Lượt gọi AI hôm nay</span>
          <span v-if="agentNearCap" class="sr-only"> (ngân sách sắp chạm hạn mức ngày)</span>
        </div>
      </div>
      <p class="ai-cost-note">
        <IconLine class="ai-cost-note-icon" name="info" aria-hidden="true" />
        <span>Tác vụ AI tự động: <strong>{{ cost?.agent_budget?.enabled ? 'BẬT' : 'TẮT (mặc định)' }}</strong> — cấu hình hạn mức ngày trong thiết lập máy chủ.</span>
      </p>
    </div>

    <!-- Actions -->
    <div class="ai-section">
      <h2 class="admin-section-title">Hành động</h2>
      <div class="ai-action-grid">
        <button type="button" class="ai-action-btn ai-action-primary" :disabled="triggerLoading" @click="triggerLearn">
          <span v-if="triggerLoading" class="ai-action-spinner" aria-hidden="true"></span>
          <span v-else class="ai-action-icon" aria-hidden="true"><IconLine name="cpu" /></span>
          <span>{{ triggerLoading ? 'Đang chạy…' : 'Chạy tự học' }}</span>
        </button>
        <button type="button" class="ai-action-btn ai-action-primary" :disabled="triageLoading" @click="triage">
          <span v-if="triageLoading" class="ai-action-spinner" aria-hidden="true"></span>
          <span v-else class="ai-action-icon" aria-hidden="true"><IconLine name="bot" /></span>
          <span>{{ triageLoading ? 'Đang phân tích…' : 'Gợi ý ưu tiên' }}</span>
        </button>
        <button type="button" class="ai-action-btn ai-action-secondary" @click="reload">
          <span class="ai-action-icon" aria-hidden="true"><IconLine name="repeat" /></span>
          <span>Tải lại tri thức</span>
        </button>
      </div>
      <p v-if="triggerResult" class="ai-trigger-result" :class="{ 'ai-result-error': triggerResultIsError }" role="status" aria-live="polite">{{ triggerResult }}</p>
      <div v-if="triageOut" class="ai-triage-box" :class="{ 'ai-triage-error': triageOutIsError }" role="status" aria-live="polite">
        <span class="ai-triage-icon" aria-hidden="true"><IconLine :name="triageOutIsError ? 'alert-triangle' : 'check'" /></span>
        <span class="ai-triage-text">{{ triageOut }}</span>
      </div>
    </div>

    </template>
  </div>
</template>

<script setup lang="ts">
interface AgentHealth {
  status?: string
  version?: string
  model?: string
  llm_api?: string
  uptime_seconds?: number
  entities?: number
  memory_mb?: number
  cache?: { size?: number; hits?: number; misses?: number }
  data_quality?: { coverage_pct?: number; missing_summary?: number }
  response_times?: { avg_ms?: number; p95_ms?: number; total?: number }
  errors?: { total?: number; recent?: number }
  [key: string]: any
}

interface CostOverview {
  llm?: { available?: boolean; total_cost_usd?: number }
  agent_budget?: {
    enabled?: boolean
    used_today?: number
    cap_per_day?: number
    remaining_today?: number
  }
}

interface TriggerLearnResponse {
  message?: string
}

interface TriageResponse {
  ok?: boolean
  suggestion?: string
  note?: string
  context?: string
}
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'AI Quản lý - Quản trị' })
const { authHeaders } = useAuth()
const { show: showToast } = useToast()
const { confirmDialog } = useConfirm()

const refreshing = ref(false)
async function refreshAll() {
  refreshing.value = true
  await Promise.all([fetchHealth(), fetchCost()])
  refreshing.value = false
}

const health = ref<AgentHealth | null>(null)
const healthError = ref(false)
const triggerLoading = ref(false)
const triggerResult = ref('')

const statusColor = computed(() => {
  if (!health.value) return 'var(--muted)'
  if (health.value.status === 'ok') return 'rgb(var(--success-rgb))'
  if (health.value.status === 'degraded') return 'rgb(var(--color-warning-rgb))'
  return 'var(--cat-dish-accent)'
})
const statusBg = computed(() => {
  if (!health.value) return 'rgba(var(--gray-rgb), .1)'
  if (health.value.status === 'ok') return 'rgba(var(--color-success-rgb),.1)'
  if (health.value.status === 'degraded') return 'rgba(var(--warning-rgb),.1)'
  return 'rgba(var(--danger-rgb),.1)'
})

const uptime = computed(() => {
  const s = Number(health.value?.uptime_seconds) || 0
  if (s < 3600) return `${Math.floor(s / 60)}m`
  if (s < 86400) return `${Math.floor(s / 3600)}h ${Math.floor((s % 3600) / 60)}m`
  return `${Math.floor(s / 86400)}d ${Math.floor((s % 86400) / 3600)}h`
})

const hitRate = computed(() => {
  const c = health.value?.cache
  if (!c) return 0
  const hits = c.hits || 0
  const misses = c.misses || 0
  const total = hits + misses
  return total ? Math.round((hits / total) * 100) : 0
})

const dataQualityCoverage = computed(() => Number(health.value?.data_quality?.coverage_pct ?? 0))
const missingSummary = computed(() => Number(health.value?.data_quality?.missing_summary ?? 0))

const subsystems = computed(() => {
  if (!health.value) return {}
  const keys = ['vector_search', 'recommender', 'realtime', 'semantic_cache', 'guardrails',
    'circuit_breaker', 'parallel_tools', 'autocorrect', 'orchestrator', 'agent_relay',
    'contextual_retrieval', 'ab_testing', 'tracing', 'cost_tracker']
  const result: Record<string, boolean> = {}
  for (const k of keys) {
    if (health.value[k]) result[k.replace(/_/g, ' ')] = (health.value[k] as Record<string, unknown>).available !== false
  }
  return result
})

async function fetchHealth() {
  try { health.value = await $fetch<AgentHealth>('/health'); healthError.value = false } catch { healthError.value = true; showToast('Không kết nối được agent', 'error') }
}

async function triggerLearn() {
  triggerLoading.value = true
  triggerResult.value = ''
  try {
    const res = await $fetch<TriggerLearnResponse>('/admin-api/trigger-learn', { method: 'POST', headers: authHeaders() })
    triggerResult.value = res.message || 'Learning triggered successfully'
  } catch (e: unknown) {
    triggerResult.value = 'Error: ' + getErrorDetail(e, 'failed')
  } finally {
    triggerLoading.value = false
  }
}

const cost = ref<CostOverview | null>(null)
const agentNearCap = computed(() => {
  const b = cost.value?.agent_budget
  if (!b?.enabled) return false
  const remaining = b.remaining_today ?? b.cap_per_day ?? 0
  const cap = b.cap_per_day ?? 0
  return remaining <= Math.max(1, Math.floor(cap / 5))
})
async function fetchCost() {
  try { cost.value = await $fetch<CostOverview>('/admin-api/cost-overview', { headers: authHeaders() }) } catch { showToast('Không tải được chi phí', 'error') }
}

const triageLoading = ref(false)
const triageOut = ref('')
async function triage() {
  triageLoading.value = true
  triageOut.value = ''
  try {
    const r = await $fetch<TriageResponse>('/admin-api/ai/triage', { method: 'POST', headers: authHeaders() })
    triageOut.value = r.ok
      ? `${r.suggestion}`
      : `${r.note || 'Lỗi xử lý AI'}\n\n${r.context || ''}`
  } catch (e: unknown) {
    triageOut.value = 'Lỗi: ' + getErrorDetail(e, 'không gọi được')
  } finally {
    triageLoading.value = false
  }
}

async function reload() {
  if (!await confirmDialog('Tải lại cơ sở tri thức? Hệ thống sẽ nạp lại toàn bộ dữ liệu.', { danger: true })) return
  try {
    await $fetch('/reload', { method: 'POST', headers: authHeaders() })
    triggerResult.value = 'KB reloaded'
    await fetchHealth()
  } catch { triggerResult.value = 'Reload failed' }
}

// ── Presentational helpers (display-only, no effect on call logic) ──
function rtColor(ms: number | undefined): string {
  const v = Number(ms) || 0
  if (v <= 0) return 'var(--ink)'
  if (v < 500) return 'var(--success)'
  if (v <= 1000) return 'var(--warning)'
  return 'var(--danger)'
}
const triggerResultIsError = computed(() => /error|failed|lỗi/i.test(triggerResult.value))
const triageOutIsError = computed(() => /^lỗi|llm lỗi|error/i.test(triageOut.value.trim()))

// ── Auto-hide stale result feedback after 5s (display-only) ──
let triggerResultTimer: ReturnType<typeof setTimeout> | null = null
let triageOutTimer: ReturnType<typeof setTimeout> | null = null
watch(triggerResult, (v) => {
  if (triggerResultTimer) { clearTimeout(triggerResultTimer); triggerResultTimer = null }
  if (v) triggerResultTimer = setTimeout(() => { triggerResult.value = '' }, 5000)
})
watch(triageOut, (v) => {
  if (triageOutTimer) { clearTimeout(triageOutTimer); triageOutTimer = null }
  if (v) triageOutTimer = setTimeout(() => { triageOut.value = '' }, 5000)
})
onBeforeUnmount(() => {
  if (triggerResultTimer) clearTimeout(triggerResultTimer)
  if (triageOutTimer) clearTimeout(triageOutTimer)
})

onMounted(() => { fetchHealth(); fetchCost() })
</script>
