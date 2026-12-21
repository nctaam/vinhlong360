<template>
  <article
    :class="['card', `cat-${typeMeta.cat}`, surface === 'home' ? 'card--home' : undefined]"
    :data-surface="surface"
    :data-color-recipe="colorRecipe || undefined"
    :data-material-accent="cardMaterialAccent"
  >
    <div class="cover cover-img" :class="{ 'cover-generated': !activeDescriptor.url || imgError, [`cat-${typeMeta.cat}`]: true }" :style="(!activeDescriptor.url || imgError) ? { backgroundImage: placeholderBg } : undefined">
      <template v-if="activeDescriptor.url && !imgError">
        <NuxtImg v-if="isRemote" ref="coverImgRef" :src="activeDescriptor.url" :alt="activeDescriptor.alt" :key="activeDescriptor.url" loading="lazy" width="400" height="300" sizes="sm:100vw md:50vw lg:400px" decoding="async" :aria-describedby="activeDisclosureId" @load="($event.target as HTMLElement)?.classList.add('loaded')" @error="imgError = true" />
        <img v-else ref="coverImgRef" :src="activeDescriptor.url" :alt="activeDescriptor.alt" :key="activeDescriptor.url" loading="lazy" width="400" height="300" decoding="async" :aria-describedby="activeDisclosureId" @load="($event.target as HTMLElement)?.classList.add('loaded')" @error="imgError = true" />
      </template>
      <template v-else>
        <span class="cover-svg-icon" aria-hidden="true" v-html="placeholderSvg" />
        <span class="cover-disclosure" :data-material-accent="colorRecipe === 'tri-region-v1' ? 'neutral' : undefined">
          <ImageDisclosure :id="activeDisclosureId" :descriptor="displayDescriptor" presentation="short" />
        </span>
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
      <span v-if="singleTag && surface !== 'home'" :class="['card-tag', `card-tag--${singleTag.tone}`]">
        {{ singleTag.label }}
      </span>
    </div>
    <NuxtLink :to="cardPath" class="card-b card-body-link">
      <div class="card-identity">
        <h3 class="card-name">{{ entity.name }}</h3>
        <p v-if="placeName" class="place">
          <IconLine name="pin" class="card-place-icon" aria-hidden="true" />
          <span>{{ placeName }}</span>
        </p>
      </div>
      <p v-if="storyTeaser" class="summary card-teaser">{{ storyTeaser }}</p>
      <div v-if="surface !== 'home'" class="card-footer">
        <span
          v-if="activeDescriptor.url && !imgError"
          :class="['cover-disclosure', 'cover-disclosure--meta', { 'sr-only': !displayDescriptor.short_label && !displayDescriptor.credit }]"
          :data-material-accent="colorRecipe === 'tri-region-v1' ? 'neutral' : undefined"
        >
          <ImageDisclosure :id="activeDisclosureId" :descriptor="displayDescriptor" presentation="short" />
        </span>
        <span class="card-cta-cue" aria-hidden="true">
          <span>Chi tiết</span>
          <IconLine name="arrow-right" />
        </span>
      </div>
    </NuxtLink>
    <span v-if="surface === 'home' && activeDescriptor.url && !imgError" class="sr-only">
      <ImageDisclosure :id="activeDisclosureId" :descriptor="displayDescriptor" presentation="short" />
    </span>
    <ClientOnly><SaveButton class="card-save" :entity="entity" size="sm" :subtle="surface === 'home'" /></ClientOnly>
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
import { generateCategoryPlaceholder, generateCategoryIcon } from '~/composables/useCategoryPlaceholder'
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

const ocopBadge = computed(() => {
  if (typeof props.entity.ocop_label === 'string') return props.entity.ocop_label
  return ocopBadgeLabel(props.entity as any)
})
const heritageBadge = computed(() => {
  const h = props.entity.attributes?.heritage_level
  if (typeof h !== 'string' || !h.trim()) return null
  const clean = h.trim().replace(/\s*\(.*?\)\s*/g, '').trim()
  if (clean.length <= 26) return clean
  return `${clean.slice(0, 24).replace(/\s+\S*$/, '')}…`
})
const peakLabel = computed(() => {
  const sf = props.seasonFilter
  if (!sf || sf === 'all') return ''
  if (sf === 'flood') return 'Mùa nước nổi'
  return `Tháng ${sf}`
})

const singleTag = computed<{ label: string; tone: 'ocop' | 'accent' | 'neutral' } | null>(() => {
  if (props.entity.type === 'product' && ocopBadge.value) return { label: ocopBadge.value, tone: 'ocop' }
  if (isPeak.value && peakLabel.value) return { label: peakLabel.value, tone: 'accent' }
  if (heritageBadge.value) return { label: heritageBadge.value, tone: 'accent' }
  if (seasonLabel.value && !isYearRoundSeason.value) return { label: seasonLabel.value, tone: 'neutral' }
  if (typeMeta.value?.label) return { label: typeMeta.value.label, tone: 'neutral' }
  if (ocopBadge.value) return { label: ocopBadge.value, tone: 'ocop' }
  return null
})
</script>

<style scoped>
.cover-img { aspect-ratio: 4 / 3; height: auto; }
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
  outline: 2px solid var(--color-focus);
  outline-offset: -2px;
}
.card-body-link {
  color: inherit;
  text-decoration: none;
}
.card-tag {
  position: absolute;
  top: var(--space-3);
  left: var(--space-3);
  z-index: 2;
  pointer-events: none;
  max-width: calc(100% - 68px);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding: 4px 10px;
  border-radius: var(--radius-control);
  font-size: var(--text-2xs);
  font-weight: var(--weight-semibold);
  line-height: 1.25;
  background: var(--color-surface);
  color: var(--color-text);
  border: 1px solid var(--color-border);
}
.card-tag--ocop {
  background: var(--badge-ocop-bg);
  color: var(--color-success);
  border-color: color-mix(in srgb, var(--color-success) 30%, transparent);
}
.card-tag--accent {
  background: var(--color-surface);
  color: var(--color-action);
  border-color: color-mix(in srgb, var(--color-action) 30%, transparent);
}
.card-identity {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.card-name {
  font-family: var(--font-editorial);
  font-weight: var(--weight-semibold);
  font-size: 1.0625rem;
  letter-spacing: -0.015em;
  line-height: 1.32;
  overflow-wrap: break-word;
  text-wrap: pretty;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.card-place-icon {
  flex-shrink: 0;
  font-size: 0.78rem;
  color: var(--color-text-muted);
}
.card-teaser {
  color: var(--color-text-muted);
  overflow-wrap: break-word;
  text-wrap: pretty;
}
.card-footer {
  margin-top: auto;
  padding-top: var(--space-2);
  border-top: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  min-width: 0;
}
.card-cta-cue {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-inline-start: auto;
  color: var(--color-action);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  white-space: nowrap;
}
.cover-disclosure--meta {
  position: static;
  max-width: 100%;
  pointer-events: auto;
  min-width: 0;
}
.cover-disclosure--meta :deep(.image-disclosure) {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--color-text-muted);
  font-size: var(--text-2xs);
  line-height: 1.3;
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
  border-radius: 50%;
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
  border-radius: 50%;
  background: rgba(var(--white-rgb), 0.65);
}
.card-dot.active {
  background: var(--text-on-dark, var(--white));
}
</style>
