<template>
  <section class="page" data-color-system="tri-region-v1" data-page-recipe="planner">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Lịch trình', to: '/lich-trinh' }, { label: 'Tạo lịch trình' }]" :json-ld="true" />

    <header class="planner-head">
      <h1>Tạo lịch trình</h1>
      <p>Tự chọn điểm dừng và sắp xếp lộ trình theo ý muốn.</p>
      <p class="smart-upgrade-callout" role="region" aria-label="Trình lập lịch trình tự động">
        <span>Muốn gợi ý nhanh lịch trình theo chi phí và thời gian?</span>
        <NuxtLink to="/lich-trinh?tab=builder" class="smart-upgrade-link">Mở trình lập tự động</NuxtLink>
      </p>
    </header>

    <PlannerSteps :stop-count="stops.length" :active-step="activeStep" @select-step="step => activeStep = step" />

    <div class="planner-layout" :data-active-step="activeStep">
      <!-- Left: Entity picker -->
      <div class="planner-picker">
        <div class="picker-toolbar">
          <div class="picker-source-tabs" role="group" aria-label="Nguồn">
            <button type="button" :class="['picker-tab', { active: sourceTab === 'all' }]" :aria-pressed="sourceTab === 'all'" @click="sourceTab = 'all'">Tất cả</button>
            <button type="button" :class="['picker-tab', { active: sourceTab === 'saved' }]" :aria-pressed="sourceTab === 'saved'" @click="sourceTab = 'saved'">Đã lưu ({{ favCount }})</button>
          </div>
          <select v-if="sourceTab === 'all'" id="planner-type-filter" v-model="typeFilter" name="type" class="picker-type-select" aria-label="Lọc theo loại">
            <option value="all">Tất cả loại hình</option>
            <option v-for="t in typeChips" :key="t.value" :value="t.value">{{ t.label }}</option>
          </select>
        </div>
        <div class="search-row search-row-spaced">
          <input id="planner-search-q" v-model="searchQ" name="q" type="search" enterkeyhint="search" aria-label="Tìm điểm đến" placeholder="Tìm điểm đến, đặc sản…" />
        </div>
        <div class="picker-list">
          <button
            v-for="e in pickerResults"
            :key="e.id"
            type="button"
            :class="['picker-item', { adding: addingId === e.id }]"
            @click="addStop(e)"
          >
            <img :src="plannerItemThumb(e)" alt="" class="picker-thumb" loading="lazy" decoding="async" width="44" height="44" />
            <div class="picker-info">
              <strong :title="e.name">{{ e.name }}</strong>
              <small :title="`${e.place_name || ''}${e.place_name ? ' · ' : ''}${getTypeMeta(e.type).label}`">{{ e.place_name ? `${e.place_name} · ` : '' }}{{ getTypeMeta(e.type).label }}</small>
            </div>
            <span class="btn btn-sm btn-ghost" aria-hidden="true"><IconLine name="plus" /></span>
          </button>
          <p v-if="(status === 'pending' || pickerInitialLoading) && !pickerResults.length" class="empty picker-empty" data-picker-state="loading" role="status">Đang tải danh sách điểm đến…</p>
          <p v-else-if="fetchError" class="empty picker-empty"><IconLine name="alert-triangle" aria-hidden="true" /> Không thể tải danh sách. <button type="button" class="btn btn-outline btn-sm" @click="refreshPicker()">Thử lại</button></p>
          <div v-else-if="sourceTab === 'saved' && !favCount" class="premium-empty-state">
            <EmptyState icon-name="heart" title="Chưa có điểm đã lưu" message="Nhấn hình trái tim ở các điểm đến để lưu lại, rồi quay lại đây thêm vào lịch trình." />
          </div>
          <div v-else-if="!pickerResults.length" class="premium-empty-state">
            <EmptyState icon-name="search" title="Không tìm thấy" message="Thử từ khóa khác hoặc bỏ bộ lọc loại.">
              <template #actions>
                <button type="button" class="btn btn-outline btn-sm" @click="resetPickerFilters">Xóa bộ lọc</button>
              </template>
            </EmptyState>
          </div>
        </div>
        <div class="planner-wizard-step-action">
          <button type="button" class="btn btn-primary btn-wizard-next" :disabled="!stops.length" @click="activeStep = 2">
            Tiếp tục sang bước 2 ({{ stops.length }} điểm) <IconLine name="arrow-right" aria-hidden="true" />
          </button>
        </div>
      </div>

      <!-- Right: Itinerary builder -->
      <div class="planner-builder">
        <div class="planner-timeline-column">
        <div class="builder-header">
          <div class="builder-title-wrap">
            <input id="planner-plan-title" v-model="planTitle" name="title" class="input builder-title" placeholder="Đặt tên lịch trình…" aria-label="Tên lịch trình" maxlength="100" />
            <span v-if="planTitle.length > 80" class="title-counter" :class="{ warn: planTitle.length >= 95 }">{{ planTitle.length }}/100</span>
          </div>
        </div>

        <!-- Transport mode selector -->
        <div v-if="stops.length >= 2" class="transport-mode">
          <span class="tm-label">Phương tiện:</span>
          <button type="button" v-for="m in transportModes" :key="m.value" :class="['chip', { active: transportMode === m.value }]" :aria-pressed="transportMode === m.value" :disabled="optimizing" @click="transportMode = m.value">
            <IconLine :name="m.icon" aria-hidden="true" /> {{ m.label }}
          </button>
          <button
            v-if="stops.length >= 3 && optimizerEnabled"
            type="button"
            class="btn btn-sm btn-outline optimize-route-btn"
            :disabled="!canOptimizeRoute || optimizing"
            :title="optimizeRouteTitle"
            @click="optimizePlanRoute"
          >
            {{ optimizing ? 'Đang tối ưu…' : 'Tối ưu tuyến' }}
          </button>
          <div v-if="routeResult" class="route-total">
            {{ formatDistance(routeResult.totalDistance) }} · {{ formatDuration(routeResult.totalDuration) }}
          </div>
          <div v-if="routeLoading" class="route-total route-loading">Đang tính…</div>
          <div v-else-if="routeError" class="route-total" role="status"><IconLine name="alert-triangle" aria-hidden="true" /> Chưa tính được lộ trình (thử lại sau)</div>
        </div>
        <p
          v-if="optimizationMessage || (stops.length >= 3 && !canOptimizeRoute)"
          class="optimization-status"
          role="status"
        >
          {{ optimizationMessage || optimizeRouteTitle }}
        </p>

        <div v-if="stops.length >= 2" class="planner-budget" data-planner-budget>
          <label for="planner-time-budget">Giới hạn thời gian di chuyển</label>
          <div class="planner-budget__control">
            <input
              id="planner-time-budget"
              v-model.number="travelBudgetMinutes"
              name="travel_budget"
              class="input"
              type="number"
              min="1"
              step="5"
              placeholder="Không đặt giới hạn"
              @input="invalidatePlannerSchedule"
            />
            <span>phút</span>
          </div>
        </div>

        <section v-if="plannerFrictionNotices.length" class="planner-frictions" data-planner-frictions aria-label="Lưu ý lịch trình">
          <PlannerFrictionNotice
            v-for="notice in plannerFrictionNotices"
            :key="`${notice.code}-${notice.stopId || 'plan'}`"
            :code="notice.code"
            :severity="notice.severity"
            :reason="notice.reason"
            :recovery="notice.recovery"
            @recover="handleFrictionRecovery(notice)"
          />
        </section>

        <PlannerConflictDiff
          v-if="plannerRevisionConflict"
          ref="plannerConflictEl"
          :conflict="plannerRevisionConflict"
          :plan-title="planTitle"
          :differences="plannerConflictDifferences"
          :saving="saving"
          @choose="choosePlannerConflict"
        />

        <PlannerOptimizationPreview
          v-if="optimizationPreview"
          :before="optimizationPreview.before"
          :after="optimizationPreview.after"
          :changes="optimizationPreview.changes"
          :tradeoffs="optimizationPreview.tradeoffs"
          @confirm="confirmOptimizationPreview"
          @cancel="cancelOptimizationPreview"
        />

        <p v-if="stops.length >= 20" class="max-stops-warn" role="status">Đã đạt tối đa 20 điểm mỗi lịch trình.</p>
        <span class="sr-only" aria-live="polite" aria-atomic="true">{{ stopAnnounce }}</span>
        <div v-if="!stops.length" class="builder-empty">
          <EmptyState
            icon-name="compass"
            title="Chưa có điểm dừng nào"
            message="Chọn điểm đến từ danh sách bên trái hoặc tìm kiếm để bắt đầu lập lịch trình."
          />
        </div>

        <div v-else class="stop-list">
          <PlannerRiverTransitWarning :stops="stops" />
          <template v-for="(stop, idx) in stops" :key="stop.id + '-' + idx">
            <div
              class="stop-item"
              :class="{
                'is-dragging': draggedStopIndex === idx,
                'drag-over': dragOverStopIndex === idx && draggedStopIndex !== idx
              }"
              :style="{ animationDelay: `${idx * 50}ms` }"
              draggable="true"
              :data-stop-index="idx"
              @dragstart="beginStopDrag(idx, $event)"
              @dragover="handleStopDragOver(idx, $event)"
              @dragleave="handleStopDragLeave(idx)"
              @drop="dropStop(idx)"
              @dragend="endStopDrag"
            >
              <div class="stop-num">{{ idx + 1 }}</div>
              <div class="stop-connector" v-if="idx < stops.length - 1"></div>
              <div
                class="stop-card"
                tabindex="0"
                role="group"
                :aria-label="`Điểm dừng ${idx + 1}: ${stop.name}. Nhấn Alt+Lên hoặc Alt+Xuống để đổi vị trí.`"
                @keydown.alt.up.prevent="moveStop(idx, -1)"
                @keydown.alt.down.prevent="moveStop(idx, 1)"
              >
                <div class="stop-card-head">
                  <img :src="plannerItemThumb(stop)" alt="" class="stop-thumb" loading="lazy" decoding="async" width="44" height="44" />
                  <div class="stop-card-info">
                    <strong>{{ stop.name }}</strong>
                    <small>{{ stop.place_name || '' }} · {{ getTypeMeta(stop.type).label }}</small>
                    <span
                      v-if="stopAccessFact(stop)"
                      :class="['stop-access-fact', { 'is-restricted': isVehicleAccessRestricted(stop) }]"
                      :title="stopAccessFact(stop)!"
                    >
                      <IconLine :name="isVehicleAccessRestricted(stop) ? 'alert-triangle' : 'car'" aria-hidden="true" />
                      {{ stopAccessFact(stop) }}
                    </span>
                  </div>
                  <div class="stop-card-actions">
                    <button type="button" v-if="idx > 0" class="btn-icon-sm move" title="Lên (Alt+↑)" aria-label="Di chuyển lên" @click="moveStop(idx, -1)"><IconLine name="arrow-up" aria-hidden="true" /></button>
                    <button type="button" v-if="idx < stops.length - 1" class="btn-icon-sm move" title="Xuống (Alt+↓)" aria-label="Di chuyển xuống" @click="moveStop(idx, 1)"><IconLine name="arrow-down" aria-hidden="true" /></button>
                    <button type="button" class="btn-icon-sm danger" title="Xóa" aria-label="Xóa điểm dừng" @click="removeStop(idx)"><IconLine name="trash" aria-hidden="true" /></button>
                  </div>
                </div>
                <div class="stop-card-fields">
                  <input
                    :id="`planner-stop-time-${idx}`"
                    v-model="stop.time"
                    :name="`stop_time_${idx}`"
                    class="input stop-time-input"
                    type="text"
                    aria-label="Thời gian dừng"
                    placeholder="VD: 8:00–10:00"
                    @input="invalidatePlannerSchedule"
                  />
                  <input
                    :id="`planner-stop-notes-${idx}`"
                    v-model="stop.notes"
                    :name="`stop_notes_${idx}`"
                    class="input stop-note-input"
                    type="text"
                    aria-label="Ghi chú điểm dừng"
                    placeholder="Ghi chú (tùy chọn)"
                  />
                </div>
                <small v-if="scheduledIntervalForStop(stop)" class="scheduled-interval">
                  Lịch đề xuất: {{ scheduledIntervalForStop(stop) }}
                </small>
              </div>
            </div>
            <!-- Route leg info between stops -->
            <div v-if="idx < stops.length - 1 && plannerRouteLeg(idx)" class="route-leg">
              <div class="route-leg-line"></div>
              <div class="route-leg-info">
                <IconLine :name="transportMode === 'driving' ? 'car' : transportMode === 'cycling' ? 'bike' : 'foot'" aria-hidden="true" />
                <span>{{ formatDistance(plannerRouteLeg(idx)?.distance || 0) }} · {{ formatDuration(plannerRouteLeg(idx)?.duration || 0) }}</span>
              </div>
            </div>
          </template>
        </div>
        </div>

        <!-- Route map -->
        <PlannerRouteMap
          v-if="stops.length > 0"
          ref="plannerRouteMapRef"
          :stops="stops"
          :route-result="routeResult"
          :is-active="isPlannerLifecycleActive"
        />

        <button
          type="button"
          class="btn btn-outline planner-summary-toggle"
          :aria-expanded="summaryDrawerOpen"
          aria-controls="planner-summary-drawer"
          @click="summaryDrawerOpen = !summaryDrawerOpen"
        >
          Tóm tắt lịch trình
        </button>
        <div id="planner-summary-drawer" class="planner-summary-shell" :class="{ 'is-open': summaryDrawerOpen }">
          <PlannerSummary
            :stop-count="stops.length"
            :total-duration="plannerTotalDuration"
            :total-duration-partial="plannerTotalDurationPartial"
            :travel-duration="plannerTravelDuration"
            :warnings="plannerSummaryWarnings"
          />
        </div>

        <ActionDock class="planner-action-dock" data-planner-action-safe-area>
          <template #primary>
            <button type="button" :class="['btn', optimizationPreview ? 'btn-outline' : 'btn-primary', { 'save-pulse': savePulse }]" @click="savePlan" :disabled="!stops.length || saving">
              {{ saving ? 'Đang lưu…' : 'Lưu lịch trình' }}
            </button>
          </template>
          <button
            v-if="stops.length"
            type="button"
            class="btn btn-outline"
            @click="openPassModal"
          >
            <IconLine name="ticket" aria-hidden="true" /> Thẻ lịch trình
          </button>
          <button v-if="stops.length" type="button" class="btn btn-outline" aria-label="Tải lịch trình định dạng lịch (.ics)" @click="exportPlanIcs">
            <IconLine name="calendar" aria-hidden="true" /> Tải lịch (.ics)
          </button>
          <button type="button" class="btn btn-ghost" @click="clearPlan" :disabled="!stops.length || saving">Xóa tất cả</button>
        </ActionDock>

        <!-- Saved itineraries -->
        <PlannerSavedPlans
          :saved-plans="savedPlans"
          :saving="saving"
          :plan-busy="planBusy"
          :publish-blocked-by-conflict="publishBlockedByConflict"
          @load="loadPlan"
          @publish="publishPlan"
          @share="sharePlan"
          @delete="deletePlan"
        />

        <PocketPassModal
          v-if="passModalRequested"
          v-model:open="showPassModal"
          :title="planTitle"
          :stops="stops"
        />
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import type { EntityListResponse } from '~/types/api'
import { usePublicApi } from '~/composables/usePublicApi'
import { TYPE_META, CARD_TYPES, getTypeMeta } from '~/composables/useConstants'
import { formatDistance, formatDuration, type TransportMode, type RouteResult } from '~/composables/useRouting'
import { enrichPlannerStopFromDetail, plannerMetadataForEntity, plannerMetadataForLoadedStop, plannerFreshnessEvidenceForEntity, type PlannerInputState, type PlannerScheduleMetadata } from '~/composables/useItineraryOptimization'
import PlannerFrictionNotice from '~/components/planner/PlannerFrictionNotice.vue'
import PlannerOptimizationPreview from '~/components/planner/PlannerOptimizationPreview.vue'
import PlannerSummary from '~/components/planner/PlannerSummary.vue'
import ActionDock from '~/components/public/ActionDock.vue'
import type { PlanStop, SavedPlan } from '~/utils/plannerSnapshots'
import { usePlannerStopOperations } from '~/composables/usePlannerStopOperations'
import { usePlannerServerPlans, LS_PLANS } from '~/composables/usePlannerServerPlans'
import { usePlannerRouteOptimization } from '~/composables/usePlannerRouteOptimization'
import { usePlannerDraftState } from '~/composables/usePlannerDraftState'
import { usePlannerFrictions } from '~/composables/usePlannerFrictions'
import { trimPlannerEntity } from '~/utils/ssrPayloadTrim'

