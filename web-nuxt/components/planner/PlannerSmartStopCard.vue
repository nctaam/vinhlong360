<template>
  <div :id="`smart-stop-${stop.id}`">
    <div v-if="idx > 0" class="transit-pill ps-muted">
      <IconLine name="route" aria-hidden="true" />
      <span>Di chuyển ~{{ stop.travelFromPrevMin || 8 }} phút · {{ stop.travelFromPrevKm || 1.2 }} km</span>
    </div>

    <article
      class="ps-card ps-col ps-stop"
      :class="{
        'is-pinned': stop.pinned,
        'is-checked': isChecked,
        'is-skipped': isSkipped,
        'is-highlighted': highlighted,
      }"
      :draggable="dragArmed"
      @dragstart="onDragStart"
      @dragover.prevent
      @drop.prevent="$emit('drag-drop', idx)"
      @dragend="dragArmed = false"
    >
      <div class="ps-stop-head">
        <div class="ps-ord" :class="{ 'ps-green': isFood }">{{ idx + 1 }}</div>
        <img
          :src="`/img/entities/${stop.id}.webp`"
          :alt="stop.name"
          class="ps-thumb"
          width="56"
          height="56"
          loading="lazy"
          decoding="async"
          @error="onImgError"
        />
        <div>
          <div class="ps-row">
            <span class="ps-chip is-time">{{ stop.time }}</span>
            <button
              type="button"
              class="ps-chip is-dur"
              :aria-expanded="durOpen"
              title="Đổi thời lượng dừng"
              @click="durOpen = !durOpen"
            >
              {{ stop.durationMinutes }} phút
            </button>
            <span class="ps-chip">{{ formatVnd(stop.estimatedCost) }}</span>
            <span v-if="stop.pinned" class="ps-chip is-pin">Đã ghim</span>
            <span v-if="isLate" class="ps-chip is-late">Quá 22:00</span>
          </div>
          <h3 class="ps-serif">
            <NuxtLink :to="`/dia-diem/${stop.id}`">{{ stop.name }}</NuxtLink>
          </h3>
          <p class="ps-muted">
            {{ typeLabel }}<template v-if="stop.place_name"> · {{ stop.place_name }}</template>
            <template v-if="stop.openingHours"> · {{ stop.openingHours }}</template>
          </p>
        </div>
      </div>

      <div v-if="durOpen" class="ps-row ps-muted" role="group" aria-label="Chọn thời lượng">
        <span>Thời lượng:</span>
        <button
          v-for="mins in [45, 60, 90, 120]"
          :key="mins"
          type="button"
          class="ps-dur-pill"
          :class="{ active: stop.durationMinutes === mins }"
          @click="$emit('update-duration', mins); durOpen = false"
        >
          {{ mins }}p
        </button>
      </div>

      <div v-if="swapOpen" class="ps-box" role="region" aria-label="Gợi ý thay thế">
        <div class="ps-between">
          <strong>Gợi ý thay thế gần đó</strong>
          <button type="button" class="btn btn-sm btn-ghost" @click="$emit('close-swap')">Đóng</button>
        </div>
        <div class="ps-row ps-scroll">
          <button
            v-for="cand in swapCandidates"
            :key="cand.id"
            type="button"
            class="ps-ctl ps-swap"
            @click="$emit('pick-swap', cand)"
          >
            <strong class="ps-ell">{{ cand.name }}</strong>
            <small class="ps-muted ps-ell">{{ cand.place_name || cand.type }}</small>
          </button>
          <p v-if="!swapCandidates.length" class="ps-muted">Chưa có điểm thay thế khác cùng tiêu chí.</p>
        </div>
      </div>

      <div v-if="noteOpen || stop.notes">
        <input
          :id="`smart-stop-note-${idx}`"
          :name="`stop_note_${idx}`"
          type="text"
          class="input ps-w100"
          :value="stop.notes"
          placeholder="Ghi chú riêng (đặt bàn, giờ hẹn, vé đò)…"
          aria-label="Ghi chú điểm dừng"
          @input="$emit('update-note', ($event.target as HTMLInputElement).value)"
        />
      </div>

      <div v-if="liveActive" class="ps-between ps-top">
        <label :for="`smart-stop-expense-${idx}`" class="ps-row">
          <span>Chi thực tế (đ):</span>
          <input
            :id="`smart-stop-expense-${idx}`"
            :name="`stop_expense_${idx}`"
            aria-label="Chi thực tế (đồng)"
            type="number"
            min="0"
            step="5000"
            class="input ps-num-in"
            :value="actualExpense || ''"
            placeholder="0"
            @input="$emit('update-expense', Number(($event.target as HTMLInputElement).value))"
          />
        </label>
        <div class="ps-row">
          <button type="button" class="btn btn-sm" :class="isChecked ? 'btn-primary' : 'btn-outline'" @click="$emit('check-in')">
            <IconLine name="check-circle" aria-hidden="true" /> Đã đến
          </button>
          <button type="button" class="btn btn-sm" :class="isSkipped ? 'btn-primary' : 'btn-ghost'" @click="$emit('skip')">
            <IconLine name="x-circle" aria-hidden="true" /> Bỏ qua
          </button>
        </div>
      </div>

      <div class="ps-between ps-top">
        <div class="ps-row">
          <button
            type="button"
            class="ps-ctl drag-grip-btn"
            title="Kéo để sắp xếp lại vị trí"
            aria-label="Kéo để sắp xếp"
            @mousedown="dragArmed = true"
            @mouseup="dragArmed = false"
          >
            ⋮⋮
          </button>
          <button type="button" class="ps-ctl" :disabled="idx === 0" title="Đưa lên" aria-label="Đưa lên" @click="$emit('move', -1)">
            <IconLine name="arrow-up" aria-hidden="true" />
          </button>
          <button type="button" class="ps-ctl" :disabled="idx === total - 1" title="Đưa xuống" aria-label="Đưa xuống" @click="$emit('move', 1)">
            <IconLine name="arrow-down" aria-hidden="true" />
          </button>
        </div>

        <div class="ps-row">
          <button type="button" class="btn btn-sm btn-outline" @click="$emit('open-swap', isFood ? 'food' : 'place')">
            <IconLine name="repeat" aria-hidden="true" />
            <span>{{ isFood ? 'Đổi quán' : 'Đổi điểm' }}</span>
          </button>

          <div class="ps-rel">
            <button
              type="button"
              class="ps-ctl"
              title="Thêm thao tác"
              aria-label="Thêm thao tác"
              :aria-expanded="moreOpen"
              @click="moreOpen = !moreOpen"
            >
              <IconLine name="more-horizontal" aria-hidden="true" />
            </button>
            <div v-if="moreOpen" class="ps-card ps-menu is-up" role="menu">
              <button type="button" role="menuitem" @click="moreOpen = false; $emit('toggle-pin')">
                <IconLine name="bookmark" aria-hidden="true" /> {{ stop.pinned ? 'Bỏ ghim điểm' : 'Ghim cố định' }}
              </button>
              <button type="button" role="menuitem" @click="moreOpen = false; noteOpen = !noteOpen">
                <IconLine name="pencil" aria-hidden="true" /> {{ noteOpen ? 'Ẩn ghi chú' : 'Thêm ghi chú' }}
              </button>
              <button type="button" role="menuitem" class="ps-danger" @click="moreOpen = false; $emit('remove')">
                <IconLine name="trash" aria-hidden="true" /> Xóa điểm này
              </button>
            </div>
          </div>
        </div>
      </div>
    </article>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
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
  highlighted?: boolean
}>()

const emit = defineEmits<{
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
  (e: 'drag-start', idx: number): void
  (e: 'drag-drop', idx: number): void
}>()

const durOpen = ref(false)
const moreOpen = ref(false)
const noteOpen = ref(false)
const dragArmed = ref(false)

const isFood = computed(() => props.stop.type === 'dish' || props.stop.type === 'restaurant')
const isLate = computed(() => props.stop.startMinutes + props.stop.durationMinutes > 22 * 60)
const typeLabel = computed(() => TYPE_META[props.stop.type]?.label || props.stop.type)

function onDragStart() {
  emit('drag-start', props.idx)
}

function onImgError(e: Event) {
  const img = e.target as HTMLImageElement
  if (img && !img.dataset.fallback) {
    img.dataset.fallback = '1'
    img.src = '/img/cat-du-lich.webp'
  }
}
</script>
