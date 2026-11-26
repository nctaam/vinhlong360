<template>
  <aside class="smart-insights" aria-label="Phân tích tính khả thi và dự toán">
    <!-- Feasibility card -->
    <section class="insight-card">
      <div class="insight-head">
        <div>
          <span class="insight-kicker">Khả thi lịch trình</span>
          <h3>Độ khớp thực địa</h3>
        </div>
        <button
          type="button"
          class="score-badge"
          :aria-expanded="showScoreDetail"
          @click="showScoreDetail = !showScoreDetail"
        >
          <span>{{ feasibility.score }}%</span>
          <IconLine :name="showScoreDetail ? 'chevron-up' : 'chevron-down'" aria-hidden="true" />
        </button>
      </div>

      <dl class="insight-stats">
        <div>
          <dt>Giờ mở cửa</dt>
          <dd>{{ feasibility.openHoursPct }}%</dd>
        </div>
        <div>
          <dt>Tổng cự ly</dt>
          <dd>{{ feasibility.distanceKm }} km</dd>
        </div>
        <div>
          <dt>Con nước</dt>
          <dd>{{ tideLabel }}</dd>
        </div>
      </dl>

      <div v-if="showScoreDetail" class="score-detail">
        <p class="tide-note">{{ feasibility.tideNote }}</p>
        <ul v-if="feasibility.warnings.length" class="warning-list">
          <li v-for="(w, i) in feasibility.warnings" :key="i">
            <IconLine name="alert-triangle" aria-hidden="true" />
            <span>{{ w }}</span>
          </li>
        </ul>
        <p v-else class="ok-note">
          <IconLine name="check-circle" aria-hidden="true" />
          <span>Khung giờ và khoảng cách giữa các điểm đều hợp lý.</span>
        </p>
      </div>

      <button type="button" class="btn btn-outline btn-rain" @click="$emit('apply-rain')">
        <IconLine name="cloud-rain" aria-hidden="true" />
        <span>{{ rainApplied ? 'Đã bật phương án trời mưa' : 'Chuyển phương án trời mưa' }}</span>
      </button>
    </section>

    <!-- Cost breakdown -->
    <section class="insight-card">
      <div class="insight-head">
        <div>
          <span class="insight-kicker">Dự toán tham khảo</span>
          <h3>Chi phí dự kiến</h3>
        </div>
        <strong class="cost-headline">{{ formatVnd(cost.perGuest) }}/khách</strong>
      </div>
      <p class="cost-group-line">Tổng đoàn ({{ guests }} khách): <strong>{{ formatVnd(cost.totalGroup) }}</strong></p>

      <div class="cost-bar" aria-hidden="true">
        <span :style="{ flexGrow: Math.max(1, cost.sightseeing), background: 'var(--color-brand)' }" />
        <span :style="{ flexGrow: Math.max(1, cost.food), background: 'var(--color-success)' }" />
        <span :style="{ flexGrow: Math.max(1, cost.transport), background: 'var(--color-material-amber)' }" />
        <span v-if="cost.lodging" :style="{ flexGrow: Math.max(1, cost.lodging), background: 'var(--color-action)' }" />
      </div>

      <ul class="cost-legend">
        <li><span class="dot" style="background: var(--color-brand)" /> Tham quan <strong>{{ formatVnd(cost.sightseeing) }}</strong></li>
        <li><span class="dot" style="background: var(--color-success)" /> Ẩm thực <strong>{{ formatVnd(cost.food) }}</strong></li>
        <li><span class="dot" style="background: var(--color-material-amber)" /> Di chuyển <strong>{{ formatVnd(cost.transport) }}</strong></li>
        <li v-if="cost.lodging"><span class="dot" style="background: var(--color-action)" /> Lưu trú <strong>{{ formatVnd(cost.lodging) }}</strong></li>
      </ul>
    </section>

    <!-- Dynamic packing checklist -->
    <section class="insight-card">
      <button
        type="button"
        class="checklist-toggle"
        :aria-expanded="checklistOpen"
        @click="checklistOpen = !checklistOpen"
      >
        <span>
          <IconLine name="clipboard-list" aria-hidden="true" />
          <strong>Đồ cần chuẩn bị ({{ checkedIds.length }}/{{ checklist.length }})</strong>
        </span>
        <IconLine :name="checklistOpen ? 'chevron-up' : 'chevron-down'" aria-hidden="true" />
      </button>
      <ul v-if="checklistOpen" class="packing-list">
        <li v-for="item in checklist" :key="item.id">
          <label class="packing-item">
            <input
              type="checkbox"
              :checked="checkedIds.includes(item.id)"
              @change="togglePack(item.id)"
            />
            <span>
              <strong>{{ item.label }}</strong>
              <small>{{ item.reason }}</small>
            </span>
          </label>
        </li>
      </ul>
    </section>
  </aside>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import IconLine from '~/components/IconLine.vue'
