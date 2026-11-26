<template>
  <section class="home-quick-stats block" aria-label="Thống kê nhanh danh mục">
    <div class="quick-stats-grid">
      <NuxtLink to="/dia-diem" class="quick-stat-card">
        <span class="qs-icon" aria-hidden="true"><IconLine name="landmark" /></span>
        <div class="qs-body">
          <span class="qs-label">Điểm tham quan</span>
          <strong class="qs-num">{{ stats.attractions }}</strong>
        </div>
        <IconLine name="arrow-right" class="qs-arrow" aria-hidden="true" />
      </NuxtLink>

      <NuxtLink to="/am-thuc" class="quick-stat-card">
        <span class="qs-icon" aria-hidden="true"><IconLine name="bowl" /></span>
        <div class="qs-body">
          <span class="qs-label">Ẩm thực &amp; đặc sản</span>
          <strong class="qs-num">{{ stats.culinary }}</strong>
        </div>
        <IconLine name="arrow-right" class="qs-arrow" aria-hidden="true" />
      </NuxtLink>

      <NuxtLink to="/luu-tru" class="quick-stat-card">
        <span class="qs-icon" aria-hidden="true"><IconLine name="home" /></span>
        <div class="qs-body">
          <span class="qs-label">Lưu trú</span>
          <strong class="qs-num">{{ stats.stays }}</strong>
        </div>
        <IconLine name="arrow-right" class="qs-arrow" aria-hidden="true" />
      </NuxtLink>

      <NuxtLink to="/lich-trinh" class="quick-stat-card quick-stat-card--tide">
        <span class="qs-icon" aria-hidden="true"><IconLine name="compass" /></span>
        <div class="qs-body">
          <span class="qs-label">Lịch trình · {{ tideLabel }}</span>
          <strong class="qs-num">{{ stats.itineraries }} tuyến</strong>
        </div>
        <IconLine name="arrow-right" class="qs-arrow" aria-hidden="true" />
      </NuxtLink>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive } from 'vue'
import IconLine from '~/components/IconLine.vue'
import { useCognitiveTerroir } from '~/composables/useCognitiveTerroir'

const props = withDefaults(defineProps<{
  itineraryCount?: number
}>(), {
  itineraryCount: 32,
})

const { tide } = useCognitiveTerroir()
const tideLabel = computed(() => tide.value?.tidePhaseLabel || 'Con nước')

const stats = reactive({
  attractions: 222,
  culinary: 110,
  stays: 31,
  itineraries: props.itineraryCount,
})

onMounted(async () => {
  try {
    const res = await fetch('/data/entity-index.json')
    if (!res.ok) return
    const list = await res.json()
    if (!Array.isArray(list) || !list.length) return
    stats.attractions = list.filter((e: any) => ['attraction', 'history', 'nature', 'craft_village'].includes(e.type)).length
    stats.culinary = list.filter((e: any) => ['dish', 'restaurant', 'product'].includes(e.type)).length
    stats.stays = list.filter((e: any) => e.type === 'accommodation').length
  } catch { /* fallback counts preserved */ }
})
</script>

<style scoped>
.home-quick-stats { max-width: var(--maxw); margin-inline: auto; padding: var(--space-4) var(--space-5) var(--space-2); }
.quick-stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: var(--space-3); }
.quick-stat-card { display: flex; align-items: center; gap: var(--space-3); min-height: 44px; padding: var(--space-3) var(--space-4); background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-control); color: inherit; text-decoration: none; }
.quick-stat-card:hover { border-color: var(--color-action); }
.qs-icon { flex: none; width: 36px; height: 36px; border-radius: var(--radius-control); background: var(--bg-alt); color: var(--color-brand); display: grid; place-items: center; }
.quick-stat-card--tide .qs-icon { color: var(--color-action); }
.qs-body { flex: 1 1 auto; min-width: 0; }
.qs-label { display: block; font-size: var(--text-xs); color: var(--muted); }
.qs-num { display: block; font-family: var(--font-editorial); font-size: var(--text-lg); }
.qs-arrow { color: var(--muted); }
</style>
