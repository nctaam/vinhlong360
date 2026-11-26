import { PROVINCE_CONFIG, PROVINCE_SITE_URL } from './provinceConfig'

export interface ItineraryIcsStop {
  id?: string
  name: string
  place_name?: string
  place?: string
  time?: string
  duration_minutes?: number
  summary?: string
  note?: string
  notes?: string
}

export interface ItineraryIcsInput {
  id?: string
  title: string
  summary?: string
  startDate?: string
  stops: ItineraryIcsStop[]
}

const DEFAULT_DURATION_MINUTES = 90
const MIN_DURATION_MINUTES = 15
const MAX_DURATION_MINUTES = 480
const FALLBACK_START_MINUTES = 8 * 60
const VN_OFFSET_MS = 7 * 60 * 60 * 1000

const PERIOD_MINUTES: ReadonlyArray<readonly [string, number]> = [
  ['sáng sớm', 6 * 60],
  ['bình minh', 5 * 60 + 30],
  ['giữa sáng', 9 * 60],
  ['sáng', 8 * 60],
  ['trưa', 11 * 60 + 30],
  ['xế chiều', 15 * 60 + 30],
  ['chiều', 14 * 60],
  ['hoàng hôn', 17 * 60 + 30],
  ['tối', 19 * 60],
  ['đêm', 20 * 60 + 30],
]

/** Escape text per RFC 5545 §3.3.11 (backslash, semicolon, comma, newline). */
export function escapeIcsText(value?: string | null): string {
  return String(value ?? '')
    .replace(/\\/g, '\\\\')
    .replace(/;/g, '\\;')
    .replace(/,/g, '\\,')
    .replace(/\r?\n/g, '\\n')
}

