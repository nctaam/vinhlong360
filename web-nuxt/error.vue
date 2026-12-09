<template>
  <div class="error-page" data-color-system="tri-region-v1">
    <div class="error-content" role="alert">
      <!-- Mekong Cultural Visual: Bến Đò Lỡ Chuyến -->
      <div class="error-illust" aria-hidden="true">
        <div class="illust-halo">
          <VernacularGlyph name="three-plank-sampan" :size="64" accent="clay" />
        </div>
      </div>

      <!-- Cultural Heritage Narrative -->
      <h1 class="error-heading">
        {{ is404 ? 'Bến Đò Lỡ Chuyến — Không tìm thấy trang' : 'Con Nước Tạm Đứng — Tạm thời không tải được trang' }}
      </h1>

      <p class="error-msg">
        {{ is404 ? 'Dòng sông Cổ Chiên mênh mông — đôi khi liên kết bạn tìm đã đổi địa chỉ hoặc không còn tồn tại. Bạn có thể tìm kiếm hoặc chọn các mục chính bên dưới.' : message }}
      </p>

      <!-- 404: Tìm kiếm nhanh & Lối rẽ về bến an toàn -->
      <div v-if="is404" class="error-discovery">
        <div class="error-search" role="search">
          <input
            v-model="q"
            type="search"
            class="error-search-input"
            placeholder="Tìm di sản, món ngon, bến đò…"
            aria-label="Tìm kiếm trên vinhlong360"
            @keyup.enter="goSearch"
          />
          <button type="button" class="error-search-btn" @click="goSearch">
            <IconLine name="search" aria-hidden="true" />
            <span>Tìm</span>
          </button>
        </div>

        <p class="error-discovery-label">Hoặc truy cập nhanh:</p>
        <nav class="error-links" aria-label="Liên kết phổ biến">
          <NuxtLink v-for="l in popularLinks" :key="l.to" :to="l.to" class="error-link-pill">
            <IconLine v-if="l.icon" :name="l.icon" class="error-link-pill__icon" />
            <span>{{ l.label }}</span>
          </NuxtLink>
        </nav>
      </div>

      <!-- 4 Safe Haven Waypoint Cards -->
      <div class="safe-haven-grid">
        <button type="button" class="safe-haven-card haven-primary" @click="handleError">
          <IconLine name="home" aria-hidden="true" />
          <div>
            <strong>Về trang chủ</strong>
            <small>Trang chủ Vĩnh Long 360</small>
          </div>
        </button>

        <NuxtLink to="/ban-do" class="safe-haven-card">
          <IconLine name="map" aria-hidden="true" />
          <div>
            <strong>Bản đồ địa điểm</strong>
            <small>Vị trí điểm đến &amp; bến đò</small>
          </div>
        </NuxtLink>

        <NuxtLink to="/am-thuc" class="safe-haven-card">
          <IconLine name="bowl" aria-hidden="true" />
          <div>
            <strong>Ký Sự Ẩm Thực</strong>
            <small>Món ngon &amp; đặc sản miệt vườn</small>
          </div>
        </NuxtLink>

        <NuxtLink to="/danh-ba" class="safe-haven-card">
          <IconLine name="phone" aria-hidden="true" />
          <div>
            <strong>Danh bạ khẩn cấp</strong>
            <small>Số điện thoại hỗ trợ &amp; y tế 24/7</small>
          </div>
        </NuxtLink>
      </div>

      <!-- Actions & Offline Rescue Trigger -->
      <div class="error-actions">
        <button type="button" class="btn btn-primary" @click="handleError">
          <IconLine name="home" aria-hidden="true" />
          <span>Về trang chủ</span>
        </button>
        <button type="button" v-if="!is404" class="btn btn-outline" @click="retry">
          <IconLine name="repeat" aria-hidden="true" />
          <span>Thử lại</span>
        </button>
        <button
          type="button"
          class="btn btn-offline-trigger"
          aria-label="Kích hoạt bảng cứu hộ ngoại tuyến"
          @click="showOfflinePanel = true"
        >
          <VernacularGlyph name="three-plank-sampan" :size="18" accent="silt" />
          <span>Chế độ Cứu hộ Ngoại tuyến</span>
        </button>
      </div>

      <!-- Offline Terroir Panel Modal Triggered when Requested -->
      <ClientOnly>
        <OfflineTerroirPanel
          v-model:open="showOfflinePanel"
          :is-offline="true"
          @close="showOfflinePanel = false"
        />
      </ClientOnly>

      <!-- Technical Status at Footer -->
      <footer class="error-technical-footer">
        <span class="error-code-badge">Mã trạng thái: {{ error?.statusCode || 500 }}</span>
      </footer>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { captureClientError, installGlobalErrorCapture } from '~/composables/useClientError'

