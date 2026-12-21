import {
  calculateAstronomicalTide,
  type TideCalculationResult,
} from '~/composables/useCognitiveTerroir'
import type { PlanStop } from '~/utils/plannerSnapshots'
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'

export type SmartDuration = 'half' | 'day' | 'two_days' | 'three_days'
export type SmartTheme = 'balanced' | 'heritage' | 'cuisine' | 'island'
export type SmartBudget = 'saving' | 'moderate' | 'comfort'
export type SmartPace = 'relaxed' | 'balanced' | 'packed'
export type SmartVehicle = 'auto' | 'motorbike' | 'car' | 'walking'

export interface SmartEntityLite {
  id: string
  name: string
  type: string
  area?: string
  place_area?: string
  placeId?: string
  place_name?: string
  summary?: string
  address?: string
  image?: string
  coords?: [number, number] | null
  coordinates?: [number, number] | null
  attributes?: Record<string, any>
}

export interface SmartHub {
  id: string
  label: string
  area: string
  coords: [number, number]
}

export interface SmartPlannerOptions {
  duration: SmartDuration
  theme: SmartTheme
  hubId: string
  budget: SmartBudget
  pace: SmartPace
  startTime: string
  endTime: string
  travelDate: string
  guests: number
  vehicle: SmartVehicle
  lodgingId: string
  roundTrip: boolean
  vegetarianOnly: boolean
  familyFriendly: boolean
}

export interface SmartStop {
  id: string
  name: string
  type: string
  area?: string
  place_name?: string
  address?: string
  coords: [number, number] | null
  day: number
  startMinutes: number
  durationMinutes: number
  time: string
  estimatedCost: number
  openingHours?: string
  pinned?: boolean
  notes: string
  travelFromPrevKm?: number
  travelFromPrevMin?: number
  indoor?: boolean
}

export interface SmartFeasibility {
  score: number
  openHoursPct: number
  distanceKm: number
  isLateFinish: boolean
  tideNote: string
  warnings: string[]
}

export interface SmartDaySummary {
  day: number
  count: number
  km: number
  cost: number
}

export interface SmartTimeBreakdown {
  sightseeingMin: number
  foodMin: number
  transitMin: number
  totalMin: number
}

export interface SmartCostBreakdown {
  perGuest: number
  totalGroup: number
  sightseeing: number
  food: number
  transport: number
  lodging: number
}

export interface PackingItem {
  id: string
  label: string
  reason: string
  category: 'clothing' | 'river' | 'money' | 'stay' | 'weather'
}

export interface SmartPresetDef {
  id: string
  label: string
  icon: string
  isManual?: boolean
  options?: Partial<SmartPlannerOptions>
}

export const DEFAULT_SMART_OPTIONS: SmartPlannerOptions = {
  duration: 'day',
  theme: 'balanced',
  hubId: 'trung-tam-vinh-long',
  budget: 'moderate',
  pace: 'balanced',
  startTime: '07:30',
  endTime: 'flexible',
  travelDate: '',
  guests: 2,
  vehicle: 'auto',
  lodgingId: '',
  roundTrip: false,
  vegetarianOnly: false,
  familyFriendly: false,
}

export const SMART_PLANNER_PRESETS: readonly SmartPresetDef[] = [
  {
    id: 'full-day-24h',
    label: 'Trọn ngày 24h',
    icon: 'sun',
    options: { duration: 'day', theme: 'balanced', pace: 'balanced', startTime: '07:30' },
  },
  {
    id: 'heritage-craft',
    label: 'Di sản và làng nghề',
    icon: 'landmark',
    options: { duration: 'day', theme: 'heritage', pace: 'balanced', startTime: '07:30' },
  },
  {
    id: 'river-cuisine',
    label: 'Ẩm thực địa phương',
    icon: 'bowl',
    options: { duration: 'day', theme: 'cuisine', pace: 'balanced', startTime: '08:00' },
  },
  {
    id: 'island-eco',
    label: 'Cù lao và sinh thái',
    icon: 'leaf',
    options: { duration: 'day', theme: 'island', pace: 'relaxed', startTime: '07:30' },
  },
  {
    id: 'weekend-2d1n',
    label: 'Cuối tuần 2N1Đ',
    icon: 'calendar',
    options: { duration: 'two_days', theme: 'balanced', pace: 'balanced', startTime: '07:30' },
  },
  {
    id: 'manual',
    label: 'Tự tạo thủ công',
    icon: 'pencil',
    isManual: true,
  },
]