const PlannerRiverTransitWarning = defineAsyncComponent(() => import('~/components/planner/PlannerRiverTransitWarning.vue'))
const PocketPassModal = defineAsyncComponent(() => import('~/components/PocketPassModal.vue'))

const route = useRoute()
const router = useRouter()
definePageMeta({ chatFab: 'hidden' })
const passModalRequested = ref(false)
const showPassModal = ref(false)
const activeStep = ref(1)
const openPassModal = () => { passModalRequested.value = true; showPassModal.value = true }
async function exportPlanIcs() {
  const { downloadItineraryIcs } = await import('~/utils/itineraryIcal')
  return downloadItineraryIcs({ title: planTitle.value.trim() || 'Lịch trình tự tạo', stops: stops.value })
}
const runtimeConfig = useRuntimeConfig()
const itineraryScheduleV2 = runtimeConfig.public.itineraryScheduleV2 === true

const plannerSchema = computed(() => buildUnifiedSchemaGraph([buildWebSiteSchema(), buildOrganizationSchema(), {
  '@type': 'WebApplication',
  '@id': canonicalUrl('/tao-lich-trinh') + '#webapp',
  url: canonicalUrl('/tao-lich-trinh'),
  name: 'Tạo lịch trình | Vĩnh Long 360',
  applicationCategory: 'TravelApplication',
  operatingSystem: 'All',
  description: 'Công cụ lập kế hoạch và tối ưu lộ trình du lịch tự túc tại 124 xã, phường tỉnh Vĩnh Long.',
  publisher: { '@type': 'Organization', name: 'Vĩnh Long 360', url: SITE_URL },
}]))

