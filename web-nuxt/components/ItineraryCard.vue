<template>
  <article class="card cat-itinerary">
    <NuxtLink :to="`/lich-trinh/${itinerary.id}`" class="itinerary-card-link">
      <div
        v-if="coverSrc && !imgErr"
        class="cover cover-img cat-itinerary"
      >
        <img
          :src="coverSrc"
          :alt="itinerary.title || itinerary.name"
          loading="lazy" width="400" height="240" decoding="async"
          @load="($event.target as HTMLElement)?.classList.add('loaded')"
          @error="imgErr = true"
        />
      </div>
      <div
        v-else
        class="cover cover-img cover-generated cat-itinerary"
        :style="{ backgroundImage: placeholderBg }"
      >
        <span class="cover-grain" aria-hidden="true"></span>
        <span class="cover-svg-icon" v-html="placeholderSvg" />
      </div>
      <div class="card-b">
        <span class="card-dateline">{{ dateline }}</span>
        <h3 class="card-name">{{ itinerary.title || itinerary.name }}</h3>
        <span class="card-rule" aria-hidden="true"></span>
        <div class="itinerary-badge-row">
          <span v-if="itinerary.duration" class="itinerary-duration-badge">{{ itinerary.duration }}</span>
          <span class="itinerary-stops-badge">{{ stopCount }} điểm dừng</span>
          <span v-if="isMangThitHeritage" class="itinerary-heritage-badge">
            <IconLine name="shield" aria-hidden="true" />
            <span>Di sản Mang Thít</span>
          </span>
        </div>
        <p class="summary card-teaser">{{ itinerary.summary || itinerary.description || '' }}</p>
      </div>
    </NuxtLink>
    <div v-if="showCustomize" class="itinerary-card-foot">
      <button type="button" class="btn btn-sm btn-outline itinerary-customize-btn" @click="$emit('customize', itinerary)">
        <IconLine name="sliders" aria-hidden="true" />
        <span>Đưa lên tùy chỉnh</span>
      </button>
    </div>
  </article>
</template>

<script setup lang="ts">
import { AREA_META } from '~/composables/useConstants'
import { generateCategoryPlaceholder, generateCategoryIcon } from '~/composables/useCategoryPlaceholder'

const props = defineProps<{
  itinerary: Record<string, any>
  showCustomize?: boolean
}>()

defineEmits<{
  (e: 'customize', itinerary: Record<string, any>): void
}>()

const imgErr = ref(false)
// Cover = real AI-gen Mekong photo per former province (was flat /img/cat/*.jpg illustrations that
// repeated — every "liên vùng" trip showed the same itinerary.jpg). Multi-region/unknown trips
// rotate deterministically by id so adjacent cards show different real photos.
const AREA_PHOTO: Record<string, string> = {
  'vinh-long': '/img/area-vinh-long.webp',
  'ben-tre': '/img/area-ben-tre.webp',
  'tra-vinh': '/img/area-tra-vinh.webp',
}
const ROVING = [
  '/img/spread/cu-lao-an-binh-640.webp',
  '/img/entities/lo-gach-mang-thit.webp',
  '/img/spread/song-nuoc-640.webp',
  '/img/entities/chua-ang.webp',
  '/img/area-vinh-long.webp',
  '/img/area-ben-tre.webp',
  '/img/area-tra-vinh.webp',
  '/img/cat-du-lich.webp',
]
const coverSrc = computed(() => {
  const explicit = props.itinerary.image || props.itinerary.cover
  if (typeof explicit === 'string' && explicit.trim()) return explicit.trim()
  for (const stop of (props.itinerary.stops || [])) {
    const descUrl = stop?.image_descriptors?.[0]?.url
    if (typeof descUrl === 'string' && descUrl.trim()) return descUrl.trim()
  }
  const text = `${props.itinerary.id || ''} ${props.itinerary.title || ''} ${props.itinerary.name || ''} ${props.itinerary.summary || ''}`.toLowerCase()
  if (text.includes('gốm') || text.includes('mang thít') || text.includes('mang-thit') || text.includes('làng nghề')) return '/img/entities/lo-gach-mang-thit.webp'
  if (text.includes('cù lao') || text.includes('an bình') || text.includes('an-binh') || text.includes('miệt vườn') || text.includes('trái cây')) return '/img/spread/cu-lao-an-binh-640.webp'
  if (text.includes('chùa') || text.includes('khmer') || text.includes('tâm linh')) return '/img/entities/chua-ang.webp'
  if (text.includes('ẩm thực') || text.includes('món ngon') || text.includes('ăn')) return '/img/cat-am-thuc.webp'
  if (text.includes('sông') || text.includes('chợ nổi') || text.includes('nước nổi')) return '/img/spread/song-nuoc-640.webp'
  const direct = AREA_PHOTO[props.itinerary.area]
  const id = String(props.itinerary.id || props.itinerary.title || '')
  let h = 0
  for (let i = 0; i < id.length; i++) h = (h * 31 + id.charCodeAt(i)) >>> 0
  if (direct && h % 2 === 0) return direct
  return ROVING[h % ROVING.length]
})
// Deterministic per-itinerary placeholder fallback — seeded by id.
const placeholderBg = computed(() => generateCategoryPlaceholder(props.itinerary.id, 'itinerary'))
const placeholderSvg = computed(() => generateCategoryIcon('itinerary'))

