<template>
  <aside class="ps-col ps-mt" aria-label="Phân tích tính khả thi và dự toán">
    <!-- Feasibility card -->
    <section class="ps-card">
      <div class="ps-between">
        <div>
          <span class="ps-cap">Khả thi lịch trình</span>
          <h3 class="ps-serif">Mức độ phù hợp</h3>
        </div>
        <button
          type="button"
          class="ps-score ps-pill"
          :aria-expanded="showScoreDetail"
          @click="showScoreDetail = !showScoreDetail"
        >
          <span>{{ feasibility.score }}%</span>
          <IconLine :name="showScoreDetail ? 'chevron-up' : 'chevron-down'" aria-hidden="true" />
        </button>
      </div>

      <dl class="ps-stats">
        <div>
          <dt class="ps-cap">Giờ mở cửa</dt>
          <dd>{{ feasibility.openHoursPct }}%</dd>
        </div>
        <div>
          <dt class="ps-cap">Tổng cự ly</dt>
          <dd>{{ feasibility.distanceKm }} km</dd>
        </div>
        <div>
          <dt class="ps-cap">Con nước</dt>
          <dd>{{ tideLabel }}</dd>
        </div>
      </dl>

      <div v-if="showScoreDetail" class="ps-muted">
        <p>{{ feasibility.tideNote }}</p>
        <ul v-if="feasibility.warnings.length" class="ps-list ps-col ps-g2 ps-warn">
          <li v-for="(w, i) in feasibility.warnings" :key="i" class="ps-row">
            <IconLine name="alert-triangle" aria-hidden="true" />
            <span>{{ w }}</span>
          </li>
        </ul>
        <p v-else class="ps-row ps-ok">
          <IconLine name="check-circle" aria-hidden="true" />
          <span>Khung giờ và khoảng cách giữa các điểm đều hợp lý.</span>
        </p>
      </div>

      <button type="button" class="btn btn-outline ps-w100" @click="$emit('apply-rain')">
        <IconLine name="cloud-rain" aria-hidden="true" />
        <span>{{ rainApplied ? 'Đã bật phương án trời mưa' : 'Chuyển phương án trời mưa' }}</span>
      </button>
    </section>

    <!-- Cost breakdown -->
    <section class="ps-card">
      <div class="ps-between">
        <div>
          <span class="ps-cap">Dự toán tham khảo</span>
          <h3 class="ps-serif">Chi phí dự kiến</h3>
        </div>
        <strong class="ps-tag">{{ formatVnd(cost.perGuest) }}/khách</strong>
      </div>
      <p class="ps-muted">Tổng đoàn ({{ guests }} khách): <strong>{{ formatVnd(cost.totalGroup) }}</strong></p>

      <div class="ps-bar ps-pill" aria-hidden="true">
        <span :style="{ flexGrow: Math.max(1, cost.sightseeing), background: 'var(--color-brand)' }" />
        <span :style="{ flexGrow: Math.max(1, cost.food), background: 'var(--color-success)' }" />
        <span :style="{ flexGrow: Math.max(1, cost.transport), background: 'var(--color-material-amber)' }" />
        <span v-if="cost.lodging" :style="{ flexGrow: Math.max(1, cost.lodging), background: 'var(--color-action)' }" />
      </div>

      <ul class="ps-list ps-grid2">
        <li class="ps-row"><span class="lg-dot lg-dot--brand" aria-hidden="true" /> Tham quan <strong>{{ formatVnd(cost.sightseeing) }}</strong></li>
        <li class="ps-row"><span class="lg-dot lg-dot--success" aria-hidden="true" /> Ẩm thực <strong>{{ formatVnd(cost.food) }}</strong></li>
        <li class="ps-row"><span class="lg-dot lg-dot--amber" aria-hidden="true" /> Di chuyển <strong>{{ formatVnd(cost.transport) }}</strong></li>
        <li v-if="cost.lodging" class="ps-row"><span class="lg-dot lg-dot--action" aria-hidden="true" /> Lưu trú <strong>{{ formatVnd(cost.lodging) }}</strong></li>
      </ul>

      <div v-if="timeBreakdown" class="ps-top ps-mt">
        <div class="ps-between">
          <span>Phân bổ quỹ thời gian</span>
          <strong>{{ formatHoursMin(timeBreakdown.totalMin) }}</strong>
        </div>
        <div class="ps-bar ps-pill" aria-hidden="true">
          <span :style="{ flexGrow: Math.max(1, timeBreakdown.sightseeingMin), background: 'var(--color-brand)' }" />
          <span :style="{ flexGrow: Math.max(1, timeBreakdown.foodMin), background: 'var(--color-success)' }" />
          <span :style="{ flexGrow: Math.max(1, timeBreakdown.transitMin), background: 'var(--color-material-amber)' }" />
        </div>
        <p class="ps-muted">
          Tham quan: {{ formatHoursMin(timeBreakdown.sightseeingMin) }} · Ăn uống: {{ formatHoursMin(timeBreakdown.foodMin) }} · Đi lại: {{ formatHoursMin(timeBreakdown.transitMin) }}
        </p>
      </div>

      <p class="ps-box ps-muted ps-mt">
        {{ guests >= 4 ? `Nhóm ${guests} khách: đi xe 4–7 chỗ hoặc ghép tàu đò cù lao sẽ tiết kiệm ~20–30% chi phí.` : 'Mẹo nhỏ: đi tàu ghép bến An Bình giúp tiết kiệm hơn thuê nguyên chuyến.' }}
      </p>
    </section>

    <!-- Dynamic packing checklist -->
    <section class="ps-card">
      <button
        type="button"
        class="ps-between ps-w100 ps-chk-btn"
        :aria-expanded="checklistOpen"
        @click="checklistOpen = !checklistOpen"
      >
        <span>
          <IconLine name="clipboard-list" aria-hidden="true" />
          <strong>Đồ cần chuẩn bị ({{ checkedIds.length }}/{{ checklist.length }})</strong>
        </span>
        <IconLine :name="checklistOpen ? 'chevron-up' : 'chevron-down'" aria-hidden="true" />
      </button>
      <ul v-if="checklistOpen" class="ps-list ps-col ps-g2 ps-top ps-checks ps-mt">
        <li v-for="item in checklist" :key="item.id">
          <label class="packing-item">
            <input
              type="checkbox"
              :checked="checkedIds.includes(item.id)"
              @change="togglePack(item.id)"
            />
            <span>
              <strong>{{ item.label }}</strong>
              <small class="ps-muted">{{ item.reason }}</small>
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
import type { PackingItem, SmartCostBreakdown, SmartFeasibility, SmartTimeBreakdown } from '~/utils/smartPlannerEngine'
import { formatVnd } from '~/utils/smartPlannerExport'

defineProps<{
  feasibility: SmartFeasibility
  cost: SmartCostBreakdown
  timeBreakdown?: SmartTimeBreakdown
  guests: number
  tideLabel: string
  checklist: PackingItem[]
  rainApplied: boolean
}>()

function formatHoursMin(mins: number): string {
  const h = Math.floor(mins / 60)
  const m = mins % 60
  return h ? `${h}h${m ? `${m}p` : ''}` : `${m}p`
}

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

<style scoped>
.lg-dot--brand { background: var(--color-brand); }
.lg-dot--success { background: var(--color-success); }
.lg-dot--amber { background: var(--color-material-amber); }
.lg-dot--action { background: var(--color-action); }
.ps-stats dd,
.ps-tag,
.ps-list strong { font-variant-numeric: tabular-nums; }
</style>