useSeoMeta({
  title: 'Tạo lịch trình | Vĩnh Long 360',
  description: 'Công cụ lập kế hoạch chuyến đi tự túc tại 124 xã, phường tỉnh Vĩnh Long.',
  robots: 'noindex, nofollow',
  ogTitle: 'Tạo lịch trình | Vĩnh Long 360',
  ogDescription: 'Lập kế hoạch chuyến đi của bạn: chọn điểm đến, sắp xếp thứ tự và lưu lại.',
  ogUrl: () => canonicalUrl('/tao-lich-trinh'),
  twitterCard: 'summary_large_image',
})

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/tao-lich-trinh') }],
  script: [{ key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(plannerSchema.value) }],
}))

const { favorites: favList, count: favCount } = useFavorites()
const { confirmDialog } = useConfirm()
const { show: showToast } = useToast()
const { user, isLoggedIn, authHeaders } = useAuth()
const { capabilityMode } = useFeature()
const optimizerEnabled = computed(() => capabilityMode('optimizer') === 'enhanced')
const revisionSafeSaveEnabled = optimizerEnabled
const journeyThread = useJourneyThread({
  ownerScope: () => isLoggedIn.value ? String(user.value?.id || 'authenticated') : 'guest',
})
const journeyOwner = computed(() => isLoggedIn.value ? String(user.value?.id || 'authenticated') : 'guest')

