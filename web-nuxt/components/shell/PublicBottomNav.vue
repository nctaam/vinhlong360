<template>
  <nav class="public-bottom-nav" aria-label="Điều hướng nhanh">
    <NuxtLink
      v-for="item in items"
      :key="item.to"
      :to="item.to"
      class="public-bottom-nav-item"
      data-mobile-nav-item
      :class="{ active: isActive(item.to) }"
      :aria-current="isActive(item.to) ? 'page' : undefined"
    >
      <IconLine :name="item.icon" aria-hidden="true" />
      <span>{{ item.label }}</span>
    </NuxtLink>
  </nav>
</template>

<script setup lang="ts">
const route = useRoute()

const items = [
  { to: '/', label: 'Trang chủ', icon: 'home' },
  { to: '/du-lich', label: 'Du lịch', icon: 'compass' },
  { to: '/dia-diem', label: 'Địa điểm', icon: 'pin' },
  { to: '/ban-do', label: 'Bản đồ', icon: 'map' },
  { to: '/tai-khoan', label: 'Tài khoản', icon: 'user' },
] as const

function isActive(path: string) {
  if (path === '/') return route.path === '/'
  if (path === '/tai-khoan') {
    return route.path === '/tai-khoan' || route.path.startsWith('/tai-khoan/') || route.path === '/da-luu'
  }
  return route.path === path || route.path.startsWith(`${path}/`)
}
</script>
