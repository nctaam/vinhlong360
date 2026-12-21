<template>
  <form class="sf" @submit.prevent="onSave">
    <div v-for="field in fields" :key="field.key" class="sf-field">
      <label :for="`sf-${field.key}`" class="sf-label">
        {{ field.label || field.key }}
        <small v-if="field.description" class="sf-desc">{{ field.description }}</small>
      </label>

      <template v-if="field.input_type === 'toggle'">
        <label class="sf-toggle">
          <input :id="`sf-${field.key}`" type="checkbox" class="sr-only" :checked="!!localValues[field.key]"
            :aria-label="`${field.label || field.key}: ${localValues[field.key] ? 'Bật' : 'Tắt'}`"
            @change="localValues[field.key] = ($event.target as HTMLInputElement).checked" />
          <span class="sf-toggle-track"><span class="sf-toggle-thumb"></span></span>
          <span class="sf-toggle-label">{{ localValues[field.key] ? 'Bật' : 'Tắt' }}</span>
        </label>
      </template>

      <template v-else-if="field.input_type === 'color'">
        <div class="sf-color-row">
          <input :id="`sf-${field.key}`" type="color" :value="localValues[field.key] || 'rgb(var(--black-rgb))'"
            @input="localValues[field.key] = ($event.target as HTMLInputElement).value" class="sf-color-picker" />
          <input type="text" :value="localValues[field.key]" class="sf-color-hex"
            placeholder="rgb(var(--black-rgb))" :aria-label="`${field.label || field.key} (mã hex)`" @input="localValues[field.key] = ($event.target as HTMLInputElement).value" />
          <button v-if="localValues[field.key]" type="button" class="sf-color-clear" @click="localValues[field.key] = ''" title="Xoá (dùng mặc định)" aria-label="Xoá màu (dùng mặc định)"><IconLine name="x" aria-hidden="true" /></button>
        </div>
      </template>

      <template v-else-if="field.input_type === 'textarea'">
        <textarea :id="`sf-${field.key}`" v-model="localValues[field.key]" rows="3" class="sf-textarea" :placeholder="field.placeholder"></textarea>
      </template>

      <template v-else-if="field.input_type === 'repeater' && field.itemSchema">
        <AdminSortableList
          :items="Array.isArray(localValues[field.key]) ? localValues[field.key] : []"
          :label-field="field.itemSchema[0]?.field"
          :editable-fields="field.itemSchema.map(s => s.field)"
          :add-label="field.addLabel || 'Thêm mục'"
          :new-item-template="repeaterTemplate(field)"
          @update:items="localValues[field.key] = $event"
        >
          <template #display="{ item }">
            <span class="sf-rep-label">{{ item[repeaterField(field, 0)] || '(chưa đặt tên)' }}</span>
            <span v-if="repeaterField(field, 1, '')" class="sf-rep-sub">{{ item[repeaterField(field, 1, '')] }}</span>
          </template>
          <template #edit-fields="{ item, update }">
            <div v-for="s in field.itemSchema" :key="s.field" class="sf-rep-field">
              <label class="sf-rep-flabel">{{ s.label }}</label>
              <textarea v-if="s.input_type === 'textarea'" :value="item[s.field]" rows="2" class="sf-rep-input"
                :aria-label="s.label" @input="update(s.field, ($event.target as HTMLTextAreaElement).value)"></textarea>
              <input v-else :value="item[s.field]" :placeholder="s.label" class="sf-rep-input"
                :aria-label="s.label" @input="update(s.field, ($event.target as HTMLInputElement).value)" />
            </div>
          </template>
        </AdminSortableList>
      </template>

      <template v-else-if="field.input_type === 'json' || field.input_type === 'repeater'">
        <textarea :id="`sf-${field.key}`" v-model="jsonTexts[field.key]" rows="8" spellcheck="false" class="sf-textarea sf-json"
          :class="{ 'sf-json-invalid': jsonErrors[field.key] }" @blur="validateJson(field.key)"></textarea>
        <small v-if="jsonErrors[field.key]" class="sf-json-error">{{ jsonErrors[field.key] }}</small>
      </template>

      <template v-else-if="field.input_type === 'url'">
        <input :id="`sf-${field.key}`" type="url" spellcheck="false" v-model="localValues[field.key]" class="sf-input" placeholder="https://…" />
        <img v-if="asString(localValues[field.key]) && isImageUrl(asString(localValues[field.key]))" :src="asString(localValues[field.key])" class="sf-url-preview" alt="Ảnh xem trước" width="120" height="80" loading="lazy" decoding="async" @error="(e: Event) => ((e.target as HTMLImageElement).style.opacity = '.15')" />
      </template>

      <template v-else>
        <input :id="`sf-${field.key}`" :type="field.input_type === 'number' ? 'number' : 'text'" v-model="localValues[field.key]" class="sf-input" :placeholder="field.placeholder" />
      </template>
    </div>

    <div class="sf-actions" :class="{ 'sf-actions-dirty': isDirty && !saving }">
      <button type="submit" class="btn-primary sf-save" :disabled="saving">
        <span v-if="saving" class="sf-spinner" aria-hidden="true"></span>
        {{ saving ? 'Đang lưu…' : (changedCount > 0 ? `Lưu ${changedCount} thay đổi` : 'Lưu thay đổi') }}
      </button>
      <button type="button" v-if="!hideReset" class="btn-outline sf-reset" :disabled="saving" @click="onReset">
        Đặt lại mặc định
      </button>
      <span v-if="isDirty && !saving" class="sf-dirty-badge" role="status">Chưa lưu</span>
    </div>
    <div v-if="history.length" class="sf-history" aria-label="Lịch sử thay đổi">
      <div class="sf-history-head">
        <strong>Lịch sử gần đây</strong>
        <button type="button" class="btn-ghost-sm" :disabled="historyLoading" @click="loadHistory">Tải lại</button>
      </div>
      <div v-for="h in history" :key="h.id" class="sf-history-row">
        <span class="sf-history-main">{{ h.setting_key }} · {{ historyActionLabel(h.action) }}</span>
        <time class="sf-history-time" :datetime="h.created_at">{{ formatDate(h.created_at) }}</time>
        <button type="button" class="btn-outline sf-history-rollback" :disabled="saving" @click="rollbackHistory(h.id)">Khôi phục</button>
      </div>
    </div>
  </form>