const planBusy = ref(-1)
const saving = ref(false)
const savePulse = ref(false)
const stopAnnounce = ref('')
let plannerLifecycleActive = true

function isPlannerLifecycleActive() {
  return plannerLifecycleActive
}

type PlannerType = (typeof CARD_TYPES)[number]
const TYPES = CARD_TYPES as readonly PlannerType[]
const typeChips = TYPES.map(t => ({ value: t, label: (TYPE_META[t] ?? getTypeMeta(t)).label }))

function isPlannerType(type: string): type is PlannerType {
  return (TYPES as readonly string[]).includes(type)
}

const transportModes = [
  { value: 'driving' as TransportMode, icon: 'car', label: 'Ô tô' },
  { value: 'cycling' as TransportMode, icon: 'bike', label: 'Xe đạp' },
  { value: 'foot' as TransportMode, icon: 'foot', label: 'Đi bộ' },
]

const sourceTab = ref(normalizeRouteParam(route.query.source as any) === 'saved' ? 'saved' : 'all')
const searchQ = ref('')
const typeFilter = ref('all')
const publicApi = usePublicApi()

function resetPickerFilters() {
  searchQ.value = ''
  typeFilter.value = 'all'
}

const planTitle = ref(normalizeRouteParam(route.query.title as any) || '')
const stops = ref<PlanStop[]>([])
const savedPlans = ref<SavedPlan[]>([])
const transportMode = ref<TransportMode>('driving')
const travelBudgetMinutes = ref<number | null>(null)
const summaryDrawerOpen = ref(false)
const MAX_STOPS = 20
let addingTimer: ReturnType<typeof setTimeout> | null = null
const addingId = ref<string | null>(null)

const plannerInputState = reactive<PlannerInputState>({ version: 0 })
const plannerScheduleMetadata = new WeakMap<object, PlannerScheduleMetadata>()
const plannerRouteMapRef = ref<{ updateMap: (route: RouteResult | null) => Promise<void>; retryMap: () => Promise<void> } | null>(null)

async function updateMap(result: RouteResult | null = routeResult.value) {
  await plannerRouteMapRef.value?.updateMap(result)
}

// ── Domain 1: Route Optimization Composable ───────────────────
const {
  routeResult, routeLoading, routeError, optimizing, optimizationMessage, optimizationPreview,
  suspendAutoRoute, currentRoutableStops, canOptimizeRoute, optimizeRouteTitle,
  visibleOpeningHourConflicts, invalidatePlannerSchedule, announceOptimization,
  optimizePlanRoute, confirmOptimizationPreview, cancelOptimizationPreview,
  computeRoute, autoRouteScheduler, scheduleRouteCalc,
} = usePlannerRouteOptimization({
  stops, transportMode, plannerScheduleMetadata, plannerInputState,
  itineraryScheduleV2, optimizerEnabled, isPlannerLifecycleActive, updateMap, showToast, stopAnnounce,
})

// ── Domain 2: Draft State & Offline Persistence Composable ────
const {
  plannerOnline, draftSavedAt, draftSource, localDraftRevision, localDirty,
  activeServerPlanId, baseServerRevision, plannerRevisionConflict, plannerDraftGeneration,
  plannerConflictEl, draftPersistenceReady, isDraftPersistenceReady, setDraftPersistenceReady,
  advancePlannerDraftGeneration, clearActiveServerPlan, persistPlannerDraft,
  restorePlannerDraft, updatePlannerConnectivity, choosePlannerConflict,
} = usePlannerDraftState({
  planTitle, stops, travelBudgetMinutes, plannerScheduleMetadata, plannerInputState,
  plannerMetadataForLoadedStop, invalidatePlannerSchedule, saving,
  acceptServerComparisonBase: (snapshot) => acceptServerComparisonBase(snapshot),
})

