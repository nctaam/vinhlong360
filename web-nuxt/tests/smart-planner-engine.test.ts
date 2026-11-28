import { describe, expect, it } from 'vitest'
import {
  applyRainBackup,
  buildPackingChecklist,
  compactScheduleForEvening,
  computeCostBreakdown,
  computeDaySummaries,
  computeFeasibility,
  computeTimeBreakdown,
  DEFAULT_SMART_OPTIONS,
  findSwapAlternatives,
  generateSmartPlan,
  getSmartStartHubs,
  pickQuickNextStop,
  recalculateSchedule,
  shiftStopTimes,
  SMART_PLANNER_PRESETS,
  type SmartEntityLite,
} from '../utils/smartPlannerEngine'
import {
  buildGoogleMapsRouteUrl,
  buildInternalMapUrl,
  exportPlanJson,
  formatOfflineAddressesText,
  formatZaloShareText,
  parseImportedPlanJson,
  parsePlanFromQuery,
  serializePlanToQuery,
} from '../utils/smartPlannerExport'
import { renderQrSvg } from '../server/utils/qrSvg'

const SAMPLE_ENTITIES: SmartEntityLite[] = [
  { id: 'van-thanh-mieu', name: 'Văn Thánh Miếu Vĩnh Long', type: 'history', place_area: 'Vĩnh Long', place_name: 'Phường Phước Hậu', coords: [10.246, 105.974], attributes: { hours: '07:00-17:00', admission: 'Miễn phí' } },
  { id: 'bao-tang-vinh-long', name: 'Bảo tàng Vĩnh Long', type: 'attraction', place_area: 'Vĩnh Long', place_name: 'Phường Long Châu', coords: [10.257, 105.971], attributes: { hours: '07:30-17:00', admission: 'Miễn phí' } },
  { id: 'chua-tien-chau-tien-chau-tu', name: 'Chùa Tiên Châu', type: 'history', place_area: 'Vĩnh Long', place_name: 'Xã An Bình', coords: [10.261, 105.982], attributes: { hours: '06:00-18:00' } },
  { id: 'cu-lao-an-binh', name: 'Cù lao An Bình', type: 'nature', place_area: 'Vĩnh Long', place_name: 'Xã An Bình', coords: [10.278, 105.994] },
  { id: 'khu-du-lich-vinh-sang', name: 'Khu du lịch Vinh Sang', type: 'attraction', place_area: 'Vĩnh Long', place_name: 'Xã An Bình', coords: [10.281, 105.999], attributes: { admission: '80.000đ' } },
  { id: 'lo-gach-mang-thit', name: 'Lò gạch Mang Thít', type: 'attraction', place_area: 'Vĩnh Long', place_name: 'Xã Nhơn Phú', coords: [10.175, 106.077] },
  { id: 'ca-tai-tuong-chien-xu', name: 'Cá tai tượng chiên xù', type: 'dish', place_area: 'Vĩnh Long', place_name: 'Phường Long Châu', coords: [10.254, 105.972], attributes: { price_range: '150.000-220.000đ' } },
  { id: 'nha-hang-phuong-thuy', name: 'Nhà hàng Phương Thủy', type: 'restaurant', place_area: 'Vĩnh Long', place_name: 'Phường Long Châu', coords: [10.258, 105.971], attributes: { price_range: '80.000-250.000đ' } },
  { id: 'bun-mam-vinh-long', name: 'Bún mắm Vĩnh Long', type: 'dish', place_area: 'Vĩnh Long', place_name: 'Phường Long Châu', coords: [10.251, 105.969], attributes: { price_range: '45.000đ' } },
  { id: 'homestay-ut-trinh', name: 'Homestay Út Trinh', type: 'accommodation', place_area: 'Vĩnh Long', place_name: 'Xã An Bình', coords: [10.275, 105.991], attributes: { price_range: '650.000đ' } },
]

