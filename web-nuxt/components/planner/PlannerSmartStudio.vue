<template>
  <section class="ps-col" aria-label="Trình tạo lịch trình">
    <!-- Unified Builder Card -->
    <div class="builder-shell">
      <div class="builder-shell__top ps-between">
        <h2 class="ps-serif">Tùy chọn lịch trình</h2>
        <div class="ps-row" role="group" aria-label="Gợi ý tạo nhanh">
          <button
            v-for="p in SMART_PLANNER_PRESETS"
            :key="p.id"
            type="button"
            class="ps-ctl ps-pill"
            :class="{ active: activePreset === p.id, 'is-brand': p.isManual }"
            :aria-pressed="activePreset === p.id"
            @click="selectPreset(p.id)"
          >
            <IconLine :name="p.icon" aria-hidden="true" />
            <span>{{ p.label }}</span>
          </button>
        </div>
      </div>

      <div class="studio-bar">
        <label v-for="sel in MAIN_SELECTORS" :key="sel.key" :for="`smart-opt-${sel.key}`" class="ps-col ps-g2">
          <span class="ps-cap">{{ sel.label }}</span>
          <select :id="`smart-opt-${sel.key}`" v-model="options[sel.key]" :name="sel.key" :aria-label="sel.label" class="input">
            <option v-for="o in sel.opts" :key="o[0]" :value="o[0]">{{ o[1] }}</option>
          </select>
        </label>

        <label for="smart-opt-hub" class="ps-col ps-g2">
          <span class="ps-cap">Xuất phát từ</span>
          <select id="smart-opt-hub" v-model="options.hubId" name="hubId" aria-label="Xuất phát từ" class="input">
            <option v-for="h in hubs" :key="h.id" :value="h.id">{{ h.label }}</option>
          </select>
        </label>

        <button type="button" class="btn btn-primary" :disabled="loadingEntities" @click="generate(false)">
          <IconLine name="wand" aria-hidden="true" />
          <span>{{ loadingEntities ? 'Đang tải…' : 'Tạo lịch trình' }}</span>
        </button>
      </div>

      <div class="adv-bar-wrap">
        <button type="button" class="adv-footer-btn ps-between ps-w100" :aria-expanded="advancedOpen" @click="advancedOpen = !advancedOpen">
          <span class="ps-row">
            <IconLine name="sliders" aria-hidden="true" />
            <span>Tùy chọn nâng cao</span>
            <span v-if="advancedActiveCount" class="adv-badge ps-pill">{{ advancedActiveCount }} đang bật</span>
          </span>
          <span class="ps-row">
            <span class="adv-hint ps-muted">Ngân sách · Nhịp độ · Ngày đi · Nhóm · Ăn chay</span>
            <IconLine :name="advancedOpen ? 'chevron-up' : 'chevron-down'" aria-hidden="true" />
          </span>
        </button>

        <div v-if="advancedOpen" class="adv-panel">
          <div class="adv-grid">
            <label v-for="sel in ADV_SELECTORS" :key="sel.key" :for="`smart-adv-${sel.key}`" class="ps-col ps-g2">
              <span class="ps-cap">{{ sel.label }}</span>
              <select :id="`smart-adv-${sel.key}`" v-model="options[sel.key]" :name="sel.key" :aria-label="sel.label" class="input">
                <option v-for="o in sel.opts" :key="o[0]" :value="o[0]">{{ o[1] }}</option>
              </select>
            </label>
            <label for="smart-adv-travel-date" class="ps-col ps-g2">
              <span class="ps-cap">Ngày dự kiến</span>
              <input id="smart-adv-travel-date" v-model="options.travelDate" name="travelDate" aria-label="Ngày dự kiến" type="date" class="input" />
            </label>
            <label for="smart-adv-guests" class="ps-col ps-g2">
              <span class="ps-cap">Số khách</span>
              <select id="smart-adv-guests" v-model.number="options.guests" name="guests" aria-label="Số khách" class="input">
                <option v-for="g in [1, 2, 4, 6, 8, 10]" :key="g" :value="g">{{ g }} khách</option>
              </select>
            </label>
            <label v-if="options.duration === 'two_days' || options.duration === 'three_days'" for="smart-adv-lodging" class="ps-col ps-g2">
              <span class="ps-cap">Nghỉ đêm</span>
              <select id="smart-adv-lodging" v-model="options.lodgingId" name="lodgingId" aria-label="Nghỉ đêm" class="input">
                <option value="">Tự túc / Chưa chọn</option>
                <option v-for="l in lodgingOptions" :key="l.id" :value="l.id">{{ l.name }}</option>
              </select>
            </label>
          </div>
          <div class="ps-row ps-top ps-mt ps-checks">
            <label for="smart-adv-roundtrip"><input id="smart-adv-roundtrip" v-model="options.roundTrip" name="roundTrip" type="checkbox" /> <span>Khứ hồi về điểm xuất phát</span></label>
            <label for="smart-adv-vegetarian"><input id="smart-adv-vegetarian" v-model="options.vegetarianOnly" name="vegetarianOnly" type="checkbox" /> <span>Ưu tiên món chay</span></label>
            <label for="smart-adv-family"><input id="smart-adv-family" v-model="options.familyFriendly" name="familyFriendly" type="checkbox" /> <span>Nhóm gia đình (lớn tuổi / bé nhỏ)</span></label>
          </div>
        </div>
      </div>
    </div>

    <!-- Draft recovery banner -->
    <div v-if="pendingDraft" class="studio-banner" role="status">
      <span class="ps-row">
        <IconLine name="clock" aria-hidden="true" />
        Tìm thấy bản nháp lịch trình trước đó ({{ pendingDraft.stops.length }} điểm dừng). Bạn có muốn khôi phục?
      </span>
      <div class="ps-row">
        <button type="button" class="btn btn-sm btn-primary" @click="restoreDraft">Khôi phục nháp</button>
        <button type="button" class="btn btn-sm btn-outline" @click="dismissDraft">Bỏ qua</button>
      </div>
    </div>

    <!-- Output header & actions (title row separated above action bar to prevent truncation) -->
    <div class="ps-col ps-output-head">
      <div class="ps-row ps-title-group">
        <input id="smart-plan-title" v-model="planTitle" name="planTitle" type="text" class="input ps-serif ps-title-in" aria-label="Tiêu đề lịch trình" />
        <div class="ps-row">
          <span class="ps-chip">{{ stops.length }} điểm dừng · ~{{ totalDistanceKm }} km</span>
          <span class="ps-chip">
            <IconLine name="droplet" aria-hidden="true" />
            <span>{{ tideInfo.tidePhaseLabel }}</span>
          </span>
        </div>
      </div>

      <div class="ps-row ps-output-actions">
        <button type="button" class="btn btn-sm btn-ghost" :disabled="!undoStack.length" title="Hoàn tác" @click="undo">
          <IconLine name="rotate-cw" aria-hidden="true" /> Hoàn tác
        </button>
        <button type="button" class="btn btn-sm btn-outline" :disabled="!stops.length" @click="saveCurrentPlan(false)">
          <IconLine name="bookmark" aria-hidden="true" /> Lưu lịch trình
        </button>
        <button
          type="button"
          class="btn btn-sm"
          :class="liveMode.active ? 'btn-primary' : 'btn-outline'"
          :disabled="!stops.length"
          @click="toggleLiveMode"
        >
          <IconLine name="zap" aria-hidden="true" />
          <span>{{ liveMode.active ? 'Đang đi thực tế' : 'Bắt đầu chuyến đi' }}</span>
        </button>

        <!-- Map dropdown -->
        <div class="ps-rel" @keydown.escape="mapMenuOpen = false; mapMenuBtnRef?.focus()">
          <button
            ref="mapMenuBtnRef"
            type="button"
            class="btn btn-sm btn-outline"
            aria-haspopup="menu"
            :aria-expanded="mapMenuOpen"
            @click="mapMenuOpen = !mapMenuOpen; exportMenuOpen = false; savedMenuOpen = false"
          >
            <IconLine name="map" aria-hidden="true" /> Bản đồ
          </button>
          <div v-if="mapMenuOpen" class="ps-card ps-menu" role="menu">
            <NuxtLink :to="internalMapUrl" role="menuitem" @click="mapMenuOpen = false">
              <IconLine name="compass" aria-hidden="true" /> Bản đồ GPS Vĩnh Long 360
            </NuxtLink>
            <a
              v-for="ds in daySummaries"
              :key="`gm-${ds.day}`"
              :href="buildGoogleMapsRouteUrl(stops, ds.day)"
              target="_blank"
              rel="noopener noreferrer"
              role="menuitem"
              @click="mapMenuOpen = false"
            >
              <IconLine name="external-link" aria-hidden="true" /> Google Maps ngày {{ ds.day }} ({{ ds.count }} điểm)
            </a>
            <a
              :href="gmapsUrl"
              target="_blank"
              rel="noopener noreferrer"
              role="menuitem"
              @click="mapMenuOpen = false"
            >
              <IconLine name="route" aria-hidden="true" /> Toàn tuyến Google Maps
            </a>
          </div>
        </div>

        <!-- Export & share dropdown -->
        <div class="ps-rel" @keydown.escape="exportMenuOpen = false; exportMenuBtnRef?.focus()">
          <button
            ref="exportMenuBtnRef"
            type="button"
            class="btn btn-sm btn-outline"
            aria-haspopup="menu"
            :aria-expanded="exportMenuOpen"
            @click="exportMenuOpen = !exportMenuOpen; mapMenuOpen = false; savedMenuOpen = false"
          >
            <IconLine name="share" aria-hidden="true" /> Xuất và chia sẻ
          </button>
          <div v-if="exportMenuOpen" class="ps-card ps-menu" role="menu">
            <button v-for="act in exportMenuItems" :key="act[1]" type="button" role="menuitem" @click="act[2]">
              <IconLine :name="act[0]" aria-hidden="true" /> {{ act[1] }}
            </button>
          </div>
          <input id="smart-import-json" ref="importFileEl" name="importJson" type="file" accept="application/json,.json" class="sr-only" aria-label="Nhập tệp lịch trình (.json)" @change="onImportFile" />
        </div>
      </div>
    </div>

    <!-- Saved plans popover when toggled -->
    <div v-if="savedMenuOpen && savedPlans.length" class="ps-card ps-col ps-g2" role="region" aria-label="Mở nhanh lịch đã lưu">
      <div class="ps-between">
        <strong>MỞ NHANH LỊCH ĐÃ LƯU ({{ savedPlans.length }})</strong>
        <button type="button" class="btn btn-sm btn-ghost" @click="savedMenuOpen = false">Đóng</button>
      </div>
      <ul class="ps-list ps-col ps-g2">
        <li v-for="sp in savedPlans" :key="sp.id" class="ps-row">
          <button type="button" class="ps-ctl ps-grow" @click="loadSavedPlan(sp.id); savedMenuOpen = false">
            <strong>{{ sp.title }}</strong>
            <small class="ps-muted ps-ell">{{ sp.stops.length }} điểm dừng</small>
          </button>
          <button type="button" class="ps-ctl ps-danger" aria-label="Xóa phương án" @click="deleteSavedPlan(sp.id)">
            <IconLine name="trash" aria-hidden="true" />
          </button>
        </li>
      </ul>
    </div>

    <!-- Late-night feasibility banner -->
    <div v-if="feasibility.isLateFinish" class="studio-banner" role="status">
      <span class="ps-row">
        <IconLine name="alert-triangle" aria-hidden="true" />
        Lưu ý lịch trình kéo dài quá 22:00, dễ trễ giờ nghỉ hoặc đóng cửa.
      </span>
      <button type="button" class="btn btn-sm btn-outline" @click="compactEveningSchedule">Thu gọn giờ</button>
    </div>

    <!-- Day filter tabs -->
    <div v-if="totalDays > 1" class="ps-row" role="group" aria-label="Lọc theo ngày">
      <button type="button" class="ps-ctl ps-pill" :class="{ active: activeDayFilter === 0 }" @click="activeDayFilter = 0">
        Cả {{ totalDays }} ngày ({{ stops.length }})
      </button>
      <button
        v-for="ds in daySummaries"
        :key="ds.day"
        type="button"
        class="ps-ctl ps-pill"
        :class="{ active: activeDayFilter === ds.day }"
        @click="activeDayFilter = ds.day"
      >
        Ngày {{ ds.day }} ({{ ds.count }} điểm)
      </button>
    </div>

    <!-- 2-column workspace -->
    <div class="studio-columns">
      <div class="studio-main">
        <PlannerLiveTripBar
          v-if="liveMode.active && stops.length"
          :stops="stops"
          :checked-in="liveMode.checkedIn"
          :skipped="liveMode.skipped"
          :expenses="liveMode.expenses"
          :estimated-total="costBreakdown.totalGroup"
          :internal-map-url="internalMapUrl"
          @shift="shiftTime"
          @rebase-now="rebaseToNow"
          @find-nearby="handleFindNearby"
        />

        <PlannerRiverTransitWarning :stops="planStopsForMap" />

        <div v-if="!visibleStops.length" class="studio-empty">
          <p>Chưa có điểm dừng nào trong lịch trình. Nhấn “Chọn thêm điểm” hoặc “Tạo lịch trình” để bắt đầu.</p>
        </div>

        <div v-else class="ps-col ps-g0">
          <template v-for="(entry, pos) in visibleStops" :key="`${entry.stop.id}-${entry.index}`">
            <div v-if="pos === 0 || visibleStops[pos - 1]!.stop.day !== entry.stop.day" class="ps-row ps-day-hd">
              <span class="day-badge">NGÀY {{ entry.stop.day }}</span>
              <span v-if="daySummaryMap.get(entry.stop.day)" class="ps-muted">
                {{ daySummaryMap.get(entry.stop.day)!.count }} điểm · ~{{ dayDistanceMap.get(entry.stop.day) ?? 0 }} km · ~{{ formatVnd(daySummaryMap.get(entry.stop.day)!.cost) }}
              </span>
            </div>
            <PlannerSmartStopCard
              :stop="entry.stop"
              :idx="entry.index"
              :total="stops.length"
              :swap-open="swapTarget?.idx === entry.index"
              :swap-candidates="swapCandidates"
              :live-active="liveMode.active"
              :is-checked="liveMode.checkedIn.includes(entry.stop.id)"
              :is-skipped="liveMode.skipped.includes(entry.stop.id)"
              :actual-expense="liveMode.expenses[entry.stop.id] || 0"
              :highlighted="focusedStopId === entry.stop.id"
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
              @drag-start="dragIdx = $event"
              @drag-drop="onDropStop($event)"
            />
          </template>
        </div>

        <div class="ps-row ps-mt">
          <button type="button" class="btn btn-outline" @click="pickerModalOpen = true">
            <IconLine name="plus" aria-hidden="true" /> Chọn thêm điểm
          </button>
          <button type="button" class="btn btn-outline" :disabled="loadingEntities" @click="quickAddStop">
            <IconLine name="zap" aria-hidden="true" /> Thêm nhanh
          </button>
          <button type="button" class="btn btn-primary" :disabled="loadingEntities" @click="fillRemainingStops">
            <IconLine name="wand" aria-hidden="true" /> Điền đủ lịch
          </button>
        </div>
      </div>

      <!-- Sticky right sidebar -->
      <div class="studio-aside">
        <PlannerSchematicMap
          :stops="stopsForSchematic"
          :distance-km="totalDistanceKm"
          :transit-min="timeBreakdown.transitMin"
          :score="feasibility.score"
          :selected-id="focusedStopId"
          @focus-stop="scrollToStop"
        />
        <PlannerSmartInsights
          :feasibility="syncedFeasibility"
          :cost="costBreakdown"
          :time-breakdown="timeBreakdown"
          :guests="options.guests"
          :tide-label="tideInfo.tidePhaseLabel"
          :checklist="packingChecklist"
          :rain-applied="rainApplied"
          @apply-rain="applyRain"
        />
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

    <PlannerMobilePassModal
      v-model:open="offlineModalOpen"
      :title="planTitle"
      :stops="stops"
    />

    <!-- Lightweight Server-rendered QR Modal -->
    <Teleport to="body">
      <div v-if="qrModalOpen" ref="qrDialogRef" class="ps-modal" role="dialog" aria-modal="true" aria-labelledby="ps-qr-title" @click.self="qrModalOpen = false">
        <div class="ps-card ps-qr">
          <div class="ps-between">
            <h2 id="ps-qr-title" class="ps-serif">Chia sẻ mã QR lịch trình</h2>
            <button type="button" class="btn btn-sm btn-ghost" aria-label="Đóng hộp thoại mã QR" @click="qrModalOpen = false">
              <IconLine name="x" aria-hidden="true" />
            </button>
          </div>
          <img :src="qrImageUrl" alt="Mã QR chia sẻ lịch trình" width="220" height="220" decoding="async" />
          <p class="ps-muted">Quét bằng camera điện thoại để mở trực tiếp lịch trình này.</p>
          <div class="ps-row ps-row--center ps-mt">
            <button type="button" class="btn btn-sm btn-primary" @click="copyShareLink">
              <IconLine name="share" aria-hidden="true" /> Sao chép liên kết
            </button>
            <button type="button" class="btn btn-sm btn-outline" @click="copyZaloText">
              <IconLine name="copy" aria-hidden="true" /> Chép gửi Zalo
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import IconLine from '~/components/IconLine.vue'
import PlannerLiveTripBar from '~/components/planner/PlannerLiveTripBar.vue'
import PlannerMobilePassModal from '~/components/planner/PlannerMobilePassModal.vue'
import PlannerRiverTransitWarning from '~/components/planner/PlannerRiverTransitWarning.vue'
import PlannerSchematicMap from '~/components/planner/PlannerSchematicMap.vue'
import PlannerSmartInsights from '~/components/planner/PlannerSmartInsights.vue'
import PlannerSmartStopCard from '~/components/planner/PlannerSmartStopCard.vue'
import PlannerStopPickerModal from '~/components/planner/PlannerStopPickerModal.vue'
import { useSmartItineraryPlanner } from '~/composables/useSmartItineraryPlanner'
import { useToast } from '~/composables/useToast'
import { getSmartStartHubs, SMART_PLANNER_PRESETS } from '~/utils/smartPlannerEngine'
import { buildGoogleMapsRouteUrl, buildInternalMapUrl, formatVnd } from '~/utils/smartPlannerExport'