// ── Domain 3: Frictions & Recovery Composable ──────────────────
const {
  stalePlannerStops, plannerFrictionNotices, plannerSummaryWarnings,
  plannerConflictDifferences, handleFrictionRecovery,
} = usePlannerFrictions({
  stops, visibleOpeningHourConflicts, routeResult, travelBudgetMinutes, plannerOnline,
  localDraftRevision, draftSavedAt, draftSource, routeError, plannerRevisionConflict,
  refreshPlannerStopEvidence,
})

// ── Server Plans Composable ───────────────────────────────────
const {
  savePlan, loadPlan, deletePlan, publishPlan, sharePlan,
  publishBlockedByConflict, replaceSavedServerPlan, acceptServerComparisonBase, persistLocal,
} = usePlannerServerPlans({
  planTitle, stops, savedPlans, saving, planBusy, savePulse,
  activeServerPlanId, baseServerRevision, localDraftRevision, draftSource, localDirty,
  plannerRevisionConflict, plannerDraftGeneration, revisionSafeSaveEnabled, plannerConflictEl,
  plannerScheduleMetadata, routeResult, optimizationMessage, isDraftPersistenceReady,
  setDraftPersistenceReady, persistPlannerDraft, invalidatePlannerSchedule,
  refreshPlannerStopEvidence, plannerMetadataForLoadedStop, clearActiveServerPlan,
  advancePlannerDraftGeneration, showToast, confirmDialog, isLoggedIn, authHeaders,
})

// ── Entity Picker Data Fetching ───────────────────────────────
const plannerQueryKey = computed(() => [
  sourceTab.value,
  searchQ.value.trim(),
  typeFilter.value,
].join('|'))

const emptyEntityList = (): EntityListResponse => ({ total: 0, entities: [] })
type PickerDataCarrier = { readonly key: string; readonly data: EntityListResponse; readonly resolved: boolean }

const plannerAsyncData = useAsyncData<PickerDataCarrier>('planner-entities', async () => {
  const key = plannerQueryKey.value
  const value = sourceTab.value !== 'all'
    ? emptyEntityList()
    : await publicApi.listEntities({
        q: searchQ.value.trim() || undefined,
        type: typeFilter.value !== 'all' ? typeFilter.value : undefined,
        fields: 'minimal',
        limit: 50,
        offset: 0,
      })
  return {
    key,
    data: {
      total: Number(value?.total || 0),
      entities: Array.isArray(value?.entities) ? value.entities.map(trimPlannerEntity) : [],
    },
    resolved: true,
  }
}, {
  server: false,
  watch: [plannerQueryKey],
  default: () => ({ key: plannerQueryKey.value, data: emptyEntityList(), resolved: false }),
})
const { data, error: fetchError, status, refresh: refreshPicker } = plannerAsyncData

const pickerInitialLoading = computed(() =>
  sourceTab.value === 'all' && !data.value?.resolved && !fetchError.value,
)

const lastSuccessfulPickerData = ref<PickerDataCarrier | null>(null)
watch(data, (value) => {
  if (value?.resolved && value.data.entities?.length) lastSuccessfulPickerData.value = value
}, { immediate: true })
const currentPickerData = computed(() => data.value?.resolved && data.value.key === plannerQueryKey.value ? data.value.data : null)
const retainedPickerData = computed(() => lastSuccessfulPickerData.value?.key === plannerQueryKey.value
  ? lastSuccessfulPickerData.value.data
  : null)
const effectivePickerData = computed(() => currentPickerData.value || (fetchError.value ? retainedPickerData.value : null))

const allEntities = computed(() => {
  const raw = effectivePickerData.value
  if (!raw) return []
  return (raw.entities || []).filter((e: Entity) => isPlannerType(e.type))
})

const pickerResults = computed(() => {
  let list: Entity[]

  if (sourceTab.value === 'saved') {
    list = favList.value.map(f => {
      const fav = f as any
      return {
        id: fav.id,
        name: fav.name,
        type: fav.type,
        place_name: fav.place_name,
        summary: fav.summary,
        coordinates: fav.coordinates,
        attributes: fav.attributes,
        source_freshness: fav.source_freshness,
        quality: fav.quality,
      }
    })
  } else {
    list = allEntities.value
  }

  if (sourceTab.value === 'saved' && searchQ.value.trim()) {
    const query = searchQ.value.toLowerCase()
    list = list.filter((e: Entity) =>
      (e.name || '').toLowerCase().includes(query) ||
      (e.summary || '').toLowerCase().includes(query) ||
      (e.place_name || '').toLowerCase().includes(query)
    )
  }

  return list.slice(0, 50)
})

// ── Stop Operations (Drag, Drop, Reorder, Durations) ──────────
const {
  draggedStopIndex, dragOverStopIndex, stopAccessFactsMap,
  beginStopDrag, handleStopDragOver, handleStopDragLeave, dropStop, endStopDrag,
  moveStop, removeStop, plannerRouteLeg, scheduledIntervalForStop,
  stopAccessFact, isVehicleAccessRestricted, plannerVisitDuration,
  plannerTravelDuration, plannerTotalDurationPartial, plannerTotalDuration,
} = usePlannerStopOperations({
  stops, allEntities, favList, transportMode, routeResult, currentRoutableStops,
  plannerScheduleMetadata, plannerInputState, invalidatePlannerSchedule, optimizationMessage, stopAnnounce,
})

function extractCoords(entity: Entity): [number, number] | null {
  return normalizeCoords(entity.coordinates)
}

