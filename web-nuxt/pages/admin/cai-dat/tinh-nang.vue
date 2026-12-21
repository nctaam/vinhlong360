<template>
  <div class="admin-page-cai-dat-tinh-nang">
    <div class="admin-head-row">
      <div>
        <NuxtLink to="/admin/cai-dat" class="cs-back"><IconLine name="arrow-left" class="cs-back-icon" /> Cài đặt</NuxtLink>
        <h1>Tính năng</h1>
        <p class="cs-subtitle">Bật/tắt các khối nội dung trên website</p>
      </div>
    </div>

    <p class="cs-hint">Tắt một mục sẽ ẩn khối đó khỏi website. Mặc định tất cả đều bật.</p>

    <div v-if="loading" class="cs-skeleton">
      <div class="cs-skel-item" v-for="n in 6" :key="n"></div>
    </div>

    <Transition name="cs-fade">
      <div v-if="!loading" class="ff-wrap">
        <div v-for="group in groups" :key="group.name" class="ff-group">
          <h2 class="ff-group-title">{{ group.name }}</h2>
          <label v-for="flag in group.items" :key="flag.key" class="ff-row">
            <div class="ff-info">
              <span class="ff-label">{{ flag.label }}</span>
              <span v-if="flag.description" class="ff-desc">{{ flag.description }}</span>
            </div>
            <span class="ff-toggle">
              <input type="checkbox" :checked="isOn(flag.key)" @change="setFlag(flag.key, ($event.target as HTMLInputElement).checked)" />
              <span class="ff-track"><span class="ff-thumb"></span></span>
            </span>
          </label>
        </div>

        <div class="cs-save-row">
          <button type="button" class="sf-save" :disabled="saving" @click="onSave">
            {{ saving ? 'Đang lưu…' : 'Lưu thay đổi' }}
          </button>
          <button type="button" class="sf-reset" :disabled="saving" @click="onReset">
            Bật lại tất cả
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { FEATURE_FLAGS, featureFlagDefault } from '~/utils/featureFlags'
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Tính năng - Quản trị' })
const { authHeaders } = useAuth()
const { show: showToast } = useToast()
const { confirmDialog } = useConfirm()

const loading = ref(true)
const saving = ref(false)
const flags = ref<Record<string, boolean>>({})

const groups = computed(() => {
  const map = new Map<string, typeof FEATURE_FLAGS>()
  for (const f of FEATURE_FLAGS) {
    const g = f.group || 'Khác'
    if (!map.has(g)) map.set(g, [])
    map.get(g)!.push(f)
  }
  return [...map.entries()].map(([name, items]) => ({ name, items }))
})

function isOn(key: string): boolean {
  const v = flags.value[key]
  return typeof v === 'boolean' ? v : featureFlagDefault(key)
}
function setFlag(key: string, val: boolean) { flags.value = { ...flags.value, [key]: val } }

async function reload() {
  loading.value = true
  try {
    const r = await $fetch<any>('/admin-api/site-settings/features', { headers: authHeaders() })
    const row = (r.settings || []).find((s: any) => s.key === 'features.flags')
    flags.value = (row?.value && typeof row.value === 'object') ? row.value : {}
  } catch { showToast('Không thể tải cài đặt', 'error') }
  loading.value = false
}

function onKeydown(e: KeyboardEvent) {
  if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); if (!saving.value) onSave() }
}
onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))

async function onSave() {
  if (saving.value) return
  saving.value = true
  try {
    // Persist an explicit boolean for every known flag (so defaults are captured).
    const full: Record<string, boolean> = {}
    for (const f of FEATURE_FLAGS) full[f.key] = isOn(f.key)
    await $fetch('/admin-api/site-settings/features.flags', {
      method: 'PUT', headers: authHeaders(), body: { value: full },
    })
    showToast('Đã lưu tính năng', 'success')
  } catch (e: unknown) { showToast(extractErrorMessage(e, 'Lỗi khi lưu'), 'error') }
  saving.value = false
}

async function onReset() {
  if (saving.value) return
  if (!await confirmDialog('Bật lại tất cả tính năng?', { danger: true })) return
  saving.value = true
  try {
    await $fetch('/admin-api/site-settings/features.flags', {
      method: 'PUT', headers: authHeaders(), body: { value: {} },
    })
    showToast('Đã bật lại tất cả', 'success')
    await reload()
  } catch (e: unknown) { showToast(extractErrorMessage(e, 'Lỗi'), 'error') }
  saving.value = false
}

onMounted(reload)
</script>
