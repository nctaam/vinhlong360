<template>
  <Teleport to="body" :disabled="!isModalOpen">
  <div
    v-if="shouldShow"
    class="offline-terroir-panel"
    data-offline-terroir-panel
    :role="isModalOpen ? undefined : 'region'"
    :aria-label="isModalOpen ? undefined : 'Bảng hỗ trợ đường thủy khi ngoại tuyến'"
  >
    <!-- Scrim when open as overlay/modal -->
    <div v-if="isModalOpen" class="offline-panel-scrim" aria-hidden="true" @click="dismissModal" />

    <div
      ref="panelContainerRef"
      class="offline-panel-container"
      :class="{ 'as-modal': isModalOpen }"
      :role="isModalOpen ? 'dialog' : undefined"
      :aria-modal="isModalOpen ? 'true' : undefined"
      :aria-label="isModalOpen ? 'Thông tin hỗ trợ đường thủy và khẩn cấp' : undefined"
      :tabindex="isModalOpen ? -1 : undefined"
    >
      <!-- Status Banner -->
      <div class="offline-status-banner">
        <div class="status-left">
          <span class="offline-pulse-icon" aria-hidden="true">
            <VernacularGlyph name="three-plank-sampan" :size="20" accent="clay" />
          </span>
          <div>
            <strong v-if="effectiveOffline" class="status-title">Chế độ ngoại tuyến</strong>
            <strong v-else class="status-title">Thông tin hỗ trợ khẩn cấp</strong>
            <p class="status-desc">
              {{ networkText }}
            </p>
          </div>
        </div>

        <div class="status-right">
          <button
            type="button"
            class="offline-toggle-btn"
            :aria-expanded="expanded"
            :aria-label="expanded ? 'Thu gọn bảng cứu hộ' : 'Mở rộng bảng cứu hộ'"
            @click="expanded = !expanded"
          >
            <IconLine :name="expanded ? 'chevron-up' : 'chevron-down'" aria-hidden="true" />
          </button>
          <button
            v-if="isModalOpen"
            type="button"
            class="offline-close-btn"
            aria-label="Đóng bảng cứu hộ"
            @click="dismissModal"
          >
            <IconLine name="x" aria-hidden="true" />
          </button>
        </div>
      </div>

      <!-- Collapsible Body Content -->
      <div v-if="expanded" class="offline-panel-body">
        <!-- Section 1: Astronomical Tide Almanac (Computed Offline) -->
        <section class="offline-section" aria-labelledby="offline-tide-heading">
          <h2 id="offline-tide-heading" class="offline-section-title">
            <VernacularGlyph name="barringtonia-flower" :size="16" accent="silt" />
            <span>Lịch con nước (tính toán ngoại tuyến)</span>
          </h2>

          <div class="tide-almanac-card">
            <div class="tide-state-row">
              <div class="tide-pill">
                <span class="tide-indicator-dot" aria-hidden="true" />
                <strong>{{ tide.tidePhaseLabel }}</strong>
              </div>
              <span class="tide-flow-badge">{{ tide.waterFlowLabel }} ({{ tide.waterLevelMeters }}m)</span>
            </div>
            <p class="tide-wisdom">
              <em>“{{ tide.folkWisdom }}”</em>
            </p>
            <p class="tide-desc">
              {{ tide.waterFlowDesc }}
            </p>
          </div>
        </section>

        <!-- Section 2: Terroir Field Navigation Notes -->
        <section class="offline-section" aria-labelledby="offline-nav-heading">
          <h2 id="offline-nav-heading" class="offline-section-title">
            <IconLine name="compass" aria-hidden="true" />
            <span>Chỉ dẫn qua sông và thông tin khẩn cấp</span>
          </h2>

          <div class="offline-nav-card">
            <p class="nav-coords-row">
              <span>{{ fieldHubLabel }}:</span>
              <strong class="coords-value">{{ fieldCoordsText }}</strong>
            </p>
            <ul class="offline-notes-list">
              <li v-for="(note, idx) in fieldNotes" :key="idx">
                <strong>{{ note.title }}:</strong> {{ note.detail }}
              </li>
            </ul>
          </div>
        </section>

        <!-- Section 3: 24/7 Emergency Rescue Contacts -->
        <section class="offline-section" aria-labelledby="offline-emergency-heading">
          <h2 id="offline-emergency-heading" class="offline-section-title">
            <IconLine name="phone" aria-hidden="true" />
            <span>Số điện thoại cứu hộ đường thủy và khẩn cấp</span>
          </h2>

          <div class="emergency-contacts-grid">
            <a
              v-for="c in EMERGENCY_CONTACTS"
              :key="c.phone"
              :href="'tel:' + c.tel"
              class="emergency-contact-btn"
              :aria-label="'Gọi ' + c.name + ': ' + c.phone"
            >
              <div class="contact-info">
                <strong class="contact-name">{{ c.name }}</strong>
                <span class="contact-role">{{ c.role }}</span>
              </div>
              <span class="contact-call-action">
                <IconLine name="phone" aria-hidden="true" />
                <span class="contact-phone-num">{{ c.phone }}</span>
              </span>
            </a>
          </div>
        </section>
      </div>
    </div>
  </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useCognitiveTerroir } from '~/composables/useCognitiveTerroir'
