<template>
  <section class="ps-card ps-col ps-live" aria-label="Bảng điều khiển hành trình thực tế">
    <div class="ps-between">
      <div class="ps-row">
        <span class="ps-row ps-pill ps-green ps-badge">
          <IconLine name="zap" aria-hidden="true" />
          <span>Đang đi thực tế</span>
        </span>
        <strong>Đã qua {{ completedCount }}/{{ stops.length }} điểm ({{ pct }}%)</strong>
      </div>
      <div class="ps-muted">
        <span>Thực chi: <strong>{{ formatVnd(actualSpent) }}</strong></span>
        <span> · </span>
        <span>Dự toán ban đầu: {{ formatVnd(estimatedTotal) }}</span>
      </div>
    </div>

    <div class="ps-track ps-pill" role="progressbar" :aria-valuenow="pct" aria-valuemin="0" aria-valuemax="100">
      <div class="ps-green" :style="{ width: `${pct}%` }" />
    </div>

    <div class="ps-between">
      <div class="ps-row" role="group" aria-label="Điều chỉnh giờ thực tế">
        <button type="button" class="btn btn-sm btn-outline" @click="$emit('rebase-now')">
          <IconLine name="clock" aria-hidden="true" /> Từ giờ hiện tại
        </button>
        <button type="button" class="btn btn-sm btn-ghost" @click="$emit('shift', -30)">-30p</button>
        <button type="button" class="btn btn-sm btn-ghost" @click="$emit('shift', -15)">-15p</button>
        <button type="button" class="btn btn-sm btn-ghost" @click="$emit('shift', 15)">+15p</button>
        <button type="button" class="btn btn-sm btn-ghost" @click="$emit('shift', 30)">+30p</button>
      </div>

      <div class="ps-row">
        <button type="button" class="btn btn-sm btn-outline" @click="$emit('find-nearby')">
          <IconLine name="locate" aria-hidden="true" /> Tìm quanh tôi
        </button>
        <NuxtLink v-if="internalMapUrl" :to="internalMapUrl" class="btn btn-sm btn-outline">
          <IconLine name="map" aria-hidden="true" /> Bản đồ tuyến
        </NuxtLink>
        <a
          v-if="nextStopUrl"
          :href="nextStopUrl"
          target="_blank"
          rel="noopener noreferrer"
          class="btn btn-sm btn-primary"
        >
          <IconLine name="compass" aria-hidden="true" />
          <span>Chỉ đường ({{ nextStop?.name }})</span>
        </a>
      </div>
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
  internalMapUrl?: string
}>()

defineEmits<{
  (e: 'shift', delta: number): void
  (e: 'rebase-now'): void
  (e: 'find-nearby'): void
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
