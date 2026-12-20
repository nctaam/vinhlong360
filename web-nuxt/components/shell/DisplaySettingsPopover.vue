<template>
  <div ref="popoverRoot" class="display-settings-wrapper">
    <button
      ref="triggerRef"
      type="button"
      class="display-settings-trigger theme-mode-btn"
      :class="{ 'has-active': hasActiveMode, 'is-open': isOpen }"
      :aria-expanded="isOpen"
      aria-haspopup="dialog"
      aria-label="Cỡ chữ và hiển thị (Alt+E, Alt+S)"
      :title="triggerTooltip"
      @click="toggleOpen"
    >
      <VernacularGlyph name="field-compass" :size="16" aria-hidden="true" />
      <span class="display-settings-trigger-text sr-only-md-down">Cỡ chữ và hiển thị</span>
      <span v-if="hasActiveMode" class="display-settings-counter" aria-hidden="true">
        {{ activeCount }}
      </span>
      <IconLine name="chevron-down" class="display-settings-caret" :class="{ 'is-rotated': isOpen }" aria-hidden="true" />
    </button>

    <Transition name="popover-fade">
      <div
        v-if="isOpen"
        class="display-settings-card"
        role="dialog"
        aria-modal="false"
        aria-label="Bảng tùy chọn cỡ chữ và hiển thị"
      >
        <div class="display-settings-header">
          <div class="display-settings-titles">
            <span class="display-settings-title">Cỡ chữ và hiển thị</span>
            <span class="display-settings-subtitle">Tùy chỉnh cỡ chữ và độ tương phản</span>
          </div>
          <button
            ref="closeBtnRef"
            type="button"
            class="display-settings-close-btn"
            aria-label="Đóng bảng tùy chọn"
            @click="closePopover(true)"
          >
            <IconLine name="chevron-up" aria-hidden="true" />
          </button>
        </div>

        <div class="display-settings-list" role="group" aria-label="Danh sách tùy chọn hiển thị">
          <!-- 1. Chữ lớn dễ đọc -->
          <div class="display-settings-item" :class="{ 'is-active': isElderMode }">
            <div class="display-settings-icon-box">
              <VernacularGlyph name="elder-glasses" :size="20" aria-hidden="true" />
            </div>
            <div class="display-settings-info">
              <div class="display-settings-name-row">
                <span class="display-settings-item-name">Chữ lớn dễ đọc</span>
                <kbd class="display-settings-badge-kbd">Alt+E</kbd>
              </div>
              <p class="display-settings-item-desc">Tăng cỡ chữ và khoảng cách dòng để dễ đọc hơn</p>
            </div>
            <button
              type="button"
              class="display-settings-toggle-btn"
              :class="{ 'is-checked': isElderMode }"
              role="switch"
              :aria-checked="isElderMode"
              aria-label="Bật hoặc tắt chế độ chữ lớn (Alt+E)"
              @click="toggleElderMode()"
            >
              <span class="toggle-rail">
                <span class="toggle-knob"></span>
              </span>
            </button>
          </div>

          <!-- 2. Nắng Gắt Sông Nước -->
          <div class="display-settings-item" :class="{ 'is-active': isHighGlare }">
            <div class="display-settings-icon-box">
              <VernacularGlyph name="sun-glare" :size="20" aria-hidden="true" />
            </div>
            <div class="display-settings-info">
              <div class="display-settings-name-row">
                <span class="display-settings-item-name">Tương phản ngoài trời</span>
                <kbd class="display-settings-badge-kbd">Alt+S</kbd>
              </div>
              <p class="display-settings-item-desc">Tăng độ tương phản để dễ nhìn khi xem ngoài trời</p>
            </div>
            <button
              type="button"
              class="display-settings-toggle-btn"
              :class="{ 'is-checked': isHighGlare }"
              role="switch"
              :aria-checked="isHighGlare"
              aria-label="Bật hoặc tắt chế độ tương phản ngoài trời (Alt+S)"
              @click="toggleHighGlare()"
            >
              <span class="toggle-rail">
                <span class="toggle-knob"></span>
              </span>
            </button>
          </div>

          <!-- 3. Sinh Thái Sông Nước -->
          <div class="display-settings-item" :class="{ 'is-active': isEcoTerroir }">
            <div class="display-settings-icon-box">
              <VernacularGlyph name="eco-routing" :size="20" aria-hidden="true" />
            </div>
            <div class="display-settings-info">
              <div class="display-settings-name-row">
                <span class="display-settings-item-name">Tiết kiệm dữ liệu</span>
              </div>
              <p class="display-settings-item-desc">Giảm hiệu ứng và tải dữ liệu nền khi sóng yếu</p>
            </div>
            <button
              type="button"
              class="display-settings-toggle-btn eco-mode-toggle"
              :class="{ 'is-checked': isEcoTerroir }"
              role="switch"
              :aria-checked="isEcoTerroir"
              aria-label="Bật hoặc tắt chế độ tiết kiệm dữ liệu"
              @click="toggleEcoMode()"
            >
              <span class="toggle-rail">
                <span class="toggle-knob"></span>
              </span>
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue'
import { useCognitiveTerroir } from '~/composables/useCognitiveTerroir'

const {
  isElderMode,
  isHighGlare,
  isEcoTerroir,
  toggleElderMode,
  toggleHighGlare,
  toggleEcoMode,
} = useCognitiveTerroir()

const popoverRoot = ref<HTMLElement | null>(null)
const triggerRef = ref<HTMLButtonElement | null>(null)
const closeBtnRef = ref<HTMLButtonElement | null>(null)
const isOpen = ref(false)

const activeCount = computed(() => {
  let count = 0
  if (isElderMode.value) count++
  if (isHighGlare.value) count++
  if (isEcoTerroir.value) count++
  return count
})

const hasActiveMode = computed(() => activeCount.value > 0)

const triggerTooltip = computed(() => {
  if (hasActiveMode.value) {
    return `Đang bật ${activeCount.value} tùy chọn hiển thị (Alt+E, Alt+S)`
  }
  return 'Cỡ chữ và hiển thị (Alt+E, Alt+S)'
})

function toggleOpen() {
  if (isOpen.value) {
    closePopover(false)
    return
  }
  isOpen.value = true
  nextTick(() => closeBtnRef.value?.focus())
}

function closePopover(restoreFocus = false) {
  if (!isOpen.value) return
  isOpen.value = false
  if (restoreFocus) nextTick(() => triggerRef.value?.focus())
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape' && isOpen.value) {
    event.preventDefault()
    closePopover(true)
  }
}

function handleClickOutside(event: MouseEvent) {
  if (!isOpen.value) return
  if (popoverRoot.value && !popoverRoot.value.contains(event.target as Node)) {
    closePopover(false)
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  document.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  document.removeEventListener('keydown', handleKeydown)
})
</script>
