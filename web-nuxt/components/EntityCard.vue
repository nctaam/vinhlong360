<template>
  <article
    :class="['card', `cat-${typeMeta.cat}`]"
    :data-color-recipe="colorRecipe || undefined"
    :data-material-accent="cardMaterialAccent"
  >
    <div class="cover cover-img" :class="{ 'cover-generated': !activeDescriptor.url || imgError, [`cat-${typeMeta.cat}`]: true }" :style="(!activeDescriptor.url || imgError) ? { backgroundImage: placeholderBg } : undefined">
      <template v-if="activeDescriptor.url && !imgError">
        <NuxtLink :to="cardPath" class="card-cover-link" tabindex="-1" aria-hidden="true">
          <NuxtImg v-if="isRemote" ref="coverImgRef" :src="activeDescriptor.url" :alt="activeDescriptor.alt" :key="activeDescriptor.url" loading="lazy" width="400" height="267" sizes="sm:100vw md:50vw lg:400px" decoding="async" :aria-describedby="activeDisclosureId" @load="($event.target as HTMLElement)?.classList.add('loaded')" @error="imgError = true" />
          <img v-else ref="coverImgRef" :src="activeDescriptor.url" :alt="activeDescriptor.alt" :key="activeDescriptor.url" loading="lazy" width="400" height="267" decoding="async" :aria-describedby="activeDisclosureId" @load="($event.target as HTMLElement)?.classList.add('loaded')" @error="imgError = true" />
        </NuxtLink>
      </template>
      <template v-else>
        <NuxtLink :to="cardPath" class="card-cover-link" tabindex="-1" aria-hidden="true">
          <span class="cover-svg-icon" v-html="placeholderSvg" />
        </NuxtLink>
      </template>
      <template v-if="allDescriptors.length > 1">
        <button v-if="activeSlide > 0" type="button" class="card-arrow card-arrow-prev" aria-label="Ảnh trước" @click.prevent="activeSlide--">
          <IconLine name="chevron-left" aria-hidden="true" />
        </button>
        <button v-if="activeSlide < allDescriptors.length - 1" type="button" class="card-arrow card-arrow-next" aria-label="Ảnh sau" @click.prevent="activeSlide++">
          <IconLine name="chevron-right" aria-hidden="true" />
        </button>
        <div class="card-dots" aria-hidden="true">
          <span v-for="(_, i) in allDescriptors.slice(0, 5)" :key="i" :class="['card-dot', { active: i === activeSlide }]" />
        </div>
      </template>
      <span class="cover-disclosure" :data-material-accent="colorRecipe === 'tri-region-v1' ? 'neutral' : undefined">
        <ImageDisclosure :id="activeDisclosureId" :descriptor="displayDescriptor" presentation="short" />
      </span>
      <ClientOnly><SaveButton class="card-save" :entity="entity" size="sm" /></ClientOnly>
    </div>
    <NuxtLink :to="cardPath" class="card-b card-body-link">
      <span class="card-dateline">{{ dateline }}</span>
      <SourceMark
        v-if="colorRecipe === 'tri-region-v1'"
        :tier="sourceTier"
        :source-title="sourceTitle"
        :source-url="sourceUrl"
        :verified-at="verifiedAt"
        compact
      />
      <h3 class="card-name">{{ entity.name }}</h3>
      <span class="card-rule" aria-hidden="true"></span>
      <p class="summary card-teaser">{{ storyTeaser }}</p>
      <p v-if="placeName" class="place">{{ placeName }}</p>
      <div v-if="cardMeta" class="card-meta">
        <span v-if="cardMeta.price" class="cm-item"><IconLine name="tag" /> {{ cardMeta.price }}</span>
        <span v-if="cardMeta.hours" class="cm-item"><IconLine name="clock" /> {{ cardMeta.hours }}</span>
        <span v-if="cardMeta.access" class="cm-item"><IconLine name="car" /> {{ cardMeta.access }}</span>
      </div>
      <div v-if="ratingDisplay" class="card-rating">
        <span class="cr-stars" aria-hidden="true"><IconLine v-for="s in ratingDisplay.full" :key="s" name="star" />{{ ratingDisplay.half }}</span>
        <span class="cr-score">{{ ratingDisplay.score }}</span>
        <span class="cr-count">({{ ratingDisplay.count }})</span>
      </div>
      <div v-if="amenityIcons.length" class="card-amenities" :aria-label="amenityIcons.map(a => a.label).join(', ') + (amenityExtra > 0 ? ` và ${amenityExtra} tiện ích khác` : '')">
        <span v-for="a in amenityIcons" :key="a.key" class="ca-icon" :title="a.label" aria-hidden="true"><IconLine :name="a.icon" /></span>
        <span v-if="amenityExtra > 0" class="ca-more" :title="`${amenityExtra} tiện ích khác`">+{{ amenityExtra }}</span>
      </div>
      <div v-if="primaryBadge" class="badges">
        <span v-if="primaryBadge.kind === 'heritage'" class="badge heritage"><IconLine name="shield-check" /> {{ primaryBadge.label }}</span>
        <span v-else-if="primaryBadge.kind === 'ocop'" :class="['badge', 'ocop', { 'ocop-5': ocopTier === 5, 'ocop-4': ocopTier === 4, 'ocop-3': ocopTier === 3 }]"><IconLine name="star" /> {{ primaryBadge.label }}</span>
        <span v-else-if="primaryBadge.kind === 'peak'" class="badge peak"><span class="peak-dot" aria-hidden="true"></span> Đang mùa {{ peakLabel }}</span>
        <span v-else-if="primaryBadge.kind === 'season'" class="badge season">{{ primaryBadge.label }}</span>
        <span v-else-if="primaryBadge.kind === 'new'" class="badge new-badge">Mới</span>
      </div>
    </NuxtLink>
  </article>