const VINH_LONG_HUBS: readonly SmartHub[] = [
  { id: 'trung-tam-vinh-long', label: 'Trung tâm Vĩnh Long', area: 'Vĩnh Long', coords: [10.2537, 105.9722] },
  { id: 'cu-lao-an-binh', label: 'Cù lao An Bình', area: 'Vĩnh Long', coords: [10.2785, 105.9945] },
  { id: 'lang-gach-mang-thit', label: 'Làng gạch Mang Thít', area: 'Vĩnh Long', coords: [10.1755, 106.0772] },
  { id: 'phuong-ben-tre', label: 'Phường Bến Tre', area: 'Bến Tre', coords: [10.2433, 106.3755] },
  { id: 'phuong-tra-vinh', label: 'Phường Trà Vinh', area: 'Trà Vinh', coords: [9.9347, 106.3453] },
  { id: 'cho-lach', label: 'Chợ Lách', area: 'Bến Tre', coords: [10.2564, 106.1228] },
  { id: 'ben-xe-vinh-long', label: 'Bến xe Vĩnh Long', area: 'Vĩnh Long', coords: [10.2392, 105.9565] },
]

export function getSmartStartHubs(): SmartHub[] {
  if (
    PROVINCE_CONFIG.identity.provinceSlug === 'vinh-long'
    || PROVINCE_CONFIG.identity.provinceId === 'province-vl'
    || PROVINCE_CONFIG.identity.provinceId === 'vinh-long'
  ) {
    return [...VINH_LONG_HUBS]
  }
  const center: [number, number] = PROVINCE_CONFIG.map?.center
    ? [PROVINCE_CONFIG.map.center[0], PROVINCE_CONFIG.map.center[1]]
    : [10.2537, 105.9722]
  return PROVINCE_CONFIG.areas.items.map((item, idx) => ({
    id: item.slug,
    label: item.name,
    area: item.name,
    coords: [center[0] + idx * 0.01, center[1] + idx * 0.01],
  }))
}

export function resolveHub(hubId?: string): SmartHub {
  const hubs = getSmartStartHubs()
  return hubs.find(h => h.id === hubId) || hubs[0]!
}

export function extractCoords(ent: Pick<SmartEntityLite, 'coords' | 'coordinates'> | null | undefined): [number, number] | null {
  const candidate = ent?.coords || ent?.coordinates
  if (!Array.isArray(candidate) || candidate.length < 2) return null
  const lat = Number(candidate[0])
  const lng = Number(candidate[1])
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) return null
  return [lat, lng]
}

export function haversineKm(a: [number, number], b: [number, number]): number {
  const toRad = (deg: number) => (deg * Math.PI) / 180
  const dLat = toRad(b[0] - a[0])
  const dLng = toRad(b[1] - a[1])
  const sinLat = Math.sin(dLat / 2)
  const sinLng = Math.sin(dLng / 2)
  const h = sinLat * sinLat + Math.cos(toRad(a[0])) * Math.cos(toRad(b[0])) * sinLng * sinLng
  return 6371 * 2 * Math.atan2(Math.sqrt(h), Math.sqrt(1 - h))
}

export function estimateLeg(
  km: number,
  vehicle: SmartVehicle,
  guests = 2,
): { km: number; minutes: number; effectiveVehicle: Exclude<SmartVehicle, 'auto'> } {
  const cleanKm = Math.max(0, Math.round(km * 100) / 100)
  let eff: Exclude<SmartVehicle, 'auto'> = vehicle === 'auto'
    ? (cleanKm <= 1.2 ? 'walking' : guests >= 4 ? 'car' : 'motorbike')
    : vehicle
  const speed = eff === 'walking' ? 4.5 : eff === 'car' ? 40 : 32
  const minutes = cleanKm === 0 ? 0 : Math.max(3, Math.round((cleanKm / speed) * 60 + 2))
  return { km: cleanKm, minutes, effectiveVehicle: eff }
}

