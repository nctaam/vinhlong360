<template>
  <div class="page access-denied-page" data-color-system="tri-region-v1">
    <SystemStatePanel
      kind="permission-denied"
      title="Bạn chưa có quyền truy cập"
      :description="description"
      :details="requiredDetail"
      :primary-label="primaryLabel"
      secondary-label="Về trang chủ"
      @primary="openAllowedArea"
      @secondary="navigateTo('/')"
    />
  </div>
</template>

<script setup lang="ts">
import { firstAdminRoute, resolveAdminScopes } from '~/utils/adminAccess'

const { user } = useAuth()

useSeoMeta({
  title: 'Không đủ quyền truy cập | Vĩnh Long 360',
  description: 'Tài khoản hiện tại không có phạm vi cần thiết để mở màn hình này.',
  robots: 'noindex, nofollow',
  ogTitle: 'Không đủ quyền truy cập | Vĩnh Long 360',
  twitterCard: 'summary_large_image',
})

const scopes = computed(() => resolveAdminScopes(user.value))
const landing = computed(() => firstAdminRoute(scopes.value))

const description = computed(() => 'Tài khoản hiện tại không có quyền mở màn hình này. Bạn có thể quay về trang chủ hoặc khu vực được phép.')
const requiredDetail = computed(() => undefined)
const primaryLabel = computed(() => landing.value === '/' ? 'Về trang chủ' : 'Mở khu vực được phép')

function openAllowedArea() {
  return navigateTo(landing.value)
}
</script>

<style scoped>
.access-denied-page {
  display: grid;
  min-height: min(72vh, 760px);
  min-height: min(72dvh, 760px);
  padding: clamp(var(--space-8), 8vw, var(--space-16)) var(--page-gutter, var(--space-4));
  place-items: center;
  background: var(--bg);
}
</style>
