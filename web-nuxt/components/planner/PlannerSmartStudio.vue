<template>
  <section class="smart-studio" aria-label="Trình lập lịch trình thông minh">
    <!-- Preset chips -->
    <div class="preset-strip" role="group" aria-label="Gợi ý tạo nhanh">
      <button
        v-for="p in SMART_PLANNER_PRESETS"
        :key="p.id"
        type="button"
        class="preset-chip"
        :class="{ active: activePreset === p.id }"
        :aria-pressed="activePreset === p.id"
        @click="selectPreset(p.id)"
      >
        <IconLine :name="p.icon" aria-hidden="true" />
        <span>{{ p.label }}</span>
      </button>
    </div>

    <!-- Main planner bar -->
    <div class="studio-bar">
      <label v-for="sel in MAIN_SELECTORS" :key="sel.key" class="studio-field">
        <span>{{ sel.label }}</span>
        <select v-model="options[sel.key]" class="input">
          <option v-for="o in sel.opts" :key="o[0]" :value="o[0]">{{ o[1] }}</option>
        </select>
      </label>

      <label class="studio-field">
        <span>Xuất phát từ</span>
        <select v-model="options.hubId" class="input">
          <option v-for="h in hubs" :key="h.id" :value="h.id">{{ h.label }}</option>
        </select>
      </label>

      <div class="studio-cta-group">
        <button type="button" class="btn btn-primary" :disabled="loadingEntities" @click="generate(false)">
          <IconLine name="wand" aria-hidden="true" />
          <span>{{ loadingEntities ? 'Đang tải...' : 'Tạo lịch trình' }}</span>
        </button>
        <button type="button" class="btn btn-outline" :aria-expanded="advancedOpen" @click="advancedOpen = !advancedOpen">
          <IconLine name="sliders" aria-hidden="true" />
          <span>Tùy chọn nâng cao</span>
          <span v-if="advancedActiveCount" class="adv-badge">{{ advancedActiveCount }}</span>
        </button>
      </div>
    </div>

    <!-- Advanced options accordion -->
    <div v-if="advancedOpen" class="adv-panel">
      <div class="adv-grid">
        <label v-for="sel in ADV_SELECTORS" :key="sel.key" class="studio-field">
          <span>{{ sel.label }}</span>
          <select v-model="options[sel.key]" class="input">
            <option v-for="o in sel.opts" :key="o[0]" :value="o[0]">{{ o[1] }}</option>
          </select>
        </label>
        <label class="studio-field">
          <span>Ngày dự kiến</span>
          <input v-model="options.travelDate" type="date" class="input" />
        </label>
        <label class="studio-field">
          <span>Số khách</span>
          <select v-model.number="options.guests" class="input">
            <option v-for="g in [1, 2, 4, 6, 8, 10]" :key="g" :value="g">{{ g }} khách</option>
          </select>
        </label>
        <label v-if="options.duration === 'two_days' || options.duration === 'three_days'" class="studio-field">
          <span>Nghỉ đêm</span>
          <select v-model="options.lodgingId" class="input">
            <option value="">Tự túc / Chưa chọn</option>
            <option v-for="l in lodgingOptions" :key="l.id" :value="l.id">{{ l.name }}</option>
          </select>
        </label>
      </div>

      <div class="adv-checks">
        <label><input v-model="options.roundTrip" type="checkbox" /> <span>Khứ hồi về điểm xuất phát</span></label>
        <label><input v-model="options.vegetarianOnly" type="checkbox" /> <span>Ưu tiên món chay</span></label>
        <label><input v-model="options.familyFriendly" type="checkbox" /> <span>Nhóm gia đình (trẻ nhỏ / người lớn tuổi)</span></label>
      </div>
    </div>

    <!-- Output header & actions -->
    <div class="output-toolbar">
      <div class="output-title-wrap">
        <input v-model="planTitle" type="text" class="input output-title-input" aria-label="Tiêu đề lịch trình" />
        <span class="tide-pill">
          <IconLine name="droplet" aria-hidden="true" />
          <span>{{ tideInfo.tidePhaseLabel }}</span>
        </span>
      </div>

      <div class="output-actions">
        <button type="button" class="btn btn-sm btn-ghost" :disabled="!undoStack.length" @click="undo">
          <IconLine name="rotate-cw" aria-hidden="true" /> Undo
        </button>
        <button type="button" class="btn btn-sm btn-outline" :disabled="!stops.length" @click="saveCurrentPlan(false)">
          <IconLine name="bookmark" aria-hidden="true" /> Lưu
        </button>
        <button
          type="button"
          class="btn btn-sm"
          :class="liveMode.active ? 'btn-primary' : 'btn-outline'"
          :disabled="!stops.length"
          @click="toggleLiveMode"
        >
          <IconLine name="zap" aria-hidden="true" />
          <span>{{ liveMode.active ? 'Đang đi thực tế' : 'Bắt đầu hành trình' }}</span>
        </button>
        <a
          :href="gmapsUrl"
          target="_blank"
          rel="noopener noreferrer"
          class="btn btn-sm btn-outline"
        >
          <IconLine name="map" aria-hidden="true" /> Google Maps
        </a>

        <div class="share-menu-wrap">
          <button
            type="button"
            class="btn btn-sm btn-outline"
            :aria-expanded="exportMenuOpen"
            @click="exportMenuOpen = !exportMenuOpen"
          >
            <IconLine name="share" aria-hidden="true" /> Xuất &amp; chia sẻ
          </button>
          <div v-if="exportMenuOpen" class="export-dropdown" role="menu">
            <button v-for="act in exportMenuItems" :key="act.label" type="button" role="menuitem" @click="act.run">
              <IconLine :name="act.icon" aria-hidden="true" /> {{ act.label }}
            </button>
          </div>
          <input ref="importFileEl" type="file" accept="application/json,.json" class="sr-only" @change="onImportFile" />
        </div>
      </div>
    </div>

    <!-- Day filter tabs -->
    <div v-if="totalDays > 1" class="day-filter-row" role="group" aria-label="Lọc theo ngày">
      <button
        type="button"
        class="day-pill"
        :class="{ active: activeDayFilter === 0 }"
        @click="activeDayFilter = 0"
      >
        Cả {{ totalDays }} ngày ({{ stops.length }})
      </button>
      <button
        v-for="d in totalDays"
        :key="d"
        type="button"
        class="day-pill"
        :class="{ active: activeDayFilter === d }"
        @click="activeDayFilter = d"
      >
        Ngày {{ d }} ({{ stops.filter(s => s.day === d).length }} điểm)
      </button>
    </div>

    <!-- 2-column output body -->
    <div class="studio-columns">
      <div class="studio-main">
        <PlannerLiveTripBar
          v-if="liveMode.active && stops.length"
          :stops="stops"
          :checked-in="liveMode.checkedIn"
          :skipped="liveMode.skipped"
          :expenses="liveMode.expenses"
          :estimated-total="costBreakdown.totalGroup"
          @shift="shiftTime"
          @rebase-now="rebaseToNow"
        />

        <PlannerRiverTransitWarning :stops="planStopsForMap" />

        <div v-if="!visibleStops.length" class="studio-empty">
          <p>Chưa có điểm dừng nào trong lịch trình. Nhấn "Chọn thêm điểm" hoặc "Tạo lịch trình" để bắt đầu.</p>
        </div>

        <div v-else class="smart-stop-list">
          <PlannerSmartStopCard
            v-for="entry in visibleStops"
            :key="`${entry.stop.id}-${entry.index}`"
            :stop="entry.stop"
            :idx="entry.index"
            :total="stops.length"
            :swap-open="swapTarget?.idx === entry.index"
            :swap-candidates="swapCandidates"
            :live-active="liveMode.active"
            :is-checked="liveMode.checkedIn.includes(entry.stop.id)"
            :is-skipped="liveMode.skipped.includes(entry.stop.id)"
            :actual-expense="liveMode.expenses[entry.stop.id] || 0"
            @move="moveStop(entry.index, $event)"
            @remove="removeStop(entry.index)"
            @toggle-pin="togglePinStop(entry.index)"
            @update-duration="updateStopDuration(entry.index, $event)"
            @update-note="updateStopNote(entry.index, $event)"
            @open-swap="swapTarget = { idx: entry.index, mode: $event }"
            @close-swap="swapTarget = null"
            @pick-swap="swapStop(entry.index, $event)"
            @check-in="toggleCheckedIn(entry.stop.id)"
            @skip="toggleSkipped(entry.stop.id)"
            @update-expense="setActualExpense(entry.stop.id, $event)"
          />
        </div>

        <div class="builder-footer-actions">
          <button type="button" class="btn btn-outline" @click="pickerModalOpen = true">
            <IconLine name="plus" aria-hidden="true" /> Chọn thêm điểm
          </button>
          <button type="button" class="btn btn-primary" @click="fillRemainingStops">
            <IconLine name="wand" aria-hidden="true" /> Điền đủ lịch
          </button>
        </div>
      </div>

      <div class="studio-aside">
        <PlannerRouteMap :stops="planStopsForMap" :route-result="null" />
        <PlannerSmartInsights
          :feasibility="feasibility"
          :cost="costBreakdown"
          :guests="options.guests"
          :tide-label="tideInfo.tidePhaseLabel"
          :checklist="packingChecklist"
          :rain-applied="rainApplied"
          @apply-rain="applyRain"
        />

        <section v-if="savedPlans.length" class="saved-local-card">
          <h3>Phương án đã lưu ({{ savedPlans.length }})</h3>
          <ul>
            <li v-for="sp in savedPlans" :key="sp.id">
              <button type="button" class="saved-load-btn" @click="loadSavedPlan(sp.id)">
                <strong>{{ sp.title }}</strong>
                <small>{{ sp.stops.length }} điểm dừng</small>
              </button>
              <button type="button" class="saved-del-btn" aria-label="Xóa phương án" @click="deleteSavedPlan(sp.id)">
                <IconLine name="trash" aria-hidden="true" />
              </button>
            </li>
          </ul>
        </section>
      </div>
    </div>

    <PlannerStopPickerModal
      :open="pickerModalOpen"
      :entities="entities"
      :existing-ids="new Set(stops.map(s => s.id))"
      :stop-count="stops.length"
      @close="pickerModalOpen = false"
      @select="(ent, idx) => addStopAt(ent, idx)"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import IconLine from '~/components/IconLine.vue'