</template>

<script setup lang="ts">
interface RepeaterItemField {
  field: string
  label: string
  input_type?: string
  default?: string
}
interface SettingField {
  key: string
  value?: unknown
  label: string
  description?: string
  placeholder?: string
  input_type: string
  category?: string
  // Repeater mode (A3): array-of-objects editor (falls back to JSON textarea
  // when itemSchema is absent).
  itemSchema?: RepeaterItemField[]
  addLabel?: string
}

function isJsonLike(f: SettingField): boolean {
  return f.input_type === 'json' || (f.input_type === 'repeater' && !f.itemSchema)
}
function repeaterTemplate(f: SettingField): Record<string, string> {
  const t: Record<string, string> = {}
  for (const s of f.itemSchema || []) t[s.field] = s.default ?? ''
  return t
}

function repeaterField(f: SettingField, index: number, fallback = 'label'): string {
  return f.itemSchema?.[index]?.field ?? fallback
}

function asString(value: unknown): string {
  return typeof value === 'string' ? value : ''
}

const props = defineProps<{
  category: string
  fields: SettingField[]
  // Nested mode (A2): when set, all `fields` are sub-fields of this single
  // JSON setting key; values come from `objectValue` and save as one object.
  objectKey?: string
  objectValue?: Record<string, any>
  // Hide the "reset" button (e.g. single-key editors where a category-wide
  // reset would be too broad).
  hideReset?: boolean
}>()

const emit = defineEmits<{
  saved: []
}>()

const { authHeaders } = useAuth()
const { show: showToast } = useToast()
const { confirmDialog } = useConfirm()
const saving = ref(false)

const localValues = ref<Record<string, any>>({})
const jsonTexts = ref<Record<string, string>>({})
const jsonErrors = ref<Record<string, string>>({})
const history = ref<any[]>([])
const historyLoading = ref(false)
// Snapshot of values at load/save time, used purely for dirty-state display.
// Does NOT participate in the save/data path.
const initialSnapshot = ref<string>('{}')

function initValues() {
  const vals: Record<string, any> = {}
  const jTexts: Record<string, string> = {}
  const nested = !!props.objectKey
  for (const f of props.fields) {
    const base = nested ? props.objectValue?.[f.key] : f.value
    if (isJsonLike(f)) {
      vals[f.key] = base
      jTexts[f.key] = JSON.stringify(base ?? null, null, 2)
    } else if (f.input_type === 'repeater') {
      vals[f.key] = Array.isArray(base) ? base : []
    } else {
      vals[f.key] = base ?? ''
    }
  }
  localValues.value = vals
  jsonTexts.value = jTexts
  jsonErrors.value = {}
  initialSnapshot.value = snapshotOf(vals, jTexts)
}

// Build a stable string snapshot of the editable state for dirty comparison.
function snapshotOf(vals: Record<string, any>, jTexts: Record<string, string>): string {
  try {
    const out: Record<string, any> = {}
    for (const f of props.fields) {
      out[f.key] = isJsonLike(f) ? (jTexts[f.key] ?? '') : vals[f.key]
    }
    return JSON.stringify(out)
  } catch { return '' }
}

const currentSnapshot = computed(() => snapshotOf(localValues.value, jsonTexts.value))
const isDirty = computed(() => currentSnapshot.value !== initialSnapshot.value)
const changedCount = computed(() => {
  try {
    const before = JSON.parse(initialSnapshot.value || '{}')
    const after = JSON.parse(currentSnapshot.value || '{}')
    let n = 0
    for (const f of props.fields) {
      if (JSON.stringify(before[f.key]) !== JSON.stringify(after[f.key])) n++
    }
    return n
  } catch { return 0 }
})

