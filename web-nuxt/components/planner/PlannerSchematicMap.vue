<template>
  <section class="ps-card" aria-label="Sơ đồ tuyến tối ưu">
    <div class="ps-between">
      <div>
        <span class="ps-cap">Sơ đồ tuyến tối ưu</span>
        <p class="ps-muted">{{ stops.length }} điểm dừng · ~{{ distanceKm }} km · ~{{ transitMin }}p di chuyển</p>
      </div>
      <span class="ps-score ps-pill">{{ score }}% khớp</span>
    </div>

    <svg viewBox="0 0 360 185" class="schematic-svg ps-w100" role="group" :aria-label="`Sơ đồ ${stops.length} điểm dừng`">
      <path d="M 0 112 Q 95 96, 180 118 T 360 104" fill="none" stroke="var(--color-material-river)" stroke-opacity="0.22" stroke-width="14" stroke-linecap="round" />
      <text x="16" y="138" class="river-lbl">SÔNG CỔ CHIÊN · HÀM LUÔNG</text>

      <line
        v-for="(seg, idx) in segments"
        :key="`seg-${idx}`"
        :x1="seg.x1"
        :y1="seg.y1"
        :x2="seg.x2"
        :y2="seg.y2"
        class="route-seg"
        :class="{ 'is-ferry': seg.isFerry }"
      />

      <g
        v-for="(pt, idx) in nodes"
        :key="pt.id"
        role="button"
        tabindex="0"
        :aria-label="`Điểm ${idx + 1}: ${pt.name}`"
        class="ps-ptr"
        @click="pickNode(pt.id)"
        @keydown.enter.prevent="pickNode(pt.id)"
        @keydown.space.prevent="pickNode(pt.id)"
      >
        <circle :cx="pt.x" :cy="pt.y" r="27" fill="transparent" />
        <circle v-if="selectedId === pt.id" :cx="pt.x" :cy="pt.y" r="15" class="node-ring" />
        <circle :cx="pt.x" :cy="pt.y" r="11" :class="pt.isFood ? 'ps-green' : 'node-visit'" />
        <text :x="pt.x" :y="pt.y + 4" text-anchor="middle" class="node-num">{{ idx + 1 }}</text>
      </g>
    </svg>

    <div class="ps-between ps-muted">
      <div class="ps-row">
        <span><i class="lg-dot node-visit" /> Tham quan</span>
        <span><i class="lg-dot ps-green" /> Ẩm thực</span>
        <span><i class="lg-dash" /> Qua sông</span>
      </div>
      <span>{{ activeLabel || 'Bấm số để xem điểm' }}</span>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { SmartStop } from '~/utils/smartPlannerEngine'

const props = defineProps<{
  stops: SmartStop[]
  distanceKm: number
  transitMin: number
  score: number
  selectedId?: string | null
}>()

const emit = defineEmits<{
  (e: 'focus-stop', stopId: string): void
}>()

const isRiverText = (s: SmartStop) => /cù lao|an bình|cồn |cổ chiên/i.test(`${s.name} ${s.place_name || ''}`)

const nodes = computed(() => {
  const list = props.stops
  if (!list.length) return []
  const valid = list.filter(s => Array.isArray(s.coords) && Number.isFinite(s.coords[0]) && Number.isFinite(s.coords[1]))
  if (valid.length < 2) {
    return list.map((s, i) => ({
      id: s.id,
      name: s.name,
      x: Math.round(36 + (i / Math.max(1, list.length - 1)) * 288),
      y: Math.round(92 + Math.sin(i * 1.15) * 42),
      isFood: s.type === 'dish' || s.type === 'restaurant',
      stop: s,
    }))
  }
  const lats = valid.map(s => s.coords![0])
  const lngs = valid.map(s => s.coords![1])
  const minLat = Math.min(...lats)
  const maxLat = Math.max(...lats)
  const minLng = Math.min(...lngs)
  const maxLng = Math.max(...lngs)
  const spanLat = Math.max(0.012, maxLat - minLat)
  const spanLng = Math.max(0.012, maxLng - minLng)

  return list.map((s, i) => {
    const c = s.coords
    const x = c ? Math.round(32 + ((c[1] - minLng) / spanLng) * 296) : Math.round(32 + (i / Math.max(1, list.length - 1)) * 296)
    const y = c ? Math.round(154 - ((c[0] - minLat) / spanLat) * 118) : 92
    return {
      id: s.id,
      name: s.name,
      x,
      y,
      isFood: s.type === 'dish' || s.type === 'restaurant',
      stop: s,
    }
  })
})

const segments = computed(() => {
  const pts = nodes.value
  const out: Array<{ x1: number; y1: number; x2: number; y2: number; isFerry: boolean }> = []
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1]!
    const b = pts[i]!
    const ferry = isRiverText(a.stop) !== isRiverText(b.stop) || (b.stop.travelFromPrevKm || 0) >= 6
    out.push({ x1: a.x, y1: a.y, x2: b.x, y2: b.y, isFerry: ferry })
  }
  return out
})

const activeLabel = computed(() => {
  if (!props.selectedId) return ''
  const idx = props.stops.findIndex(s => s.id === props.selectedId)
  return idx >= 0 ? `#${idx + 1} ${props.stops[idx]!.name}` : ''
})

function pickNode(id: string) {
  emit('focus-stop', id)
}
</script>