import { PROVINCE_CONFIG, PROVINCE_EMERGENCY_HOTLINES } from '~/utils/provinceConfig'

const props = withDefaults(defineProps<{
  isOffline?: boolean
  open?: boolean
  modelValue?: boolean
}>(), {
  isOffline: undefined,
  open: false,
  modelValue: false,
})

const emit = defineEmits<{
  (e: 'update:open', val: boolean): void
  (e: 'update:modelValue', val: boolean): void
  (e: 'close'): void
}>()

const { tide, isOffline: terroirOffline } = useCognitiveTerroir()

const effectiveOffline = computed(() => {
  if (typeof props.isOffline === 'boolean') return props.isOffline
  return terroirOffline.value
})

const isModalOpen = computed(() => props.open || props.modelValue)
const shouldShow = computed(() => effectiveOffline.value || isModalOpen.value)
const panelContainerRef = ref<HTMLElement | null>(null)

const expanded = ref(true)

const networkText = computed(() => {
  if (effectiveOffline.value) {
    return 'Mất kết nối Internet, đang hiển thị lịch con nước và danh bạ cứu hộ có thể xem ngoại tuyến.'
  }
  return 'Thông tin hỗ trợ khẩn cấp dùng được cả khi không có mạng.'
})

const fieldHubLabel = PROVINCE_CONFIG.offlineFieldNotes?.hubLabel || PROVINCE_CONFIG.weather.measurePoint.label
const fieldCoordsText = PROVINCE_CONFIG.offlineFieldNotes?.coordsText || `${PROVINCE_CONFIG.weather.measurePoint.coordinates[0].toFixed(3)}° N, ${PROVINCE_CONFIG.weather.measurePoint.coordinates[1].toFixed(3)}° E`
const fieldNotes = PROVINCE_CONFIG.offlineFieldNotes?.notes?.length
  ? PROVINCE_CONFIG.offlineFieldNotes.notes
  : [{ title: PROVINCE_CONFIG.identity.provinceName, detail: PROVINCE_CONFIG.identity.tagline }]

const EMERGENCY_CONTACTS = PROVINCE_EMERGENCY_HOTLINES.map(h => ({
  name: h.name,
  role: h.service_scope,
  phone: h.phone,
  tel: h.tel_uri.replace(/^tel:/, ''),
}))

function dismissModal() {
  emit('update:open', false)
  emit('update:modelValue', false)
  emit('close')
}

useModalA11y(isModalOpen, panelContainerRef, {
  onClose: dismissModal,
  trapFocus: true,
  lockScroll: true,
  inertBackground: true,
})
</script>

<style scoped>
.offline-terroir-panel {
  position: relative;
  width: 100%;
  z-index: var(--z-sticky);
}

.offline-panel-scrim {
  position: fixed;
  inset: 0;
  background: color-mix(in srgb, var(--night-canvas) 60%, transparent);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  z-index: var(--z-modal);
}

.offline-panel-container {
  width: 100%;
  background: var(--color-surface);
  color: var(--color-text);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  box-shadow: var(--shadow-md);
  overflow: hidden;
  transition: background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.offline-panel-container.as-modal {
  position: fixed;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  max-width: 600px;
  width: 95%;
  max-height: 85vh;
  max-height: 85dvh;
  z-index: var(--z-modal);
  box-shadow: var(--shadow-xl);
  overflow-y: auto;
  overscroll-behavior: contain;
  margin-bottom: var(--space-fib-3);
}

.offline-status-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-fib-2) var(--space-fib-3);
  background: color-mix(in srgb, var(--color-material-clay) 8%, var(--color-surface));
  border-bottom: 1px solid var(--color-border);
}

