<template>
  <main class="error-page" data-color-system="tri-region-v1">
    <div class="error-content" role="alert">
      <div class="error-code-pill" aria-hidden="true">
        <span>HTTP {{ statusCode }}</span>
      </div>

      <h1 class="error-heading">
        {{ is404 ? 'Không tìm thấy trang' : 'Tạm thời không tải được trang' }}
      </h1>

      <p class="error-msg">
        {{ is404 ? 'Trang bạn truy cập có thể đã đổi địa chỉ hoặc không còn tồn tại. Bạn có thể tìm kiếm lại hoặc chọn một chuyên mục bên dưới.' : message }}
      </p>

      <div v-if="is404" class="error-search" role="search">
        <input
          v-model="q"
          type="search"
          class="error-search-input"
          placeholder="Tìm địa điểm, món ngon, đặc sản…"
          aria-label="Tìm kiếm trên Vĩnh Long 360"
          @keyup.enter="goSearch"
        />
        <button type="button" class="error-search-btn" @click="goSearch">
          <IconLine name="search" aria-hidden="true" />
          <span>Tìm</span>
        </button>
      </div>

      <nav class="safe-haven-grid" aria-label="Chuyên mục chính">
        <NuxtLink
          v-for="link in quickLinks"
          :key="link.to"
          :to="link.to"
          class="safe-haven-card"
        >
          <IconLine :name="link.icon" aria-hidden="true" />
          <div>
            <strong>{{ link.title }}</strong>
            <small>{{ link.subtitle }}</small>
          </div>
        </NuxtLink>
      </nav>

      <div class="error-actions">
        <button type="button" class="btn btn-primary" @click="handleError">
          <IconLine name="home" aria-hidden="true" />
          <span>Về trang chủ</span>
        </button>
        <button v-if="!is404" type="button" class="btn btn-outline" @click="retry">
          <IconLine name="repeat" aria-hidden="true" />
          <span>Thử lại</span>
        </button>
        <button
          type="button"
          class="btn btn-offline-trigger"
          aria-label="Mở thông tin hỗ trợ ngoại tuyến"
          @click="showOfflinePanel = true"
        >
          <IconLine name="phone" aria-hidden="true" />
          <span>Thông tin ngoại tuyến</span>
        </button>
      </div>

      <ClientOnly>
        <OfflineTerroirPanel
          v-model:open="showOfflinePanel"
          :is-offline="false"
          @close="showOfflinePanel = false"
        />
      </ClientOnly>

      <div class="error-technical-footer">
        <span class="error-code-badge">Mã trạng thái: {{ statusCode }}</span>
      </div>
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { captureClientError, installGlobalErrorCapture } from '~/composables/useClientError'

const props = defineProps<{ error: { statusCode?: number; message?: string; url?: string } }>()

const statusCode = computed(() => props.error?.statusCode || 500)
const is404 = computed(() => props.error?.statusCode === 404)
const showOfflinePanel = ref(false)
const q = ref('')

const quickLinks = [
  { to: '/du-lich', icon: 'compass', title: 'Du lịch và di sản', subtitle: 'Điểm tham quan, di tích và làng nghề' },
  { to: '/am-thuc', icon: 'bowl', title: 'Ẩm thực địa phương', subtitle: 'Món ngon và đặc sản Vĩnh Long' },
  { to: '/ban-do', icon: 'map', title: 'Bản đồ địa điểm', subtitle: 'Vị trí điểm đến và bến phà' },
  { to: '/danh-ba', icon: 'phone', title: 'Danh bạ khẩn cấp', subtitle: 'Số điện thoại hỗ trợ và y tế 24/7' },
] as const

function goSearch() {
  const term = q.value.trim()
  if (term) navigateTo(`/tim-kiem?q=${encodeURIComponent(term)}`)
}

onMounted(() => {
  try {
    installGlobalErrorCapture()
    const code = props.error?.statusCode
    if (code !== 404) {
      captureClientError(
        `error.vue: HTTP ${code}`,
        props.error?.message || `status ${code}`,
        { statusCode: code, url: props.error?.url },
      )
    }
  } catch {
    /* capture không bao giờ làm vỡ trang lỗi */
  }
})

