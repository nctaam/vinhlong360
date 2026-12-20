// B7 — default content for the first-visit onboarding sheet (OnboardingSheet.vue).
// Editable via the CMS key `onboarding`; component merges override-over-default.

export interface OnboardingFeature { icon: string; title: string; desc: string }
export interface OnboardingContent {
  emoji: string
  title: string
  intro: string
  features: OnboardingFeature[]
  cta_primary_label: string
  cta_primary_to: string
  cta_secondary_label: string
}

const LEGACY_ONBOARDING_ICON_MAP: Record<string, string> = {
  '🌴': 'leaf',
  '🗺️': 'map',
  '🗺': 'map',
  '📅': 'calendar',
  '💬': 'message',
  '✨': 'sparkle',
  '🍊': 'leaf',
  '🧭': 'compass',
  '📍': 'pin',
}

const VALID_ONBOARDING_ICONS = new Set([
  'leaf', 'map', 'calendar', 'message', 'sparkle', 'compass', 'pin',
  'star', 'book', 'award', 'building', 'camera', 'check', 'clock',
  'globe', 'heart', 'home', 'info', 'layers', 'route', 'search',
  'shield', 'sun', 'tag', 'user', 'users', 'utensils',
])

export function resolveOnboardingIcon(raw: string | undefined, fallback = 'sparkle'): string {
  const trimmed = (raw || '').trim()
  if (!trimmed) return fallback
  if (VALID_ONBOARDING_ICONS.has(trimmed)) return trimmed
  return LEGACY_ONBOARDING_ICON_MAP[trimmed] || fallback
}

export const DEFAULT_ONBOARDING: OnboardingContent = {
  emoji: 'leaf',
  title: 'Chào mừng đến Vĩnh Long 360',
  intro: 'Cẩm nang du lịch, ẩm thực, đặc sản OCOP và nơi lưu trú tại 124 xã, phường tỉnh Vĩnh Long.',
  features: [
    { icon: 'map', title: 'Địa điểm và đặc sản', desc: 'Miệt vườn, di tích, làng nghề và món ngon địa phương dễ tra cứu.' },
    { icon: 'calendar', title: 'Lịch trình gợi ý theo mùa', desc: 'Lộ trình chi tiết kèm bản đồ, mùa trái cây và lễ hội sắp diễn ra.' },
    { icon: 'message', title: 'Hỏi đáp nhanh', desc: 'Đặt câu hỏi trực tiếp để nhận gợi ý điểm đến và lịch trình.' },
  ],
  cta_primary_label: 'Bắt đầu xem',
  cta_primary_to: '/du-lich',
  cta_secondary_label: 'Để sau',
}

export function mergeOnboarding(override: unknown): OnboardingContent {
  const o = (override && typeof override === 'object' && !Array.isArray(override))
    ? override as Partial<OnboardingContent>
    : {}
  const d = DEFAULT_ONBOARDING
  return {
    emoji: o.emoji || d.emoji,
    title: o.title || d.title,
    intro: o.intro || d.intro,
    features: Array.isArray(o.features) && o.features.length ? o.features : d.features,
    cta_primary_label: o.cta_primary_label || d.cta_primary_label,
    cta_primary_to: o.cta_primary_to || d.cta_primary_to,
    cta_secondary_label: o.cta_secondary_label || d.cta_secondary_label,
  }
}