import PlannerLiveTripBar from '~/components/planner/PlannerLiveTripBar.vue'
import PlannerRiverTransitWarning from '~/components/planner/PlannerRiverTransitWarning.vue'
import PlannerRouteMap from '~/components/planner/PlannerRouteMap.vue'
import PlannerSmartInsights from '~/components/planner/PlannerSmartInsights.vue'
import PlannerSmartStopCard from '~/components/planner/PlannerSmartStopCard.vue'
import PlannerStopPickerModal from '~/components/planner/PlannerStopPickerModal.vue'
import { useSmartItineraryPlanner } from '~/composables/useSmartItineraryPlanner'
import { getSmartStartHubs, SMART_PLANNER_PRESETS } from '~/utils/smartPlannerEngine'
import { buildGoogleMapsRouteUrl } from '~/utils/smartPlannerExport'

const {
  entities,
  loadingEntities,
  options,
  activePreset,
  planTitle,
  stops,
  visibleStops,
  totalDays,
  activeDayFilter,
  undoStack,
  swapTarget,
  swapCandidates,
  pickerModalOpen,
  rainApplied,
  liveMode,
  savedPlans,
  planStopsForMap,
  feasibility,
  costBreakdown,
  packingChecklist,
  lodgingOptions,
  tideInfo,
  advancedActiveCount,
  selectPreset,
  generate,
  importCuratedItinerary,
  moveStop,
  removeStop,
  updateStopDuration,
  togglePinStop,
  updateStopNote,
  swapStop,
  addStopAt,
  fillRemainingStops,
  applyRain,
  optimizeOrder,
  undo,
  shiftTime,
  rebaseToNow,
  toggleLiveMode,
  toggleCheckedIn,
  toggleSkipped,
  setActualExpense,
  saveCurrentPlan,
  loadSavedPlan,
  deleteSavedPlan,
  copyZaloText,
  copyShareLink,
  exportIcs,
  exportJsonFile,
  importJsonText,
} = useSmartItineraryPlanner()

