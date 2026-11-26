// @vitest-environment node
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it, vi } from 'vitest'
import {
  buildItineraryIcs,
  downloadItineraryIcs,
  escapeIcsText,
  parseItineraryStopSlot,
} from '../utils/itineraryIcal'
import { PROVINCE_CONFIG } from '../utils/provinceConfig'

const appRoot = resolve(import.meta.dirname, '..')

function veventBlocks(ics: string): string[][] {
  const lines = ics.split('\r\n')
  const blocks: string[][] = []
  let current: string[] | null = null
  for (const line of lines) {
    if (line === 'BEGIN:VEVENT') { current = []; continue }
    if (line === 'END:VEVENT') { if (current) blocks.push(current); current = null; continue }
    if (current) current.push(line)
  }
  return blocks
}

function prop(block: string[], key: string): string | undefined {
  const hit = block.find(line => (line.split(':')[0] ?? '').split(';')[0] === key)
  return hit === undefined ? undefined : hit.slice(hit.indexOf(':') + 1)
}

describe('itineraryIcal — RFC 5545 itinerary calendar export', () => {
  it('returns empty string and does not download when itinerary has no stops', () => {
    expect(buildItineraryIcs({ title: 'Trống', stops: [] })).toBe('')
    expect(downloadItineraryIcs({ title: 'Trống', stops: [] })).toBe(false)
  })

  it('escapes RFC 5545 text delimiters cleanly', () => {
    expect(escapeIcsText('A, B; C\\D\nE')).toBe('A\\, B\\; C\\\\D\\nE')
  })

  it('parses Vietnamese multi-day, clock, period, and sequential fallback slots', () => {
    expect(parseItineraryStopSlot('07:30', 0)).toEqual({
      dayOffset: 0,
      startMinutes: 7 * 60 + 30,
      explicitClock: true,
    })
    expect(parseItineraryStopSlot('Ngày 2 – 14h15', 1)).toEqual({
      dayOffset: 1,
      startMinutes: 14 * 60 + 15,
      explicitClock: true,
    })
    expect(parseItineraryStopSlot('Hoàng hôn', 2)).toEqual({
      dayOffset: 0,
      startMinutes: 17 * 60 + 30,
      explicitClock: true,
    })
    expect(parseItineraryStopSlot('', 2)).toEqual({
      dayOffset: 0,
      startMinutes: 11 * 60,
      explicitClock: false,
    })
  })

  it('builds valid CRLF-terminated VCALENDAR with PROVINCE_CONFIG domain and monotonic DTEND > DTSTART', () => {
    const ics = buildItineraryIcs({
      id: 'kham-pha-cu-lao',
      title: 'Khám phá Cù lao, 1 ngày; Sông Cổ Chiên',
      startDate: '2026-04-30',
      stops: [
        {
          id: 'cho-noi',
          name: 'Chợ sớm',
          place_name: 'Phường Long Châu',
          time: 'Sáng sớm',
          duration_minutes: 60,
          note: 'Đi sớm trước nắng, mang nón',
        },
        {
          id: 'vuon-trai-cay',
          name: 'Vườn cây ăn trái',
          note: 'Ăn trưa tại nhà vườn; nghỉ ngơi',
        },
        {
          id: 'homestay-ngay-2',
          name: 'Chèo xuồng ngày 2',
          time: 'Ngày 2 – 08:15',
          duration_minutes: 120,
        },
      ],
    }, new Date('2026-04-20T03:04:05Z'))

    expect(ics.endsWith('\r\n')).toBe(true)
    const lines = ics.split('\r\n')
    expect(lines).toContain('BEGIN:VCALENDAR')
    expect(lines).toContain('VERSION:2.0')
    expect(lines).toContain(`PRODID:-//${PROVINCE_CONFIG.identity.domain}//Itinerary//VI`)
    expect(lines).toContain('X-WR-TIMEZONE:Asia/Ho_Chi_Minh')
    expect(lines).toContain('X-WR-CALNAME:Khám phá Cù lao\\, 1 ngày\\; Sông Cổ Chiên')
    expect(lines).toContain('END:VCALENDAR')

    const blocks = veventBlocks(ics)
    expect(blocks).toHaveLength(3)

    // Stop 1: 06:00 -> 07:00
    expect(prop(blocks[0]!, 'UID')).toBe(`kham-pha-cu-lao-stop-1@${PROVINCE_CONFIG.identity.domain}`)
    expect(prop(blocks[0]!, 'DTSTART')).toBe('20260430T060000')
    expect(prop(blocks[0]!, 'DTEND')).toBe('20260430T070000')
    expect(prop(blocks[0]!, 'LOCATION')).toBe('Phường Long Châu')
    expect(prop(blocks[0]!, 'DESCRIPTION')).toBe('Đi sớm trước nắng\\, mang nón')

    // Stop 2: sequential fallback 09:30 -> 11:00 (90 min)
    expect(prop(blocks[1]!, 'DTSTART')).toBe('20260430T093000')
    expect(prop(blocks[1]!, 'DTEND')).toBe('20260430T110000')

    // Stop 3: Ngày 2 – 08:15 -> 2026-05-01 (across April 30 month boundary)
    expect(prop(blocks[2]!, 'DTSTART')).toBe('20260501T081500')
    expect(prop(blocks[2]!, 'DTEND')).toBe('20260501T101500')
  })

  it('guarantees DTEND > DTSTART across every stop even when untimed stops follow early stops', () => {
    const ics = buildItineraryIcs({
      id: 'tour-dem',
      title: 'Hành trình',
      startDate: '2026-12-31',
      stops: [
        { name: 'Điểm 1', time: '09:00', duration_minutes: 90 },
        { name: 'Điểm 2' },
        { name: 'Điểm 3', time: '23:30', duration_minutes: 90 },
      ],
    }, new Date('2026-12-01T00:00:00Z'))

    const blocks = veventBlocks(ics)
    expect(blocks).toHaveLength(3)
    expect(prop(blocks[0]!, 'DTSTART')).toBe('20261231T090000')
    expect(prop(blocks[0]!, 'DTEND')).toBe('20261231T103000')
    // Untimed stop 2 had raw fallback 09:30 < 10:30, so pushed monotonically to 10:30..12:00
    expect(prop(blocks[1]!, 'DTSTART')).toBe('20261231T103000')
    expect(prop(blocks[1]!, 'DTEND')).toBe('20261231T120000')
    // Stop 3 crosses midnight into next year cleanly
    expect(prop(blocks[2]!, 'DTSTART')).toBe('20261231T233000')
    expect(prop(blocks[2]!, 'DTEND')).toBe('20270101T010000')
  })

  it('triggers a text/calendar Blob download in browser environments', () => {
    const click = vi.fn()
    const appendChild = vi.fn()
    const removeChild = vi.fn()
    const link = { href: '', download: '', click }
    const createObjectURL = vi.fn(() => 'blob:mock-ics')
    const revokeObjectURL = vi.fn()

    vi.stubGlobal('window', {})
    vi.stubGlobal('document', {
      createElement: vi.fn(() => link),
      body: { appendChild, removeChild },
    })
    vi.stubGlobal('URL', { createObjectURL, revokeObjectURL })

    try {
      const ok = downloadItineraryIcs({
        id: 'tuyen-1',
        title: 'Tuyến mẫu',
        stops: [{ name: 'Chùa cổ' }],
      })
      expect(ok).toBe(true)
      expect(createObjectURL).toHaveBeenCalledTimes(1)
      expect(link.download).toBe('tuyen-1.ics')
      expect(click).toHaveBeenCalledTimes(1)
      expect(revokeObjectURL).toHaveBeenCalledWith('blob:mock-ics')
    } finally {
      vi.unstubAllGlobals()
    }
  })

  it('is wired into both itinerary detail and planner pages with accessible button labels', () => {
    const detailSrc = readFileSync(resolve(appRoot, 'pages/lich-trinh/[id].vue'), 'utf8')
    const plannerSrc = readFileSync(resolve(appRoot, 'pages/tao-lich-trinh.vue'), 'utf8')

    expect(detailSrc).toContain('downloadItineraryIcs')
    expect(detailSrc).toContain('aria-label="Tải lịch trình định dạng lịch (.ics)"')
    expect(detailSrc).toContain('Tải lịch (.ics)')

    expect(plannerSrc).toContain('downloadItineraryIcs')
    expect(plannerSrc).toContain('aria-label="Tải lịch trình định dạng lịch (.ics)"')
    expect(plannerSrc).toContain('Tải lịch (.ics)')
  })
})