watch(() => [props.fields, props.objectValue], initValues, { immediate: true })
watch(() => [props.category, props.objectKey], () => loadHistory(), { immediate: true })

function validateJson(key: string): boolean {
  try {
    const parsed = JSON.parse(jsonTexts.value[key] ?? '')
    localValues.value[key] = parsed
    jsonErrors.value[key] = ''
    return true
  } catch (e: unknown) {
    jsonErrors.value[key] = `JSON không hợp lệ: ${extractErrorMessage(e, 'cú pháp sai')}`
    return false
  }
}

function isImageUrl(url: string): boolean {
  try {
    const u = new URL(url)
    if (!/^https?:$/i.test(u.protocol)) return false
    return /\.(jpg|jpeg|png|gif|webp|svg)(\?.*)?$/i.test(u.pathname)
  } catch { return false }
}

async function onSave() {
  for (const f of props.fields) {
    if (isJsonLike(f) && !validateJson(f.key)) {
      showToast(`JSON không hợp lệ cho "${f.label}"`, 'error')
      return
    }
  }

  saving.value = true
  try {
    if (props.objectKey) {
      // Nested mode: merge fields into one object, save under the single key.
      const src = props.objectValue || {}
      const obj: Record<string, any> = {}
      for (const k of Object.keys(src)) {
        if (k !== '__proto__' && k !== 'constructor' && k !== 'prototype') obj[k] = (src as any)[k]
      }
      for (const f of props.fields) obj[f.key] = localValues.value[f.key]
      await $fetch(`/admin-api/site-settings/${props.objectKey}`, {
        method: 'PUT',
        headers: authHeaders(),
        body: { value: obj },
      })
    } else {
      const updates: Record<string, unknown> = {}
      for (const f of props.fields) {
        updates[f.key] = localValues.value[f.key]
      }
      await $fetch('/admin-api/site-settings/bulk', {
        method: 'POST',
        headers: authHeaders(),
        body: { updates },
      })
    }
    initialSnapshot.value = snapshotOf(localValues.value, jsonTexts.value)
    showToast('Đã lưu cài đặt', 'success')
    await loadHistory()
    emit('saved')
  } catch (e: unknown) {
    showToast(extractErrorMessage(e, 'Lỗi khi lưu'), 'error')
  }
  saving.value = false
}

function onKeydown(e: KeyboardEvent) {
  if ((e.ctrlKey || e.metaKey) && e.key === 's') {
    e.preventDefault()
    if (!saving.value) onSave()
  }
}
onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))

async function onReset() {
  if (props.objectKey) {
    if (!await confirmDialog('Đặt lại nội dung trang này về mặc định? (xoá mọi tuỳ chỉnh)')) return
    saving.value = true
    try {
      await $fetch(`/admin-api/site-settings/${props.objectKey}`, {
        method: 'PUT',
        headers: authHeaders(),
        body: { value: {} },
      })
      showToast('Đã đặt lại về mặc định', 'success')
      await loadHistory()
      emit('saved')
    } catch (e: unknown) {
      showToast(extractErrorMessage(e, 'Lỗi'), 'error')
    }
    saving.value = false
    return
  }
  if (!await confirmDialog(`Đặt lại tất cả cài đặt "${props.category}" về mặc định?`)) return
  saving.value = true
  try {
    await $fetch(`/admin-api/site-settings/reset/${props.category}`, {
      method: 'POST',
      headers: authHeaders(),
    })
    showToast('Đã đặt lại về mặc định', 'success')
    await loadHistory()
    emit('saved')
  } catch (e: unknown) {
    showToast(extractErrorMessage(e, 'Lỗi'), 'error')
  }
  saving.value = false
}

function historyActionLabel(action?: string) {
  if (action === 'rollback') return 'rollback'
  if (action === 'reset') return 'reset'
  if (action === 'bulk_update') return 'cập nhật'
  return action || 'cập nhật'
}

async function loadHistory() {
  historyLoading.value = true
  try {
    const params = new URLSearchParams({ limit: '5' })
    if (props.objectKey) params.set('key', props.objectKey)
    else params.set('category', props.category)
    const res = await $fetch<{ history?: any[] }>(`/admin-api/site-settings-history?${params}`, { headers: authHeaders() })
    history.value = res.history || []
  } catch {
    history.value = []
  } finally {
    historyLoading.value = false
  }
}

async function rollbackHistory(id: string) {
  if (!await confirmDialog('Hoàn tác cài đặt này về bản lưu trước đó?', { danger: true })) return
  saving.value = true
  try {
    await $fetch(`/admin-api/site-settings-history/${id}/rollback`, { method: 'POST', headers: authHeaders() })
    showToast('Đã hoàn tác cài đặt', 'success')
    await loadHistory()
    emit('saved')
  } catch (e: unknown) {
    showToast(extractErrorMessage(e, 'Không thể hoàn tác'), 'error')
  } finally {
    saving.value = false
  }
}

const formatDate = formatDateVN
</script>
