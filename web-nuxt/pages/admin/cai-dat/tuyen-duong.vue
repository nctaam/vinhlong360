<template>
  <div>
    <div class="admin-head-row">
      <div>
        <NuxtLink to="/admin/cai-dat" class="cs-back"><IconLine name="arrow-left" class="cs-back-icon" /> Cài đặt</NuxtLink>
        <h1>Tuyến đường gợi ý</h1>
        <p class="cs-subtitle">
          Dữ liệu các tuyến đường tự khám phá
          <a href="/tuyen-duong" target="_blank" rel="noopener" class="cs-view">/tuyen-duong <IconLine name="arrow-up" class="cs-view-icon" /></a>
        </p>
      </div>
    </div>

    <div class="cs-help">
      <p>Mỗi tuyến là một đối tượng JSON. Trường <code>area</code> phải là <code>vinh-long</code>, <code>ben-tre</code> hoặc <code>tra-vinh</code>. <code>stops</code> là danh sách điểm dừng (mỗi điểm có <code>name</code> và <code>note</code>).</p>
    </div>

    <div v-if="loading" class="cs-skeleton">
      <div class="cs-skel-item"></div>
    </div>
    <Transition name="cs-fade">
      <div v-if="!loading" class="cs-form-wrap">
        <AdminSettingsForm :category="'page'" :fields="fields" :hide-reset="true" @saved="reload" />
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { DEFAULT_ROUTES } from '~/utils/routesContent'
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Tuyến đường - Quản trị' })
const { authHeaders } = useAuth()
const { show: showToast } = useToast()

const loading = ref(true)
const fields = ref<any[]>([])

async function reload() {
  loading.value = true
  try {
    const r = await $fetch<any>('/admin-api/site-settings/page', { headers: authHeaders() })
    const stored = (r.settings || []).find((s: any) => s.key === 'tuyen_duong.routes')?.value
    const value = Array.isArray(stored) && stored.length ? stored : structuredClone(DEFAULT_ROUTES)
    fields.value = [{
      key: 'tuyen_duong.routes',
      value,
      label: 'Danh sách tuyến đường',
      description: 'Mảng JSON các tuyến. Xoá hết = quay về mặc định.',
      input_type: 'json',
      category: 'page',
    }]
  } catch { showToast('Không thể tải cài đặt', 'error') }
  loading.value = false
}

onMounted(reload)
</script>

<style scoped>
.cs-view { color: var(--color-action); text-decoration: none; margin-left: 6px; font-family: var(--font-mono); font-size: .78rem; line-height: 1.4; display: inline-flex; align-items: center; gap: 4px; min-block-size: 28px; padding-block: 4px; }
.cs-view:hover { text-decoration: underline; }
@media (pointer: coarse) {
  .cs-view { min-block-size: 44px; padding-inline: var(--space-1); }
}
.cs-form-wrap { max-width: 760px; }
.cs-help {
  max-width: 760px; margin-bottom: var(--space-5); padding: var(--space-4);
  background: rgba(var(--color-brand-rgb),.04); border: .5px solid var(--line); border-radius: var(--radius-surface);
  font-size: .82rem; color: var(--muted); line-height: 1.6; overflow-wrap: break-word;
}
.cs-help p { margin: 0; }
.cs-help code { font-family: var(--font-mono); font-size: .76rem; color: var(--color-brand); }
.cs-skeleton { max-width: 760px; }
.cs-skel-item { height: 280px; border-radius: var(--radius-surface); background: var(--line); opacity: .4; animation: cs-pulse 1.5s var(--ease-in-out) infinite; }
.dark .cs-help { background: rgba(var(--color-brand-rgb),.08); }
@media (prefers-reduced-motion: reduce) {
  .cs-skel-item { animation: none; }
}
</style>