</template>

<script lang="ts">
const ID_TOKEN_RE = /[^A-Za-z0-9_-]+/g
const PARAGRAPH_SPLIT_RE = /\n\s*\n/

const AMENITY_ICONS: Record<string, { icon: string; label: string }> = {
  wifi: { icon: 'wind', label: 'Wi-Fi' },
  free_entry: { icon: 'tag', label: 'Miễn phí' },
  kid_friendly: { icon: 'users', label: 'Phù hợp trẻ nhỏ' },
  wheelchair: { icon: 'compass', label: 'Lối đi xe lăn' },
  pet_friendly: { icon: 'heart', label: 'Đón thú cưng' },
  air_conditioned: { icon: 'wind', label: 'Máy lạnh' },
  restroom: { icon: 'building', label: 'Nhà vệ sinh' },
  photography: { icon: 'camera', label: 'Điểm chụp ảnh' },
}
</script>

<script setup lang="ts">
import { ocopBadgeLabel, ocopStars } from '~/utils/ocop'
import { TYPE_META } from '~/composables/useConstants'
import { isYearRound, seasonText, relevanceScore } from '~/composables/useSeason'
import { generateCategoryPlaceholder, generateCategoryIcon } from '~/composables/useCategoryPlaceholder'
import { entityStoryTeaser, entityDateline } from '~/composables/useEntityStory'
import { describeEntityImages, describeEntityPlaceholder } from '~/utils/imageDescriptors'
import type { ImageDescriptor } from '~/types/image'
import { resolveRegionalAccent, resolveSourceTier } from '~/utils/regionalColor'
import { useId } from 'vue'

const props = defineProps<{
  entity: Record<string, any>
  seasonFilter?: string | null
  colorRecipe?: 'tri-region-v1'
}>()

const imgError = ref(false)
const activeSlide = ref(0)
const coverImgRef = ref<HTMLImageElement | { $el?: HTMLImageElement } | null>(null)
function checkHydratedBrokenImg() {
  const raw = coverImgRef.value
  const el = raw && '$el' in raw ? raw.$el : raw
  if (
    el instanceof HTMLImageElement
    && el.complete
    && el.naturalWidth === 0
    && Boolean(el.currentSrc)
    && typeof performance !== 'undefined'
    && typeof performance.getEntriesByName === 'function'
    && performance.getEntriesByName(el.currentSrc).length > 0
  ) {
    imgError.value = true
  }
}
onMounted(() => { checkHydratedBrokenImg() })
const cardPath = computed(() => entityPath(props.entity.id))
const typeMeta = computed(() => TYPE_META[props.entity.type] || { label: props.entity.type, cat: 'place' })
const cardMaterialAccent = computed(() => props.colorRecipe === 'tri-region-v1'
  ? resolveRegionalAccent(props.entity.type)
  : undefined)
