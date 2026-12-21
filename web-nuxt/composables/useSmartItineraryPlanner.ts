import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useToast } from '~/composables/useToast'
import { calculateAstronomicalTide } from '~/composables/useCognitiveTerroir'
import { apiFetch } from '~/utils/apiFetch'
import { PROVINCE_STORAGE_PREFIX } from '~/utils/provinceConfig'
import {
  applyRainBackup,
  buildPackingChecklist,
  compactScheduleForEvening,
  computeCostBreakdown,
  computeDaySummaries,
  computeFeasibility,
  computeTimeBreakdown,
  DEFAULT_SMART_OPTIONS,
  extractCoords,
  findSwapAlternatives,
  generateSmartPlan,
  haversineKm,
  parsePriceEstimate,
  pickQuickNextStop,
  rebaseStopsToNow,
  recalculateSchedule,
  resolveHub,
  shiftStopTimes,
  SMART_PLANNER_PRESETS,
  toPlanStops,
  type SmartEntityLite,
  type SmartPlannerOptions,
  type SmartStop,
} from '~/utils/smartPlannerEngine'
import {
  downloadSmartPlanIcs,
  downloadTextFile,
  exportPlanJson,
  formatZaloShareText,
  parseImportedPlanJson,
  parsePlanFromQuery,
  serializePlanToQuery,
} from '~/utils/smartPlannerExport'

export interface SmartLiveTripState {
  active: boolean
  checkedIn: string[]
  skipped: string[]
  expenses: Record<string, number>
}

export interface SmartSavedPlanRecord {
  id: string
  title: string
  savedAt: string
  options: SmartPlannerOptions
  stops: SmartStop[]
}

const LIVE_KEY = `${PROVINCE_STORAGE_PREFIX}_smart_live_v1`
const SAVED_KEY = `${PROVINCE_STORAGE_PREFIX}_smart_plans_v1`
const DRAFT_KEY = `${PROVINCE_STORAGE_PREFIX}_smart_draft_v1`

