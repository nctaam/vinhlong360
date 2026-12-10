<template>
  <div class="review-stats">
    <div class="reviews-header">
      <h2 class="sediment-head">Đánh giá</h2>
      <div v-if="rating.count" class="reviews-summary">
        <span class="star-rating-inline" role="img" :aria-label="`${rating.avg} trên 5 sao`">
          <span v-for="s in 5" :key="s" class="star" :class="{ active: s <= Math.round(rating.avg) }" aria-hidden="true"><IconLine name="star" /></span>
        </span>
        <strong class="rs-avg">{{ rating.avg }}</strong>
        <span class="review-count">({{ rating.count }} đánh giá)</span>
      </div>
    </div>

    <div v-if="rating.count && hasReviews" class="er-distribution" role="group" aria-label="Phân bố đánh giá">
      <div v-for="star in 5" :key="star" class="er-dist-row">
        <span class="er-dist-label"><span class="sr-only">{{ 6 - star }} sao</span><span aria-hidden="true">{{ 6 - star }}<IconLine name="star" /></span></span>
        <div class="er-dist-track">
          <div class="er-dist-fill" :style="{ width: distPercent(6 - star) + '%' }" />
        </div>
        <span class="er-dist-count">{{ distCount(6 - star) }}</span>
      </div>
    </div>

    <div v-if="mentionChips.length" class="er-mentions">
      <h3 class="er-mentions-title">Mọi người hay nhắc đến</h3>
      <FilterChips :filters="mentionChips" v-model="selectedMentions" />
    </div>
    <span class="er-sediment-rule" aria-hidden="true"></span>
  </div>
</template>

<script setup lang="ts">
import type { Review } from '~/types'

const props = defineProps<{
  rating: { avg: number; count: number }
  reviews: Review[]
}>()

const selectedMentions = defineModel<string[]>('selectedMentions', { default: () => [] })
const hasReviews = computed(() => props.reviews.length > 0)

const ratingDistribution = computed(() => {
  const counts = [0, 0, 0, 0, 0]
  for (const r of props.reviews) {
    const s = Math.round(r.rating || 0)
    if (s >= 1 && s <= 5) {
      const idx = s - 1
      counts[idx] = (counts[idx] ?? 0) + 1
    }
  }
  return counts
})
const maxDistCount = computed(() => Math.max(1, ...ratingDistribution.value))
function distCount(star: number) { return ratingDistribution.value[star - 1] || 0 }
function distPercent(star: number) { return (distCount(star) / maxDistCount.value) * 100 }

const WORD_SPLIT_RE = /[\s,.!?;:()"“”'’\-–—/]+/
const STOP_WORDS = new Set([
  'và', 'là', 'của', 'cho', 'với', 'được', 'này', 'đã', 'có', 'không', 'rất',
  'các', 'một', 'những', 'trong', 'ở', 'tại', 'cũng', 'nhưng', 'nên', 'thì', 'mà',
  'khi', 'đến', 'từ', 'ra', 'vào', 'lại', 'đi', 'về', 'nhiều', 'hơn', 'nhất',
  'quá', 'lắm', 'đây', 'đó', 'mình', 'bạn', 'nơi', 'chỗ',
])
const mentionChips = computed(() => {
  const freq = new Map<string, number>()
  for (const r of props.reviews) {
    const text = (r.content || '').toLowerCase()
    const words = text.split(WORD_SPLIT_RE).filter((w: string) => w.length >= 2 && !/^\d+$/.test(w) && !STOP_WORDS.has(w))
    const seen = new Set<string>()
    for (const w of words) {
      if (!seen.has(w)) { seen.add(w); freq.set(w, (freq.get(w) || 0) + 1) }
    }
  }
  return [...freq.entries()]
    .filter(([, c]) => c >= 2)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([word, count]) => ({ key: word, label: word, count }))
})
</script>

<style scoped>
/* Section heading — editorial serif via shared .sediment-head; avg score gets tabular-nums so it reads as a quiet figure, not a KPI. */
.rs-avg { font-variant-numeric: tabular-nums; font-weight: var(--weight-semibold); }

.er-distribution {
  display: flex; flex-direction: column;
  gap: var(--space-1h); margin-bottom: var(--space-5); max-width: 320px;
}
.er-dist-row { display: grid; grid-template-columns: 28px 1fr 28px; align-items: center; gap: var(--space-2); }
.er-dist-label { font-size: var(--text-xs); font-weight: var(--weight-medium); line-height: var(--leading-snug); color: var(--muted); text-align: right; font-variant-numeric: tabular-nums; }
.er-dist-track { height: 6px; border-radius: var(--radius-pill, 999px); background: var(--bg-warm, var(--bg-alt)); overflow: hidden; }
/* sediment fill: river→amber→clay wash instead of generic --secondary, echoes the tri-province tick at bar scale */
.er-dist-fill {
  height: 100%; border-radius: var(--radius-pill, 999px);
  background: linear-gradient(90deg, var(--color-material-river) 0%, var(--color-material-amber) 55%, var(--color-material-clay) 100%);
  min-width: 2px;
}
.er-dist-count { font-size: var(--text-xs); color: var(--muted); font-variant-numeric: tabular-nums; }

.er-mentions { margin-bottom: var(--space-5); }
.er-mentions-title {
  font-family: var(--font-editorial); font-size: var(--text-sm); font-weight: var(--weight-semibold);
  line-height: var(--leading-snug); text-wrap: balance; overflow-wrap: break-word;
  color: var(--ink); margin: 0 0 var(--space-2);
}

/* Quiet hairline close — a settled sediment thread under the whole stats block, echoing the section tick without repeating it */
.er-sediment-rule {
  display: block; height: 1px; margin-top: var(--space-2);
  background: linear-gradient(90deg, var(--color-material-river) 0%, var(--color-material-amber) 50%, var(--color-material-clay) 100%);
  opacity: .18;
}
.dark .er-sediment-rule { opacity: .22; }
</style>
