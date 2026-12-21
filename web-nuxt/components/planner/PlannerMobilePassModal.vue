<template>
  <Teleport to="body">
  <div
    v-if="open"
    ref="modalRef"
    class="planner-pass-modal"
    role="dialog"
    aria-modal="true"
    aria-labelledby="pass-modal-title"
  >
    <div class="planner-pass-modal__backdrop" aria-hidden="true" @click="close" />
    <div class="planner-pass-modal__sheet">
      <div class="planner-pass-modal__head">
        <div class="planner-pass-modal__brand">
          <div class="planner-pass-modal__badge-row">
            <span class="planner-pass-modal__pill">Thẻ lịch trình</span>
            <span class="planner-pass-modal__offline-pill">
              <IconLine name="wifi" aria-hidden="true" />
              <span>Khả dụng ngoại tuyến</span>
            </span>
          </div>
          <h2 id="pass-modal-title" class="planner-pass-modal__title">{{ title || `Lịch trình ${PROVINCE_CONFIG.identity.provinceName}` }}</h2>
        </div>
        <button
          type="button"
          class="planner-pass-modal__close"
          aria-label="Đóng thẻ lịch trình"
          @click="close"
        >
          <IconLine name="x" aria-hidden="true" />
        </button>
      </div>

      <div class="planner-pass-modal__card">
        <div class="planner-pass-modal__meta">
          <div>
            <span class="planner-pass-modal__label">Số điểm đến</span>
            <strong>{{ stops.length }} điểm</strong>
          </div>
          <div>
            <span class="planner-pass-modal__label">Phương thức</span>
            <strong>Đường bộ và đò sông</strong>
          </div>
        </div>

        <ol class="planner-pass-modal__timeline">
          <li v-for="(stop, i) in stops" :key="stop.id" class="planner-pass-modal__stop">
            <span class="planner-pass-modal__step-num">{{ i + 1 }}</span>
            <div class="planner-pass-modal__stop-info">
              <span v-if="stop.time" class="pass-stop-time">{{ stop.time }}</span>
              <strong class="planner-pass-modal__stop-name">{{ stop.name }}</strong>
              <span v-if="stop.address || stop.place_name" class="planner-pass-modal__stop-place">{{ stop.address || stop.place_name }}</span>
              <span v-if="stop.coords" class="planner-pass-modal__stop-place">GPS: {{ stop.coords[0].toFixed(5) }}, {{ stop.coords[1].toFixed(5) }}</span>
            </div>
          </li>
        </ol>

        <div class="planner-pass-modal__notice">
          <p>
            <strong>Cứu hộ và hỗ trợ địa phương:</strong> {{ supportHeadline }}
          </p>
        </div>
      </div>

      <div class="planner-pass-modal__foot">
        <span class="sr-only" role="status" aria-live="polite">{{ copied ? 'Đã chép địa chỉ và số điện thoại.' : '' }}</span>
        <button type="button" class="planner-pass-modal__btn-print" @click="copyOfflineText">
          <IconLine name="copy" aria-hidden="true" />
          <span>{{ copied ? 'Đã chép địa chỉ' : 'Chép địa chỉ và SĐT' }}</span>
        </button>
        <button type="button" class="planner-pass-modal__btn-print" @click="printPass">
          <IconLine name="printer" aria-hidden="true" />
          <span>In hoặc Lưu PDF</span>
        </button>
        <button type="button" class="planner-pass-modal__btn-done" @click="close">
          <span>Xong</span>
        </button>
      </div>
    </div>
  </div>
  </Teleport>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue'
import { PROVINCE_CONFIG, PROVINCE_EMERGENCY_HOTLINES } from '~/utils/provinceConfig'

const supportHotline = PROVINCE_EMERGENCY_HOTLINES.find(h => h.phone.includes('3822 188')) || PROVINCE_EMERGENCY_HOTLINES[0]
const supportNoteTitle = PROVINCE_CONFIG.offlineFieldNotes?.notes?.[0]?.title
const supportHeadline = supportNoteTitle
  ? `${supportNoteTitle} (24/7) · Đường dây nóng ${supportHotline?.phone || '114'}.`
  : `${supportHotline?.name || PROVINCE_CONFIG.identity.brandDisplayName} · Đường dây nóng ${supportHotline?.phone || '114'}.`

const props = defineProps<{
  open: boolean
  title: string
  stops: Array<{ id: string; name: string; place_name?: string; time?: string; address?: string; coords?: [number, number] | null }>
}>()

const emit = defineEmits<{
  (e: 'update:open', val: boolean): void
}>()

const modalRef = ref<HTMLElement | null>(null)
const isOpen = computed(() => props.open)
const copied = ref(false)
let copiedTimer: ReturnType<typeof setTimeout> | null = null

onBeforeUnmount(() => {
  if (copiedTimer) clearTimeout(copiedTimer)
})

function close() {
  emit('update:open', false)
}

useModalA11y(isOpen, modalRef, { onClose: close })

function printPass() {
  if (typeof window !== 'undefined') window.print()
}