export function useSmartItineraryPlanner() {
  const route = useRoute()
  const { show: showToast } = useToast()

  const entities = useState<SmartEntityLite[]>(`${PROVINCE_STORAGE_PREFIX}-smart-entities`, () => [])
  const loadingEntities = ref(false)
  const options = reactive<SmartPlannerOptions>({ ...DEFAULT_SMART_OPTIONS })
  const activePreset = ref<string>('full-day-24h')
  const planTitle = ref('Lịch trình khám phá Vĩnh Long')
  const stops = ref<SmartStop[]>([])
  const activeDayFilter = ref<number>(0)
  const undoStack = ref<Array<{ title: string; stops: SmartStop[] }>>([])
  const swapTarget = ref<{ idx: number; mode: 'place' | 'food' } | null>(null)
  const pickerModalOpen = ref(false)
  const pickerInsertIdx = ref<number | undefined>(undefined)
  const rainApplied = ref(false)
  const shareStatus = ref('')
  const pendingDraft = ref<{ title: string; preset: string; options: SmartPlannerOptions; stops: SmartStop[] } | null>(null)

  const liveMode = reactive<SmartLiveTripState>({
    active: false,
    checkedIn: [],
    skipped: [],
    expenses: {},
  })
  const savedPlans = ref<SmartSavedPlanRecord[]>([])

  function pushUndo() {
    undoStack.value = [
      ...undoStack.value.slice(-14),
      { title: planTitle.value, stops: stops.value.map(s => ({ ...s })) },
    ]
  }

  function readStore<T>(key: string): T | null {
    if (typeof window === 'undefined') return null
    try { const raw = localStorage.getItem(key); return raw ? (JSON.parse(raw) as T) : null } catch { return null }
  }
  function writeStore(key: string, val: unknown) {
    if (typeof window === 'undefined') return
    try { localStorage.setItem(key, JSON.stringify(val)) } catch { /* ignore */ }
  }
  const persistDraft = () => writeStore(DRAFT_KEY, { title: planTitle.value, preset: activePreset.value, options: { ...options }, stops: stops.value })
  const persistLive = () => writeStore(LIVE_KEY, { ...liveMode })
  const persistSavedPlans = () => writeStore(SAVED_KEY, savedPlans.value)

  async function ensureEntitiesLoaded() {
    if (entities.value.length || loadingEntities.value) return
    loadingEntities.value = true
    try {
      if (typeof window !== 'undefined') {
        const res = await fetch('/data/entity-index.json')
        if (res.ok) {
          const data = await res.json()
          if (Array.isArray(data) && data.length) {
            entities.value = data as SmartEntityLite[]
            loadingEntities.value = false
            return
          }
        }
      }
      const apiRes = await apiFetch<any>('/api/entities?limit=500')
      const list = Array.isArray(apiRes) ? apiRes : (apiRes?.entities || [])
      entities.value = list
    } catch {
      entities.value = []
    } finally {
      loadingEntities.value = false
    }
  }

  function buildDefaultTitle() {
    const durLabel = options.duration === 'half'
      ? 'Nửa ngày'
      : options.duration === 'two_days'
        ? '2 ngày 1 đêm'
        : options.duration === 'three_days'
          ? '3 ngày 2 đêm'
          : '1 ngày'
    const themeLabel = options.theme === 'heritage'
      ? 'di sản và làng nghề'
      : options.theme === 'cuisine'
        ? 'ẩm thực địa phương'
        : options.theme === 'island'
          ? 'cù lao sông nước'
          : 'khám phá Vĩnh Long'
    return `Hành trình ${durLabel} - ${themeLabel}`
  }

  async function generate(keepPinned = true) {
    await ensureEntitiesLoaded()
    if (stops.value.length) pushUndo()
    const pinned = keepPinned ? stops.value.filter(s => s.pinned) : []
    stops.value = generateSmartPlan(entities.value, { ...options }, pinned)
    rainApplied.value = false
    swapTarget.value = null
    activeDayFilter.value = 0
    if (!planTitle.value.trim() || planTitle.value.startsWith('Hành trình ') || planTitle.value.startsWith('Lịch trình ')) {
      planTitle.value = buildDefaultTitle()
    }
    syncQueryUrl()
    persistDraft()
  }

  function syncQueryUrl() {
    if (typeof window === 'undefined') return
    try {
      const q = serializePlanToQuery({ ...options })
      const url = new URL(window.location.href)
      for (const [k, v] of Object.entries(q)) url.searchParams.set(k, v)
      window.history.replaceState({}, '', url.pathname + url.search)
    } catch { /* ignore */ }
  }

  async function selectPreset(presetId: string) {
    activePreset.value = presetId
    const preset = SMART_PLANNER_PRESETS.find(p => p.id === presetId)
    if (!preset) return
    if (preset.isManual) {
      pushUndo()
      stops.value = []
      planTitle.value = 'Lịch trình tự chọn'
      pickerInsertIdx.value = undefined
      pickerModalOpen.value = true
      persistDraft()
      return
    }
    Object.assign(options, DEFAULT_SMART_OPTIONS, preset.options || {})
    planTitle.value = buildDefaultTitle()
    await generate(false)
  }

  async function importCuratedItinerary(itinerary: Record<string, any>) {
    await ensureEntitiesLoaded()
    if (stops.value.length) pushUndo()
    const byId = new Map(entities.value.map(e => [e.id, e]))
    const rawStops = Array.isArray(itinerary.stops) ? itinerary.stops : []
    const mapped: SmartStop[] = rawStops.map((st: any, idx: number) => {
      const sid = String(st.entityId || st.entity_id || st.id || '')
      const ent = byId.get(sid)
      const coords = extractCoords(ent) || extractCoords(st)
      const dayMatch = /(\d+)/.exec(String(st.time || ''))
      const day = String(itinerary.duration || '').includes('2') || String(st.time || '').toLowerCase().includes('ngày 2')
        ? Math.min(2, Math.max(1, dayMatch ? Number(dayMatch[1]) : (idx >= Math.ceil(rawStops.length / 2) ? 2 : 1)))
        : 1
      return {
        id: sid || `curated-${idx}`,
        name: String(st.name || ent?.name || `Điểm dừng ${idx + 1}`),
        type: String(st.type || ent?.type || 'attraction'),
        area: ent?.place_area || st.area || itinerary.area,
        place_name: st.place_name || ent?.place_name || '',
        address: ent?.address || ent?.attributes?.address || '',
        coords,
        day,
        startMinutes: 8 * 60 + idx * 90,
        durationMinutes: 90,
        time: String(st.time || ''),
        estimatedCost: ent ? parsePriceEstimate(ent, options.budget) : 30_000,
        openingHours: ent?.attributes?.hours || ent?.attributes?.opening_hours,
        pinned: false,
        notes: String(st.notes || st.tip || ''),
      }
    })
    options.duration = rawStops.length >= 6 || String(itinerary.duration || '').includes('2') ? 'two_days' : 'day'
    planTitle.value = String(itinerary.title || itinerary.name || 'Lộ trình tùy chỉnh')
    stops.value = recalculateSchedule(mapped, { ...options })
    activeDayFilter.value = 0
    swapTarget.value = null
    persistDraft()
    showToast(`Đã đưa "${planTitle.value}" vào trình tùy chỉnh`, 'success')
  }

  function commitStops(next: SmartStop[], { recalc = true, saveUndo = true, clearSwap = false } = {}) {
    if (saveUndo) pushUndo()
    stops.value = recalc ? recalculateSchedule(next, { ...options }) : next
    if (clearSwap) swapTarget.value = null
    persistDraft()
  }

  function entityToStop(ent: SmartEntityLite, day: number, durationMinutes: number, pinned = false): SmartStop {
    return {
      id: ent.id,
      name: ent.name,
      type: ent.type,
      area: ent.place_area || ent.area,
      place_name: ent.place_name,
      address: ent.address || ent.attributes?.address,
      coords: extractCoords(ent),
      day,
      startMinutes: 8 * 60,
      durationMinutes,
      time: '',
      estimatedCost: parsePriceEstimate(ent, options.budget),
      openingHours: ent.attributes?.hours || ent.attributes?.opening_hours,
      pinned,
      notes: '',
    }
  }

  function reorderStop(fromIdx: number, toIdx: number) {
    if (fromIdx === toIdx || fromIdx < 0 || toIdx < 0 || fromIdx >= stops.value.length || toIdx >= stops.value.length) return
    const next = [...stops.value]
    const [moved] = next.splice(fromIdx, 1)
    if (!moved) return
    next.splice(toIdx, 0, moved)
    commitStops(next, { clearSwap: true })
  }

  function compactEveningSchedule() {
    commitStops(compactScheduleForEvening(stops.value, { ...options }), { recalc: false })
    showToast('Đã thu gọn thời lượng để kịp giờ nghỉ tối', 'success')
  }

  async function quickAddStop() {
    await ensureEntitiesLoaded()
    const picked = pickQuickNextStop(stops.value, entities.value, { ...options })
    if (!picked) {
      showToast('Chưa tìm thấy điểm phù hợp gần cuối tuyến', 'info')
      return
    }
    addStopAt(picked)
  }

  function findNearestStopFromCoords(lat: number, lng: number): { id: string; name: string; km: number } | null {
    let best: { id: string; name: string; km: number } | null = null
    for (const s of stops.value) {
      if (!s.coords) continue
      const km = Math.round(haversineKm([lat, lng], s.coords) * 10) / 10
      if (!best || km < best.km) best = { id: s.id, name: s.name, km }
    }
    return best
  }

  function restoreDraft() {
    const d = pendingDraft.value
    if (!d) return
    pushUndo()
    planTitle.value = d.title || planTitle.value
    activePreset.value = d.preset || 'full-day-24h'
    Object.assign(options, DEFAULT_SMART_OPTIONS, d.options || {})
    stops.value = d.stops
    pendingDraft.value = null
    persistDraft()
    showToast('Đã khôi phục bản nháp trước đó', 'success')
  }

  function dismissDraft() {
    pendingDraft.value = null
    persistDraft()
  }

  function moveStop(idx: number, dir: -1 | 1) {
    const target = idx + dir
    if (target < 0 || target >= stops.value.length) return
    const next = [...stops.value]
    const [moved] = next.splice(idx, 1)
    if (!moved) return
    next.splice(target, 0, moved)
    commitStops(next)
  }

  function removeStop(idx: number) {
    if (idx < 0 || idx >= stops.value.length) return
    const next = [...stops.value]
    next.splice(idx, 1)
    commitStops(next, { clearSwap: true })
  }

  function updateStopDuration(idx: number, minutes: number) {
    if (!stops.value[idx]) return
    commitStops(stops.value.map((item, i) => (i === idx ? { ...item, durationMinutes: minutes } : item)))
  }

  function togglePinStop(idx: number) {
    if (!stops.value[idx]) return
    commitStops(stops.value.map((item, i) => (i === idx ? { ...item, pinned: !item.pinned } : item)), { recalc: false, saveUndo: false })
  }

  function updateStopNote(idx: number, note: string) {
    if (!stops.value[idx]) return
    commitStops(stops.value.map((item, i) => (i === idx ? { ...item, notes: note } : item)), { recalc: false, saveUndo: false })
  }

  function swapStop(idx: number, replacement: SmartEntityLite) {
    const cur = stops.value[idx]
    if (!cur) return
    const updated = entityToStop(replacement, cur.day, cur.durationMinutes, cur.pinned)
    updated.startMinutes = cur.startMinutes
    updated.time = cur.time
    commitStops(stops.value.map((item, i) => (i === idx ? updated : item)), { clearSwap: true })
    showToast(`Đã đổi sang ${replacement.name}`, 'success')
  }

  function addStopAt(ent: SmartEntityLite, insertIdx?: number) {
    if (stops.value.some(s => s.id === ent.id)) {
      showToast(`${ent.name} đã có trong lịch trình`, 'info')
      return
    }
    const day = activeDayFilter.value > 0 ? activeDayFilter.value : 1
    const newStop = entityToStop(ent, day, ['dish', 'restaurant'].includes(ent.type) ? 60 : 90)
    const next = [...stops.value]
    if (typeof insertIdx === 'number' && insertIdx >= 0 && insertIdx <= next.length) next.splice(insertIdx, 0, newStop)
    else next.push(newStop)
    pickerModalOpen.value = false
    commitStops(next)
    showToast(`Đã thêm ${ent.name}`, 'success')
  }

  async function fillRemainingStops() {
    await ensureEntitiesLoaded()
    const pinnedExisting = stops.value.map(s => ({ ...s, pinned: true }))
    commitStops(generateSmartPlan(entities.value, { ...options }, pinnedExisting), { recalc: false })
    showToast('Đã điền bổ sung các điểm phù hợp nhất', 'success')
  }

  async function applyRain() {
    await ensureEntitiesLoaded()
    const res = applyRainBackup(stops.value, entities.value, { ...options })
    rainApplied.value = true
    commitStops(res.stops, { recalc: false })
    showToast(res.swappedCount ? `Đã chuyển ${res.swappedCount} điểm sang không gian có mái che` : 'Tất cả điểm hiện tại đều phù hợp khi trời mưa', 'info')
  }

  function optimizeOrder() {
    if (stops.value.length < 3) return
    pushUndo()
    const first = stops.value[0]!
    const rest = [...stops.value.slice(1)]
    const sorted: SmartStop[] = [first]
    let anchor = first.coords || resolveHub(options.hubId).coords
    while (rest.length) {
      let bestIdx = 0
      let bestDist = Infinity
      for (let i = 0; i < rest.length; i++) {
        const c = rest[i]!.coords
        if (!c) continue
        const dx = c[0] - anchor[0]
        const dy = c[1] - anchor[1]
        const d = dx * dx + dy * dy
        if (d < bestDist) { bestDist = d; bestIdx = i }
      }
      const picked = rest.splice(bestIdx, 1)[0]!
      sorted.push(picked)
      if (picked.coords) anchor = picked.coords
    }
    stops.value = recalculateSchedule(sorted, { ...options })
    persistDraft()
    showToast('Đã tối ưu thứ tự gần nhất theo tọa độ', 'success')
  }

  function undo() {
    const prev = undoStack.value.pop()
    if (!prev) return
    planTitle.value = prev.title
    stops.value = prev.stops
    persistDraft()
    showToast('Đã hoàn tác thao tác vừa rồi', 'info')
  }

  function shiftTime(delta: number) {
    pushUndo()
    stops.value = shiftStopTimes(stops.value, delta)
    persistDraft()
  }

  function rebaseToNow() {
    pushUndo()
    stops.value = rebaseStopsToNow(stops.value, new Date())
    persistDraft()
  }

  function toggleLiveMode() {
    liveMode.active = !liveMode.active
    persistLive()
    showToast(liveMode.active ? 'Đã bật chế độ đi thực tế' : 'Đã tạm dừng chế độ đi thực tế', 'info')
  }

  function toggleLiveStatus(kind: 'checkedIn' | 'skipped', stopId: string) {
    const other = kind === 'checkedIn' ? 'skipped' : 'checkedIn'
    liveMode[other] = liveMode[other].filter(id => id !== stopId)
    liveMode[kind] = liveMode[kind].includes(stopId) ? liveMode[kind].filter(id => id !== stopId) : [...liveMode[kind], stopId]
    persistLive()
  }
  const toggleCheckedIn = (stopId: string) => toggleLiveStatus('checkedIn', stopId)
  const toggleSkipped = (stopId: string) => toggleLiveStatus('skipped', stopId)

  function setActualExpense(stopId: string, amount: number) {
    liveMode.expenses = { ...liveMode.expenses, [stopId]: Math.max(0, Number(amount) || 0) }
    persistLive()
  }

  function saveCurrentPlan(asCopyB = false) {
    const title = asCopyB ? `${planTitle.value} (Phương án B)` : planTitle.value
    savedPlans.value = [{ id: `sp-${Date.now()}`, title, savedAt: new Date().toISOString(), options: { ...options }, stops: stops.value.map(s => ({ ...s })) }, ...savedPlans.value].slice(0, 12)
    persistSavedPlans()
    showToast(asCopyB ? 'Đã tạo bản sao Phương án B' : 'Đã lưu lịch trình vào máy', 'success')
  }

  function loadSavedPlan(id: string) {
    const found = savedPlans.value.find(p => p.id === id)
    if (!found) return
    pushUndo()
    Object.assign(options, DEFAULT_SMART_OPTIONS, found.options)
    planTitle.value = found.title
    stops.value = found.stops.map(s => ({ ...s }))
    activeDayFilter.value = 0
    persistDraft()
    showToast(`Đã mở lại "${found.title}"`, 'success')
  }

  function deleteSavedPlan(id: string) {
    savedPlans.value = savedPlans.value.filter(p => p.id !== id)
    persistSavedPlans()
  }

  async function copyClip(text: string, msg: string) {
    if (typeof navigator !== 'undefined' && navigator.clipboard) {
      await navigator.clipboard.writeText(text)
      showToast(msg, 'success')
    }
  }
  const copyZaloText = () => copyClip(formatZaloShareText(planTitle.value, stops.value, costBreakdown.value, { ...options }, typeof window !== 'undefined' ? window.location.href : ''), 'Đã chép lịch trình gọn để dán vào Zalo / Messenger')
  const copyShareLink = () => { syncQueryUrl(); return typeof window !== 'undefined' ? copyClip(window.location.href, 'Đã sao chép đường dẫn lịch trình') : Promise.resolve() }

  function exportIcs() {
    downloadSmartPlanIcs(planTitle.value, stops.value, options.travelDate)
  }

  function exportJsonFile() {
    const content = exportPlanJson(planTitle.value, { ...options }, stops.value)
    downloadTextFile(content, 'vinhlong360-lich-trinh.json')
  }

  function importJsonText(rawText: string): boolean {
    const parsed = parseImportedPlanJson(rawText)
    if (!parsed) {
      showToast('Tệp lịch trình không hợp lệ hoặc thiếu điểm dừng', 'error')
      return false
    }
    pushUndo()
    planTitle.value = parsed.title
    Object.assign(options, parsed.options)
    stops.value = recalculateSchedule(parsed.stops, { ...options })
    persistDraft()
    showToast(`Đã nhập lịch trình "${parsed.title}"`, 'success')
    return true
  }

  const swapCandidates = computed(() => {
    if (!swapTarget.value) return []
    const s = stops.value[swapTarget.value.idx]
    if (!s) return []
    return findSwapAlternatives(s, stops.value, entities.value, swapTarget.value.mode)
  })

  const totalDays = computed(() => (options.duration === 'two_days' ? 2 : options.duration === 'three_days' ? 3 : 1))

  const visibleStops = computed(() => {
    if (!activeDayFilter.value || totalDays.value === 1) {
      return stops.value.map((stop, index) => ({ stop, index }))
    }
    return stops.value
      .map((stop, index) => ({ stop, index }))
      .filter(entry => entry.stop.day === activeDayFilter.value)
  })

  const planStopsForMap = computed(() => toPlanStops(stops.value))
  const feasibility = computed(() => computeFeasibility(stops.value, { ...options }))
  const costBreakdown = computed(() => computeCostBreakdown(stops.value, { ...options }))
  const daySummaries = computed(() => computeDaySummaries(stops.value))
  const timeBreakdown = computed(() => computeTimeBreakdown(stops.value))
  const packingChecklist = computed(() => buildPackingChecklist(stops.value, { ...options }))
  const lodgingOptions = computed(() => entities.value.filter(e => e.type === 'accommodation'))
  const tideInfo = computed(() => {
    const d = options.travelDate ? new Date(`${options.travelDate}T08:00:00+07:00`) : new Date()
    return calculateAstronomicalTide(Number.isNaN(d.getTime()) ? new Date() : d)
  })

  const ADV_KEYS = ['budget', 'pace', 'startTime', 'endTime', 'guests', 'vehicle', 'lodgingId', 'roundTrip', 'vegetarianOnly', 'familyFriendly'] as const
  const advancedActiveCount = computed(() => ADV_KEYS.filter(k => options[k] !== DEFAULT_SMART_OPTIONS[k]).length)

  onMounted(async () => {
    if (!options.travelDate) options.travelDate = new Date().toISOString().slice(0, 10)
    savedPlans.value = readStore<SmartSavedPlanRecord[]>(SAVED_KEY) || []
    const liveRaw = readStore<Partial<SmartLiveTripState>>(LIVE_KEY)
    if (liveRaw) Object.assign(liveMode, liveRaw)

    const queryPatch = parsePlanFromQuery(route.query)
    await ensureEntitiesLoaded()
    if (Object.keys(queryPatch).length) { Object.assign(options, queryPatch); await generate(false); return }

    const draft = readStore<{ title?: string; preset?: string; options?: Partial<SmartPlannerOptions>; stops?: SmartStop[] }>(DRAFT_KEY)
    if (Array.isArray(draft?.stops) && draft.stops.length) {
      pendingDraft.value = { title: String(draft.title || planTitle.value), preset: String(draft.preset || 'full-day-24h'), options: { ...DEFAULT_SMART_OPTIONS, ...(draft.options || {}) }, stops: draft.stops }
    }
    await generate(false)
  })

  watch(planTitle, () => { persistDraft() })

  return {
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
    pickerInsertIdx,
    rainApplied,
    shareStatus,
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
    ensureEntitiesLoaded,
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
  }
}