const PLANNER_TYPE_THUMBS: Record<string, string> = {
  attraction: '/img/cat-du-lich.webp',
  dish: '/img/cat-am-thuc.webp',
  accommodation: '/img/cat-luu-tru.webp',
  product: '/img/cat-ocop.webp',
  craft_village: '/img/entities/lo-gach-mang-thit.webp',
  event: '/img/cat-le-hoi.webp',
  history: '/img/entities/van-thanh-mieu.webp',
  nature: '/img/spread/song-nuoc-640.webp',
  experience: '/img/spread/cu-lao-an-binh-640.webp',
}
function plannerTypeThumb(type?: string): string {
  return (type && PLANNER_TYPE_THUMBS[type]) || '/img/cat-du-lich.webp'
}
function plannerItemThumb(item?: { id?: string; type?: string; primary_image?: string | null; image_descriptor?: { url?: string | null } | null; image_descriptors?: Array<{ url?: string | null }> | null } | null): string {
  const verifiedUrl = item?.image_descriptors?.[0]?.url
    || item?.image_descriptor?.url
    || item?.primary_image
    || ''
  if (verifiedUrl && (verifiedUrl.startsWith('/img/') || verifiedUrl.startsWith('https://'))) {
    return verifiedUrl
  }
  return plannerTypeThumb(item?.type)
}

async function refreshPlannerStopEvidence(stopId: string): Promise<boolean> {
  const stop = stops.value.find(candidate => candidate.id === stopId)
  if (!stop) return false
  try {
    const detail = await publicApi.getEntity(stopId)
    if (!stops.value.includes(stop)) return false
    const evidence = plannerFreshnessEvidenceForEntity(detail)
    if (!evidence || evidence.status === 'unknown') return false
    stop.sourceFreshness = evidence
    return true
  } catch {
    return false
  }
}

async function addStop(entity: Entity) {
  if (stops.value.length >= MAX_STOPS) {
    stopAnnounce.value = ''
    nextTick(() => { stopAnnounce.value = `Tối đa ${MAX_STOPS} điểm.` })
    return
  }
  invalidatePlannerSchedule()
  optimizationMessage.value = ''
  const sourceFreshness = plannerFreshnessEvidenceForEntity(entity)
  const stop = reactive<PlanStop>({
    id: entity.id,
    name: entity.name,
    type: entity.type,
    place_name: entity.place_name,
    coords: extractCoords(entity),
    time: '',
    notes: '',
    ...(sourceFreshness ? { sourceFreshness } : {}),
  })
  plannerScheduleMetadata.set(
    stop,
    plannerMetadataForEntity(entity.type, entity.attributes),
  )
  stops.value.push(stop)
  stopAnnounce.value = ''
  nextTick(() => { stopAnnounce.value = `Đã thêm ${entity.name}. ${stops.value.length} điểm.` })
  addingId.value = entity.id
  if (addingTimer) clearTimeout(addingTimer)
  addingTimer = setTimeout(() => { addingId.value = null }, 300)
  if (entity.attributes?.vehicle_access || entity.attributes?.road_access) {
    const access = String(entity.attributes.vehicle_access || entity.attributes?.road_access).trim()
    if (access) stopAccessFactsMap.set(entity.id, access)
  }
  if ((!stop.coords || !stop.sourceFreshness) && entity.id) {
    try {
      const detail = await publicApi.getEntity(entity.id)
      if (detail?.attributes?.vehicle_access || detail?.attributes?.road_access) {
        const access = String(detail.attributes.vehicle_access || detail.attributes?.road_access).trim()
        if (access) stopAccessFactsMap.set(stop.id, access)
      }
      await enrichPlannerStopFromDetail({
        stop,
        fetchDetail: () => Promise.resolve(detail),
        isCurrentStop: currentStop => stops.value.includes(currentStop),
        coordinatesFromDetail: detail => normalizeCoords(detail?.coordinates),
        metadataFromDetail: detail => plannerMetadataForEntity(
          detail?.type || stop.type,
          detail?.attributes,
        ),
        metadataByStop: plannerScheduleMetadata,
        invalidate: invalidatePlannerSchedule,
      })
      const evidence = plannerFreshnessEvidenceForEntity(detail)
      if (evidence) stop.sourceFreshness = evidence
    } catch { /* coords stay null */ }
  }
}

async function clearPlan() {
  if (saving.value) return
  if (stops.value.length && !await confirmDialog('Xóa toàn bộ điểm trong lịch trình đang tạo?', { danger: true, confirmText: 'Xóa' })) return
  if (saving.value) return
  invalidatePlannerSchedule()
  stops.value = []
  planTitle.value = ''
  routeResult.value = null
  optimizationMessage.value = ''
  draftSource.value = 'local'
  clearActiveServerPlan()
  journeyThread.clear()
}

// ── Query Parameter Auto-Add Handler ──────────────────────────
const pendingAddId = ref(normalizeRouteParam(route.query.add as any))
const autoAddedFromQuery = ref(false)

function clearPlannerAddQuery() {
  if (!route.query.add) return
  const query = { ...route.query }
  delete query.add
  router.replace({ query, hash: route.hash }).catch(() => {})
}

watch(() => route.query.add, (value) => {
  const next = normalizeRouteParam(value as any)
  if (next === pendingAddId.value) return
  pendingAddId.value = next
  autoAddedFromQuery.value = false
})

async function resolvePlannerEntity(id: string) {
  const cached = allEntities.value.find((e: Entity) => e.id === id)
  if (cached) return cached
  try {
    return await publicApi.getEntity(id)
  } catch {
    return null
  }
}

watch([allEntities, pendingAddId], async () => {
  if (autoAddedFromQuery.value || !pendingAddId.value) return
  const requestedId = pendingAddId.value
  autoAddedFromQuery.value = true
  const entity = await resolvePlannerEntity(requestedId)
  if (!entity) {
    showToast('Không tìm thấy điểm để thêm vào lịch trình', 'error')
    pendingAddId.value = ''
    clearPlannerAddQuery()
    return
  }
  if (stops.value.some(s => s.id === entity.id)) {
    showToast(`"${entity.name}" đã có trong lịch trình`, 'info')
    pendingAddId.value = ''
    clearPlannerAddQuery()
    return
  }
  await addStop(entity)
  pendingAddId.value = ''
  clearPlannerAddQuery()
  showToast(`Đã thêm "${entity.name}" vào lịch trình`, 'success')
}, { immediate: true })

const formatDate = formatDateVN

function advancePlannerJourney() {
  const restored = journeyThread.restore()
  journeyThread.pushIntent('plan', { currentPath: route.fullPath, returnPath: restored?.returnPath || '/du-lich' })
}

