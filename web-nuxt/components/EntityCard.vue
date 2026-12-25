<template>
  <article
    :class="['card', `cat-${typeMeta.cat}`, surface === 'home' ? 'card--home' : undefined]"
    :data-surface="surface"
    :data-color-recipe="colorRecipe || undefined"
    :data-material-accent="cardMaterialAccent"
  >
    <div class="cover cover-img" :class="{ 'cover-generated cover-typographic': !activeDescriptor.url || imgError, [`cat-${typeMeta.cat}`]: true }">
      <template v-if="activeDescriptor.url && !imgError">
        <NuxtImg v-if="isRemote" ref="coverImgRef" :src="activeDescriptor.url" :alt="activeDescriptor.alt" :key="activeDescriptor.url" :loading="surface === 'home' ? 'eager' : 'lazy'" width="400" height="300" sizes="sm:100vw md:50vw lg:400px" decoding="async" :aria-describedby="activeDisclosureId" @load="($event.target as HTMLElement)?.classList.add('loaded')" @error="imgError = true" />
        <img v-else ref="coverImgRef" :src="activeDescriptor.url" :alt="activeDescriptor.alt" :key="activeDescriptor.url" :loading="surface === 'home' ? 'eager' : 'lazy'" width="400" height="300" decoding="async" :aria-describedby="activeDisclosureId" @load="($event.target as HTMLElement)?.classList.add('loaded')" @error="imgError = true" />
      </template>
      <template v-else>
        <span class="cover-typographic-label" aria-hidden="true">{{ metaCategoryLabel }}</span>
        <span class="cover-svg-icon" aria-hidden="true" v-html="placeholderSvg" />
        <span class="cover-typographic-note" aria-hidden="true">Chưa có ảnh thực tế</span>
      </template>
      <template v-if="allDescriptors.length > 1 && surface !== 'home'">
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
      <ClientOnly><SaveButton class="card-save" :entity="entity" size="sm" :subtle="true" /></ClientOnly>
    </div>
    <NuxtLink :to="cardPath" class="card-b card-body-link">
      <p v-if="cardMetaLine" class="card-meta">{{ cardMetaLine }}</p>
      <h3 class="card-name">{{ entity.name }}</h3>
      <p v-if="storyTeaser" class="summary card-teaser">{{ storyTeaser }}</p>
    </NuxtLink>
    <span class="sr-only">
      <ImageDisclosure :id="activeDisclosureId" :descriptor="displayDescriptor" presentation="short" />
    </span>
  </article>
</template>

<script lang="ts">
const ID_TOKEN_RE = /[^A-Za-z0-9_-]+/g
const PARAGRAPH_SPLIT_RE = /\n\s*\n/
</script>

<script setup lang="ts">
import { ocopBadgeLabel } from '~/utils/ocop'
import { TYPE_META } from '~/composables/useConstants'
import { isYearRound, seasonText, relevanceScore } from '~/composables/useSeason'
import { generateCategoryIcon } from '~/composables/useCategoryPlaceholder'
import { entityStoryTeaser } from '~/composables/useEntityStory'
import { describeEntityImages, describeEntityPlaceholder } from '~/utils/imageDescriptors'
import type { ImageDescriptor } from '~/types/image'
import { resolveRegionalAccent } from '~/utils/regionalColor'
import { useId } from 'vue'

const props = withDefaults(defineProps<{
  entity: Record<string, any>
  seasonFilter?: string | null
  colorRecipe?: 'tri-region-v1'
  surface?: 'home' | 'catalog'
}>(), {
  surface: 'catalog',
})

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

const PRESS_IMAGE_TYPES = new Set(['documentary', 'journalistic', 'official', 'press'])
const allDescriptors = computed<ImageDescriptor[]>(() => {
  const descriptors = describeEntityImages(props.entity)
  return descriptors.length ? descriptors : [describeEntityPlaceholder(props.entity)]
})
const activeDescriptor = computed(() => allDescriptors.value[activeSlide.value] || allDescriptors.value[0]!)
const displayDescriptor = computed<ImageDescriptor>(() => {
  if (imgError.value) return describeEntityPlaceholder(props.entity)
  const base = activeDescriptor.value
  const attrs = props.entity?.attributes
  if (
    base.disclosure_key === 'entity-ai'
    && attrs?.image_author
    && attrs?.image_source
    && PRESS_IMAGE_TYPES.has(String(attrs.image_type || '').toLowerCase())
  ) {
    return {
      ...base,
      short_label: 'Ảnh tư liệu',
      full_disclosure: `Ảnh tư liệu: ${attrs.image_author} (${attrs.image_source}).`,
    }
  }
  return base
})
const disclosureInstance = useId().replace(ID_TOKEN_RE, '-')
const entityToken = computed(() => String(props.entity.id || 'entity').replace(ID_TOKEN_RE, '-'))
const activeDisclosureId = computed(() => `entity-card-${entityToken.value}-${disclosureInstance}-${activeSlide.value}`)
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
const storyTeaser = computed(() => {
  const raw = typeof props.entity.card_teaser === 'string'
    ? props.entity.card_teaser
    : (entityStoryTeaser(props.entity, { includeProvenancePrefix: false }) || cardSummary.value)
  if (!raw) return ''
  return raw
    .replace(/\b(đông|tây|nam|bắc)\s*[—–]\s*(đông|tây|nam|bắc)\b/gi, '$1 – $2')
    .replace(/\s*—\s*/g, ' · ')
    .trim()
})