const message = computed(() => {
  const code = props.error?.statusCode
  if (code === 404) return 'Trang bạn tìm kiếm hiện không còn ở địa chỉ này. Vui lòng tìm kiếm lại hoặc quay về trang chủ.'
  if (code === 403) return 'Bạn chưa có quyền truy cập trang này. Vui lòng liên hệ hỗ trợ nếu cần cấp quyền.'
  return 'Hệ thống đang gặp sự cố tạm thời. Vui lòng thử tải lại trang sau ít phút.'
})

function handleError() {
  clearError({ redirect: '/' })
}

function retry() {
  const raw = props.error?.url || window.location.pathname
  const url = raw.startsWith('/') && !raw.startsWith('//') ? raw : '/'
  clearError()
  navigateTo(url, { replace: true })
}

useSeoMeta({
  title: `${statusCode.value} | Vĩnh Long 360`,
  robots: 'noindex, nofollow',
  ogTitle: `${statusCode.value} | Vĩnh Long 360`,
  twitterCard: 'summary_large_image',
})
</script>

<style scoped>
.error-page {
  min-height: 80vh;
  min-height: 80dvh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-8) var(--space-4);
  background: var(--color-canvas);
  color: var(--color-text);
}

.error-content {
  width: 100%;
  max-width: 660px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: var(--space-4);
}

.error-code-pill {
  display: inline-flex;
  align-items: center;
  padding: var(--space-1) var(--space-3);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-pill, 999px);
  background: var(--color-surface);
  color: var(--color-text-muted);
  font-family: var(--font-mono, monospace);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  font-variant-numeric: tabular-nums;
}

.error-heading {
  margin: 0;
  font-family: var(--font-editorial);
  font-size: var(--font-size-headline);
  font-weight: var(--weight-title);
  color: var(--color-text);
  line-height: 1.3;
}

.error-msg {
  margin: 0;
  font-size: var(--font-size-body);
  color: var(--color-text-muted);
  line-height: 1.65;
  max-width: 56ch;
}

.error-search {
  display: flex;
  gap: var(--space-2);
  width: 100%;
  max-width: 480px;
  margin-inline: auto;
}

.error-search-input {
  flex: 1;
  min-width: 0;
  min-height: 44px;
  padding: 0 var(--space-4);
  font-family: var(--font-body, inherit);
  font-size: var(--font-size-body);
  color: var(--color-text);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-control);
  outline: none;
}

.error-search-input:focus {
  border-color: var(--color-action);
}

.error-search-input:focus-visible,
.error-search-btn:focus-visible,
.safe-haven-card:focus-visible,
.btn:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.error-search-btn {
  min-width: 44px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-1);
  padding: 0 var(--space-4);
  background: var(--color-action);
  color: var(--color-on-action);
  border: none;
  border-radius: var(--radius-control);
  font-weight: var(--weight-title-sm);
  cursor: pointer;
}

.safe-haven-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-3);
  width: 100%;
  margin: var(--space-2) 0;
}

.safe-haven-card {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-height: 52px;
  padding: var(--space-3) var(--space-4);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  color: var(--color-text);
  text-decoration: none;
  text-align: left;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.safe-haven-card:hover {
  background: var(--color-surface-raised);
  border-color: var(--color-action);
}

.safe-haven-card strong {
  display: block;
  font-family: var(--font-sans);
  font-size: var(--font-size-body);
  font-weight: var(--weight-semibold);
}

.safe-haven-card small {
  display: block;
  font-size: var(--font-size-label);
  color: var(--color-text-muted);
}

.error-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--space-3);
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  min-height: 44px;
  padding: 0 var(--space-5);
  border-radius: var(--radius-control);
  font-size: var(--font-size-body);
  font-weight: var(--weight-title-sm);
  cursor: pointer;
  text-decoration: none;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.btn-primary {
  background: var(--color-action);
  color: var(--color-on-action);
  border: none;
}

.btn-outline,
.btn-offline-trigger {
  background: var(--color-surface);
  color: var(--color-text);
  border: 1px solid var(--color-border);
}

.btn-outline:hover,
.btn-offline-trigger:hover {
  background: var(--color-surface-raised);
  border-color: var(--color-action);
}

.error-technical-footer {
  margin-top: var(--space-2);
  font-size: var(--font-size-label);
  color: var(--color-text-muted);
}

.error-code-badge {
  font-family: var(--font-mono, monospace);
  padding: 2px 8px;
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-control);
  font-variant-numeric: tabular-nums;
}
</style>
