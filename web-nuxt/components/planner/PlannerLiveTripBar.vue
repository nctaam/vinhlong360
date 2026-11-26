<template>
  <section class="live-trip-bar" aria-label="Bảng điều khiển hành trình thực tế">
    <div class="live-trip-bar__top">
      <div class="live-trip-bar__status">
        <span class="live-trip-badge">
          <IconLine name="zap" aria-hidden="true" />
          <span>Đang đi thực tế</span>
        </span>
        <strong class="live-trip-progress">Đã qua {{ completedCount }}/{{ stops.length }} điểm ({{ pct }}%)</strong>
      </div>
      <div class="live-trip-bar__spend">
        <span>Thực chi: <strong>{{ formatVnd(actualSpent) }}</strong></span>
        <span class="sep">·</span>
        <span>Dự toán ban đầu: {{ formatVnd(estimatedTotal) }}</span>
      </div>
    </div>

    <div class="live-progress-track" role="progressbar" :aria-valuenow="pct" aria-valuemin="0" aria-valuemax="100">
      <div class="live-progress-fill" :style="{ width: `${pct}%` }" />
    </div>

    <div class="live-trip-bar__actions">
      <div class="live-shift-group" role="group" aria-label="Điều chỉnh giờ thực tế">
        <button type="button" class="btn btn-sm btn-outline" @click="$emit('rebase-now')">
          <IconLine name="clock" aria-hidden="true" /> Từ giờ hiện tại
        </button>
        <button type="button" class="btn btn-sm btn-ghost" @click="$emit('shift', -30)">-30p</button>
        <button type="button" class="btn btn-sm btn-ghost" @click="$emit('shift', -15)">-15p</button>
        <button type="button" class="btn btn-sm btn-ghost" @click="$emit('shift', 15)">+15p</button>
        <button type="button" class="btn btn-sm btn-ghost" @click="$emit('shift', 30)">+30p</button>
      </div>

      <a
        v-if="nextStopUrl"
        :href="nextStopUrl"
        target="_blank"
        rel="noopener noreferrer"
        class="btn btn-sm btn-primary"
      >
        <IconLine name="compass" aria-hidden="true" />
        <span>Chỉ đường điểm kế ({{ nextStop?.name }})</span>
      </a>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import IconLine from '~/components/IconLine.vue'
import type { SmartStop } from '~/utils/smartPlannerEngine'
import { formatVnd } from '~/utils/smartPlannerExport'

const props = defineProps<{
  stops: SmartStop[]
  checkedIn: string[]
  skipped: string[]
  expenses: Record<string, number>
  estimatedTotal: number
}>()

defineEmits<{
  (e: 'shift', delta: number): void
  (e: 'rebase-now'): void
}>()

const completedCount = computed(() => {
  const done = new Set([...props.checkedIn, ...props.skipped])
  return props.stops.filter(s => done.has(s.id)).length
})

const pct = computed(() => (props.stops.length ? Math.round((completedCount.value / props.stops.length) * 100) : 0))

const actualSpent = computed(() => Object.values(props.expenses).reduce((sum, n) => sum + (Number(n) || 0), 0))

const nextStop = computed(() => {
  const done = new Set([...props.checkedIn, ...props.skipped])
  return props.stops.find(s => !done.has(s.id) && s.coords) || props.stops.find(s => s.coords)
})

const nextStopUrl = computed(() => {
  if (!nextStop.value?.coords) return ''
  return `https://www.google.com/maps/dir/?api=1&destination=${nextStop.value.coords[0]},${nextStop.value.coords[1]}`
})
</script>

<style>
.live-trip-bar { background: color-mix(in srgb, var(--color-success) 8%, var(--color-surface)); border: 1px solid color-mix(in srgb, var(--color-success) 32%, var(--color-border)); border-radius: var(--radius-surface); padding: var(--space-4); margin-bottom: var(--space-4); display: flex; flex-direction: column; gap: var(--space-3); }
.live-trip-bar__top, .live-trip-bar__actions, .live-trip-bar__status, .live-shift-group { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: var(--space-2); }
.live-trip-badge { display: inline-flex; align-items: center; gap: var(--space-1); padding: 4px var(--space-3); border-radius: var(--radius-pill, 999px); background: var(--color-success); color: var(--color-on-action); font-size: var(--text-xs); font-weight: var(--weight-bold); }
.live-trip-bar__spend, .live-trip-bar .sep { font-size: var(--text-sm); color: var(--muted); }
.live-trip-bar .sep { margin-inline: var(--space-1); }
.live-progress-track { height: 6px; border-radius: var(--radius-pill, 999px); background: var(--bg-alt); overflow: hidden; }
.live-progress-fill { height: 100%; background: var(--color-success); }
</style>