const itineraryAreas = computed(() => Array.isArray(props.itinerary.areas) ? props.itinerary.areas.filter(Boolean) : [])
const areaMeta = computed(() => AREA_META[props.itinerary.area] || { name: props.itinerary.area })
const areaName = computed(() => {
  const primary = areaMeta.value.name
  const extra = itineraryAreas.value
    .filter((key: string) => key !== props.itinerary.area)
    .map((key: string) => AREA_META[key]?.name)
    .filter(Boolean)
  return extra.length ? `${primary} + ${extra.join(', ')}` : primary
})
// stop count drives the curated-trip indicator badge (duration + stops)
const stopCount = computed(() => props.itinerary.stops?.length ?? props.itinerary.days?.reduce((n: number, d: any) => n + (d.stops?.length || 0), 0) ?? 0)
// Dateline eyebrow echoes the Story Card pattern ({LOẠI} · {KHU VỰC}) so itinerary cards
// read as the same "spec-tag" idiom as EntityCard, not a bespoke label.
const dateline = computed(() => `Lịch trình · ${areaName.value}`)

const isMangThitHeritage = computed(() => {
  const area = String(props.itinerary.area || '').toLowerCase()
  const title = String(props.itinerary.title || props.itinerary.name || '').toLowerCase()
  const summary = String(props.itinerary.summary || props.itinerary.description || '').toLowerCase()
  const areas = Array.isArray(props.itinerary.areas) ? props.itinerary.areas.map(String).map(s => s.toLowerCase()) : []
  return (
    area.includes('mang-thit') ||
    areas.some(a => a.includes('mang-thit')) ||
    title.includes('mang thít') ||
    title.includes('gốm') ||
    summary.includes('mang thít') ||
    summary.includes('lò gốm')
  )
})
</script>

<style scoped>
/* ── Story Card parity (echoes EntityCard's editorial idiom, §2 of the narrative system) ── */
.card-name { font-family: var(--font-editorial); font-weight: 600; letter-spacing: -.01em; }
.card-dateline {
  display: inline-block; margin-bottom: 2px;
  font-family: var(--font-sans); font-size: var(--text-2xs); font-weight: 700;
  letter-spacing: .1em; text-transform: uppercase; color: var(--muted);
}
.card-rule {
  display: block; width: 26px; height: 2px; border-radius: 2px; margin: 5px 0 6px;
  background: linear-gradient(90deg, var(--color-material-river) 0%, var(--color-material-amber) 52%, var(--color-material-clay, var(--clay-600)) 100%);
}
.dark .card-rule { background: linear-gradient(90deg, var(--river-legacy-dark) 0%, var(--amber-500) 52%, var(--clay-400) 100%); }
.card-teaser { color: var(--muted); }

.itinerary-badge-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-bottom: var(--space-2);
}

.itinerary-duration-badge,
.itinerary-stops-badge {
  display: inline-flex;
  align-items: center;
  font-size: var(--text-2xs);
  font-weight: var(--weight-medium);
  padding: 2px var(--space-2);
  border-radius: var(--radius-pill, 999px);
  background: var(--bg-alt);
  color: var(--muted);
  border: 1px solid var(--line);
}

.itinerary-heritage-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: var(--text-2xs);
  font-weight: var(--weight-semibold);
  padding: 2px var(--space-2);
  border-radius: var(--radius-pill, 999px);
  background: color-mix(in srgb, var(--mangthit-500) 12%, transparent);
  color: var(--mangthit-500);
  border: 1px solid color-mix(in srgb, var(--mangthit-500) 28%, transparent);
}

.dark .itinerary-duration-badge,
.dark .itinerary-stops-badge {
  background: rgba(var(--white-rgb), 0.05);
  border-color: var(--line);
}

.dark .itinerary-heritage-badge {
  background: color-mix(in srgb, var(--mangthit-500) 18%, transparent);
  border-color: color-mix(in srgb, var(--mangthit-500) 40%, transparent);
}

/* grain overlay — turns the flat generated-placeholder gradient into an intentional
   illustration instead of a bare gradient (anti-slop tell #1) */
.cover-grain {
  position: absolute; inset: 0; z-index: 1; pointer-events: none;
  background-image: var(--grain); background-size: 120px 120px; opacity: .06;
}
.dark .cover-grain { opacity: .09; }
.itinerary-card-link {
  display: flex;
  flex-direction: column;
  flex: 1 1 auto;
  color: inherit;
  text-decoration: none;
}
.itinerary-card-foot {
  padding: 0 var(--space-4) var(--space-4);
  margin-top: auto;
}
.itinerary-customize-btn {
  width: 100%;
  min-height: 44px;
  border-radius: var(--radius-control);
  justify-content: center;
}
</style>
