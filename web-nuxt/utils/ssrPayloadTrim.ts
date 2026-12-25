import type { Entity } from '~/types'

const BULKY_TOP_KEYS = new Set<string>([
  'description',
  'content',
  'body',
  'editorial',
  'editorial_note',
  'reviews',
  'source',
  'sources',
  'relationships',
  'raw_source',
  'provenance',
  'faq',
  'faqs',
  'gallery',
  'seo',
  'meta_description',
  'tags',
  'related',
  'nearby',
  'history',
  'highlights',
])

const BULKY_ATTR_KEYS = new Set<string>([
  'description',
  'long_description',
  'history',
  'story',
  'editorial',
  'tips',
  'how_to_get_there',
  'sources',
  'raw',
  'notes',
  'faq',
  'faqs',
])

const REQUIRED_IMAGE_DESCRIPTOR_KEYS = [
  'url',
  'alt',
  'source_class',
  'source_kind',
  'disclosure_key',
  'short_label',
  'full_disclosure',
  'credit',
  'source_url',
  'width',
  'height',
] as const

const OPTIONAL_IMAGE_DESCRIPTOR_KEYS = [
  'is_placeholder',
] as const

const SEASON_ATTR_ALLOWLIST = new Set<string>([
  'heritage_level',
  'image_author',
  'image_source',
  'image_type',
])

const SEARCH_ATTR_ALLOWLIST = new Set<string>([
  'address',
  'opening_hours',
  'hours',
  'heritage_level',
  'ocop_stars',
  'ocop_rank',
])

const EVENT_ATTR_ALLOWLIST = new Set<string>([
  'date_start',
  'date_end',
  'date_start_iso',
  'date_end_iso',
  'lunar_date',
  'category',
  'category_array',
  'address',
  'ticket_price',
  'heritage_level',
  'opening_hours',
  'suggested_duration',
])

const MAP_PIN_DROP_KEYS = new Set<string>([
  'category_color',
  'emoji',
  'summary',
  'confidence',
])

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function truncateCompactText(value: unknown, maxLen: number): string | undefined {
  if (typeof value !== 'string') return undefined
  const cleaned = value.trim()
  if (!cleaned) return undefined
  if (cleaned.length <= maxLen) return cleaned
  const sliced = cleaned.slice(0, maxLen - 1).replace(/\s+\S*$/, '').trim()
  return `${sliced || cleaned.slice(0, maxLen - 1)}…`
}

function trimImageDescriptor(descriptor: unknown): unknown {
  if (!isPlainObject(descriptor)) return descriptor
  const out: Record<string, unknown> = {}
  for (const key of REQUIRED_IMAGE_DESCRIPTOR_KEYS) {
    if (Object.hasOwn(descriptor, key)) out[key] = descriptor[key]
  }
  for (const key of OPTIONAL_IMAGE_DESCRIPTOR_KEYS) {
    const value = descriptor[key]
    if (value !== undefined && value !== null && value !== '') out[key] = value
  }
  return out
}

function stripBulkyAttributes(attrs: Record<string, unknown>): Record<string, unknown> {
  const cleaned: Record<string, unknown> = {}
  for (const [key, value] of Object.entries(attrs)) {
    if (!BULKY_ATTR_KEYS.has(key)) cleaned[key] = value
  }
  return cleaned
}

function pickAttributes(attrs: Record<string, unknown>, allowlist: Set<string>): Record<string, unknown> {
  const cleaned: Record<string, unknown> = {}
  for (const key of allowlist) {
    const value = attrs[key]
    if (value !== undefined && value !== null && value !== '') cleaned[key] = value
  }
  return cleaned
}

function hasDescriptors(entity: Record<string, unknown>): boolean {
  return Array.isArray(entity.image_descriptors) && entity.image_descriptors.length > 0
}

export function stripBulkyEntityFields<T>(input: T): T {
  if (!isPlainObject(input)) return input
  const out: Record<string, unknown> = {}
  const skipImages = hasDescriptors(input)

  for (const [key, value] of Object.entries(input)) {
    if (BULKY_TOP_KEYS.has(key)) continue
    if (key === 'images') {
      if (!skipImages && Array.isArray(value) && value.length > 0) out[key] = [value[0]]
      continue
    }
    if (key === 'attributes' && isPlainObject(value)) {
      const cleaned = stripBulkyAttributes(value)
      if (Object.keys(cleaned).length > 0) out.attributes = cleaned
      continue
    }
    out[key] = value
  }

  return out as T
}