watch(journeyOwner, advancePlannerJourney)

onMounted(async () => {
  advancePlannerJourney()
  updatePlannerConnectivity()
  window.addEventListener('online', updatePlannerConnectivity)
  window.addEventListener('offline', updatePlannerConnectivity)
  restorePlannerDraft()
  await nextTick()
  setDraftPersistenceReady(true)
  let local: SavedPlan[] = []
  try {
    const raw = localStorage.getItem(LS_PLANS)
    if (raw) {
      const parsed = JSON.parse(raw)
      if (Array.isArray(parsed)) local = parsed
    }
  } catch { /* ignore */ }

  if (isLoggedIn.value) {
    try {
      if (local.length) {
        const merged = await $fetch<{ plans: SavedPlan[] }>('/api/my-plans/merge', {
          method: 'POST', headers: authHeaders(), body: { plans: local },
        })
        savedPlans.value = merged.plans || []
        localStorage.removeItem(LS_PLANS)
      } else {
        const res = await $fetch<{ plans: SavedPlan[] }>('/api/my-plans', { headers: authHeaders() })
        savedPlans.value = res.plans || []
      }
    } catch {
      savedPlans.value = local
    }
  } else {
    savedPlans.value = local
  }
})

onBeforeUnmount(() => {
  plannerLifecycleActive = false
  window.removeEventListener('online', updatePlannerConnectivity)
  window.removeEventListener('offline', updatePlannerConnectivity)
  autoRouteScheduler.dispose()
  if (addingTimer) clearTimeout(addingTimer)
})

await plannerAsyncData
</script>

<style scoped>
/* ── Editorial Planner Header (DESIGN.md v8.0) ── */
.planner-head { padding-block: var(--space-4) var(--space-3); border-bottom: 1px solid var(--color-border); margin-bottom: var(--space-4); }
.planner-head h1 {
  margin: 0 0 var(--space-1);
  font-family: var(--font-editorial);
  font-size: clamp(1.75rem, 3vw, 2.35rem);
  font-weight: 500;
  line-height: 1.2;
  letter-spacing: -0.025em;
  color: var(--color-text);
  text-wrap: balance;
}
.planner-head p { margin: 0; color: var(--color-text-muted); font-size: var(--text-base); line-height: var(--leading-normal); max-width: var(--measure-read); }
.smart-upgrade-callout {
  display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2) var(--space-3);
  margin: var(--space-3) 0 0; padding-top: var(--space-3);
  border-top: 1px solid var(--color-border);
  font-size: var(--text-sm); color: var(--color-text-muted);
}
.smart-upgrade-link {
  display: inline-flex; align-items: center; min-height: 44px;
  color: var(--color-action); font-weight: var(--weight-semibold);
  text-decoration: underline; text-underline-offset: 3px;
}
.smart-upgrade-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }

.search-row input, .builder-title, .planner-budget input, .stop-time-input, .stop-note-input,
.transport-mode .chip, .optimize-route-btn, .picker-empty .btn, .planner-action-dock .btn, .planner-summary-toggle { min-height: 44px; }

/* Open hairline layout — zero nested card-in-card borders */
.planner-picker {
  background: transparent; border: 0; border-inline-end: 1px solid var(--color-border);
  border-radius: 0; padding: 0 var(--space-5) 0 0; box-shadow: none;
}
.picker-toolbar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--space-2); margin-bottom: var(--space-3); }
.picker-source-tabs { display: inline-flex; gap: var(--space-3); border-bottom: 1px solid var(--color-border); }
.picker-tab {
  min-height: 44px; min-width: 44px; padding: var(--space-1) var(--space-2) var(--space-2);
  border: 0; border-bottom: 2px solid transparent; margin-bottom: -1px;
  background: transparent; color: var(--color-text-muted);
  font-size: var(--text-sm); font-weight: var(--weight-medium); cursor: pointer;
}
.picker-tab.active { color: var(--color-action); border-bottom-color: var(--color-action); font-weight: var(--weight-semibold); }
.picker-tab:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.picker-type-select {
  min-height: 44px; padding: var(--space-1) var(--space-3);
  border: 1px solid var(--color-border); border-radius: var(--radius-control);
  background: var(--color-surface); color: var(--color-text); font-size: var(--text-sm);
}
.picker-type-select:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.planner-picker .search-row-spaced { padding: 0; border: 0; background: transparent; margin-bottom: var(--space-3); }
.planner-picker .search-row-spaced input[type=search] { border: 1px solid var(--color-border); background: var(--color-surface); }

