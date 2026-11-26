type UnknownRecord = Record<string, unknown>

export type DetailFetchResolution =
  | { kind: 'not_found' }
  | { kind: 'hidden'; retryable: false }
  | { kind: 'error'; retryable: true }

export type DetailActionContext = {
  family: 'entity' | 'ward'
  id: string
}

export type DetailAction = {
  id: 'directions' | 'call' | 'plan' | 'browse'
  label: string
  href: string
}

export type DetailTrustConflict = {
  label: string
  value: string
  sourceTitle?: string
  updatedLabel?: string
}

type DetailActionEntity = {
  coords?: unknown
  coordinates?: unknown
  phone?: unknown
}

function record(value: unknown): UnknownRecord | null {
  return value && typeof value === 'object' && !Array.isArray(value)
    ? value as UnknownRecord
    : null
}

function trustedDetailValue(error: unknown): string {
  const source = record(error)
  if (!source) return ''
  const response = record(source.response)
  const responseData = record(response?._data)
  const data = record(source.data)
  const detail = responseData?.detail ?? data?.detail
  return typeof detail === 'string' ? detail : ''
}

function statusValue(error: unknown): number | null {
  const source = record(error)
  if (!source) return null
  const response = record(source.response)
  const status = response?.status ?? source.statusCode ?? source.status
  return typeof status === 'number' && Number.isInteger(status) ? status : null
}

export function resolveDetailFetchError(error: unknown): DetailFetchResolution {
  const detail = trustedDetailValue(error)
  const status = statusValue(error)
  if (status === 404 && detail === 'not_found') return { kind: 'not_found' }
  if (detail === 'hidden' || detail === 'private') return { kind: 'hidden', retryable: false }
  return { kind: 'error', retryable: true }
}

function coordinateMember(value: unknown): number | null {
  if (typeof value === 'number') return Number.isFinite(value) ? value : null
  if (typeof value !== 'string' || !value.trim()) return null
  const parsed = Number(value)
  return Number.isFinite(parsed) ? parsed : null
}

function validCoordinates(value: unknown): [number, number] | null {
  if (Array.isArray(value) && value.length === 2) {
    const lat = coordinateMember(value[0])
    const lng = coordinateMember(value[1])
    return lat !== null && lng !== null && Math.abs(lat) <= 90 && Math.abs(lng) <= 180
      ? [lat, lng]
      : null
  }
  const source = record(value)
  if (!source) return null
  return validCoordinates([source.lat, source.lng])
}

const VALID_PHONE_RE = /^\+?[\d\s().-]+$/
const NON_DIGIT_RE = /\D/g
const PHONE_PUNCT_RE = /[\s().-]+/g
const BLANK_LINE_SPLIT_RE = /\n\s*\n/
const WHITESPACE_RE = /\s+/g
const H2_HEADING_RE = /^##\s+(.+)$/
const H3_HEADING_RE = /^###\s+(.+)$/
const REDUNDANT_META_STUB_RE = /^(?:\.+|Sản phẩm OCOP\s*\d?\s*sao\.?|(?:Vé(?: tham quan| vào cửa)?|Vào cửa|Miễn phí|Giá(?: phòng| tham khảo| rẻ| bình dân)?|Giờ(?: mở cửa)?|Mở cửa|Địa chỉ|Liên hệ|Đánh giá)\s*[:0-9A-Za-zÀ-ỹ.,–—/\s()-]*)$/i

function isRedundantRemainderStub(rem: string): boolean {
  if (!rem || rem.length <= 2) return true
  if (rem.length > 65) return false
  return REDUNDANT_META_STUB_RE.test(rem)
}

function normalizeSectionProse(s: unknown): string {
  return String(s ?? '').replace(WHITESPACE_RE, ' ').trim().toLowerCase()
}

function validPhone(value: unknown): string {
  if (typeof value !== 'string') return ''
  const normalized = value.trim()
  if (!normalized || !VALID_PHONE_RE.test(normalized)) return ''
  const digits = normalized.replace(NON_DIGIT_RE, '')
  return digits.length >= 4 && digits.length <= 15 ? normalized.replace(PHONE_PUNCT_RE, '') : ''
}

export function resolveDetailAction(entity: DetailActionEntity, context: DetailActionContext): DetailAction {
  const coords = validCoordinates(entity.coords ?? entity.coordinates)
  if (coords) {
    const params = new URLSearchParams({
      ...(context.family === 'entity' ? { id: context.id } : {}),
      lat: String(coords[0]),
      lng: String(coords[1]),
    })
    return { id: 'directions', label: 'Chỉ đường', href: `/ban-do?${params.toString()}` }
  }

  const phone = validPhone(entity.phone)
  if (phone) return { id: 'call', label: 'Gọi', href: `tel:${phone}` }

  if (context.family === 'ward') {
    return { id: 'browse', label: 'Xem địa điểm trong khu vực', href: '/danh-ba' }
  }
  return {
    id: 'plan',
    label: 'Thêm vào lịch trình',
    href: `/tao-lich-trinh?add=${encodeURIComponent(context.id)}`,
  }
}

