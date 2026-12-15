<template>
  <div>
    <div class="admin-head-row">
      <div>
        <NuxtLink to="/admin/cai-dat/trang" class="cs-back"><IconLine name="arrow-left" class="cs-back-icon" /> Nội dung trang</NuxtLink>
        <h1>{{ manifest?.title || slug }}</h1>
        <p class="cs-subtitle" v-if="manifest">
          Sửa nội dung trang
          <a :href="manifest.route" target="_blank" rel="noopener" class="cs-view">{{ manifest.route }} <IconLine name="arrow-up" class="cs-view-icon" /></a>
        </p>
      </div>
    </div>

    <div v-if="!manifest" class="cs-missing">
      <p>Không tìm thấy cấu hình cho trang <code>{{ slug }}</code>.</p>
      <NuxtLink to="/admin/cai-dat/trang" class="btn btn-outline"><IconLine name="arrow-left" /> Quay lại</NuxtLink>
    </div>

    <template v-else>
      <p class="cs-hint">Để trống một ô = dùng nội dung mặc định (hiển thị mờ bên trong ô).</p>

      <div v-if="loading" class="cs-skeleton">
        <div class="cs-skel-row" v-for="n in manifest.fields.length" :key="n"><div class="cs-skel-label"></div><div class="cs-skel-input"></div></div>
      </div>
      <Transition name="cs-fade">
        <div v-if="!loading" class="cs-form-wrap">
          <AdminSettingsForm
            :category="'page'"
            :object-key="`page.${slug}`"
            :object-value="current"
            :fields="formFields"
            @saved="reload"
          />
        </div>
      </Transition>
    </template>
  </div>
</template>

<script setup lang="ts">
import { getPageManifest } from '~/utils/pageManifest'
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Chỉnh sửa trang - Quản trị' })

const route = useRoute()
const slug = computed(() => String(route.params.slug || ''))
const manifest = computed(() => getPageManifest(slug.value))

const { authHeaders } = useAuth()
const { show: showToast } = useToast()
const current = ref<Record<string, any>>({})
const loading = ref(true)

// Map manifest fields → AdminSettingsForm field shape (default shown as placeholder).
const formFields = computed(() =>
  (manifest.value?.fields || []).map(f => ({
    key: f.field,
    label: f.label,
    description: f.description,
    placeholder: f.default,
    input_type: f.input_type,
  })),
)

async function reload() {
  if (!manifest.value) { loading.value = false; return }
  loading.value = true
  try {
    const r = await $fetch<any>('/admin-api/site-settings/page', { headers: authHeaders() })
    const row = (r.settings || []).find((s: any) => s.key === `page.${slug.value}`)
    current.value = (row?.value && typeof row.value === 'object') ? row.value : {}
  } catch {
    current.value = {}
    showToast('Không thể tải cài đặt', 'error')
  }
  loading.value = false
}

watch(slug, reload)
onMounted(reload)
</script>

<style scoped>
.cs-view { color: var(--color-action); text-decoration: none; margin-left: 6px; font-family: var(--font-mono); font-size: .78rem; line-height: 1.4; display: inline-flex; align-items: center; gap: 4px; min-block-size: 28px; padding-block: 4px; }
.cs-view:hover { text-decoration: underline; }
@media (pointer: coarse) {
  .cs-view { min-block-size: 44px; padding-inline: var(--space-1); }
}
.cs-missing { padding: var(--space-6); color: var(--muted); line-height: 1.6; overflow-wrap: break-word; }
.cs-missing code { font-family: var(--font-mono); color: var(--color-brand); }
</style>
