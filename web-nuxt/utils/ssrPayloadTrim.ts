import type { Entity } from '~/types'

const BULKY_TOP_KEYS = new Set<string>([
  'description',
  'content',
  'body',
  'editorial',
  'editorial_note',
  'reviews',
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

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function stripBulkyAttributes(attrs: Record<string, unknown>): Record<string, unknown> {
  const cleaned: Record<string, unknown> = {}
  for (const [key, value] of Object.entries(attrs)) {
    if (!BULKY_ATTR_KEYS.has(key)) cleaned[key] = value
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

const SEASON_ATTR_ALLOWLIST = new Set<string>([
  'heritage_level',
  'image_author',
  'image_source',
  'image_type',
])

export function trimSeasonEntity(entity: Entity): Entity {
  if (!isPlainObject(entity)) return entity
  const raw = entity as Record<string, unknown>
  const out: Record<string, unknown> = {}

  for (const key of ['id', 'name', 'type', 'place_name', 'area', 'season', 'card_teaser', 'ocop_label'] as const) {
    if (raw[key] !== undefined && raw[key] !== null) out[key] = raw[key]
  }

  const legacyImagesKey = 'images'
  const rawLegacyImages = raw[legacyImagesKey]
  if (Array.isArray(raw.image_descriptors) && raw.image_descriptors.length > 0) {
    out.image_descriptors = [raw.image_descriptors[0]]
  } else if (Array.isArray(rawLegacyImages) && rawLegacyImages.length > 0) {
    out[legacyImagesKey] = [rawLegacyImages[0]]
  }

  if (isPlainObject(raw.attributes)) {
    const attrs: Record<string, unknown> = {}
    for (const key of SEASON_ATTR_ALLOWLIST) {
      if (raw.attributes[key] !== undefined && raw.attributes[key] !== null) {
        attrs[key] = raw.attributes[key]
      }
    }
    if (Object.keys(attrs).length > 0) out.attributes = attrs
  }

  return out as unknown as Entity
}

export function trimMapPin<T>(pin: T): T {
  return stripBulkyEntityFields(pin)
}

export function trimEventEntity(entity: Entity): Entity {
  return stripBulkyEntityFields(entity)
}

export function trimPlannerEntity(entity: Entity): Entity {
  return stripBulkyEntityFields(entity)
}
