<template>
  <div class="theme-mode-control" data-theme-control>
    <button
      type="button"
      data-theme-toggle
      :data-theme-mode="selectedMode"
      :aria-pressed="selectedMode === 'dark'"
      :aria-label="nextModeLabel"
      :title="nextModeLabel"
      @click="toggleMode"
    >
      <IconLine :name="selectedMode === 'dark' ? 'sun' : 'moon'" aria-hidden="true" />
      <span class="theme-mode-label sr-only">{{ nextModeLabel }}</span>
    </button>
  </div>
</template>

<script setup lang="ts">
type Mode = 'light' | 'dark'
const colorMode = useColorMode()
const accessibility = useAccessibilityProfile({ colorMode, autoHydrate: false })
const selectedMode = computed<Mode>(() => accessibility.profile.value.theme === 'nocturne' ? 'dark' : 'light')
const nextModeLabel = computed(() =>
  selectedMode.value === 'dark' ? 'Chuyển sang giao diện sáng' : 'Chuyển sang giao diện tối',
)

watch(() => colorMode.preference, (preference) => {
  const nextTheme = preference === 'dark' ? 'nocturne' : 'parchment'
  if (accessibility.profile.value.theme !== nextTheme) accessibility.setProfile({ theme: nextTheme })
})

onMounted(() => {
  accessibility.hydrate()
})

function toggleMode() {
  const nextMode: Mode = selectedMode.value === 'dark' ? 'light' : 'dark'
  colorMode.preference = nextMode
  accessibility.setProfile({ theme: nextMode === 'dark' ? 'nocturne' : 'parchment' })
}
</script>