const SHORT_HERITAGE_RULES: Array<[RegExp, string]> = [
  [/quốc gia đặc biệt/i, 'Di tích QG đặc biệt'],
  [/cấp quốc gia|quốc gia/i, 'Di tích quốc gia'],
  [/cấp tỉnh/i, 'Di tích cấp tỉnh'],
  [/phi vật thể/i, 'Di sản phi vật thể'],
  [/du lịch cộng đồng/i, 'Du lịch cộng đồng'],
  [/làng nghề/i, 'Làng nghề truyền thống'],
  [/khu bảo tồn/i, 'Khu bảo tồn'],
]

function shortenBadgeLabel(raw: string): string {
  const clean = raw.trim().replace(/\s*\(.*?\)\s*/g, '').trim()
  for (const [pattern, mapped] of SHORT_HERITAGE_RULES) {
    if (pattern.test(clean)) return mapped
  }
  return clean
}

const ocopBadge = computed(() => {
  const raw = typeof props.entity.ocop_label === 'string'
    ? props.entity.ocop_label
    : ocopBadgeLabel(props.entity as any)
  if (!raw) return null
  return raw.trim()
})
const heritageBadge = computed(() => {
  const h = props.entity.attributes?.heritage_level
  if (typeof h !== 'string' || !h.trim()) return null
  const clean = h.trim().replace(/\s*\(.*?\)\s*/g, '').trim()
  for (const [pattern, mapped] of SHORT_HERITAGE_RULES) {
    if (pattern.test(clean) && mapped.length <= 22) return mapped
  }
  return null
})
const peakLabel = computed(() => {
  const sf = props.seasonFilter
  if (!sf || sf === 'all') return ''
  if (sf === 'flood') return 'Mùa nước nổi'
  return `Tháng ${sf}`
})

const metaCategoryLabel = computed(() => {
  if (props.entity.type === 'product' && ocopBadge.value) return ocopBadge.value
  if (isPeak.value && peakLabel.value) return peakLabel.value
  if (heritageBadge.value) return heritageBadge.value
  if (seasonLabel.value && !isYearRoundSeason.value) return seasonLabel.value
  if (typeMeta.value?.label) return shortenBadgeLabel(typeMeta.value.label)
  if (ocopBadge.value) return ocopBadge.value
  return ''
})

const cardMetaLine = computed(() => {
  const parts = [metaCategoryLabel.value, placeName.value].filter(Boolean)
  return parts.join(' · ')
})
</script>

<style scoped>
.cover-img { aspect-ratio: 4 / 3; height: auto; }
.cover-img :deep(.card-save.save-btn--subtle),
.cover-img :deep(.card-save) {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 2;
}
.card-body-link {
  color: inherit;
  text-decoration: none;
}
.card-body-link:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  border-radius: var(--radius-control);
}
.card-meta {
  margin: 0;
  font-size: 0.8125rem;
  line-height: 1.35;
  color: var(--color-text-muted);
  font-weight: var(--weight-medium);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.card-name {
  margin: 0;
  font-family: var(--font-sans);
  font-weight: var(--weight-semibold);
  font-size: 1rem;
  letter-spacing: -0.01em;
  line-height: 1.38;
  color: var(--color-text);
  overflow-wrap: break-word;
  text-wrap: pretty;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.card-teaser {
  margin: 0;
  color: var(--color-text-muted);
  font-size: var(--text-sm);
  line-height: 1.45;
  overflow-wrap: break-word;
  text-wrap: pretty;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

@keyframes heart-pop {
  0% { transform: scale(1); }
  50% { transform: scale(1.2); }
  100% { transform: scale(1); }
}
.card-save :deep(.save-active) { animation: heart-pop .25s; }
@media (prefers-reduced-motion: reduce) { .card-save :deep(.save-active) { animation: none; } }

.card-arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  z-index: 3;
  width: 28px;
  height: 28px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  color: var(--color-text);
  line-height: 1;
  cursor: pointer;
  opacity: 0;
  transition: opacity 200ms var(--ease-out);
  display: flex;
  align-items: center;
  justify-content: center;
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
.card .card-arrow:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 1px; opacity: 1; }
:deep(.card:hover) .card-arrow { opacity: 1; }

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
  border-radius: var(--radius-pill);
  background: rgba(var(--white-rgb), 0.65);
}
.card-dot.active {
  background: var(--text-on-dark, var(--white));
}
</style>