defineExpose({ importCuratedItinerary })

const MAIN_SELECTORS = [
  { key: 'duration' as const, label: 'Thời gian', opts: [['half', 'Nửa ngày (3 điểm)'], ['day', '1 ngày (5 điểm)'], ['two_days', '2 ngày 1 đêm (7 điểm)'], ['three_days', '3 ngày 2 đêm (10 điểm)']] },
  { key: 'theme' as const, label: 'Chủ đề chính', opts: [['balanced', 'Tổng hợp cân bằng'], ['heritage', 'Di sản & làng nghề'], ['cuisine', 'Ẩm thực bản địa'], ['island', 'Cù lao & sinh thái']] },
]
const ADV_SELECTORS = [
  { key: 'budget' as const, label: 'Ngân sách', opts: [['saving', 'Tiết kiệm'], ['moderate', 'Vừa phải'], ['comfort', 'Thoải mái']] },
  { key: 'pace' as const, label: 'Nhịp độ', opts: [['relaxed', 'Thong thả'], ['balanced', 'Cân bằng'], ['packed', 'Nhiều điểm']] },
  { key: 'startTime' as const, label: 'Giờ xuất phát', opts: [['06:30', '06:30 · Sáng sớm'], ['07:30', '07:30 · Chuẩn mực'], ['08:30', '08:30 · Thong thả'], ['10:00', '10:00 · Giữa buổi'], ['13:30', '13:30 · Buổi chiều'], ['16:00', '16:00 · Hoàng hôn']] },
  { key: 'endTime' as const, label: 'Giờ về dự kiến', opts: [['flexible', 'Linh hoạt'], ['15:00', '15:00'], ['17:00', '17:00'], ['19:00', '19:00'], ['21:00', '21:00']] },
  { key: 'vehicle' as const, label: 'Phương tiện', opts: [['auto', 'Tự động'], ['motorbike', 'Xe máy'], ['car', 'Ô tô / Taxi'], ['walking', 'Đi bộ cụm gần']] },
]

