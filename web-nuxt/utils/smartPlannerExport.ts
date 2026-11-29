import type { LocationQuery } from 'vue-router'
import { downloadItineraryIcs, type ItineraryIcsInput } from '~/utils/itineraryIcal'
import {
  DEFAULT_SMART_OPTIONS,
  type SmartCostBreakdown,
  type SmartPlannerOptions,
  type SmartStop,
} from '~/utils/smartPlannerEngine'

export interface ExportedSmartPlan {
  version: number
  title: string
  options: SmartPlannerOptions
  stops: SmartStop[]
}

export function formatVnd(amount: number): string {
  if (!amount) return 'Miễn phí'
  return `${amount.toLocaleString('vi-VN')}đ`
}

export function formatZaloShareText(
  title: string,
  stops: SmartStop[],
  cost: SmartCostBreakdown,
  options: SmartPlannerOptions,
  shareUrl: string,
): string {
  const lines: string[] = [
    `[LỊCH TRÌNH] ${title || 'Lịch trình tham quan Vĩnh Long'}`,
    `Số khách: ${options.guests} · Phương tiện: ${options.vehicle} · Ngân sách ước tính: ${formatVnd(cost.perGuest)}/khách (${formatVnd(cost.totalGroup)} cả đoàn)`,
    '',
  ]
  stops.forEach((s, idx) => {
    const loc = s.place_name ? ` (${s.place_name})` : ''
    lines.push(`${idx + 1}. [${s.time}] ${s.name}${loc} — ${formatVnd(s.estimatedCost)}`)
  })
  if (shareUrl) {
    lines.push('', `Xem và chỉnh trực tiếp: ${shareUrl}`)
  }
  return lines.join('\n')
}

export function serializePlanToQuery(options: SmartPlannerOptions): Record<string, string> {
  const q: Record<string, string> = {
    duration: options.duration,
    theme: options.theme,
    hub: options.hubId,
    budget: options.budget,
    pace: options.pace,
    start: options.startTime,
    guests: String(options.guests),
    vehicle: options.vehicle,
  }
  if (options.endTime !== 'flexible') q.end = options.endTime
  if (options.travelDate) q.date = options.travelDate
  if (options.lodgingId) q.lodging = options.lodgingId
  if (options.roundTrip) q.roundTrip = '1'
  if (options.vegetarianOnly) q.veg = '1'
  if (options.familyFriendly) q.family = '1'
  return q
}

export function parsePlanFromQuery(query: LocationQuery | Record<string, unknown>): Partial<SmartPlannerOptions> {
  const pick = (k: string): string => {
    const v = (query as Record<string, unknown>)[k]
    return typeof v === 'string' ? v : ''
  }
  const patch: Partial<SmartPlannerOptions> = {}
  const dur = pick('duration')
  if (dur === 'half' || dur === 'day' || dur === 'two_days' || dur === 'three_days') patch.duration = dur
  const theme = pick('theme')
  if (theme === 'balanced' || theme === 'heritage' || theme === 'cuisine' || theme === 'island') patch.theme = theme
  if (pick('hub')) patch.hubId = pick('hub')
  const budget = pick('budget')
  if (budget === 'saving' || budget === 'moderate' || budget === 'comfort') patch.budget = budget
  const pace = pick('pace')
  if (pace === 'relaxed' || pace === 'balanced' || pace === 'packed') patch.pace = pace
  if (pick('start')) patch.startTime = pick('start')
  if (pick('end')) patch.endTime = pick('end')
  if (pick('date')) patch.travelDate = pick('date')
  const g = Number(pick('guests'))
  if (Number.isInteger(g) && g >= 1 && g <= 20) patch.guests = g
  const veh = pick('vehicle')
  if (veh === 'auto' || veh === 'motorbike' || veh === 'car' || veh === 'walking') patch.vehicle = veh
  if (pick('lodging')) patch.lodgingId = pick('lodging')
  if (pick('roundTrip') === '1') patch.roundTrip = true
  if (pick('veg') === '1') patch.vegetarianOnly = true
  if (pick('family') === '1') patch.familyFriendly = true
  return patch
}

export function exportPlanJson(title: string, options: SmartPlannerOptions, stops: SmartStop[]): string {
  const payload: ExportedSmartPlan = { version: 1, title, options, stops }
  return JSON.stringify(payload, null, 2)
}

export function parseImportedPlanJson(rawText: string): ExportedSmartPlan | null {
  try {
    const parsed = JSON.parse(rawText) as Record<string, unknown>
    if (!parsed || typeof parsed !== 'object' || !Array.isArray(parsed.stops)) return null
    const validStops = parsed.stops.filter(
      (s): s is SmartStop => Boolean(s && typeof s === 'object' && typeof (s as SmartStop).id === 'string' && typeof (s as SmartStop).name === 'string'),
    )
    if (!validStops.length) return null
    return {
      version: 1,
      title: typeof parsed.title === 'string' && parsed.title.trim() ? parsed.title.trim() : 'Lịch trình đã nhập',
      options: { ...DEFAULT_SMART_OPTIONS, ...((parsed.options as Partial<SmartPlannerOptions>) || {}) },
      stops: validStops,
    }
  } catch {
    return null
  }
}

export function downloadTextFile(content: string, filename: string, mimeType = 'application/json;charset=utf-8'): boolean {
  if (typeof window === 'undefined' || typeof document === 'undefined' || typeof URL.createObjectURL !== 'function') return false
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
  return true
}

export function downloadSmartPlanIcs(title: string, stops: SmartStop[], travelDate?: string): boolean {
  const input: ItineraryIcsInput = {
    title,
    startDate: travelDate || undefined,
    stops: stops.map(s => ({
      id: s.id,
      name: s.name,
      place_name: s.place_name || s.area,
      time: s.time,
      duration_minutes: s.durationMinutes,
      notes: s.notes,
    })),
  }
  return downloadItineraryIcs(input)
}

export function buildGoogleMapsRouteUrl(stops: SmartStop[], dayFilter = 0): string {
  const scoped = dayFilter > 0 ? stops.filter(s => s.day === dayFilter) : stops
  const pts = scoped.filter(s => Array.isArray(s.coords) && s.coords.length === 2).map(s => `${s.coords![0]},${s.coords![1]}`)
  if (!pts.length) return 'https://www.google.com/maps/search/?api=1&query=Vinh+Long'
  if (pts.length === 1) return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(pts[0]!)}`
  const origin = pts[0]!
  const destination = pts[pts.length - 1]!
  const waypoints = pts.slice(1, -1).join('|')
  const base = `https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(origin)}&destination=${encodeURIComponent(destination)}`
  return waypoints ? `${base}&waypoints=${encodeURIComponent(waypoints)}` : base
}

export function buildInternalMapUrl(stops: SmartStop[], title: string): string {
  const ids = stops.slice(0, 15).map(s => encodeURIComponent(s.id)).join(',')
  if (!ids) return '/ban-do'
  return `/ban-do?stops=${ids}&title=${encodeURIComponent(title || 'Lịch trình Vĩnh Long')}`
}

export function formatOfflineAddressesText(title: string, stops: SmartStop[]): string {
  const lines = [`[NGOẠI TUYẾN] ${title || 'Lịch trình Vĩnh Long'}`]
  stops.forEach((s, i) => {
    const addr = s.address || s.place_name || s.area || 'Vĩnh Long'
    const gps = s.coords ? ` | GPS: ${s.coords[0].toFixed(5)}, ${s.coords[1].toFixed(5)}` : ''
    lines.push(`${i + 1}. [${s.time}] ${s.name} — ${addr}${gps}`)
  })
  return lines.join('\n')
}