const emit = defineEmits<{
  (e: 'saved-count', count: number): void
}>()

const { show: showToast } = useToast()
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
  daySummaries,
  timeBreakdown,
  packingChecklist,
  lodgingOptions,
  tideInfo,
  advancedActiveCount,
  pendingDraft,
  selectPreset,
  generate,
  importCuratedItinerary,
  reorderStop,
  compactEveningSchedule,
  quickAddStop,
  findNearestStopFromCoords,
  restoreDraft,
  dismissDraft,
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

const savedMenuOpen = ref(false)
function toggleSavedMenu() {
  savedMenuOpen.value = !savedMenuOpen.value
  exportMenuOpen.value = false
  mapMenuOpen.value = false
}

watch(() => savedPlans.value.length, c => emit('saved-count', c), { immediate: true })
defineExpose({ importCuratedItinerary, toggleSavedMenu })

const parseOpts = (s: string) => s.split('|').map(x => x.split(':') as [string, string])
const MAIN_SELECTORS = [
  { key: 'duration' as const, label: 'Thời gian', opts: parseOpts('half:Nửa ngày (3 điểm)|day:1 ngày (5 điểm)|two_days:2 ngày 1 đêm (7 điểm)|three_days:3 ngày 2 đêm (10 điểm)') },
  { key: 'theme' as const, label: 'Chủ đề chính', opts: parseOpts('balanced:Tổng hợp cân bằng|heritage:Di sản và làng nghề|cuisine:Ẩm thực địa phương|island:Cù lao và sinh thái') },
]
const ADV_SELECTORS = [
  { key: 'budget' as const, label: 'Ngân sách', opts: parseOpts('saving:Tiết kiệm|moderate:Vừa phải|comfort:Thoải mái') },
  { key: 'pace' as const, label: 'Nhịp độ', opts: parseOpts('relaxed:Thong thả|balanced:Cân bằng|packed:Nhiều điểm') },
  { key: 'startTime' as const, label: 'Giờ xuất phát', opts: parseOpts('06.30:06:30 · Sáng sớm|07.30:07:30 · Chuẩn mực|08.30:08:30 · Thong thả|10.00:10:00 · Giữa buổi|13.30:13:30 · Buổi chiều|16.00:16:00 · Hoàng hôn').map(([k, v]) => [k.replace('.', ':'), v] as [string, string]) },
  { key: 'endTime' as const, label: 'Giờ về dự kiến', opts: parseOpts('flexible:Linh hoạt|15.00:15:00|17.00:17:00|19.00:19:00|21.00:21:00').map(([k, v]) => [k.replace('.', ':'), v] as [string, string]) },
  { key: 'vehicle' as const, label: 'Phương tiện', opts: parseOpts('auto:Tự động|motorbike:Xe máy|car:Ô tô / Taxi|walking:Đi bộ cụm gần') },
]