const hubs = getSmartStartHubs()
const advancedOpen = ref(false)
const exportMenuOpen = ref(false)
const importFileEl = ref<HTMLInputElement | null>(null)
const gmapsUrl = computed(() => buildGoogleMapsRouteUrl(stops.value))

function runMenuAction(fn: () => unknown) {
  exportMenuOpen.value = false
  void fn()
}

const exportMenuItems = [
  { icon: 'cloud-rain', label: 'Phương án trời mưa', run: () => runMenuAction(applyRain) },
  { icon: 'route', label: 'Tối ưu thứ tự đường đi', run: () => runMenuAction(optimizeOrder) },
  { icon: 'copy', label: 'Chép gửi Zalo / Messenger', run: () => runMenuAction(copyZaloText) },
  { icon: 'share', label: 'Sao chép link chia sẻ', run: () => runMenuAction(copyShareLink) },
  { icon: 'plus', label: 'Tạo bản sao (Phương án B)', run: () => runMenuAction(() => saveCurrentPlan(true)) },
  { icon: 'file-text', label: 'In / Xuất PDF', run: () => runMenuAction(printPlan) },
  { icon: 'calendar', label: 'Xuất lịch (.ics)', run: () => runMenuAction(exportIcs) },
  { icon: 'download', label: 'Tải tệp JSON', run: () => runMenuAction(exportJsonFile) },
  { icon: 'file-text', label: 'Nhập tệp JSON', run: triggerImportJson },
]

function printPlan() {
  if (typeof window !== 'undefined' && typeof window.print === 'function') window.print()
}

