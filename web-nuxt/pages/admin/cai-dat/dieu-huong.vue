<template>
  <div class="admin-page-cai-dat-dieu-huong">
    <div class="admin-head-row">
      <div>
        <NuxtLink to="/admin/cai-dat" class="cs-back"><IconLine name="arrow-left" class="cs-back-icon" /> Cài đặt</NuxtLink>
        <h1>Điều hướng</h1>
        <p class="cs-subtitle">Thêm, xóa, sắp xếp menu điều hướng chính</p>
      </div>
    </div>

    <div v-if="loading" class="cs-skeleton">
      <div class="cs-skel-item" v-for="n in 4" :key="n"></div>
    </div>
    <Transition name="cs-fade">
      <div v-if="!loading" class="cs-form-wrap">
        <p class="cs-hint">Bấm nút sửa để đổi tên nhóm và các mục con. Dùng các nút mũi tên lên / xuống để sắp xếp thứ tự.</p>

        <AdminSortableList
          :items="navGroups"
          label-field="label"
          :editable-fields="['label', 'to']"
          add-label="Thêm nhóm menu"
          :new-item-template="{ label: 'Nhóm mới', children: [{ label: 'Mục mới', to: '/' }] }"
          @update:items="navGroups = $event"
        />

        <div class="cs-save-row">
          <button type="button" class="btn-primary sf-save" :disabled="saving" @click="onSave">
            {{ saving ? 'Đang lưu…' : 'Lưu điều hướng' }}
          </button>
          <button type="button" class="btn-outline sf-reset" :disabled="saving" @click="onReset">
            Đặt lại mặc định
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Điều hướng - Quản trị' })
const { authHeaders } = useAuth()
const { show: showToast } = useToast()
const { confirmDialog } = useConfirm()

const navGroups = ref<any[]>([])
const loading = ref(true)
const saving = ref(false)

async function reload() {
  loading.value = true
  try {
    const r = await $fetch<any>('/admin-api/site-settings/navigation', { headers: authHeaders() })
    const setting = (r.settings || []).find((s: any) => s.key === 'navigation.nav_groups')
    navGroups.value = setting?.value || []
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
    await $fetch('/admin-api/site-settings/navigation.nav_groups', {
      method: 'PUT',
      headers: authHeaders(),
      body: { value: navGroups.value },
    })
    showToast('Đã lưu điều hướng', 'success')
  } catch (e: unknown) { showToast(extractErrorMessage(e, 'Lỗi khi lưu'), 'error') }
  saving.value = false
}

async function onReset() {
  if (saving.value) return
  if (!await confirmDialog('Đặt lại menu điều hướng về mặc định?', { danger: true })) return
  saving.value = true
  try {
    await $fetch('/admin-api/site-settings/reset/navigation', { method: 'POST', headers: authHeaders() })
    showToast('Đã đặt lại', 'success')
    await reload()
  } catch (e: unknown) { showToast(extractErrorMessage(e, 'Lỗi'), 'error') }
  saving.value = false
}

onMounted(reload)
</script>
