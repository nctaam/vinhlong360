<template>
  <div class="smart-stop-wrap">
    <div v-if="idx > 0" class="transit-pill">
      <IconLine name="route" aria-hidden="true" />
      <span>Di chuyển ~{{ stop.travelFromPrevMin || 8 }} phút · {{ stop.travelFromPrevKm || 1.2 }} km</span>
    </div>

    <article class="smart-stop-card" :class="{ 'is-pinned': stop.pinned, 'is-checked': isChecked, 'is-skipped': isSkipped }">
      <div class="smart-stop-head">
        <div class="smart-stop-order">{{ idx + 1 }}</div>
        <img
          :src="`/img/entities/${stop.id}.webp`"
          :alt="stop.name"
          class="smart-stop-thumb"
          width="52"
          height="52"
          loading="lazy"
          decoding="async"
          @error="onImgError"
        />
        <div class="smart-stop-main">
          <div class="smart-stop-meta">
            <span class="time-pill">{{ stop.time }}</span>
            <span class="cost-pill">{{ formatVnd(stop.estimatedCost) }}</span>
            <span v-if="stop.pinned" class="pin-badge">Đã ghim</span>
          </div>
          <h4>
            <NuxtLink :to="`/dia-diem/${stop.id}`">{{ stop.name }}</NuxtLink>
          </h4>
          <p class="smart-stop-sub">
            {{ typeLabel }}<template v-if="stop.place_name"> · {{ stop.place_name }}</template>
            <template v-if="stop.openingHours"> · Giờ mở: {{ stop.openingHours }}</template>
          </p>
        </div>

        <div class="smart-stop-controls">
          <button type="button" class="btn-icon-ctl" :disabled="idx === 0" title="Đưa lên" aria-label="Đưa lên" @click="$emit('move', -1)">
            <IconLine name="arrow-up" aria-hidden="true" />
          </button>
          <button type="button" class="btn-icon-ctl" :disabled="idx === total - 1" title="Đưa xuống" aria-label="Đưa xuống" @click="$emit('move', 1)">
            <IconLine name="arrow-down" aria-hidden="true" />
          </button>
          <button type="button" class="btn-icon-ctl" :aria-pressed="Boolean(stop.pinned)" title="Ghim điểm" aria-label="Ghim điểm" @click="$emit('toggle-pin')">
            <IconLine name="bookmark" aria-hidden="true" />
          </button>
          <button type="button" class="btn-icon-ctl danger" title="Gỡ điểm" aria-label="Gỡ điểm" @click="$emit('remove')">
            <IconLine name="trash" aria-hidden="true" />
          </button>
        </div>
      </div>

      <div class="smart-stop-toolbar">
        <div class="duration-pills" role="group" aria-label="Thời lượng dừng">
          <span>Thời lượng:</span>
          <button
            v-for="mins in [45, 60, 90, 120]"
            :key="mins"
            type="button"
            class="dur-pill"
            :class="{ active: stop.durationMinutes === mins }"
            @click="$emit('update-duration', mins)"
          >
            {{ mins }}p
          </button>
        </div>
        <div class="swap-actions">
          <button
            type="button"
            class="btn btn-sm btn-outline"
            @click="$emit('open-swap', isFood ? 'food' : 'place')"
          >
            <IconLine name="repeat" aria-hidden="true" />
            <span>{{ isFood ? 'Đổi quán' : 'Đổi điểm' }}</span>
          </button>
        </div>
      </div>

      <div v-if="swapOpen" class="swap-drawer" aria-label="Gợi ý thay thế">
        <div class="swap-drawer__head">
          <strong>Gợi ý thay thế gần đó</strong>
          <button type="button" class="btn btn-sm btn-ghost" @click="$emit('close-swap')">Đóng</button>
        </div>
        <div class="swap-strip">
          <button
            v-for="cand in swapCandidates"
            :key="cand.id"
            type="button"
            class="swap-chip"
            @click="$emit('pick-swap', cand)"
          >
            <strong>{{ cand.name }}</strong>
            <small>{{ cand.place_name || cand.type }}</small>
          </button>
          <p v-if="!swapCandidates.length" class="swap-empty">Chưa có điểm thay thế khác cùng tiêu chí.</p>
        </div>
      </div>

      <div class="smart-stop-note">
        <input
          type="text"
          class="input note-input"
          :value="stop.notes"
          placeholder="Ghi chú riêng (VD: ghé sớm tránh nắng, đặt bàn trước)..."
          aria-label="Ghi chú điểm dừng"
          @input="$emit('update-note', ($event.target as HTMLInputElement).value)"
        />
      </div>

      <div v-if="liveActive" class="live-stop-controls">
        <label class="actual-cost-field">
          <span>Chi thực tế (đ):</span>
          <input
            type="number"
            min="0"
            step="5000"
            class="input"
            :value="actualExpense || ''"
            placeholder="0"
            @input="$emit('update-expense', Number(($event.target as HTMLInputElement).value))"
          />
        </label>
        <div class="checkin-btns">
          <button type="button" class="btn btn-sm" :class="isChecked ? 'btn-primary' : 'btn-outline'" @click="$emit('check-in')">
            <IconLine name="check-circle" aria-hidden="true" /> Đã đến
          </button>
          <button type="button" class="btn btn-sm" :class="isSkipped ? 'btn-primary' : 'btn-ghost'" @click="$emit('skip')">
            <IconLine name="x-circle" aria-hidden="true" /> Bỏ qua
          </button>
        </div>
      </div>
    </article>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import IconLine from '~/components/IconLine.vue'