export interface DescSection {
  level: 0 | 2 | 3
  heading: string
  paragraphs: string[]
}

export function parseDescriptionSections(description?: string | null, summary?: string | null): DescSection[] {
  if (!description || typeof description !== 'string') return []
  let blocks = description.split(BLANK_LINE_SPLIT_RE).map(b => b.trim()).filter(b => b.length > 0)
  if (summary && blocks.length) {
    const normSummary = normalizeSectionProse(summary)
    const normFirst = normalizeSectionProse(blocks[0])
    if (normFirst === normSummary) {
      blocks = blocks.slice(1)
    } else {
      const trimmedSummary = summary.trim()
      if (trimmedSummary && blocks[0]!.startsWith(trimmedSummary)) {
        const remainder = blocks[0]!.slice(trimmedSummary.length).trim()
        if (remainder && !isRedundantRemainderStub(remainder)) {
          blocks[0] = remainder
        } else {
          blocks = blocks.slice(1)
        }
      }
    }
  }
  if (!blocks.length) return []
  const sections: DescSection[] = []
  let current: DescSection = { level: 0, heading: '', paragraphs: [] }
  for (const block of blocks) {
    const h2 = block.match(H2_HEADING_RE)
    const h3 = block.match(H3_HEADING_RE)
    if (h3) {
      if (current.paragraphs.length || current.heading) sections.push(current)
      current = { level: 3, heading: h3[1] ?? '', paragraphs: [] }
    } else if (h2) {
      if (current.paragraphs.length || current.heading) sections.push(current)
      current = { level: 2, heading: h2[1] ?? '', paragraphs: [] }
    } else {
      current.paragraphs.push(block)
    }
  }
  if (current.paragraphs.length || current.heading) sections.push(current)
  return sections
}

export interface DetailSourceCitation {
  title: string
  url: string
}

export function parseSourceCitations(
  raw: unknown,
  sanitizeUrl: (url: string) => string,
): DetailSourceCitation[] {
  if (!Array.isArray(raw)) return []
  return raw.flatMap((entry) => {
    const item = record(entry)
    if (!item) return []
    const title = typeof item.title === 'string' ? item.title.trim() : ''
    const url = typeof item.url === 'string' ? sanitizeUrl(item.url.trim()) : ''
    return title ? [{ title, url }] : []
  })
}

export interface DetailExtraSection {
  icon: string
  title: string
  text: string
}

type ExtraSectionSpec = {
  key: string
  icon: string
  title: string
  when?: (attrs: UnknownRecord) => boolean
}

const EXTRA_SECTION_SPECS: readonly ExtraSectionSpec[] = [
  { key: 'cultural_notes', icon: 'landmark', title: 'Khảo cứu Văn hóa Thổ nhưỡng' },
  { key: 'visual_narrative', icon: 'camera', title: 'Chỉ dẫn Thị giác Thổ nhưỡng' },
  { key: 'culinary_secrets', icon: 'flame', title: 'Bí quyết Ẩm thực Bản địa' },
  { key: 'stay_experience', icon: 'compass', title: 'Trải nghiệm Lưu trú Bản địa' },
  { key: 'welcome_menu', icon: 'bowl', title: 'Thức quà Đón khách' },
  { key: 'transit_guidance', icon: 'route', title: 'Chỉ dẫn Kết nối & Lộ trình' },
  { key: 'waterway_access', icon: 'route', title: 'Tiếp cận Đường thủy' },
  { key: 'significance', icon: 'landmark', title: 'Ý nghĩa', when: a => Boolean(a.highlight || a.famous_for) },
  { key: 'atmosphere', icon: 'leaf', title: 'Không gian' },
  { key: 'famous_for', icon: 'star', title: 'Điểm đặc trưng', when: a => Boolean(a.highlight) },
  { key: 'note_for_tourists', icon: 'bulb', title: 'Lưu ý cho Du khách' },
]

export function buildDetailExtraSections(attrs?: UnknownRecord | null): DetailExtraSection[] {
  if (!attrs) return []
  const sections: DetailExtraSection[] = []
  for (const spec of EXTRA_SECTION_SPECS) {
    const value = attrs[spec.key]
    if (typeof value !== 'string' || !value) continue
    if (spec.when && !spec.when(attrs)) continue
    sections.push({ icon: spec.icon, title: spec.title, text: value })
  }
  return sections
}
