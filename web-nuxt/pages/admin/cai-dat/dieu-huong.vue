<template>
  <div>
    <div class="admin-head-row">
      <div>
        <NuxtLink to="/admin/cai-dat" class="cs-back"><IconLine name="arrow-left" class="cs-back-icon" /> Cài đặt</NuxtLink>
        <h1>Điều hướng</h1>
        <p class="cs-subtitle">Thêm, xoá, sắp xếp menu điều hướng chính</p>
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

<style scoped>
/* ── Skeleton ── */
.cs-skeleton { max-width: 640px; display: flex; flex-direction: column; gap: 2px; }
.cs-skel-item { height: 58px; border-radius: var(--radius-surface); background: var(--line); opacity: .4; animation: cs-pulse 1.5s var(--ease-in-out) infinite; }
@supports (animation-delay: calc(sibling-index() * 0.1s)) {
  .cs-skel-item { animation-delay: min(calc((sibling-index() - 1) * 0.1s), 0.3s); }
}
@supports not (animation-delay: calc(sibling-index() * 0.1s)) {
  .cs-skel-item:nth-child(2) { animation-delay: .1s; }
  .cs-skel-item:nth-child(3) { animation-delay: .2s; }
  .cs-skel-item:nth-child(4) { animation-delay: .3s; }
}

.cs-save-row {
  display: flex; gap: var(--space-3); padding-top: var(--space-5);
  margin-top: var(--space-4); border-top: .5px solid var(--line);
}
.sf-save {
  padding: var(--space-3) var(--space-7); border-radius: var(--radius-surface); font-weight: 600; font-size: .88rem;
  background: var(--color-action); color: var(--text-on-dark); border: none; cursor: pointer;
  min-height: 44px;
  transition: transform .2s var(--ease-soft), box-shadow .2s;
}
.sf-save:hover:not(:disabled) { transform: scale(1.02); box-shadow: 0 4px 12px rgba(var(--color-action-rgb),.2); }
.sf-save:active:not(:disabled) { transform: scale(.97); }
.sf-save:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.sf-save:disabled { opacity: var(--opacity-disabled); cursor: not-allowed; }
.sf-reset {
  padding: var(--space-3) var(--space-5); border-radius: var(--radius-surface); font-size: .85rem; font-weight: 500;
  background: transparent; border: .5px solid var(--line); color: var(--muted); cursor: pointer;
  min-height: 44px;
  transition: border-color .2s, color .2s, transform .15s var(--ease-soft);
}
.sf-reset:hover:not(:disabled) { border-color: var(--error); color: var(--error); }
.sf-reset:active:not(:disabled) { transform: scale(.97); }
.sf-reset:focus-visible { outline: 2px solid var(--error); outline-offset: 2px; }

@media (prefers-reduced-motion: reduce) {
  .cs-skel-item { animation: none; }
  .sf-save:hover:not(:disabled), .sf-save:active:not(:disabled),
  .sf-reset:active:not(:disabled) { transform: none; }
}
</style>