import { TYPE_META } from '~/composables/useConstants'
import type { SmartEntityLite, SmartStop } from '~/utils/smartPlannerEngine'
import { formatVnd } from '~/utils/smartPlannerExport'

const props = defineProps<{
  stop: SmartStop
  idx: number
  total: number
  swapOpen: boolean
  swapCandidates: SmartEntityLite[]
  liveActive: boolean
  isChecked: boolean
  isSkipped: boolean
  actualExpense: number
}>()

defineEmits<{
  (e: 'move', dir: -1 | 1): void
  (e: 'remove'): void
  (e: 'toggle-pin'): void
  (e: 'update-duration', minutes: number): void
  (e: 'update-note', note: string): void
  (e: 'open-swap', mode: 'place' | 'food'): void
  (e: 'close-swap'): void
  (e: 'pick-swap', cand: SmartEntityLite): void
  (e: 'check-in'): void
  (e: 'skip'): void
  (e: 'update-expense', amount: number): void
}>()

const isFood = computed(() => props.stop.type === 'dish' || props.stop.type === 'restaurant')
const typeLabel = computed(() => TYPE_META[props.stop.type]?.label || props.stop.type)

function onImgError(e: Event) {
  const img = e.target as HTMLImageElement
  if (img && !img.dataset.fallback) {
    img.dataset.fallback = '1'
    img.src = '/img/cat-du-lich.webp'
  }
}
</script>

<style>
.transit-pill { display: inline-flex; align-items: center; gap: 6px; font-size: var(--text-xs); color: var(--muted); padding: var(--space-1) var(--space-3); margin: var(--space-2) 0 var(--space-2) var(--space-4); border-left: 2px solid var(--line); }
.smart-stop-card, .swap-drawer { background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-surface); padding: var(--space-4); }
.smart-stop-card { display: flex; flex-direction: column; gap: var(--space-3); }
.smart-stop-card.is-pinned { border-color: var(--color-brand); }
.smart-stop-card.is-checked { border-color: var(--color-success); }
.smart-stop-card.is-skipped { opacity: 0.65; }
.smart-stop-head { display: grid; grid-template-columns: auto 52px minmax(0, 1fr) auto; gap: var(--space-3); align-items: start; }
.smart-stop-order { width: 28px; height: 28px; border-radius: 50%; background: var(--color-action); color: var(--color-on-action); display: grid; place-items: center; font-size: var(--text-xs); }
.smart-stop-thumb { width: 52px; height: 52px; border-radius: var(--radius-control); object-fit: cover; }
.smart-stop-meta, .smart-stop-controls, .duration-pills, .checkin-btns, .smart-stop-toolbar, .live-stop-controls, .swap-drawer__head { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); }
.smart-stop-toolbar, .live-stop-controls, .swap-drawer__head { justify-content: space-between; }
.time-pill, .cost-pill, .pin-badge { font-size: var(--text-2xs); padding: 2px var(--space-2); border-radius: var(--radius-pill, 999px); }
.time-pill { background: color-mix(in srgb, var(--color-action) 12%, transparent); color: var(--color-action); }
.cost-pill, .swap-drawer { background: var(--bg-alt); }
.pin-badge { background: color-mix(in srgb, var(--color-brand) 14%, transparent); color: var(--color-brand); }
.smart-stop-main h4 { margin: 2px 0 0; font-family: var(--font-editorial); }
.smart-stop-sub, .duration-pills, .swap-chip small { font-size: var(--text-xs); color: var(--muted); }
.btn-icon-ctl, .swap-chip, .dur-pill { min-width: 44px; min-height: 44px; border-radius: var(--radius-control); border: 1px solid var(--color-border); background: var(--color-canvas); color: inherit; cursor: pointer; display: grid; place-items: center; }
.btn-icon-ctl:disabled { opacity: 0.4; }
.btn-icon-ctl.danger { color: var(--error); }
.dur-pill { min-height: 36px; min-width: 0; padding: 2px var(--space-2); display: inline-grid; }
.dur-pill.active { background: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); }
.swap-strip { display: flex; gap: var(--space-2); overflow-x: auto; margin-top: var(--space-2); }
.swap-chip { flex: 0 0 auto; display: block; max-width: 210px; padding: var(--space-2) var(--space-3); background: var(--color-surface); text-align: left; }
.swap-chip strong, .swap-chip small { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.note-input { width: 100%; }
.live-stop-controls { padding-top: var(--space-2); border-top: 1px solid var(--line); }
.actual-cost-field { display: inline-flex; align-items: center; gap: var(--space-2); }
.actual-cost-field input { width: 120px; }
@media (max-width: 640px) { .smart-stop-head { grid-template-columns: auto 44px minmax(0, 1fr); } .smart-stop-controls { grid-column: 1 / -1; } }
</style>