describe('smartPlannerEngine & smartPlannerExport', () => {
  it('provides 6 presets and start hubs dynamically without error', () => {
    expect(SMART_PLANNER_PRESETS).toHaveLength(6)
    expect(getSmartStartHubs().length).toBeGreaterThanOrEqual(2)
  })

  it('generates a multi-stop timed itinerary with pinned stops preserved', () => {
    const firstPass = generateSmartPlan(SAMPLE_ENTITIES, { ...DEFAULT_SMART_OPTIONS, duration: 'day' })
    expect(firstPass.length).toBeGreaterThanOrEqual(4)
    expect(firstPass[0]?.time).toMatch(/^\d{2}:\d{2} - \d{2}:\d{2}$/)

    const pinned = [{ ...firstPass[0]!, pinned: true }]
    const secondPass = generateSmartPlan(SAMPLE_ENTITIES, { ...DEFAULT_SMART_OPTIONS, duration: 'two_days', lodgingId: 'homestay-ut-trinh' }, pinned)
    expect(secondPass.some(s => s.id === pinned[0]!.id && s.pinned)).toBe(true)
    expect(secondPass.some(s => s.id === 'homestay-ut-trinh')).toBe(true)
    expect(secondPass.some(s => s.day === 2)).toBe(true)
  })

  it('finds swap alternatives and switches outdoor stops for rain backup', () => {
    const plan = generateSmartPlan(SAMPLE_ENTITIES, { ...DEFAULT_SMART_OPTIONS, theme: 'island', duration: 'day' })
    const alts = findSwapAlternatives(plan[0]!, plan, SAMPLE_ENTITIES, 'place')
    expect(alts.length).toBeGreaterThan(0)
    expect(alts.every(a => !plan.some(p => p.id === a.id))).toBe(true)

    const rain = applyRainBackup(plan, SAMPLE_ENTITIES, DEFAULT_SMART_OPTIONS)
    expect(rain.stops.length).toBe(plan.length)
  })

  it('computes feasibility, cost breakdown, packing checklist, and shifts schedule', () => {
    const plan = recalculateSchedule(
      generateSmartPlan(SAMPLE_ENTITIES, { ...DEFAULT_SMART_OPTIONS, duration: 'two_days', guests: 4 }),
      { ...DEFAULT_SMART_OPTIONS, duration: 'two_days', guests: 4 },
    )
    const feas = computeFeasibility(plan, { ...DEFAULT_SMART_OPTIONS, duration: 'two_days', guests: 4 })
    expect(feas.score).toBeGreaterThanOrEqual(55)
    expect(feas.tideNote).toBeTruthy()

    const cost = computeCostBreakdown(plan, { ...DEFAULT_SMART_OPTIONS, duration: 'two_days', guests: 4 })
    expect(cost.totalGroup).toBe(cost.perGuest * 4)

    const packing = buildPackingChecklist(plan, { ...DEFAULT_SMART_OPTIONS, duration: 'two_days' })
    expect(packing.some(p => p.id === 'idcard')).toBe(true)

    const shifted = shiftStopTimes(plan, 30)
    expect(shifted[0]!.startMinutes).toBe(plan[0]!.startMinutes + 30)
  })

  it('round-trips URL query params, JSON export/import, Zalo text, and Google Maps link', () => {
    const opts = { ...DEFAULT_SMART_OPTIONS, duration: 'two_days' as const, theme: 'heritage' as const, guests: 4, vegetarianOnly: true }
    const q = serializePlanToQuery(opts)
    const parsedOpts = parsePlanFromQuery(q)
    expect(parsedOpts.duration).toBe('two_days')
    expect(parsedOpts.theme).toBe('heritage')
    expect(parsedOpts.guests).toBe(4)
    expect(parsedOpts.vegetarianOnly).toBe(true)

    const plan = generateSmartPlan(SAMPLE_ENTITIES, opts)
    const json = exportPlanJson('Chuyến đi thử nghiệm', opts, plan)
    const reimported = parseImportedPlanJson(json)
    expect(reimported?.title).toBe('Chuyến đi thử nghiệm')
    expect(reimported?.stops.length).toBe(plan.length)
    expect(parseImportedPlanJson('bad-json')).toBeNull()

    const cost = computeCostBreakdown(plan, opts)
    const zalo = formatZaloShareText('Chuyến đi thử nghiệm', plan, cost, opts, 'https://vinhlong360.vn/lich-trinh')
    expect(zalo).toContain('[LỊCH TRÌNH] Chuyến đi thử nghiệm')
    expect(buildGoogleMapsRouteUrl(plan)).toContain('https://www.google.com/maps/dir/')
    expect(buildGoogleMapsRouteUrl(plan, 1)).toContain('https://www.google.com/maps/')
    expect(buildInternalMapUrl(plan, 'Chuyến đi')).toContain('/ban-do?stops=')
    expect(formatOfflineAddressesText('Chuyến đi', plan)).toContain('[NGOẠI TUYẾN]')
  })

  it('computes day summaries, time breakdown, compacts late evening schedules, quick-adds, and renders deterministic QR SVG', () => {
    const lateOpts = { ...DEFAULT_SMART_OPTIONS, duration: 'day' as const, startTime: '16:30' }
    const latePlan = generateSmartPlan(SAMPLE_ENTITIES, lateOpts)
    expect(computeFeasibility(latePlan, lateOpts).isLateFinish).toBe(true)

    const compacted = compactScheduleForEvening(latePlan, lateOpts)
    expect(compacted.length).toBe(latePlan.length)
    expect(compacted.every(s => s.durationMinutes >= 45)).toBe(true)

    const summaries = computeDaySummaries(latePlan)
    expect(summaries.length).toBe(1)
    expect(summaries[0]!.count).toBe(latePlan.length)

    const tb = computeTimeBreakdown(latePlan)
    expect(tb.totalMin).toBeGreaterThan(0)
    expect(pickQuickNextStop(latePlan, SAMPLE_ENTITIES, lateOpts)).not.toBeNull()

    const svg1 = renderQrSvg('https://vinhlong360.vn/lich-trinh?duration=day')
    const svg2 = renderQrSvg('https://vinhlong360.vn/lich-trinh?duration=day')
    expect(svg1).toBe(svg2)
    expect(svg1).toContain('<svg ')
    expect(svg1).toContain('viewBox="0 0 ')
    expect(() => renderQrSvg('')).toThrow()
    expect(() => renderQrSvg('x'.repeat(360))).toThrow()
  })
})