const sourceTier = computed(() => resolveSourceTier(props.entity.quality?.source_tier || props.entity.source_freshness?.source_tier))
const sourceTitle = computed(() => (props.entity.quality?.source_title || props.entity.source_freshness?.source_title || '') as string)
const sourceUrl = computed(() => (props.entity.quality?.source_url || props.entity.source_freshness?.source_url || '') as string)
const verifiedAt = computed(() => (props.entity.quality?.verified_at || props.entity.source_freshness?.verified_at || '') as string)
const allDescriptors = computed<ImageDescriptor[]>(() => {
  const descriptors = describeEntityImages(props.entity)
  return descriptors.length ? descriptors : [describeEntityPlaceholder(props.entity)]
})
const activeDescriptor = computed(() => allDescriptors.value[activeSlide.value] || allDescriptors.value[0]!)
const displayDescriptor = computed(() => imgError.value ? describeEntityPlaceholder(props.entity) : activeDescriptor.value)
const disclosureInstance = useId().replace(ID_TOKEN_RE, '-')
const entityToken = computed(() => String(props.entity.id || 'entity').replace(ID_TOKEN_RE, '-'))
const activeDisclosureId = computed(() => `entity-card-${entityToken.value}-${disclosureInstance}-${activeSlide.value}`)
// Deterministic per-entity placeholder (no real photos exist yet) — seeded by id.
const placeholderBg = computed(() => generateCategoryPlaceholder(props.entity.id, typeMeta.value.cat))
const placeholderSvg = computed(() => generateCategoryIcon(typeMeta.value.cat))
const isRemote = computed(() => typeof activeDescriptor.value.url === 'string' && isRemoteUrl(activeDescriptor.value.url))
watch(activeSlide, () => { imgError.value = false })
watch(allDescriptors, () => {
  if (activeSlide.value >= allDescriptors.value.length) activeSlide.value = 0
  imgError.value = false
}, { deep: true })
const isYearRoundSeason = computed(() => !props.entity.season || isYearRound(props.entity.season))
const seasonLabel = computed(() => seasonText(props.entity.season))
const placeName = computed(() => props.entity.placeName || props.entity.place_name || '')
const isPeak = computed(() => props.seasonFilter && relevanceScore(props.entity, props.seasonFilter) === 4)
const cardSummary = computed(() => {
  const desc = props.entity.description
  if (desc && typeof desc === 'string') {
    const first = desc.split(PARAGRAPH_SPLIT_RE)[0]?.trim()
    if (first && first.length > 20) return first
  }
  return props.entity.summary || ''
})
const storyTeaser = computed(() => entityStoryTeaser(props.entity) || cardSummary.value)
const dateline = computed(() => entityDateline(props.entity, typeMeta.value.label))
const cardMeta = computed(() => {
  const a = props.entity.attributes
  if (!a) return null
  const price = a.price || a.admission || a.fee || a.price_range || a.ticket_price || null
  const hours = a.hours || a.opening_hours || null
  const access = a.vehicle_access || a.road_access || null
  return (price || hours || access) ? { price, hours, access } : null
})
const allAmenities = computed(() => {
  const badges = props.entity.attributes?.amenity_badges
  if (!Array.isArray(badges) || !badges.length) return []
  return badges.map((k: string) => {
    const meta = AMENITY_ICONS[k]
    return meta ? { key: k, ...meta } : null
  }).filter(Boolean) as { key: string; icon: string; label: string }[]
})
const amenityIcons = computed(() => allAmenities.value.slice(0, 3))
const amenityExtra = computed(() => Math.max(0, allAmenities.value.length - 3))
// `attributes.ocop` là VĂN XUÔI tự do, không phải số: parseInt cũ trả 0 cho gần
// như mọi sản phẩm, và huy hiệu in nguyên chuỗi thô — có entity ra tận 56 ký tự
// mang danh mục sản phẩm của công ty KHÁC. Luật đầy đủ + bộ lọc §1.7 ở
// ~/utils/ocop.ts; huy hiệu này hiện trên mọi trang danh mục nên nó là bề mặt
// rộng nhất của lỗi.
const ocopTier = computed(() => ocopStars(props.entity as any))
const ocopBadge = computed(() => ocopBadgeLabel(props.entity as any))
const heritageBadge = computed(() => {
  const h = props.entity.attributes?.heritage_level
  return typeof h === 'string' && h.trim() ? h.trim() : null
})
const isNew = computed(() => {
  const u = props.entity.updatedAt
  if (!u) return false
  const diff = Date.now() - new Date(u).getTime()
  return diff > 0 && diff < 14 * 86400000
})
const peakLabel = computed(() => {
  const sf = props.seasonFilter
  if (!sf || sf === 'all') return ''
  if (sf === 'flood') return 'nước nổi'
  return `T${sf}`
})
const primaryBadge = computed<{ kind: 'heritage' | 'ocop' | 'peak' | 'season' | 'new'; label?: string } | null>(() => {
  if (heritageBadge.value) return { kind: 'heritage', label: heritageBadge.value }
  if (ocopBadge.value) return { kind: 'ocop', label: ocopBadge.value }
  if (isPeak.value && peakLabel.value) return { kind: 'peak' }
  if (seasonLabel.value && !isYearRoundSeason.value) return { kind: 'season', label: seasonLabel.value }
  if (isNew.value) return { kind: 'new' }
  return null
})
const ratingDisplay = computed(() => {
  const a = props.entity.attributes
  const r = parseFloat(a?.rating)
  const c = parseInt(a?.review_count) || 0
  if (!r || r <= 0 || c < 1) return null
  const full = Math.floor(r)
  const half = r - full >= 0.5 ? '½' : ''
  return { full, half, score: r.toFixed(1), count: c }
})
</script>