import type { PackingItem, SmartCostBreakdown, SmartFeasibility } from '~/utils/smartPlannerEngine'
import { formatVnd } from '~/utils/smartPlannerExport'

defineProps<{
  feasibility: SmartFeasibility
  cost: SmartCostBreakdown
  guests: number
  tideLabel: string
  checklist: PackingItem[]
  rainApplied: boolean
}>()

defineEmits<{
  (e: 'apply-rain'): void
}>()

const showScoreDetail = ref(false)
const checklistOpen = ref(false)
const checkedIds = ref<string[]>([])

function togglePack(id: string) {
  checkedIds.value = checkedIds.value.includes(id)
    ? checkedIds.value.filter(x => x !== id)
    : [...checkedIds.value, id]
}
</script>

<style>
.smart-insights, .warning-list, .packing-list { display: flex; flex-direction: column; gap: var(--space-2); }
.smart-insights { gap: var(--space-4); margin-top: var(--space-4); }
.insight-card { background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-surface); padding: var(--space-4); }
.insight-head, .checklist-toggle { display: flex; justify-content: space-between; align-items: center; gap: var(--space-2); }
.insight-kicker { display: block; font-size: var(--text-2xs); font-weight: var(--weight-bold); text-transform: uppercase; letter-spacing: var(--tracking-caps); color: var(--muted); }
.insight-head h3 { margin: 2px 0 0; font-family: var(--font-editorial); font-size: var(--text-base); }
.score-badge {
  display: inline-flex; align-items: center; gap: var(--space-1); min-height: 44px; padding: var(--space-1) var(--space-3); border-radius: var(--radius-control);
  border: 1px solid color-mix(in srgb, var(--color-success) 35%, var(--color-border)); background: color-mix(in srgb, var(--color-success) 10%, transparent);
  color: var(--color-success); font-weight: var(--weight-bold); cursor: pointer;
}
.insight-stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-2); margin: var(--space-3) 0; padding: var(--space-3) 0; border-block: 1px solid var(--line); }
.insight-stats dt, .score-detail, .cost-group-line, .packing-item small { font-size: var(--text-xs); color: var(--muted); }
.insight-stats dd { margin: 2px 0 0; font-weight: var(--weight-bold); font-size: var(--text-sm); }
.score-detail, .cost-bar { margin-bottom: var(--space-3); }
.warning-list, .cost-legend, .packing-list { list-style: none; margin: 0; padding: 0; }
.warning-list { color: var(--color-warning); }
.warning-list li, .ok-note, .packing-item { display: flex; align-items: flex-start; gap: var(--space-2); }
.ok-note { color: var(--color-success); }
.btn-rain { width: 100%; min-height: 44px; justify-content: center; }
.cost-headline { color: var(--color-brand); }
.cost-bar { display: flex; height: 8px; border-radius: var(--radius-pill, 999px); overflow: hidden; gap: 2px; }
.cost-legend { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--space-2); font-size: var(--text-xs); }
.cost-legend li { display: flex; align-items: center; gap: 6px; }
.cost-legend .dot { width: 8px; height: 8px; border-radius: 50%; flex: none; }
.checklist-toggle { width: 100%; min-height: 44px; background: transparent; border: 0; color: var(--ink); cursor: pointer; padding: 0; }
.checklist-toggle > span { display: inline-flex; align-items: center; gap: var(--space-2); }
.packing-list { margin-top: var(--space-2); padding-top: var(--space-2); border-top: 1px solid var(--line); }
.packing-item { cursor: pointer; min-height: 44px; }
.packing-item strong { display: block; font-size: var(--text-sm); }
</style>
