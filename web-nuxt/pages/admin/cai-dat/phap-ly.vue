<template>
  <div class="admin-page-cai-dat-phap-ly">
    <div class="admin-head-row">
      <div>
        <NuxtLink to="/admin/cai-dat" class="cs-back"><IconLine name="arrow-left" class="cs-back-icon" /> Cài đặt</NuxtLink>
        <h1>Trang pháp lý</h1>
        <p class="cs-subtitle">Chính sách bảo mật và điều khoản sử dụng</p>
      </div>
    </div>

    <div class="cs-help">
      <p>Định dạng nội dung mục bằng <strong>markdown nhẹ</strong> (an toàn, không chèn HTML):</p>
      <pre>**chữ đậm**       → chữ đậm
- mục danh sách   (mỗi dòng một gạch đầu dòng)
[Liên hệ](/lien-he)   → liên kết</pre>
    </div>

    <div v-if="loading" class="cs-skeleton">
      <div class="cs-skel-item" v-for="n in 4" :key="n"></div>
    </div>

    <Transition name="cs-fade">
      <div v-if="!loading" class="cs-form-wrap">
        <section class="legal-doc">
          <h2 class="legal-doc-title"><IconLine name="shield" /> Chính sách bảo mật</h2>
          <AdminSettingsForm :category="'legal'" :object-key="'legal.privacy'" :object-value="privacyVal" :fields="fields" @saved="reload" />
        </section>

        <section class="legal-doc">
          <h2 class="legal-doc-title"><IconLine name="file-text" /> Điều khoản sử dụng</h2>
          <AdminSettingsForm :category="'legal'" :object-key="'legal.terms'" :object-value="termsVal" :fields="fields" @saved="reload" />
        </section>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Pháp lý - Quản trị' })
const { authHeaders } = useAuth()
const { show: showToast } = useToast()

const loading = ref(true)
const privacyVal = ref<Record<string, any>>({})
const termsVal = ref<Record<string, any>>({})

const fields = [
  { key: 'title', label: 'Tiêu đề trang', input_type: 'text' },
  { key: 'seo_title', label: 'Tiêu đề SEO', input_type: 'text' },
  { key: 'seo_description', label: 'Mô tả SEO', input_type: 'textarea' },
  { key: 'intro', label: 'Đoạn mở đầu', input_type: 'textarea' },
  {
    key: 'sections', label: 'Các mục', input_type: 'repeater', addLabel: 'Thêm mục',
    itemSchema: [
      { field: 'heading', label: 'Tiêu đề mục', input_type: 'text' },
      { field: 'body', label: 'Nội dung (markdown nhẹ)', input_type: 'textarea' },
    ],
  },
]

function nonEmpty(v: any) { return v && typeof v === 'object' && Object.keys(v).length > 0 }

async function reload() {
  loading.value = true
  try {
    const r = await $fetch<any>('/admin-api/site-settings/legal', { headers: authHeaders() })
    const rows = r.settings || []
    const p = rows.find((s: any) => s.key === 'legal.privacy')?.value
    const t = rows.find((s: any) => s.key === 'legal.terms')?.value
    // Pre-fill the form with current content (default when no override yet).
    const defaults = nonEmpty(p) && nonEmpty(t)
      ? null
      : await $fetch<Record<string, any>>('/data/legal-content.json').catch(() => null)
    privacyVal.value = nonEmpty(p) ? p : structuredClone(defaults?.privacy || {})
    termsVal.value = nonEmpty(t) ? t : structuredClone(defaults?.terms || {})
  } catch { showToast('Không thể tải cài đặt', 'error') }
  loading.value = false
}

onMounted(reload)
</script>