<style scoped>
:deep(.card) { contain: content; }
/* 3:2 aspect ratio for card images */
.cover-img { aspect-ratio: 3 / 2; height: auto; }
.card-cover-link {
  position: absolute;
  inset: 0;
  z-index: 1;
  display: block;
  color: inherit;
  text-decoration: none;
}
.card .card-cover-link:focus-visible,
.card .card-body-link:focus-visible {
  outline: 2px solid var(--catalog-legacy-primary);
  outline-offset: -2px;
}
.card[data-color-recipe='tri-region-v1'] :is(.card-cover-link, .card-body-link):focus-visible {
  outline-color: var(--color-focus);
}
.card-body-link {
  color: inherit;
  text-decoration: none;
}
/* Heart pop animation */
@keyframes heart-pop {
  0% { transform: scale(1); }
  50% { transform: scale(1.25); }
  100% { transform: scale(1); }
}
.card-save :deep(.save-active) { animation: heart-pop .3s; }
@media (prefers-reduced-motion: reduce) { .card-save :deep(.save-active) { animation: none; } }
/* Carousel arrows */
.card-arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  z-index: 3;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: none;
  background: rgba(var(--white-rgb), 0.9);
  color: var(--ink-900);
  font-size: 1.1rem;
  line-height: 1;
  cursor: pointer;
  opacity: 0;
  transition: opacity 200ms var(--ease-out), transform 200ms var(--ease-out-expo);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 1px 4px rgba(var(--black-rgb), 0.15);
}
.card-arrow::before {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  min-width: 44px;
  min-height: 44px;
}
.card-arrow-prev { left: var(--space-2); }
.card-arrow-next { right: var(--space-2); }
.card-arrow:hover { transform: translateY(-50%) scale(1.1); }
.card .card-arrow:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 1px; opacity: 1; }
:deep(.card:hover) .card-arrow { opacity: 1; }
/* Carousel dots */
.card-dots {
  position: absolute;
  bottom: 8px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: var(--space-1);
  z-index: 3;
}
.card-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(var(--white-rgb), 0.6);
  transition: background 200ms var(--ease-out), transform 200ms var(--ease-out-expo);
}
.card-dot.active {
  background: var(--text-on-dark, var(--white));
  transform: scale(1.3);
}
.card-amenities { display: none; }
/* ── Story Card (Wave 1 keystone) — editorial treatment on every grid card ── */
.card-name { font-family: var(--font-editorial); font-weight: 600; letter-spacing: -.01em; line-height: var(--leading-snug, 1.32); padding-block: 1px; overflow-wrap: break-word; text-wrap: pretty; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
/* dateline eyebrow — small-caps, hairline accent, NOT a solid pill */
.card-dateline {
  display: inline-block; margin-bottom: 2px;
  font-family: var(--font-sans); font-size: var(--text-2xs); font-weight: 700;
  letter-spacing: .1em; text-transform: uppercase; color: var(--muted);
}
/* Decorative card rule is hidden to eliminate visual clutter and maintain One Primary Focal Point */
.card-rule {
  display: none;
}
.card-teaser { color: var(--muted); overflow-wrap: break-word; text-wrap: pretty; }
.ca-icon { font-size: .7rem; opacity: .7; cursor: default; }
.ca-more { font-size: var(--text-2xs); color: var(--muted); font-weight: 600; margin-left: 1px; }
.card-rating { display: flex; align-items: center; gap: .25rem; font-size: .8rem; margin-top: .25rem; }
.cr-stars { display: inline-flex; align-items: center; gap: 1px; color: var(--color-material-amber); }
.cr-score { font-weight: 600; color: var(--ink); }
.cr-count { color: var(--muted); font-size: .75rem; }
.badge.new-badge {
  background: var(--success-bg);
  color: var(--success);
  font-weight: 600;
}
.dark .badge.new-badge {
  background: color-mix(in srgb, var(--color-success) 10%, var(--color-surface));
  color: var(--color-success);
  border: 1px solid color-mix(in srgb, var(--color-success) 35%, transparent);
}
.peak-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
  vertical-align: middle;
}
.dark .card-arrow {
  background: rgba(var(--black-rgb), 0.65);
  color: var(--white);
  box-shadow: 0 1px 4px rgba(var(--black-rgb), 0.4);
}
.dark .card-dot { background: rgba(var(--white-rgb), 0.4); }
</style>