const hubs = getSmartStartHubs()
const advancedOpen = ref(false)
const exportMenuOpen = ref(false)
const exportMenuBtnRef = ref<HTMLButtonElement | null>(null)
const mapMenuOpen = ref(false)
const mapMenuBtnRef = ref<HTMLButtonElement | null>(null)
const offlineModalOpen = ref(false)
const qrModalOpen = ref(false)
const qrDialogRef = ref<HTMLElement | null>(null)
useModalA11y(qrModalOpen, qrDialogRef, { onClose: () => { qrModalOpen.value = false } })
const focusedStopId = ref<string | null>(null)
const dragIdx = ref<number | null>(null)
const importFileEl = ref<HTMLInputElement | null>(null)

const gmapsUrl = computed(() => buildGoogleMapsRouteUrl(stops.value))
const internalMapUrl = computed(() => buildInternalMapUrl(stops.value, planTitle.value))
const daySummaryMap = computed(() => new Map(daySummaries.value.map(d => [d.day, d])))
const dayDistanceMap = computed(() => {
  const sums = new Map<number, number>()
  for (const s of stops.value) {
    const day = s.day || 1
    sums.set(day, (sums.get(day) || 0) + (s.travelFromPrevKm || 0))
  }
  const rounded = new Map<number, number>()
  for (const [day, km] of sums.entries()) {
    rounded.set(day, Math.round(km * 10) / 10)
  }
  return rounded
})
const totalDistanceKm = computed(() =>
  Math.round([...dayDistanceMap.value.values()].reduce((acc, km) => acc + km, 0) * 10) / 10,
)
const syncedFeasibility = computed(() => ({
  ...feasibility.value,
  distanceKm: totalDistanceKm.value,
}))
const stopsForSchematic = computed(() => visibleStops.value.map(v => v.stop))
const qrImageUrl = computed(() => {
  const href = typeof window !== 'undefined' ? window.location.href : 'https://vinhlong360.vn/lich-trinh'
  return `/_qr?text=${encodeURIComponent(href.slice(0, 320))}`
})

