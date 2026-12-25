// Turns attributes already present on an entity into a one-line STORY HOOK + a dateline
// eyebrow. No backend/schema change — pure re-sequencing of existing fields.
// Fallback chain (narrative §1): attributes.hook → attributes.highlight →
// famous_for / signature_dish → first sentence of description → summary.
import { AREA_META } from '~/composables/useConstants'

const PROVENANCE_TYPES = new Set(['product', 'craft_village'])

/** Strip raw Markdown syntax (## headings, **bold**, *italic*, ![img](url), [label](url), blockquotes, bullets) for plain-text card teasers. */
function stripMarkdown(s: string): string {
  return (s || '')
    .replace(/\r\n?/g, '\n')
    .replace(/^\s*#{1,6}\s+/gm, '')
    .replace(/^\s*>\s?/gm, '')
    .replace(/^\s*[-*+]\s+/gm, '')
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/(\*\*|__)(.+?)\1/g, '$2')
    .replace(/(^|[^\w])\*([^*\n]+)\*(?!\w)/g, '$1$2')
    .replace(/(^|[^\w])_([^_\n]+)_(?!\w)/g, '$1$2')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\n+/g, ' ')
    .replace(/\s{2,}/g, ' ')
    .trim()
}

const VI_ABBREV_RE = /(?:^|[\s,(])(?:TP|P|Q|TX|TT|ThS|TS|PGS|GS|KCN|CCN|QL|ĐT|TL)$/i

function firstSentence(s: string): string {
  const lines = (s || '').replace(/\r\n?/g, '\n').split('\n').map(l => l.trim()).filter(Boolean)
  // Skip standalone Markdown heading lines ("## Vị trí tại...") and horizontal rules ("---") when body prose follows
  const proseLine = lines.find(l => !/^#{1,6}\s+/.test(l) && !/^([-*_])\1{2,}$/.test(l)) || lines[0] || ''
  const t = stripMarkdown(proseLine)
  if (!t) return ''
  for (let i = 0; i < t.length; i++) {
    const ch = t[i]
    if ((ch === '.' || ch === '!' || ch === '?' || ch === '…') && (i + 1 >= t.length || /\s/.test(t[i + 1]!))) {
      if (ch === '.' && VI_ABBREV_RE.test(t.slice(Math.max(0, i - 8), i))) continue
      return t.slice(0, i + 1).trim()
    }
  }
  return t.trim()
}

function isNoisyProse(s: string, entityName = ''): boolean {
  if (!s) return true
  const lower = s.toLowerCase()
  const nameLower = entityName.trim().toLowerCase()
  return (
    lower.includes('được dữ liệu địa bàn ghi nhận')
    || /\(theo\s+/i.test(s)
    || /\([^)]{70,}\)/.test(s)
    || /\bphường\s+\d+\b/i.test(s)
    || /\bhuyện\s+/i.test(s)
    || /\bTP\.\s+/i.test(s)
    || s.length > 180
    || (Boolean(nameLower) && lower.startsWith(`${nameLower} gắn với`))
  )
}

/**
 * Normalize em-dash (—) and spaced en-dash between letters ( – ) in display prose
 * without touching database content. Preserves numeric/date/time/month ranges
 * such as "1990–2000", "T5–T7", "8:00–17:00", "3–5 sao", "2-3 ngày".
 */
export function sanitizeDisplayProse(text: string): string {
  if (!text || typeof text !== 'string') return ''
  return text
    .replace(/^([^.,;!?]{2,36})\s+—\s+/, '$1: ')
    .replace(/\s+—\s+/g, ', ')
    .replace(/(?<=[A-Za-zÀ-ỹ])—(?=[A-Za-zÀ-ỹ])/g, ', ')
    .replace(/(?<=[A-Za-zÀ-ỹ])\s+–\s+(?=[A-Za-zÀ-ỹ])/g, ', ')
    .replace(/\s{2,}/g, ' ')
    .trim()
}

function cleanNarrativePhrase(s: string): string {
  return sanitizeDisplayProse(
    s
      .replace(/,?\s*được dữ liệu địa bàn ghi nhận\s*/gi, ' ')
      .replace(/\s{2,}/g, ' ')
      .trim(),
  )
}

function capitalizeLeading(s: string): string {
  if (!s) return ''
  return s.charAt(0).toUpperCase() + s.slice(1)
}

// Many auto-imported summaries are literally "{name} — {address}". The name already
// shows as the card <h3>, so drop a leading, full-name + separator prefix to avoid the echo.
function stripLeadingName(teaser: string, name: string): string {
  const nm = (name || '').trim()
  if (!nm || teaser.length <= nm.length) return teaser
  const esc = nm.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  let out = teaser
    .replace(new RegExp('^' + esc + '\\s*[—:·-]\\s*', 'i'), '')
    .replace(new RegExp('^' + esc + '\\s+là\\s+', 'i'), '')
    .replace(new RegExp('^' + esc + '\\s+(?=(?:nằm|tọa lạc|thuộc|chảy|có|giữ|được|gắn)(?:\\s|$))', 'i'), '')
    .trim()
  if (/^là\s+/i.test(out)) {
    out = out.replace(/^là\s+/i, '').trim()
  }
  if (!out) return teaser
  return capitalizeLeading(out)
}

/** One-line story hook. '' when nothing usable. Provenance-prefixed for product/craft_village by default. */
export function entityStoryTeaser(
  entity: Record<string, any>,
  options: { includeProvenancePrefix?: boolean } = {},
): string {
  const a = entity?.attributes || {}
  const entityName = (entity?.name || '').toString().trim()
  const rawHook = a.hook || a.highlight || a.famous_for || a.signature_dish || ''
  let teaser = cleanNarrativePhrase(stripMarkdown((Array.isArray(rawHook) ? rawHook[0] || '' : rawHook).toString()))
  if (entityName && teaser.toLowerCase() === entityName.toLowerCase()) teaser = ''
  const cleanSummary = cleanNarrativePhrase(stripMarkdown((entity?.summary || '').toString()))
  if (!teaser) {
    const descFirst = cleanNarrativePhrase(firstSentence(entity?.description || ''))
    teaser = (!descFirst || (isNoisyProse(descFirst, entityName) && cleanSummary && !isNoisyProse(cleanSummary, entityName)))
      ? cleanSummary
      : descFirst
  }
  if (!teaser) teaser = cleanSummary
  if (!teaser) return ''
  teaser = stripLeadingName(teaser, entityName)
  if (entityName && teaser.toLowerCase() === entityName.toLowerCase()) return ''
  // provenance-first (place before price/anything): prefix maker/place if requested and not already named
  if (options.includeProvenancePrefix !== false && PROVENANCE_TYPES.has(entity?.type)) {
    const place = (entity?.place_name || entity?.placeName || a.origin || a.maker || '').toString().trim()
    if (place && !teaser.includes(place)) teaser = `${place}: ${teaser}`
  }
  return teaser
}

/** "{TYPE LABEL} · {AREA}" — area omitted when unknown. */
export function entityDateline(entity: Record<string, any>, typeLabel: string): string {
  const key = entity?.area || entity?.place_area || ''
  const area = key && (AREA_META as Record<string, { name: string }>)[key]?.name
  return area ? `${typeLabel} · ${area}` : typeLabel
}

export default function useEntityStory() {
  return { entityStoryTeaser, entityDateline, sanitizeDisplayProse }
}