export function trimSeasonEntity(entity: Entity): Entity {
  if (!isPlainObject(entity)) return entity
  const raw = entity as Record<string, unknown>
  const out: Record<string, unknown> = {}

  for (const key of ['id', 'name', 'type', 'place_name', 'area', 'ocop_label'] as const) {
    if (raw[key] !== undefined && raw[key] !== null && raw[key] !== '') out[key] = raw[key]
  }

  const teaser = truncateCompactText(raw.card_teaser, 105)
  if (teaser) out.card_teaser = teaser

  if (isPlainObject(raw.season)) {
    const seasonOut: Record<string, unknown> = {}
    if (Array.isArray(raw.season.months)) seasonOut.months = raw.season.months
    if (Array.isArray(raw.season.peak) && raw.season.peak.length > 0) seasonOut.peak = raw.season.peak
    if (Object.keys(seasonOut).length > 0) out.season = seasonOut
  }

  const legacyImagesKey = 'images'
  const rawLegacyImages = raw[legacyImagesKey]
  const rawDescriptors = raw.image_descriptors
  const hasDesc = Array.isArray(rawDescriptors) && rawDescriptors.length > 0
  if (hasDesc) {
    out.image_descriptors = [trimImageDescriptor(rawDescriptors[0])]
  } else if (Array.isArray(rawLegacyImages) && rawLegacyImages.length > 0) {
    out[legacyImagesKey] = [rawLegacyImages[0]]
  }

  if (isPlainObject(raw.attributes)) {
    const attrs: Record<string, unknown> = {}
    for (const key of SEASON_ATTR_ALLOWLIST) {
      if (hasDesc && (key === 'image_author' || key === 'image_source' || key === 'image_type')) continue
      if (raw.attributes[key] !== undefined && raw.attributes[key] !== null && raw.attributes[key] !== '') {
        attrs[key] = raw.attributes[key]
      }
    }
    if (Object.keys(attrs).length > 0) out.attributes = attrs
  }

  return out as unknown as Entity
}

export function trimSearchEntity<T>(entity: T): T {
  const base = stripBulkyEntityFields(entity)
  if (!isPlainObject(base)) return base
  const out: Record<string, unknown> = { ...base }

  if (Array.isArray(out.image_descriptors) && out.image_descriptors.length > 0) {
    out.image_descriptors = [trimImageDescriptor(out.image_descriptors[0])]
  }

  const teaser = truncateCompactText(out.card_teaser, 120)
  if (teaser) out.card_teaser = teaser
  else delete out.card_teaser

  const summary = truncateCompactText(out.summary, 120)
  if (summary) out.summary = summary
  else delete out.summary

  if (isPlainObject(out.attributes)) {
    const attrs = pickAttributes(out.attributes, SEARCH_ATTR_ALLOWLIST)
    if (Object.keys(attrs).length > 0) out.attributes = attrs
    else delete out.attributes
  }

  return out as T
}

export function trimMapPin<T>(pin: T): T {
  const base = stripBulkyEntityFields(pin)
  if (!isPlainObject(base)) return base
  const out: Record<string, unknown> = {}

  for (const [key, value] of Object.entries(base)) {
    if (MAP_PIN_DROP_KEYS.has(key)) continue
    if (value === null || value === undefined || value === '') continue
    if (key === 'review_count' && value === 0) continue
    if (key === 'coords_approximate' && value === false) continue
    if (key === 'place_area' && base.area && value === base.area) continue
    if (key === 'image_descriptors' && Array.isArray(value) && value.length > 0) {
      out[key] = [trimImageDescriptor(value[0])]
      continue
    }
    out[key] = value
  }

  return out as T
}

export function trimEventEntity(entity: Entity): Entity {
  const base = stripBulkyEntityFields(entity)
  if (!isPlainObject(base)) return base
  const out: Record<string, unknown> = { ...base }

  if (Array.isArray(out.image_descriptors) && out.image_descriptors.length > 0) {
    out.image_descriptors = [trimImageDescriptor(out.image_descriptors[0])]
  }

  const summary = truncateCompactText(out.summary, 220)
  if (summary) out.summary = summary
  else delete out.summary

  if (isPlainObject(out.attributes)) {
    const attrs = pickAttributes(out.attributes, EVENT_ATTR_ALLOWLIST)
    if (Object.keys(attrs).length > 0) out.attributes = attrs
    else delete out.attributes
  }

  return out as unknown as Entity
}

export function trimPlannerEntity(entity: Entity): Entity {
  return stripBulkyEntityFields(entity)
}