function onDropStop(targetIdx: number) {
  if (dragIdx.value !== null && dragIdx.value !== targetIdx) reorderStop(dragIdx.value, targetIdx)
  dragIdx.value = null
}

function scrollToStop(stopId: string) {
  focusedStopId.value = stopId
  if (typeof document !== 'undefined') document.getElementById(`smart-stop-${stopId}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
}

function handleFindNearby() {
  if (typeof navigator === 'undefined' || !navigator.geolocation) { showToast('Trình duyệt không hỗ trợ định vị GPS', 'error'); return }
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const hit = findNearestStopFromCoords(pos.coords.latitude, pos.coords.longitude)
      if (!hit) { showToast('Không tìm thấy điểm có tọa độ', 'info'); return }
      scrollToStop(hit.id)
      showToast(`Điểm gần bạn nhất: ${hit.name} (~${hit.km} km)`, 'success')
    },
    () => showToast('Không thể lấy vị trí hiện tại', 'error'),
  )
}

function runMenuAction(fn: () => unknown) { exportMenuOpen.value = false; void fn() }

const exportMenuItems: Array<[string, string, () => unknown]> = [
  ['cloud-rain', 'Phương án trời mưa', () => runMenuAction(applyRain)],
  ['route', 'Tối ưu thứ tự đường đi', () => runMenuAction(optimizeOrder)],
  ['wifi', 'Xem khi mất mạng', () => { exportMenuOpen.value = false; exportMenuBtnRef.value?.focus(); offlineModalOpen.value = true }],
  ['share', 'Chia sẻ mã QR', () => { exportMenuOpen.value = false; exportMenuBtnRef.value?.focus(); qrModalOpen.value = true }],
  ['copy', 'Chép gửi Zalo / Messenger', () => runMenuAction(copyZaloText)],
  ['share', 'Sao chép liên kết chia sẻ', () => runMenuAction(copyShareLink)],
  ['plus', 'Tạo bản sao (Phương án B)', () => runMenuAction(() => saveCurrentPlan(true))],
  ['file-text', 'In / Xuất PDF', () => runMenuAction(() => typeof window !== 'undefined' && window.print())],
  ['calendar', 'Xuất lịch (.ics)', () => runMenuAction(exportIcs)],
  ['download', 'Lưu tệp sao lưu (.json)', () => runMenuAction(exportJsonFile)],
  ['file-text', 'Mở tệp đã lưu (.json)', () => { exportMenuOpen.value = false; importFileEl.value?.click() }],
]

async function onImportFile(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) importJsonText(await file.text())
}
</script>

<style>
.ps-col { display: flex; flex-direction: column; gap: var(--space-3); }
.ps-g2 { gap: var(--space-2); }
.ps-g0 { gap: 0; }
.ps-row, .ps-between { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); }
.ps-between { justify-content: space-between; }
.ps-scroll { flex-wrap: nowrap; overflow-x: auto; padding-bottom: 2px; max-width: 100%; }
.ps-card, .builder-shell { background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-surface); padding: var(--space-4); }
.builder-shell { padding: 0; box-shadow: none; overflow: hidden; }
.builder-shell__top { padding: var(--space-4) var(--space-4) var(--space-2); }
.ps-box { background: var(--bg-alt); border: 1px solid var(--line); border-radius: var(--radius-control); padding: var(--space-3); }
.ps-top { border-top: 1px solid var(--line); padding-top: var(--space-3); }
.ps-list { list-style: none; margin: 0; padding: 0; }
.ps-w100, .schematic-svg { width: 100%; }
.ps-rel { position: relative; }
.ps-serif { margin: 0; font-family: var(--font-editorial); }
.ps-serif a { display: inline-flex; align-items: center; min-height: 44px; }
@media (pointer: coarse) {
  .ps-serif a { display: inline-flex; align-items: center; min-height: 44px; }
}
.ps-ell { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ps-muted { font-size: var(--text-xs); color: var(--muted); margin: 0; }
.ps-cap { font-size: var(--text-2xs); font-weight: var(--weight-bold); text-transform: uppercase; letter-spacing: var(--tracking-caps); color: var(--muted); }
.ps-mt { margin-top: var(--space-4); }
.ps-danger { color: var(--error); }
.ps-warn { color: var(--color-warning); }
.ps-ok { color: var(--color-success); }
.ps-green { background: var(--color-success); fill: var(--color-success); }
.ps-ptr { cursor: pointer; }
.ps-ctl { flex: 0 0 auto; display: inline-flex; align-items: center; justify-content: center; gap: var(--space-1); min-width: 44px; min-height: 44px; padding: 4px var(--space-3); border-radius: var(--radius-control); border: 1px solid var(--color-border); background: var(--color-surface); color: inherit; font-size: var(--text-sm); white-space: nowrap; cursor: pointer; }
.ps-ctl.is-brand { border-color: var(--color-brand); color: var(--color-brand); }
.ps-ctl.active, .ps-dur-pill.active { background: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); }
.ps-ctl:disabled, .ps-stop.is-skipped { opacity: 0.45; }
.ps-pill { border-radius: var(--radius-pill, 999px); }
.ps-row--center { justify-content: center; }
.ps-chip { display: inline-flex; align-items: center; gap: 4px; font-size: var(--text-2xs); font-variant-numeric: tabular-nums; padding: 3px var(--space-2); border-radius: var(--radius-pill, 999px); background: var(--bg-alt); border: 1px solid var(--line); color: var(--muted); }
.ps-chip.is-time { background: color-mix(in srgb, var(--color-action) 12%, transparent); color: var(--color-action); font-weight: var(--weight-bold); border: 0; }
.ps-chip.is-dur { cursor: pointer; min-height: var(--touch-min, 44px); padding: var(--space-1) var(--space-3); color: inherit; border-color: var(--color-border); }
.ps-chip.is-pin { background: color-mix(in srgb, var(--color-brand) 14%, transparent); color: var(--color-brand); border: 0; }
.ps-chip.is-late { background: color-mix(in srgb, var(--color-warning) 16%, transparent); color: var(--color-warning); border: 0; }
.ps-score { display: inline-flex; align-items: center; gap: 4px; min-height: var(--touch-min, 44px); padding: 4px var(--space-3); border: 1px solid color-mix(in srgb, var(--color-success) 35%, var(--color-border)); background: color-mix(in srgb, var(--color-success) 10%, transparent); color: var(--color-success); font-weight: var(--weight-bold); font-size: var(--text-xs); font-variant-numeric: tabular-nums; cursor: pointer; }
.ps-menu { position: absolute; right: 0; top: calc(100% + 6px); z-index: var(--z-dropdown); min-width: 245px; padding: var(--space-2); box-shadow: var(--shadow-lg); display: flex; flex-direction: column; }
.ps-menu.is-up { top: auto; bottom: calc(100% + 6px); min-width: 170px; padding: var(--space-1); }
.ps-menu button, .ps-menu a { display: flex; align-items: center; gap: var(--space-2); min-height: 44px; padding: 6px var(--space-3); border: 0; background: transparent; color: inherit; text-align: left; text-decoration: none; border-radius: var(--radius-control); font-size: var(--text-sm); cursor: pointer; }
.ps-menu button:hover, .ps-menu a:hover { background: var(--bg-alt); }
.ps-modal { position: fixed; inset: 0; z-index: var(--z-modal); background: rgba(var(--black-rgb), 0.55); display: grid; place-items: center; padding: var(--space-4); }
.studio-bar { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)) auto; gap: var(--space-3); align-items: end; padding: var(--space-2) var(--space-4) var(--space-4); }
.adv-bar-wrap { border-top: 1px solid var(--line); background: color-mix(in srgb, var(--bg-alt) 55%, var(--color-surface)); }
.adv-footer-btn, .ps-chk-btn { min-height: 44px; padding: var(--space-2) var(--space-4); border: 0; background: transparent; color: inherit; cursor: pointer; }
.ps-chk-btn { padding: 0; }
.adv-badge, .day-badge { padding: 2px 8px; background: var(--color-brand); color: var(--color-on-action); font-size: var(--text-2xs); font-weight: var(--weight-bold); }
.day-badge { border-radius: var(--radius-control); background: var(--ink); color: var(--color-canvas); letter-spacing: var(--tracking-caps); }
.adv-panel { border-top: 1px solid var(--line); padding: var(--space-3) var(--space-4) var(--space-4); }
.adv-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: var(--space-3); }
.ps-checks label, .ps-checks .packing-item { display: inline-flex; align-items: center; gap: 8px; min-height: 44px; cursor: pointer; }
.studio-banner { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: var(--space-3); padding: var(--space-3) var(--space-4); border-radius: var(--radius-control); border: 1px solid var(--color-brand); background: color-mix(in srgb, var(--color-brand) 9%, var(--color-surface)); font-size: var(--text-sm); }
.studio-columns { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); gap: var(--space-5); align-items: start; }
.studio-aside { position: sticky; top: 84px; }
.studio-empty { padding: var(--space-6); border: 1px dashed var(--color-border); border-radius: var(--radius-surface); text-align: center; color: var(--muted); }
.ps-output-head { gap: var(--space-2); }
.ps-title-group { width: 100%; min-width: 0; }
.ps-title-in { flex: 1 1 360px; width: 100%; min-width: min(100%, 260px); font-size: var(--text-lg); }
.ps-output-actions { width: 100%; }
.ps-grow { flex: 1 1 200px; display: block; text-align: left; }
.ps-day-hd { margin: var(--space-4) 0 var(--space-2); }
.ps-day-hd:first-child { margin-top: 0; }
.ps-swap { display: block; max-width: 210px; padding: var(--space-2) var(--space-3); text-align: left; min-width: 0; }
.ps-qr { width: min(360px, 100%); text-align: center; }
.ps-qr img { margin: var(--space-3) auto; border-radius: var(--radius-control); border: 1px solid var(--color-border); }
.ps-picker { width: min(640px, 100%); max-height: 85vh; max-height: 85dvh; }
.ps-picker-res { overflow-y: auto; overscroll-behavior: contain; }
.ps-picker-row { display: flex; justify-content: space-between; align-items: center; }
.transit-pill { display: inline-flex; align-items: center; gap: 6px; padding: var(--space-1) var(--space-3); margin: var(--space-2) 0 var(--space-2) var(--space-4); border-left: 2px solid var(--line); }
.ps-stop.is-pinned, .ps-stop.is-highlighted { border-color: var(--color-brand); box-shadow: 0 0 0 2px color-mix(in srgb, var(--color-brand) 18%, transparent); }
.ps-stop.is-checked { border-color: var(--color-success); }
.ps-stop-head { display: grid; grid-template-columns: auto 56px minmax(0, 1fr); gap: var(--space-3); align-items: start; }
.ps-ord { width: 28px; height: 28px; border-radius: var(--radius-control); background: var(--color-brand); color: var(--color-on-action); display: grid; place-items: center; font-size: var(--text-xs); font-weight: var(--weight-bold); }
.ps-thumb { width: 56px; height: 56px; border-radius: var(--radius-control); object-fit: cover; }
.ps-dur-pill { min-height: var(--touch-min, 44px); padding: 2px var(--space-3); border-radius: var(--radius-control); border: 1px solid var(--color-border); background: var(--color-canvas); font-variant-numeric: tabular-nums; cursor: pointer; }
.ps-num-in { width: 120px; }
.drag-grip-btn { cursor: grab; font-weight: var(--weight-bold); }
.schematic-svg { height: auto; display: block; border-radius: var(--radius-control); background: var(--color-canvas); border: 1px solid var(--line); }
.river-lbl { font-size: 8px; fill: var(--muted); }
.route-seg { stroke: var(--color-action); stroke-width: 2; stroke-opacity: 0.75; }
.route-seg.is-ferry { stroke: var(--color-material-river); stroke-dasharray: 5 4; }
.node-ring { fill: none; stroke: var(--color-brand); stroke-width: 2; }
.node-visit { fill: var(--color-brand); background: var(--color-brand); }
.node-num { fill: var(--color-on-action); font-size: 10px; font-weight: 700; pointer-events: none; }
.lg-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.lg-dash { width: 12px; border-top: 2px dashed var(--color-material-river); display: inline-block; }
.ps-stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-2); margin: var(--space-3) 0; padding: var(--space-3) 0; border-block: 1px solid var(--line); }
.ps-stats dd { margin: 2px 0 0; font-weight: var(--weight-bold); }
.ps-tag { color: var(--color-brand); font-size: var(--text-xs); font-weight: var(--weight-bold); }
.ps-bar { display: flex; height: 8px; overflow: hidden; gap: 2px; margin: var(--space-2) 0; }
.ps-grid2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--space-2); font-size: var(--text-xs); }
.ps-live { background: color-mix(in srgb, var(--color-success) 8%, var(--color-surface)); border-color: color-mix(in srgb, var(--color-success) 32%, var(--color-border)); }
.ps-badge { padding: 4px var(--space-3); color: var(--color-on-action); font-size: var(--text-xs); font-weight: var(--weight-bold); }
.ps-track { height: 6px; background: var(--bg-alt); overflow: hidden; }
.ps-track > div { height: 100%; }
@media (max-width: 960px) { .studio-bar, .studio-columns { grid-template-columns: 1fr; } .studio-aside { position: static; } .adv-hint { display: none; } }
@media (max-width: 640px) { .ps-stop-head { grid-template-columns: auto 48px minmax(0, 1fr); } .drag-grip-btn { display: none; } }
</style>