async function copyOfflineText() {
  if (typeof navigator === 'undefined' || !navigator.clipboard) return
  const lines = [`[NGOẠI TUYẾN] ${props.title || PROVINCE_CONFIG.identity.provinceName}`]
  props.stops.forEach((s, i) => {
    const addr = s.address || s.place_name || PROVINCE_CONFIG.identity.provinceName
    const gps = s.coords ? ` (${s.coords[0].toFixed(5)}, ${s.coords[1].toFixed(5)})` : ''
    lines.push(`${i + 1}. ${s.time ? `[${s.time}] ` : ''}${s.name}: ${addr}${gps}`)
  })
  lines.push('', `Hỗ trợ: ${supportHeadline}`)
  try {
    await navigator.clipboard.writeText(lines.join('\n'))
    copied.value = true
    if (copiedTimer) clearTimeout(copiedTimer)
    copiedTimer = setTimeout(() => { copied.value = false }, 2200)
  } catch { /* ignore */ }
}
</script>

<style scoped>
.planner-pass-modal { position: fixed; inset: 0; z-index: var(--z-modal); display: flex; align-items: center; justify-content: center; padding: var(--space-4); }
.planner-pass-modal__backdrop { position: absolute; inset: 0; background: rgba(var(--black-rgb), 0.6); backdrop-filter: blur(4px); }
.planner-pass-modal__sheet { position: relative; width: min(520px, 100%); max-height: 90vh; max-height: 90dvh; overflow-y: auto; overscroll-behavior: contain; border-radius: var(--radius-sheet); background: var(--color-canvas); border: 1px solid var(--color-border); box-shadow: var(--shadow-lg); padding: var(--space-5); }
.planner-pass-modal__head, .planner-pass-modal__meta, .planner-pass-modal__foot { display: flex; justify-content: space-between; align-items: center; gap: var(--space-2); flex-wrap: wrap; }
.planner-pass-modal__head { align-items: flex-start; margin-bottom: var(--space-4); }
.planner-pass-modal__badge-row { display: flex; align-items: center; flex-wrap: wrap; gap: var(--space-2); margin-bottom: var(--space-1); }
.planner-pass-modal__pill { font-size: var(--text-2xs); font-weight: var(--weight-bold); text-transform: uppercase; letter-spacing: var(--tracking-caps); color: var(--color-brand); }
.planner-pass-modal__offline-pill { display: inline-flex; align-items: center; gap: var(--space-1); font-size: var(--text-2xs); color: var(--color-material-river); background: color-mix(in srgb, var(--color-material-river) 10%, transparent); border-radius: var(--radius-pill, 999px); padding: 2px var(--space-2); }
.planner-pass-modal__title { margin: 0; font-family: var(--font-editorial); font-size: var(--text-lg); }
.planner-pass-modal__close { display: inline-flex; align-items: center; justify-content: center; min-width: 44px; min-height: 44px; width: 44px; height: 44px; border-radius: var(--radius-pill, 999px); border: 1px solid var(--color-border); background: transparent; color: var(--color-text-muted); cursor: pointer; }
.planner-pass-modal__btn-print { display: inline-flex; align-items: center; justify-content: center; gap: var(--space-1); min-height: 44px; padding: var(--space-2) var(--space-3); border-radius: var(--radius-control, 8px); border: 1px solid var(--color-border); background: var(--color-canvas); color: inherit; cursor: pointer; font-size: var(--text-sm); }
.planner-pass-modal__btn-done { display: inline-flex; align-items: center; justify-content: center; min-height: 44px; padding: var(--space-2) var(--space-4); border-radius: var(--radius-control, 8px); border: none; background: var(--color-action); color: var(--color-on-action); cursor: pointer; font-size: var(--text-sm); font-weight: var(--weight-semibold); }
.planner-pass-modal__close:focus-visible,
.planner-pass-modal__btn-print:focus-visible,
.planner-pass-modal__btn-done:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.planner-pass-modal__card { border-radius: var(--radius-surface, 12px); border: 1px solid var(--color-border); padding: var(--space-4); background: rgba(var(--black-rgb), 0.02); margin-bottom: var(--space-4); }
.dark .planner-pass-modal__card { background: rgba(var(--white-rgb), 0.03); }
.planner-pass-modal__meta { padding-bottom: var(--space-3); margin-bottom: var(--space-3); border-bottom: 1px dashed var(--color-border); }
.planner-pass-modal__label { display: block; font-size: var(--text-2xs); text-transform: uppercase; letter-spacing: var(--tracking-caps); color: var(--color-text-muted); }
.planner-pass-modal__timeline { margin: 0 0 var(--space-4); padding: 0; list-style: none; display: flex; flex-direction: column; gap: var(--space-3); }
.planner-pass-modal__stop { display: flex; align-items: flex-start; gap: var(--space-3); }
.planner-pass-modal__step-num { display: inline-grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--color-action); color: var(--color-on-action); border: 2px solid var(--mangthit-500, var(--color-material-clay)); font-size: var(--text-xs); font-weight: var(--weight-bold); flex: none; }
.planner-pass-modal__stop-info { display: flex; flex-direction: column; gap: 2px; }
.pass-stop-time { font-size: var(--text-2xs); font-weight: var(--weight-bold); color: var(--color-action); }
.planner-pass-modal__stop-name { font-size: var(--text-sm); }
.planner-pass-modal__stop-place, .planner-pass-modal__notice { font-size: var(--text-xs); color: var(--color-text-muted); }
.planner-pass-modal__notice { border-top: 1px dashed var(--color-border); padding-top: var(--space-3); }
.planner-pass-modal__foot { justify-content: flex-end; }
</style>
