<template>
  <div class="admin-page-cai-dat-danh-muc">
    <div class="admin-head-row">
      <div>
        <NuxtLink to="/admin/cai-dat" class="cs-back"><IconLine name="arrow-left" class="cs-back-icon" /> Cài đặt</NuxtLink>
        <h1>Danh mục</h1>
        <p class="cs-subtitle">Ghi đè biểu tượng và nhãn cho loại địa điểm, khu vực</p>
      </div>
    </div>

    <div class="cs-help">
      <p>Chỉ điền những mục muốn đổi. Bỏ trống để giữ mặc định. Ví dụ ghi đè biểu tượng món ăn:</p>
      <pre tabindex="0">{ "dish": { "icon": "bowl", "label": "Ẩm thực" } }</pre>
      <p class="cs-help-keys"><strong>Loại mục dữ liệu:</strong> experience, product, dish, craft_village, attraction, accommodation, nature, history, event, drink — mỗi loại có <code>emoji</code>, <code>label</code>.</p>
      <p class="cs-help-keys"><strong>Khu vực:</strong> vinh-long, ben-tre, tra-vinh — mỗi vùng có <code>name</code>, <code>emoji</code>, <code>blurb</code>.</p>
      <p class="cs-help-keys"><strong>Loại cơ quan (danh bạ):</strong> ubnd, cong_an, y_te, truong_hoc, buu_dien, tu_phap, khac — mỗi loại có <code>emoji</code>, <code>label</code>.</p>
      <p class="cs-help-keys"><strong>Chủ đề khám phá:</strong> am-thuc, thien-nhien, van-hoa, lang-nghe, mua-sam — mỗi chủ đề có <code>emoji</code>, <code>label</code>, <code>description</code>, <code>types[]</code>.</p>
    </div>

    <div v-if="loading" class="cs-skeleton">
      <div class="cs-skel-row" v-for="n in 2" :key="n"><div class="cs-skel-label"></div><div class="cs-skel-input cs-skel-tall"></div></div>
    </div>
    <Transition name="cs-fade">
      <div v-if="!loading" class="cs-form-wrap">
        <AdminSettingsForm :category="'categories'" :fields="fields" @saved="reload" />
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Danh mục - Quản trị' })
const { authHeaders } = useAuth()
const { show: showToast } = useToast()
const fields = ref<any[]>([])
const loading = ref(true)

async function reload() {
  loading.value = true
  try {
    const r = await $fetch<any>('/admin-api/site-settings/categories', { headers: authHeaders() })
    fields.value = r.settings || []
  } catch { showToast('Không thể tải cài đặt', 'error') }
  loading.value = false
}
onMounted(reload)
</script>
