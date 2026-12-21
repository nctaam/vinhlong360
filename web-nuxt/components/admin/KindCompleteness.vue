<template>
  <details class="kc-panel">
    <summary class="kc-summary">
      <IconLine name="chart" /> Độ đầy đủ dữ liệu
      <span v-if="total" class="kc-total">{{ total }} mục</span>
    </summary>
    <div v-if="loading" class="kc-loading">Đang tính…</div>
    <template v-else-if="fields.length">
      <div class="kc-grid">
        <div v-for="f in fields" :key="f.key" class="kc-field" :title="`${f.filled}/${total} có ${f.label}`">
          <span class="kc-label">{{ f.label }}<em v-if="f.scope !== 'chung'" class="kc-scope">{{ f.scope }}</em></span>
          <span class="kc-pct" :class="pctClass(f.pct)">{{ f.pct }}%</span>
          <div class="kc-bar"><i :class="pctClass(f.pct)" :style="{ width: Math.max(f.pct, 2) + '%' }"></i></div>
        </div>
      </div>
      <div v-if="worst.length" class="kc-worst">
        <h4>Cần bổ sung nhất</h4>
        <button v-for="w in worst" :key="w.id" type="button" class="kc-worst-item"
          :title="`Thiếu: ${w.missing.join(', ')}`" @click="$emit('edit', w.id)">
          <strong>{{ w.name }}</strong>
          <span class="kc-worst-n">thiếu {{ w.missing_count }} trường</span>
          <span class="kc-worst-keys">{{ w.missing.slice(0, 5).join(', ') }}{{ w.missing.length > 5 ? '…' : '' }}</span>
        </button>
      </div>
    </template>
    <p v-else class="kc-loading">Không có dữ liệu.</p>
  </details>
</template>

<script setup lang="ts">
interface KcField { key: string; label: string; scope: string; filled: number; pct: number }
interface KcWorst { id: string; name: string; type: string; missing: string[]; missing_count: number }

const props = defineProps<{ kind: string }>()
defineEmits<{ (e: 'edit', id: string): void }>()

const { authHeaders } = useAuth()
const loading = ref(false)
const total = ref(0)
const fields = ref<KcField[]>([])
const worst = ref<KcWorst[]>([])

function pctClass(p: number): string {
  return p < 40 ? 'kc-low' : p < 75 ? 'kc-mid' : 'kc-high'
}

async function load() {
  loading.value = true
  try {
    const r = await $fetch<{ total: number; fields: KcField[]; worst: KcWorst[] }>(
      `/admin-api/entity-completeness?kind=${encodeURIComponent(props.kind)}`, { headers: authHeaders() })
    total.value = r.total
    fields.value = r.fields
    worst.value = r.worst
  } catch {
    fields.value = []
    worst.value = []
  }
  loading.value = false
}

watch(() => props.kind, load, { immediate: true })
</script>