export function parseClockMinutes(clock: string | undefined, fallback = 7 * 60 + 30): number {
  const raw = String(clock || '').trim()
  const m = /^(\d{1,2}):(\d{2})$/.exec(raw)
  if (!m) return fallback
  const h = Number(m[1])
  const min = Number(m[2])
  if (h < 0 || h > 23 || min < 0 || min > 59) return fallback
  return h * 60 + min
}

export function formatMinutesClock(totalMinutes: number): string {
  const clamped = ((Math.round(totalMinutes) % 1440) + 1440) % 1440
  const h = Math.floor(clamped / 60)
  const m = clamped % 60
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`
}

export function formatStopTimeWindow(day: number, startMinutes: number, durationMinutes: number, totalDays: number): string {
  const range = `${formatMinutesClock(startMinutes)} - ${formatMinutesClock(startMinutes + durationMinutes)}`
  return totalDays > 1 ? `Ngày ${day} · ${range}` : range
}

const DEFAULT_COST_BY_TYPE: Record<string, number> = {
  dish: 45_000,
  restaurant: 110_000,
  accommodation: 550_000,
  experience: 80_000,
  attraction: 30_000,
  nature: 30_000,
  craft_village: 35_000,
  product: 60_000,
  history: 0,
  event: 0,
  facility: 0,
  person: 0,
}

export function parsePriceEstimate(ent: SmartEntityLite, budget: SmartBudget): number {
  const attrs = ent.attributes || {}
  const raw = String(attrs.price_range || attrs.admission || attrs.price || '').toLowerCase()
  if (raw.includes('miễn phí') || raw.includes('tự do')) return 0
  const nums = raw.replace(/\./g, '').match(/\d{4,7}/g)?.map(Number).filter(n => n >= 1000 && n <= 20_000_000) || []
  let base = nums.length
    ? (nums.length >= 2 ? Math.round((nums[0]! + nums[1]!) / 2) : nums[0]!)
    : (DEFAULT_COST_BY_TYPE[ent.type] ?? 25_000)
  if (budget === 'saving') base = Math.round(base * 0.85 / 5000) * 5000
  if (budget === 'comfort') base = Math.round(base * 1.2 / 5000) * 5000
  return Math.max(0, base)
}

export function isIndoorFriendly(ent: Pick<SmartEntityLite, 'type' | 'name'>): boolean {
  if (['history', 'restaurant', 'dish', 'accommodation', 'craft_village', 'product'].includes(ent.type)) return true
  const n = ent.name.toLowerCase()
  return ['bảo tàng', 'chùa', 'đình', 'miếu', 'nhà cổ', 'nhà thờ', 'chợ', 'thất phủ'].some(k => n.includes(k))
}

const DUR_LABELS: Record<SmartDuration, number> = { half: 3, day: 5, two_days: 7, three_days: 10 }
const DURATION_BY_TYPE: Record<string, number> = { dish: 60, restaurant: 60, accommodation: 60, history: 75 }
const isVegetarianFriendly = (ent: SmartEntityLite) => !['dish', 'restaurant'].includes(ent.type) || /chay|đậu|bánh|chè/.test(`${ent.name} ${ent.summary || ''}`.toLowerCase()) || !/cá |thịt|gà|vịt|tôm|cua|ốc|chuột|mắm|hủ tiếu|bò/.test(`${ent.name} ${ent.summary || ''}`.toLowerCase())
const defaultDurationForType = (type: string) => DURATION_BY_TYPE[type] ?? 90
const durationDaysCount = (d: SmartDuration) => (d === 'two_days' ? 2 : d === 'three_days' ? 3 : 1)
const targetStopCount = (o: SmartPlannerOptions) => Math.max(2, (DUR_LABELS[o.duration] ?? 5) + (o.pace === 'relaxed' ? -1 : o.pace === 'packed' ? 1 : 0))

function themeScore(ent: SmartEntityLite, theme: SmartTheme): number {
  const t = ent.type
  if (theme === 'heritage') return ['history', 'craft_village'].includes(t) ? 30 : t === 'attraction' ? 18 : 6
  if (theme === 'cuisine') return ['dish', 'restaurant'].includes(t) ? 32 : t === 'product' ? 18 : 6
  if (theme === 'island') return /cù lao|cồn/.test(`${ent.name} ${ent.place_name || ''} ${ent.summary || ''}`.toLowerCase()) || t === 'nature' || t === 'experience' ? 32 : t === 'craft_village' ? 18 : 6
  return ['attraction', 'history', 'nature', 'craft_village', 'dish'].includes(t) ? 14 : 6
}

function toSmartStop(
  ent: SmartEntityLite,
  day: number,
  startMinutes: number,
  options: SmartPlannerOptions,
  pinned = false,
): SmartStop {
  const durationMinutes = defaultDurationForType(ent.type)
  const totalDays = durationDaysCount(options.duration)
  return {
    id: ent.id,
    name: ent.name,
    type: ent.type,
    area: ent.place_area || ent.area,
    place_name: ent.place_name,
    address: ent.address || ent.attributes?.address,
    coords: extractCoords(ent),
    day,
    startMinutes,
    durationMinutes,
    time: formatStopTimeWindow(day, startMinutes, durationMinutes, totalDays),
    estimatedCost: parsePriceEstimate(ent, options.budget),
    openingHours: ent.attributes?.hours || ent.attributes?.opening_hours,
    pinned,
    notes: '',
    indoor: isIndoorFriendly(ent),
  }
}

export function recalculateSchedule(
  stops: SmartStop[],
  options: SmartPlannerOptions,
  hub: SmartHub = resolveHub(options.hubId),
): SmartStop[] {
  const totalDays = durationDaysCount(options.duration)
  const baseStart = parseClockMinutes(options.startTime, 7 * 60 + 30)
  let currentDay = 0
  let clock = baseStart
  let prevCoords: [number, number] | null = hub.coords

  return stops.map((stop, idx) => {
    const day = Math.min(totalDays, Math.max(1, stop.day || 1))
    if (day !== currentDay) {
      currentDay = day
      clock = day === 1 ? baseStart : Math.max(7 * 60 + 30, baseStart)
      if (day > 1 && idx > 0 && stops[idx - 1]?.type === 'accommodation' && stops[idx - 1]?.coords) {
        prevCoords = stops[idx - 1]!.coords
      }
    }
    const coords = stop.coords
    const legKm = prevCoords && coords ? haversineKm(prevCoords, coords) : 0
    const leg = estimateLeg(legKm, options.vehicle, options.guests)
    const startMinutes = idx === 0 && day === 1 ? clock + Math.min(20, leg.minutes) : clock + leg.minutes
    const durationMinutes = Math.max(15, stop.durationMinutes || defaultDurationForType(stop.type))
    clock = startMinutes + durationMinutes
    if (coords) prevCoords = coords
    return {
      ...stop,
      day,
      startMinutes,
      durationMinutes,
      time: formatStopTimeWindow(day, startMinutes, durationMinutes, totalDays),
      travelFromPrevKm: leg.km,
      travelFromPrevMin: leg.minutes,
    }
  })
}

export function generateSmartPlan(
  entities: SmartEntityLite[],
  options: SmartPlannerOptions,
  pinnedStops: SmartStop[] = [],
): SmartStop[] {
  const hub = resolveHub(options.hubId)
  const target = targetStopCount(options)
  const totalDays = durationDaysCount(options.duration)
  const usedIds = new Set(pinnedStops.map(s => s.id))
  const pool = entities.filter(e =>
    e.type !== 'place'
    && e.type !== 'facility'
    && e.type !== 'person'
    && e.type !== 'accommodation'
    && !usedIds.has(e.id)
    && extractCoords(e) !== null
    && (!options.vegetarianOnly || isVegetarianFriendly(e)),
  )

  const chosen: SmartStop[] = pinnedStops.map(s => ({ ...s }))
  let anchor: [number, number] = chosen.at(-1)?.coords || hub.coords

  while (chosen.length < target && pool.length > 0) {
    const needFood = (chosen.length === 2 || chosen.length === 5) && !chosen.some(s => ['dish', 'restaurant'].includes(s.type) && chosen.length === 2)
    let bestIdx = 0
    let bestRank = -Infinity

    for (let i = 0; i < pool.length; i++) {
      const c = pool[i]!
      const cCoords = extractCoords(c)!
      const dist = haversineKm(anchor, cCoords)
      const areaBonus = (c.place_area || c.area || '').toLowerCase() === hub.area.toLowerCase() ? 10 : 0
      const foodBonus = needFood && ['dish', 'restaurant'].includes(c.type) ? 25 : 0
      const rank = themeScore(c, options.theme) + areaBonus + foodBonus - dist * 1.4
      if (rank > bestRank) {
        bestRank = rank
        bestIdx = i
      }
    }

    const picked = pool.splice(bestIdx, 1)[0]!
    const day = totalDays === 1 ? 1 : Math.min(totalDays, Math.floor((chosen.length * totalDays) / target) + 1)
    chosen.push(toSmartStop(picked, day, 8 * 60, options, false))
    anchor = extractCoords(picked) || anchor
  }

  if (totalDays >= 2 && options.lodgingId) {
    const stay = entities.find(e => e.id === options.lodgingId)
    if (stay && !chosen.some(s => s.id === stay.id)) {
      const lastDay1 = chosen.reduce((acc, s, i) => (s.day === 1 ? i : acc), -1)
      chosen.splice(lastDay1 + 1, 0, toSmartStop(stay, 1, 20 * 60, options, true))
    }
  }

  return recalculateSchedule(chosen, options, hub)
}

export function findSwapAlternatives(
  targetStop: SmartStop,
  currentStops: SmartStop[],
  entities: SmartEntityLite[],
  mode: 'place' | 'food',
  limit = 6,
): SmartEntityLite[] {
  const used = new Set(currentStops.map(s => s.id))
  const origin = targetStop.coords
  const candidates = entities.filter((e) => {
    if (used.has(e.id) || e.type === 'place' || e.type === 'person') return false
    if (mode === 'food') return e.type === 'dish' || e.type === 'restaurant'
    return e.type !== 'accommodation'
  })
  return candidates
    .sort((a, b) => {
      const sameTypeA = a.type === targetStop.type ? -4 : 0
      const sameTypeB = b.type === targetStop.type ? -4 : 0
      const ca = extractCoords(a)
      const cb = extractCoords(b)
      const da = origin && ca ? haversineKm(origin, ca) : 25
      const db = origin && cb ? haversineKm(origin, cb) : 25
      return (da + sameTypeA) - (db + sameTypeB)
    })
    .slice(0, limit)
}

export function applyRainBackup(
  stops: SmartStop[],
  entities: SmartEntityLite[],
  options: SmartPlannerOptions,
): { stops: SmartStop[]; swappedCount: number } {
  const used = new Set(stops.map(s => s.id))
  let swappedCount = 0
  const next = stops.map((stop) => {
    if (stop.pinned || stop.indoor || ['history', 'restaurant', 'dish', 'accommodation'].includes(stop.type)) {
      return stop
    }
    const replacement = entities
      .filter(e => !used.has(e.id) && isIndoorFriendly(e) && extractCoords(e) !== null)
      .sort((a, b) => {
        const ca = extractCoords(a)!
        const cb = extractCoords(b)!
        const da = stop.coords ? haversineKm(stop.coords, ca) : 20
        const db = stop.coords ? haversineKm(stop.coords, cb) : 20
        return da - db
      })[0]
    if (!replacement) return stop
    used.add(replacement.id)
    swappedCount += 1
    return {
      ...toSmartStop(replacement, stop.day, stop.startMinutes, options, false),
      notes: `Đổi phương án tránh mưa (thay cho ${stop.name})`,
    }
  })
  return { stops: recalculateSchedule(next, options), swappedCount }
}

function parseOpeningRange(raw?: string): [number, number] | null {
  if (!raw) return null
  const low = raw.toLowerCase()
  if (low.includes('cả ngày') || low.includes('24/24') || low.includes('24/7')) return [0, 24 * 60]
  const m = /(\d{1,2})\s*[:h]\s*(\d{0,2})\s*[-–đến]+\s*(\d{1,2})\s*[:h]\s*(\d{0,2})/.exec(low)
  if (!m) return null
  return [Number(m[1]) * 60 + Number(m[2] || 0), Number(m[3]) * 60 + Number(m[4] || 0)]
}

export function computeFeasibility(stops: SmartStop[], options: SmartPlannerOptions): SmartFeasibility {
  const dateObj = options.travelDate ? new Date(`${options.travelDate}T08:00:00+07:00`) : new Date()
  const tide: TideCalculationResult = calculateAstronomicalTide(Number.isNaN(dateObj.getTime()) ? new Date() : dateObj)
  const warnings: string[] = []
  let openMatches = 0
  let checkable = 0

  for (const s of stops) {
    const range = parseOpeningRange(s.openingHours)
    if (!range) continue
    checkable += 1
    if (s.startMinutes >= range[0] && s.startMinutes <= range[1]) openMatches += 1
    else warnings.push(`${s.name} có thể ngoài giờ mở cửa (${s.openingHours}).`)
  }

  const distanceKm = Math.round(stops.reduce((sum, s) => sum + (s.travelFromPrevKm || 0), 0) * 10) / 10
  const hasRiver = stops.some((s) => {
    const t = `${s.name} ${s.place_name || ''}`.toLowerCase()
    return t.includes('cù lao') || t.includes('an bình') || t.includes('cồn ')
  })
  if (hasRiver && tide.tidePhase === 'rong') {
    warnings.push('Kỳ nước rong triều dâng: lưu ý giờ phà bến đò khi qua cù lao.')
  }
  let isLateFinish = false
  for (const s of stops) {
    if (s.startMinutes + s.durationMinutes > 22 * 60) {
      isLateFinish = true
    }
  }
  if (isLateFinish) {
    warnings.push('Lịch trình kéo dài quá 22:00, dễ trễ giờ nghỉ hoặc đóng cửa.')
  }
  if (options.endTime !== 'flexible') {
    const endLimit = parseClockMinutes(options.endTime, 19 * 60)
    const day1Last = stops.filter(s => s.day === 1).at(-1)
    if (day1Last && day1Last.startMinutes + day1Last.durationMinutes > endLimit) {
      warnings.push(`Lịch Ngày 1 kết thúc sau mốc ${options.endTime}.`)
    }
  }

  const openHoursPct = checkable ? Math.round((openMatches / checkable) * 100) : 100
  const score = Math.max(55, Math.min(99, 98 - warnings.length * 7 - (distanceKm > 95 ? 5 : 0)))
  return {
    score,
    openHoursPct,
    distanceKm,
    isLateFinish,
    tideNote: `${tide.tidePhaseLabel} (${tide.waterFlowLabel}): ${tide.folkWisdom}`,
    warnings,
  }
}

export function compactScheduleForEvening(stops: SmartStop[], options: SmartPlannerOptions): SmartStop[] {
  if (!stops.length) return []
  const compactOpts: SmartPlannerOptions = parseClockMinutes(options.startTime, 450) > 8 * 60
    ? { ...options, startTime: '07:30' }
    : options
  const shortened = stops.map(s => ({
    ...s,
    durationMinutes: Math.max(45, Math.min(60, s.durationMinutes - 15)),
  }))
  return recalculateSchedule(shortened, compactOpts)
}

export function computeDaySummaries(stops: SmartStop[]): SmartDaySummary[] {
  const byDay = new Map<number, SmartDaySummary>()
  for (const s of stops) {
    const day = s.day || 1
    const cur = byDay.get(day) || { day, count: 0, km: 0, cost: 0 }
    cur.count += 1
    cur.km = Math.round((cur.km + (s.travelFromPrevKm || 0)) * 10) / 10
    cur.cost += s.estimatedCost || 0
    byDay.set(day, cur)
  }
  return [...byDay.values()].sort((a, b) => a.day - b.day)
}

export function computeTimeBreakdown(stops: SmartStop[]): SmartTimeBreakdown {
  let sightseeingMin = 0
  let foodMin = 0
  let transitMin = 0
  for (const s of stops) {
    if (s.type === 'dish' || s.type === 'restaurant') foodMin += s.durationMinutes || 0
    else if (s.type !== 'accommodation') sightseeingMin += s.durationMinutes || 0
    transitMin += s.travelFromPrevMin || 0
  }
  return {
    sightseeingMin,
    foodMin,
    transitMin,
    totalMin: sightseeingMin + foodMin + transitMin,
  }
}

export function pickQuickNextStop(
  stops: SmartStop[],
  entities: SmartEntityLite[],
  options: SmartPlannerOptions,
): SmartEntityLite | null {
  const used = new Set(stops.map(s => s.id))
  const anchor = stops.at(-1)?.coords || resolveHub(options.hubId).coords
  const candidates = entities.filter(e =>
    e.type !== 'place'
    && e.type !== 'facility'
    && e.type !== 'person'
    && e.type !== 'accommodation'
    && !used.has(e.id)
    && extractCoords(e) !== null
    && (!options.vegetarianOnly || isVegetarianFriendly(e)),
  )
  if (!candidates.length) return null
  return candidates.sort((a, b) => {
    const ca = extractCoords(a)!
    const cb = extractCoords(b)!
    return (haversineKm(anchor, ca) - themeScore(a, options.theme) * 0.15)
      - (haversineKm(anchor, cb) - themeScore(b, options.theme) * 0.15)
  })[0] || null
}

export function computeCostBreakdown(stops: SmartStop[], options: SmartPlannerOptions): SmartCostBreakdown {
  const guests = Math.max(1, options.guests || 1)
  let sightseeing = 0
  let food = 0
  let lodging = 0

  for (const s of stops) {
    if (['dish', 'restaurant'].includes(s.type)) food += s.estimatedCost
    else if (s.type === 'accommodation') lodging += Math.round(s.estimatedCost / Math.min(2, guests))
    else sightseeing += s.estimatedCost
  }

  const totalKm = stops.reduce((sum, s) => sum + (s.travelFromPrevKm || 0), 0)
  const transportTotal = options.vehicle === 'walking' ? 0 : Math.round(totalKm * (options.vehicle === 'car' ? 9_000 : 2_200))
  const transport = Math.round(transportTotal / guests)
  const perGuest = sightseeing + food + transport + lodging
  return { perGuest, totalGroup: perGuest * guests, sightseeing, food, transport, lodging }
}

export function buildPackingChecklist(stops: SmartStop[], options: SmartPlannerOptions): PackingItem[] {
  const items: PackingItem[] = [
    { id: 'cash', label: 'Tiền mặt mệnh giá nhỏ (10k–50k)', reason: 'Tiện trả tiền đò ngang, bến chợ và quán dân dã.', category: 'money' },
    { id: 'sun', label: 'Nón rộng vành và kem chống nắng', reason: 'Thời tiết nắng ấm dọc bờ sông Cổ Chiên, Hàm Luông.', category: 'weather' },
  ]
  const text = stops.map(s => `${s.name} ${s.place_name || ''}`).join(' ').toLowerCase()
  if (stops.some(s => s.type === 'history') || text.includes('chùa') || text.includes('đình') || text.includes('miếu')) {
    items.push({ id: 'temple', label: 'Trang phục lịch sự, kín đáo', reason: 'Phù hợp khi vào đình, chùa Khmer và văn miếu.', category: 'clothing' })
  }
  if (text.includes('cù lao') || text.includes('an bình') || text.includes('cồn') || stops.some(s => s.type === 'nature')) {
    items.push({ id: 'river', label: 'Giày bệt chống trượt và túi chống nước', reason: 'Thuận tiện lên xuống bến đò và đi đường vườn.', category: 'river' })
  }
  if (options.duration === 'two_days' || options.duration === 'three_days') {
    items.push({ id: 'idcard', label: 'CCCD và đồ dùng cá nhân qua đêm', reason: 'Cần khi làm thủ tục nhận phòng homestay/khách sạn.', category: 'stay' })
  }
  return items
}

export function shiftStopTimes(stops: SmartStop[], deltaMinutes: number): SmartStop[] {
  const totalDays = Math.max(1, ...stops.map(s => s.day || 1))
  return stops.map((s) => {
    const startMinutes = Math.max(5 * 60, Math.min(22 * 60, s.startMinutes + deltaMinutes))
    return {
      ...s,
      startMinutes,
      time: formatStopTimeWindow(s.day, startMinutes, s.durationMinutes, totalDays),
    }
  })
}

export function rebaseStopsToNow(stops: SmartStop[], now = new Date()): SmartStop[] {
  if (!stops.length) return []
  const nowMinutes = now.getHours() * 60 + now.getMinutes()
  const delta = nowMinutes - stops[0]!.startMinutes
  return shiftStopTimes(stops, delta)
}

export function toPlanStops(stops: SmartStop[]): PlanStop[] {
  return stops.map(s => ({
    id: s.id,
    name: s.name,
    type: s.type,
    place_name: s.place_name,
    coords: s.coords,
    time: s.time,
    notes: s.notes || '',
  }))
}