const props = defineProps<{ error: { statusCode?: number; message?: string; url?: string } }>()

const is404 = computed(() => props.error?.statusCode === 404)
const showOfflinePanel = ref(false)
const q = ref('')

const popularLinks = [
  { label: 'Du lịch', to: '/du-lich', icon: 'compass' },
  { label: 'Ẩm thực', to: '/am-thuc', icon: 'bowl' },
  { label: 'Sự kiện', to: '/su-kien', icon: 'calendar' },
  { label: 'OCOP', to: '/ocop', icon: 'gift' },
]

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
  title: `${props.error?.statusCode || 'Lỗi'} — vinhlong360`,
  robots: 'noindex, nofollow',
  ogTitle: `${props.error?.statusCode || 'Lỗi'} — vinhlong360`,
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
  padding: var(--space-fib-5) var(--space-fib-3);
  background: var(--color-canvas);
  color: var(--color-text);
}

.error-content {
  width: 100%;
  max-width: 680px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: var(--space-fib-3);
}

.error-illust {
  display: flex;
  align-items: center;
  justify-content: center;
}

.illust-halo {
  width: 110px;
  height: 110px;
  border-radius: var(--radius-pill, 999px);
  background: transparent;
  border: 1px solid var(--alluvial-gold);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: none;
}

.error-heading {
  margin: 0;
  font-family: var(--font-editorial);
  font-size: var(--font-size-headline);
  font-weight: var(--weight-title);
  color: var(--color-text);
  line-height: 1.35;
}

.error-msg {
  margin: 0;
  font-size: var(--font-size-body);
  color: var(--color-text-muted);
  line-height: 1.65;
  max-width: 58ch;
}

.error-discovery {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: var(--space-fib-2);
}

.error-search {
  display: flex;
  gap: var(--space-fib-1);
  width: 100%;
  max-width: 480px;
  margin-inline: auto;
}

.error-search-input {
  flex: 1;
  min-height: 44px;
  padding: 0 var(--space-fib-3);
  font-family: var(--font-body, inherit);
  font-size: var(--font-size-body);
  color: var(--color-text);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-control);
  outline: none;
}

.error-search-input:focus {
  border-color: var(--alluvial-gold);
}

.error-search-input:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.error-search-btn {
  min-width: 44px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 0 var(--space-fib-3);
  background: var(--color-action);
  color: var(--color-on-action);
  border: none;
  border-radius: var(--radius-control);
  font-weight: var(--weight-title-sm);
  cursor: pointer;
}
.error-search-btn:focus-visible,
.error-link-pill:focus-visible,
.safe-haven-card:focus-visible,
.btn:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.error-discovery-label {
  margin: var(--space-fib-1) 0 0;
  font-size: var(--font-size-caption);
  color: var(--color-text-muted);
}

.error-links {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--space-fib-1);
}

.error-link-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 44px;
  padding: 0 var(--space-fib-3);
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-pill, 999px);
  color: var(--color-text);
  text-decoration: none;
  font-size: var(--font-size-caption);
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.error-link-pill:hover {
  background: var(--color-surface-raised);
  border-color: var(--alluvial-gold);
}

.safe-haven-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 0 var(--space-fib-3);
  width: 100%;
  margin: var(--space-fib-2) 0;
  border-block-end: 1px solid var(--color-border);
}

.safe-haven-card {
  display: flex;
  align-items: center;
  gap: var(--space-fib-2);
  min-height: 52px;
  padding: var(--space-fib-2) 0;
  background: transparent;
  border: 0;
  border-block-start: 1px solid var(--color-border);
  border-radius: 0;
  color: var(--color-text);
  text-decoration: none;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.15s ease, color 0.15s ease;
}

.safe-haven-card:hover {
  background: transparent;
  border-block-start-color: var(--alluvial-gold);
}

.safe-haven-card strong {
  display: block;
  font-family: var(--font-editorial);
  font-size: var(--font-size-body);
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
  gap: var(--space-fib-2);
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-fib-1);
  min-height: 44px;
  padding: 0 var(--space-fib-4);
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

.btn-outline {
  background: var(--color-surface);
  color: var(--color-text);
  border: 1px solid var(--color-border);
}

.btn-offline-trigger {
  background: var(--color-surface);
  color: var(--color-material-clay);
  border: 1.5px solid var(--alluvial-gold);
}

.btn-offline-trigger:hover {
  background: var(--color-surface-raised);
}

.error-technical-footer {
  margin-top: var(--space-fib-3);
  font-size: var(--font-size-label);
  color: var(--color-text-muted);
}

.error-code-badge {
  font-family: monospace;
  padding: 2px 6px;
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-control);
}
</style>