.picker-list { max-height: 50dvh; overflow-y: auto; overscroll-behavior: contain; scrollbar-width: thin; border-top: 1px solid var(--color-border); }
.picker-item {
  width: 100%; border: 0; border-bottom: 1px solid var(--color-border); background: transparent; color: inherit; font: inherit; text-align: left;
  flex-shrink: 0; min-height: 44px; display: flex; align-items: center; gap: var(--space-3);
  padding: var(--space-2) var(--space-1); border-radius: 0; cursor: pointer;
  transition: background-color var(--duration-fast) var(--ease-ui);
}
.picker-item:hover { background: var(--color-surface-subtle); }
.picker-item.adding { background: var(--color-action-surface-hover); }
.picker-item:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; }
.picker-thumb, .stop-thumb { width: 44px; height: 44px; border-radius: var(--radius-control); object-fit: cover; flex-shrink: 0; background: var(--color-surface-subtle); }
.picker-info { flex: 1; min-width: 0; }
.picker-info strong { display: block; font-size: var(--text-sm); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--color-text); }
.picker-info small { display: block; color: var(--color-text-muted); font-size: var(--text-xs); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.picker-empty { text-align: center; padding: var(--space-5); color: var(--color-text); font-size: var(--text-sm); }
.builder-empty { color: var(--color-text); }

.builder-header { display: flex; flex-wrap: wrap; gap: var(--space-3); align-items: center; margin-bottom: var(--space-4); }
.builder-title-wrap { position: relative; flex: 1; min-width: 0; }
.title-counter { position: absolute; right: 8px; top: 50%; transform: translateY(-50%); font-size: var(--text-xs); color: var(--color-text-muted); pointer-events: none; }
.title-counter.warn { color: var(--color-error); font-weight: var(--weight-semibold); }
.max-stops-warn { font-size: var(--text-sm); color: var(--color-warning); margin: var(--space-2) 0; }
.optimization-status { margin: calc(var(--space-2) * -1) 0 var(--space-4); color: var(--color-text-muted); font-size: var(--text-sm); line-height: 1.55; }
.optimize-route-btn { white-space: nowrap; }

.stop-list { margin-bottom: var(--space-4); }
.stop-item { display: flex; gap: var(--space-3); position: relative; transition: opacity var(--duration-fast) var(--ease-ui); }
.stop-item.is-dragging { opacity: .45; }
.stop-item.drag-over .stop-card { outline: 2px solid var(--color-action); outline-offset: -2px; background: var(--color-action-surface); }
.stop-num { width: 28px; height: 28px; border-radius: var(--radius-pill); background: var(--color-action); color: var(--color-on-action); display: flex; align-items: center; justify-content: center; font-size: var(--text-sm); font-weight: var(--weight-bold); font-variant-numeric: tabular-nums; flex-shrink: 0; z-index: var(--z-rel); }
.stop-connector { position: absolute; left: 13px; top: 28px; bottom: -12px; width: 1px; background: var(--color-border-strong); }
.stop-card { flex: 1; background: transparent; border: 0; border-block-end: 1px solid var(--line); border-radius: 0; padding: var(--space-3) 0 var(--space-4); margin-bottom: 0; box-shadow: none; }
.stop-card:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.stop-card-head { display: flex; align-items: center; gap: var(--space-3); }
.stop-card-info { flex: 1; min-width: 0; }
.stop-card-info strong { display: block; font-size: var(--text-sm); overflow-wrap: break-word; color: var(--color-text); }
.stop-card-info small { color: var(--color-text-muted); font-size: var(--text-xs); overflow-wrap: break-word; }
.stop-access-fact {
  display: inline-flex; align-items: center; gap: var(--space-1); font-size: var(--text-xs);
  color: var(--color-action); background: var(--color-action-surface); border-radius: var(--radius-pill);
  padding: 1px var(--space-2); margin-top: var(--space-1); max-width: 100%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.stop-access-fact.is-restricted { color: var(--color-warning); background: var(--color-surface-subtle); font-weight: var(--weight-semibold); }
.scheduled-interval { display: block; margin-top: var(--space-2); color: var(--color-action); font-size: var(--text-xs); font-weight: var(--weight-semibold); font-variant-numeric: tabular-nums; }
.stop-card-actions { display: flex; gap: var(--space-1); }
.stop-card-actions button { min-height: 44px; min-width: 44px; display: inline-flex; align-items: center; justify-content: center; border-radius: var(--radius-control); }
.stop-card-actions button:hover { background: var(--color-surface-subtle); }
.stop-card-actions button:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* Unbox summary & action dock + remove redundant NHÌN NHANH eyebrow */
:deep(.step-dot) { box-shadow: none !important; }
:deep(.planner-summary) { background: transparent; border: 0; border-top: 1px solid var(--color-border); border-radius: 0; padding: var(--space-4) 0; box-shadow: none; }
:deep(.planner-summary__eyebrow) { display: none; }
.planner-action-dock { background: transparent; border: 0; border-top: 1px solid var(--color-border); border-radius: 0; padding: var(--space-4) 0 0; box-shadow: none; }
.premium-empty-state { background: transparent; border: 0; border-top: 1px solid var(--color-border); border-radius: 0; padding: var(--space-5) 0; box-shadow: none; }
.btn-primary, :deep(.btn-primary), .btn-ghost, :deep(.btn-ghost), .btn-outline, :deep(.btn-outline) { background-image: none; box-shadow: none; }
.btn-primary, :deep(.btn-primary) { background-color: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); }
.btn-primary:hover:not(:disabled), :deep(.btn-primary:hover:not(:disabled)) { background-color: var(--color-action-hover); border-color: var(--color-action-hover); }

.dark .builder-title, .dark .stop-time-input, .dark .stop-note-input { background: var(--color-surface-raised); border-color: var(--color-border); color: var(--color-text); }

@media (min-width: 901px) {
  .picker-list { flex: 1 1 auto; min-height: 0; max-height: none; }
  .planner-wizard-step-action { display: none; }
  .picker-type-select { flex: 1 1 100%; width: 100%; }
}

@media (max-width: 900px) {
  .planner-picker { position: static; max-height: none; border-inline-end: 0; padding-inline-end: 0; }
  .planner-layout { padding-bottom: var(--space-16); }
  .planner-wizard-step-action { flex-shrink: 0; padding-top: var(--space-3); padding-bottom: var(--space-3); border-top: 1px solid var(--color-border); background: var(--color-canvas); }
  .planner-wizard-step-action .btn-wizard-next { width: 100%; min-height: 44px; }
  .picker-list { min-height: 240px; max-height: 55dvh; }
  .planner-layout[data-active-step="1"] .planner-builder { display: none; }
  .planner-layout[data-active-step="2"] .planner-picker, .planner-layout[data-active-step="3"] .planner-picker { display: none; }
}

.save-pulse { animation: save-pop .2s var(--ease-ui); }
@keyframes save-pop { 0% { transform: scale(1); } 40% { transform: scale(.98); } 100% { transform: scale(1); } }
.route-loading { animation: route-loading-pulse 1.2s var(--ease-ui) infinite; }
@keyframes route-loading-pulse { 0%, 100% { opacity: 1; } 50% { opacity: .65; } }
@media (prefers-reduced-motion: reduce) {
  .save-pulse { animation: none; }
  .route-loading { animation: none; opacity: .75; }
}
</style>