function slugifyIcsId(value?: string | null): string {
  const normalized = String(value ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
  return normalized || 'lich-trinh'
}

/**
 * Parse Vietnamese itinerary stop time labels ("Ngày 2 – 08:30", "14h15", "Sáng sớm")
 * into a 0-based day offset and minutes from midnight, falling back to 90-min slots from 08:00.
 */
export function parseItineraryStopSlot(
  timeStr?: string,
  fallbackIndex = 0,
): { dayOffset: number; startMinutes: number; explicitClock: boolean } {
  const raw = String(timeStr ?? '').trim()
  const lower = raw.toLowerCase()

  let dayOffset = 0
  const dayMatch = /(?:ngày|day)\s*(\d+)/i.exec(lower)
  if (dayMatch) {
    dayOffset = Math.max(0, Number(dayMatch[1]) - 1)
  }

  const tail = lower.includes('–')
    ? (lower.split('–').pop() ?? lower).trim()
    : (lower.includes('-') ? (lower.split('-').pop() ?? lower).trim() : lower)

  const clockMatch = /(\d{1,2})\s*[:h]\s*(\d{1,2})?/i.exec(tail)
  if (clockMatch) {
    const hour = Number(clockMatch[1])
    const minute = clockMatch[2] ? Number(clockMatch[2]) : 0
    if (hour >= 0 && hour <= 23 && minute >= 0 && minute <= 59) {
      return { dayOffset, startMinutes: hour * 60 + minute, explicitClock: true }
    }
  }

  for (const [label, mins] of PERIOD_MINUTES) {
    if (tail.includes(label) || lower.includes(label)) {
      return { dayOffset, startMinutes: mins, explicitClock: true }
    }
  }

  const totalMinutes = FALLBACK_START_MINUTES + Math.max(0, fallbackIndex) * DEFAULT_DURATION_MINUTES
  return {
    dayOffset: dayOffset + Math.floor(totalMinutes / 1440),
    startMinutes: totalMinutes % 1440,
    explicitClock: false,
  }
}

function parseStartDateUtcMidnight(startDate: string | undefined, now: Date): Date {
  const m = /^(\d{4})-?(\d{2})-?(\d{2})/.exec(String(startDate ?? '').trim())
  if (m) {
    const [y, mo, d] = [Number(m[1]), Number(m[2]), Number(m[3])]
    const candidate = new Date(Date.UTC(y, mo - 1, d))
    if (
      candidate.getUTCFullYear() === y
      && candidate.getUTCMonth() === mo - 1
      && candidate.getUTCDate() === d
    ) {
      return candidate
    }
  }
  const vnNow = new Date(now.getTime() + VN_OFFSET_MS)
  return new Date(Date.UTC(vnNow.getUTCFullYear(), vnNow.getUTCMonth(), vnNow.getUTCDate()))
}

function formatIcsLocalDateTime(baseDayUtc: Date, dayOffset: number, minutesFromMidnight: number): string {
  const totalDayOffset = dayOffset + Math.floor(minutesFromMidnight / 1440)
  const mins = ((minutesFromMidnight % 1440) + 1440) % 1440
  const d = new Date(baseDayUtc.getTime() + totalDayOffset * 86_400_000)
  const hh = String(Math.floor(mins / 60)).padStart(2, '0')
  const mm = String(mins % 60).padStart(2, '0')
  return (
    String(d.getUTCFullYear()).padStart(4, '0')
    + String(d.getUTCMonth() + 1).padStart(2, '0')
    + String(d.getUTCDate()).padStart(2, '0')
    + 'T'
    + hh
    + mm
    + '00'
  )
}

function formatIcsUtcStamp(now: Date): string {
  return (
    String(now.getUTCFullYear()).padStart(4, '0')
    + String(now.getUTCMonth() + 1).padStart(2, '0')
    + String(now.getUTCDate()).padStart(2, '0')
    + 'T'
    + String(now.getUTCHours()).padStart(2, '0')
    + String(now.getUTCMinutes()).padStart(2, '0')
    + String(now.getUTCSeconds()).padStart(2, '0')
    + 'Z'
  )
}

function clampDurationMinutes(value?: number): number {
  const n = Number(value)
  if (!Number.isFinite(n) || n <= 0) return DEFAULT_DURATION_MINUTES
  return Math.min(MAX_DURATION_MINUTES, Math.max(MIN_DURATION_MINUTES, Math.round(n)))
}

/**
 * Build an RFC 5545 VCALENDAR string with Asia/Ho_Chi_Minh VEVENT slots for each stop.
 * Returns empty string when there are no stops.
 */
export function buildItineraryIcs(input: ItineraryIcsInput, now: Date = new Date()): string {
  const stops = Array.isArray(input?.stops) ? input.stops : []
  if (!stops.length) return ''

  const domain = PROVINCE_CONFIG.identity.domain
  const fallbackLocation = PROVINCE_CONFIG.identity.provinceFullName
  const calendarSlug = slugifyIcsId(input.id || input.title)
  const dtStamp = formatIcsUtcStamp(now)
  const baseDay = parseStartDateUtcMidnight(input.startDate, now)
  const eventUrl = input.id
    ? `${PROVINCE_SITE_URL}/lich-trinh/${encodeURIComponent(input.id)}`
    : PROVINCE_SITE_URL

  const lines: string[] = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    `PRODID:-//${domain}//Itinerary//VI`,
    'CALSCALE:GREGORIAN',
    'METHOD:PUBLISH',
    `X-WR-CALNAME:${escapeIcsText(input.title || 'Lịch trình tham quan')}`,
    'X-WR-TIMEZONE:Asia/Ho_Chi_Minh',
  ]

  let lastDayOffset = 0
  let lastEndMinutes = -1

  stops.forEach((stop, idx) => {
    const slot = parseItineraryStopSlot(stop?.time, idx)
    let dayOffset = slot.dayOffset
    let startMinutes = slot.startMinutes

    if (!slot.explicitClock && dayOffset === lastDayOffset && lastEndMinutes >= 0 && startMinutes < lastEndMinutes) {
      startMinutes = lastEndMinutes
    } else if (slot.explicitClock && idx > 0 && dayOffset === lastDayOffset && startMinutes === lastEndMinutes) {
      // Keep explicit consecutive times cleanly sequential.
      startMinutes = slot.startMinutes
    }

    const duration = clampDurationMinutes(stop?.duration_minutes)
    const endMinutes = startMinutes + duration

    const dtStart = formatIcsLocalDateTime(baseDay, dayOffset, startMinutes)
    const dtEnd = formatIcsLocalDateTime(baseDay, dayOffset, endMinutes)

    lastDayOffset = dayOffset + Math.floor(endMinutes / 1440)
    lastEndMinutes = endMinutes % 1440

    const stopName = String(stop?.name || `Điểm dừng ${idx + 1}`).trim()
    const location = String(stop?.place_name || stop?.place || fallbackLocation).trim()
    const descParts = [stop?.note || stop?.notes || stop?.summary || input.summary || ''].filter(Boolean)

    lines.push(
      'BEGIN:VEVENT',
      `UID:${calendarSlug}-stop-${idx + 1}@${domain}`,
      `DTSTAMP:${dtStamp}`,
      `DTSTART;TZID=Asia/Ho_Chi_Minh:${dtStart}`,
      `DTEND;TZID=Asia/Ho_Chi_Minh:${dtEnd}`,
      `SUMMARY:${escapeIcsText(`${idx + 1}. ${stopName}`)}`,
      `LOCATION:${escapeIcsText(location)}`,
      `DESCRIPTION:${escapeIcsText(descParts.join('\n').slice(0, 500))}`,
      `URL:${eventUrl}`,
      'SEQUENCE:0',
      'END:VEVENT',
    )
  })

  lines.push('END:VCALENDAR')
  return lines.join('\r\n') + '\r\n'
}

/** Generate and download a `.ics` file for an itinerary in browser environments. */
export function downloadItineraryIcs(input: ItineraryIcsInput, filename?: string): boolean {
  const ics = buildItineraryIcs(input)
  if (!ics) return false
  if (typeof window === 'undefined' || typeof document === 'undefined' || typeof URL === 'undefined' || typeof URL.createObjectURL !== 'function') {
    return false
  }
  const safeName = (filename || `${slugifyIcsId(input.id || input.title)}.ics`).replace(/[^a-zA-Z0-9._-]+/g, '-')
  const blob = new Blob([ics], { type: 'text/calendar;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = safeName.endsWith('.ics') ? safeName : `${safeName}.ics`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
  return true
}
