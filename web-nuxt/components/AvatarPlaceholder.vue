<template>
  <img
    v-if="src && !broken"
    ref="imgRef"
    :src="src"
    :alt="alt || ''"
    width="80"
    height="80"
    class="avatar-placeholder-img"
    loading="lazy"
    decoding="async"
    @error="broken = true"
  />
  <svg v-else viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg" class="avatar-placeholder" aria-hidden="true">
    <rect width="80" height="80" rx="40" fill="var(--color-brand)" />
    <circle cx="40" cy="30" r="14" fill="rgba(var(--white-rgb), .35)" />
    <ellipse cx="40" cy="68" rx="22" ry="18" fill="rgba(var(--white-rgb), .25)" />
    <text v-if="initial" x="40" y="38" text-anchor="middle" fill="var(--white)" font-size="28" font-weight="800" font-family="system-ui">{{ initial }}</text>
  </svg>
</template>

<script setup lang="ts">
const props = defineProps<{ src?: string | null; initial?: string; alt?: string }>()

const broken = ref(false)
const imgRef = ref<HTMLImageElement | null>(null)

function checkHydratedBrokenImg() {
  const el = imgRef.value
  if (el && el.complete && el.naturalWidth === 0) {
    broken.value = true
  }
}

watch(() => props.src, () => {
  broken.value = false
  nextTick(checkHydratedBrokenImg)
})

onMounted(checkHydratedBrokenImg)
</script>

<style scoped>
.avatar-placeholder,
.avatar-placeholder-img { width: 100%; height: 100%; }
.avatar-placeholder-img { object-fit: cover; display: block; border-radius: inherit; }
</style>
