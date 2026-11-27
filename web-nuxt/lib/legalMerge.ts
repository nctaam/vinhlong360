export interface LegalSection {
  heading: string
  body: string
}
export interface CookieInventoryItem {
  name: string
  runtimeRole: 'issued' | 'accepted-legacy'
  owner: string
  purpose: string
  expiry: string
  sameSite: 'Strict' | 'Lax' | 'None'
  secure: boolean | 'production-only'
  httpOnly: boolean
  consentControl: string
  retention: string
  deletion: {
    path: string
    sameSite: 'Strict' | 'Lax' | 'None'
    secure: boolean | 'production-only'
    httpOnly: boolean
    mechanism?: string
  }
  deprecation?: string
  expiryDecision?: string
}
export interface LegalChange {
  version: string
  date: string
  summary: string
}
export interface LegalMetadata {
  policyVersion: string
  updatedDate: string
  owner: string
  contact: string
  cookieInventory: CookieInventoryItem[]
  changeHistory: LegalChange[]
}
export interface LegalDoc {
  title: string
  updated_date: string
  seo_title: string
  seo_description: string
  intro: string
  sections: LegalSection[]
  policyVersion: string
  updatedDate: string
  owner: string
  contact: string
  cookieInventory: CookieInventoryItem[]
  changeHistory: LegalChange[]
}

export const EMPTY_LEGAL_DOC: LegalDoc = {
  title: '',
  updated_date: '',
  seo_title: '',
  seo_description: '',
  intro: '',
  sections: [],
  policyVersion: '',
  updatedDate: '',
  owner: '',
  contact: '',
  cookieInventory: [],
  changeHistory: [],
}

const ZERO_WIDTH_RE = /[\u200B-\u200D\uFEFF]/g
const FORMAT_CHAR_RE = /\p{Cf}/gu
const CONTROL_CHAR_RE = /[\u0000-\u001F\u007F]/g
const WHITESPACE_RE = /\s+/g
const COMBINING_MARKS_RE = /\p{M}/gu
const VIETNAMESE_D_RE = /[đĐ]/g
const NON_ALNUM_COMPACT_RE = /[^\p{L}\p{N}/]+/gu
const UNAPPROVED_CLAIM_NORMALIZED_RE = /(?:cam\s*kết|đảm\s*bảo|bảo\s*đảm|đã\s*xác\s*minh|được\s*chứng\s*nhận|tuân\s*thủ\s*hoàn\s*toàn|guarantee(?:d)?|within\s*\d+\s*(?:hours?|days?)|(?:trong\s*vòng|không\s*quá|chậm\s*nhất)\s*\d+\s*(?:giờ|ngày)|\b\d+\s*\/\s*\d+\s*(?:giờ|ngày)?)/iu
const UNAPPROVED_CLAIM_COMPACT_RE = /(?:camket|dambao|baodam|daxacminh|duocchungnhan|tuanthuhoantoan|guarantee\w*|within\d+(?:hours?|days?)|trongvong\d+(?:gio|ngay)|khongqua\d+(?:gio|ngay)|chamnhat\d+(?:gio|ngay)|\d+\/\d+(?:gio|ngay)?)/i

function isPlainRecord(value: unknown): value is Record<string, unknown> {
  if (value === null || typeof value !== 'object' || Array.isArray(value)) return false
  const prototype = Object.getPrototypeOf(value)
  return prototype === Object.prototype || prototype === null
}

function editableText(value: unknown, fallback: string): string {
  return typeof value === 'string' && value.trim() ? value : fallback
}

function normalizeClaimText(value: string): string {
  return value
    .normalize('NFKC')
    .replace(ZERO_WIDTH_RE, '')
    .replace(FORMAT_CHAR_RE, '')
    .replace(CONTROL_CHAR_RE, ' ')
    .replace(WHITESPACE_RE, ' ')
    .trim()
}

function containsUnapprovedClaim(value: unknown): boolean {
  if (typeof value !== 'string') return false
  const normalized = normalizeClaimText(value)
  const folded = normalized.normalize('NFD').replace(COMBINING_MARKS_RE, '').replace(VIETNAMESE_D_RE, 'd')
  const compact = folded.toLocaleLowerCase('vi-VN').replace(NON_ALNUM_COMPACT_RE, '')
  return UNAPPROVED_CLAIM_NORMALIZED_RE.test(normalized)
    || UNAPPROVED_CLAIM_COMPACT_RE.test(compact)
}

function reviewedText(value: unknown, fallback: string): string {
  return containsUnapprovedClaim(value) ? fallback : editableText(value, fallback)
}

/** Merge an admin override (possibly empty/partial) over a default doc. */
export function mergeLegalDoc(override: unknown, def: LegalDoc): LegalDoc {
  const o = isPlainRecord(override) ? override : {}
  const own = (key: string) => Object.hasOwn(o, key) ? o[key] : undefined
  const overrideIntro = reviewedText(own('intro'), def.intro)
  const candidateSections = own('sections')
  const sectionAddsUnapprovedClaim = (section: { heading: string, body: string }, index: number) => {
    if (containsUnapprovedClaim(section.heading)) return true
    const canonicalSection = def.sections[index]
    if (!canonicalSection) return true
    const canonicalBody = canonicalSection.body
    if (section.body === canonicalBody) return false
    if (section.body.includes(canonicalBody)) {
      return containsUnapprovedClaim(section.body.replace(canonicalBody, ''))
    }
    return containsUnapprovedClaim(section.body)
  }
  const editableSections = Array.isArray(candidateSections) && candidateSections.length > 0
    && candidateSections.length === def.sections.length
    && candidateSections.every((section) => isPlainRecord(section)
      && Object.keys(section).every((key) => key === 'heading' || key === 'body')
      && typeof section.heading === 'string' && section.heading.trim().length > 0
      && typeof section.body === 'string' && section.body.trim().length > 0)
    && candidateSections.every((section, index) => {
      const canonicalSection = def.sections[index]
      return canonicalSection !== undefined && section.heading === canonicalSection.heading
    })
    && !candidateSections.some((section, index) => sectionAddsUnapprovedClaim(section, index))
    ? candidateSections.map(section => ({ heading: section.heading, body: section.body }))
    : def.sections
  return {
    title: reviewedText(own('title'), def.title),
    updated_date: def.updatedDate,
    seo_title: reviewedText(own('seo_title'), def.seo_title),
    seo_description: reviewedText(own('seo_description'), def.seo_description),
    intro: overrideIntro,
    sections: editableSections,
    policyVersion: def.policyVersion,
    updatedDate: def.updatedDate,
    owner: def.owner,
    contact: def.contact,
    cookieInventory: def.cookieInventory,
    changeHistory: def.changeHistory,
  }
}

export function mergeAboutDoc(override: unknown, def: LegalDoc = EMPTY_LEGAL_DOC): LegalDoc {
  return mergeLegalDoc(override, def)
}