.status-left {
  display: flex;
  align-items: center;
  gap: var(--space-fib-2);
}

.offline-pulse-icon {
  display: flex;
  align-items: center;
  justify-content: center;
}

.status-title {
  font-size: var(--font-size-body);
  font-weight: var(--weight-bold);
  line-height: 1.3;
  text-wrap: balance;
  color: var(--color-material-clay);
}

.status-desc {
  margin: 2px 0 0;
  font-size: var(--font-size-label);
  line-height: 1.45;
  text-wrap: pretty;
  color: var(--color-text-muted);
}

.status-right {
  display: flex;
  align-items: center;
  gap: var(--space-fib-1);
}

.offline-toggle-btn,
.offline-close-btn {
  min-width: 44px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-control);
  color: var(--color-text);
  cursor: pointer;
}
.offline-toggle-btn:focus-visible,
.offline-close-btn:focus-visible,
.emergency-contact-btn:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.offline-panel-body {
  padding: var(--space-fib-3);
  display: flex;
  flex-direction: column;
  gap: var(--space-fib-3);
}

.offline-section {
  display: flex;
  flex-direction: column;
  gap: var(--space-fib-1);
}

.offline-section-title {
  display: flex;
  align-items: center;
  gap: var(--space-fib-1);
  font-size: var(--font-size-caption);
  font-weight: var(--weight-title-sm);
  color: var(--color-text-muted);
  margin: 0;
}

.tide-almanac-card,
.offline-nav-card {
  padding: var(--space-fib-2) 0;
  background: transparent;
  border: 0;
  border-block: 1px solid var(--color-border);
  border-radius: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-fib-1);
}

.tide-state-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.tide-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: var(--font-size-body);
  color: var(--color-text);
}

.tide-indicator-dot {
  width: 8px;
  height: 8px;
  border-radius: var(--radius-pill, 999px);
  background: var(--alluvial-gold);
}

.tide-flow-badge {
  font-size: var(--font-size-caption);
  line-height: 1.35;
  font-variant-numeric: tabular-nums;
  font-weight: var(--weight-bold);
  color: var(--color-action);
}

.tide-wisdom {
  margin: 0;
  font-size: var(--font-size-caption);
  font-family: var(--font-sans);
  line-height: 1.5;
  text-wrap: pretty;
  color: var(--color-text-muted);
}

.tide-desc {
  margin: 0;
  font-size: var(--font-size-label);
  line-height: 1.5;
  text-wrap: pretty;
  color: var(--color-text-muted);
}

.nav-coords-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 0;
  font-size: var(--font-size-caption);
}

.coords-value {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  color: var(--color-action);
}

.offline-notes-list {
  margin: var(--space-fib-1) 0 0;
  padding-left: var(--space-fib-3);
  font-size: var(--font-size-label);
  color: var(--color-text-muted);
  line-height: 1.5;
}

.emergency-contacts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 0 var(--space-fib-3);
  border-block-start: 1px solid var(--color-border);
}

.emergency-contact-btn {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 48px;
  padding: var(--space-fib-2) 0;
  background: transparent;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
  color: var(--color-text);
  text-decoration: none;
  transition: border-color 0.15s ease, color 0.15s ease;
}

.emergency-contact-btn:hover {
  border-block-end-color: var(--alluvial-gold);
}

.contact-info {
  display: flex;
  flex-direction: column;
}

.contact-name {
  font-size: var(--font-size-caption);
  font-weight: var(--weight-title-sm);
  line-height: 1.35;
  overflow-wrap: break-word;
  color: var(--color-text);
}

.contact-role {
  font-size: var(--font-size-label);
  line-height: 1.4;
  text-wrap: pretty;
  color: var(--color-text-muted);
}

.contact-call-action {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  border-radius: var(--radius-control);
  background: var(--color-action);
  color: var(--color-on-action);
  font-size: var(--font-size-label);
  font-weight: var(--weight-bold);
  line-height: 1.35;
  white-space: nowrap;
}

.contact-phone-num {
  font-variant-numeric: tabular-nums;
}

@media (prefers-reduced-motion: reduce) {
  .emergency-contact-btn {
    transition: none;
  }
}
</style>