function triggerImportJson() {
  exportMenuOpen.value = false
  importFileEl.value?.click()
}

async function onImportFile(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (!file) return
  const txt = await file.text()
  importJsonText(txt)
}
</script>

<style>
.smart-studio, .smart-stop-list, .studio-field, .export-dropdown, .saved-local-card ul { display: flex; flex-direction: column; gap: var(--space-4); }
.smart-stop-list, .export-dropdown { gap: 0; }
.studio-field, .saved-local-card ul { gap: var(--space-2); }
.preset-strip, .day-filter-row, .studio-cta-group, .output-actions, .output-title-wrap, .output-toolbar, .adv-checks, .builder-footer-actions, .saved-local-card li { display: flex; flex-wrap: wrap; gap: var(--space-2); align-items: center; }
.preset-strip { flex-wrap: nowrap; overflow-x: auto; padding-bottom: 4px; }
.preset-chip, .day-pill, .saved-load-btn, .saved-del-btn {
  flex: 0 0 auto; display: inline-flex; align-items: center; gap: var(--space-1); min-height: 44px; padding: 4px var(--space-3);
  border-radius: var(--radius-control); border: 1px solid var(--color-border); background: var(--color-surface); color: var(--ink); cursor: pointer;
}
.preset-chip, .day-pill, .adv-badge, .tide-pill { border-radius: var(--radius-pill, 999px); }
.preset-chip.active, .day-pill.active { background: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); }
.studio-bar, .adv-grid, .studio-columns { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: var(--space-3); align-items: end; }
.studio-bar, .adv-panel, .saved-local-card, .export-dropdown { background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-surface); padding: var(--space-4); }
.studio-field > span { font-size: var(--text-2xs); font-weight: var(--weight-bold); text-transform: uppercase; letter-spacing: var(--tracking-caps); color: var(--muted); }
.adv-badge { display: inline-grid; place-items: center; min-width: 20px; height: 20px; padding: 0 6px; background: var(--color-brand); color: var(--color-on-action); font-size: var(--text-2xs); }
.adv-checks { gap: var(--space-4); margin-top: var(--space-3); padding-top: var(--space-3); border-top: 1px solid var(--line); }
.adv-checks label { display: inline-flex; align-items: center; gap: 8px; min-height: 44px; cursor: pointer; }
.output-toolbar { justify-content: space-between; }
.output-title-wrap, .output-title-input, .saved-load-btn { flex: 1 1 240px; }
.output-title-input { font-family: var(--font-editorial); font-size: var(--text-lg); font-weight: var(--weight-bold); }
.tide-pill { display: inline-flex; align-items: center; gap: 6px; padding: 6px var(--space-3); background: var(--bg-alt); border: 1px solid var(--line); font-size: var(--text-xs); color: var(--muted); }
.share-menu-wrap { position: relative; }
.export-dropdown { position: absolute; right: 0; top: calc(100% + 6px); z-index: var(--z-dropdown); min-width: 230px; box-shadow: var(--shadow-lg); padding: var(--space-2); }
.export-dropdown button { display: flex; align-items: center; gap: var(--space-2); min-height: 44px; padding: 6px var(--space-3); border: 0; background: transparent; color: var(--ink); text-align: left; cursor: pointer; }
.export-dropdown button:hover { background: var(--bg-alt); }
.studio-columns { grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr); gap: var(--space-5); align-items: start; }
.studio-empty { padding: var(--space-6); border: 1px dashed var(--color-border); border-radius: var(--radius-surface); text-align: center; color: var(--muted); }
.builder-footer-actions, .saved-local-card { margin-top: var(--space-4); }
.saved-local-card h3 { margin: 0 0 var(--space-3); font-family: var(--font-editorial); }
.saved-local-card ul { list-style: none; margin: 0; padding: 0; }
.saved-load-btn { display: block; text-align: left; }
.saved-load-btn small { display: block; color: var(--muted); }
.saved-del-btn { min-width: 44px; color: var(--error); justify-content: center; }
@media (max-width: 960px) { .studio-columns { grid-template-columns: 1fr; } }
</style>
