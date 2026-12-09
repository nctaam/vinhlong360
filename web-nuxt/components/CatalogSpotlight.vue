<template>
  <section v-if="pick" class="block reveal">
    <div :class="['cspot-bento', { 'cspot-bento--with-satellites': satellites.length > 0 }]">
      <div
        class="cspot"
        :data-color-recipe="colorRecipe || undefined"
        :data-material-accent="spotlightMaterialAccent"
      >
        <NuxtLink :to="entityPath(pick.id)" class="cspot-visual" :style="(!leadPhotoUrl || leadImgError) ? { backgroundImage: bg } : undefined" :aria-label="pick.name">
          <img
            v-if="leadPhotoUrl && !leadImgError"
            :src="leadPhotoUrl"
            :alt="pick.name"
            class="cspot-photo"
            :class="{ 'is-loaded': leadImgLoaded }"
            loading="lazy"
            decoding="async"
            width="900"
            height="560"
            @load="leadImgLoaded = true"
            @error="leadImgError = true"
          >
          <span v-if="region" class="cspot-region">{{ region }}</span>
          <span v-if="!leadPhotoUrl || leadImgError" class="cspot-icon" v-html="icon" aria-hidden="true" />
        </NuxtLink>
        <div class="cspot-body">
          <span class="cspot-kicker">{{ meta?.label }} · Đáng chú ý</span>
          <h2 class="cspot-h">{{ pick.name }}</h2>
          <span class="cspot-rule" aria-hidden="true"></span>
          <div class="cspot-badges">
            <span v-if="isPeak" class="cspot-badge cspot-badge-peak">Đang mùa</span>
            <span v-else-if="isAllYear" class="cspot-badge cspot-badge-year">Quanh năm</span>
            <span v-if="relCount >= 3" class="cspot-badge cspot-badge-pop">{{ relCount }} liên kết</span>
          </div>
          <p v-if="pick.summary" class="cspot-sum">{{ pick.summary }}</p>
          <NuxtLink :to="entityPath(pick.id)" class="btn btn-primary cspot-cta">
            Xem chi tiết <IconLine name="arrow-right" aria-hidden="true" />
          </NuxtLink>
        </div>
      </div>

      <div v-if="satellites.length" class="cspot-satellites" role="group" aria-label="Gợi ý cùng chuyên mục">
        <NuxtLink
          v-for="sat in satellites"
          :key="sat.id"
          :to="entityPath(sat.id)"
          class="cspot-sat-card"
        >
          <span class="cspot-sat-thumb">
            <img
              v-if="sat.photoUrl"
              :src="sat.photoUrl"
              :alt="sat.name"
              loading="lazy"
              decoding="async"
              width="240"
              height="180"
              @error="($event.target as HTMLImageElement).style.display = 'none'"
            >
          </span>
          <span class="cspot-sat-body">
            <span class="cspot-sat-kicker">{{ sat.typeLabel }}<template v-if="sat.regionName"> · {{ sat.regionName }}</template></span>
            <strong class="cspot-sat-title">{{ sat.name }}</strong>
            <span class="cspot-sat-sum">{{ sat.summary }}</span>
          </span>
          <IconLine name="arrow-right" class="cspot-sat-arrow" aria-hidden="true" />
        </NuxtLink>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
// Spotlight Bento dùng-chung cho trang catalog — kết hợp thẻ nổi bật dùng ảnh thực tế của
// thực thể + 2 thẻ vệ tinh ngang gọn bên cạnh (chỉ render khi items >= 2).
import type { Entity } from '~/types'
import { TYPE_META, AREA_META } from '~/composables/useConstants'
import { generateCategoryPlaceholder, generateCategoryIcon } from '~/composables/useCategoryPlaceholder'
import { inSeason, isYearRound } from '~/composables/useSeason'
import { resolveRegionalAccent } from '~/utils/regionalColor'
import { describeEntityImages } from '~/utils/imageDescriptors'

const props = defineProps<{
  items: Entity[]
  colorRecipe?: 'tri-region-v1'
}>()

const leadImgError = ref(false)
const leadImgLoaded = ref(false)

const pick = computed<any>(() => {
  const pool = (props.items || []).filter((e: any) => (e?.summary || '').trim().length >= 80)
  if (!pool.length) return null
  return pool.reduce((best: any, cur: any) =>
    (cur?.summary || '').length > (best?.summary || '').length ? cur : best
  )
})

watch(() => pick.value?.id, () => {
  leadImgError.value = false
  leadImgLoaded.value = false
})

const meta = computed(() => pick.value ? (TYPE_META[pick.value.type] || { label: pick.value.type, cat: 'place' }) : null)
const spotlightMaterialAccent = computed(() => props.colorRecipe === 'tri-region-v1'
  ? resolveRegionalAccent(pick.value?.type)
  : undefined)
const SPOTLIGHT_CATEGORY_IMAGES: Record<string, string> = {
  place: '/img/cat-du-lich.webp',
  attraction: '/img/cat-du-lich.webp',
  experience: '/img/spread/cu-lao-an-binh-640.webp',
  dish: '/img/cat-am-thuc.webp',
  product: '/img/cat-ocop.webp',
  craft: '/img/entities/lo-gach-mang-thit.webp',
  accommodation: '/img/cat-luu-tru.webp',
  event: '/img/cat-le-hoi.webp',
  nature: '/img/spread/song-nuoc-640.webp',
  history: '/img/entities/van-thanh-mieu.webp',
}

const leadPhotoUrl = computed(() => {
  if (!pick.value) return ''
  const descs = describeEntityImages(pick.value)
  return descs.find(d => d.url && d.source_class !== 'placeholder')?.url || ''
})

const satellites = computed(() => {
  if (!pick.value) return []
  return (props.items || [])
    .filter((e: any) => e?.id && e.id !== pick.value.id && (e?.summary || '').trim().length >= 40)
    .slice(0, 2)
    .map((e: any) => {
      const m = TYPE_META[e.type] || { label: e.type, cat: 'place' }
      const areaKey = e.area || e.attributes?.area || e.place_area
      const areaObj = areaKey ? (AREA_META as Record<string, { name: string }>)[String(areaKey)] : null
      const descs = describeEntityImages(e)
      const photoUrl = descs.find(d => d.url && d.source_class !== 'placeholder')?.url || ''
      return {
        id: e.id,
        name: e.name,
        summary: e.summary,
        typeLabel: m.label,
        regionName: areaObj ? areaObj.name : '',
        photoUrl,
      }
    })
})

const bg = computed(() => {
  if (!pick.value || !meta.value) return ''
  const placeholder = generateCategoryPlaceholder(pick.value.id, meta.value.cat)
  const catPhoto = SPOTLIGHT_CATEGORY_IMAGES[meta.value.cat] || '/img/cat-du-lich.webp'
  return `var(--scrim-hero), url(${catPhoto}), ${placeholder}`
})
const icon = computed(() => meta.value ? generateCategoryIcon(meta.value.cat) : '')
const region = computed(() => {
  const a = pick.value?.area || pick.value?.attributes?.area || pick.value?.attributes?.province
  if (!a) return ''
  const m = (AREA_META as Record<string, { name: string }>)[String(a)]
  return m ? m.name : String(a)
})

const currentMonth = String(new Date().getMonth() + 1)
const isPeak = computed(() => pick.value && inSeason(pick.value, currentMonth))
const isAllYear = computed(() => pick.value && isYearRound(pick.value?.season))
const relCount = computed(() => pick.value?.relationship_total || 0)
</script>

<style scoped>
.cspot-bento {
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-5);
  border-block: 1px solid var(--color-border);
  padding-block: var(--space-6);
}
.cspot {
  display: grid; grid-template-columns: 1.05fr 1fr; gap: var(--space-6);
  align-items: stretch; background: transparent; border: 0;
  border-radius: 0;
  overflow: hidden; box-shadow: none;
  contain: layout style paint;
}
.dark .cspot {
  box-shadow: none;
}
@media (max-width: 760px) { .cspot { grid-template-columns: 1fr; } }
.cspot-visual {
  position: relative; min-height: 260px; aspect-ratio: 16 / 10;
  background-color: var(--color-surface-subtle);
  background-size: cover; background-position: center;
  display: flex; align-items: center; justify-content: center;
  border-radius: var(--radius-surface-refined, var(--radius-surface));
  overflow: hidden; text-decoration: none; isolation: isolate;
}
@media (max-width: 760px) { .cspot-visual { min-height: 180px; } }
.cspot-visual::before {
  content: ""; position: absolute; inset: -18%; z-index: 0; pointer-events: none;
  background: radial-gradient(46% 46% at 34% 30%, rgba(var(--white-rgb),.22) 0%, transparent 68%);
}
.cspot-photo {
  position: absolute; inset: 0; z-index: 0;
  width: 100%; height: 100%; object-fit: cover;
  opacity: 1; transition: transform 0.45s var(--ease-out-expo), opacity 0.3s ease;
}
.cspot-visual:hover .cspot-photo { transform: scale(1.03); }
.cspot-region, .cspot-icon { position: relative; z-index: 1; }
.cspot-icon { width: 112px; height: 112px; opacity: .86; color: var(--text-on-dark, var(--white)); filter: drop-shadow(0 4px 14px rgba(var(--black-rgb),.26)); }
@media (max-width: 760px) { .cspot-icon { width: 84px; height: 84px; } }
.cspot-icon :deep(svg) { width: 100%; height: 100%; display: block; }
.cspot-region {
  position: absolute; top: var(--space-4); left: var(--space-4);
  padding: var(--space-1) var(--space-3); background: rgba(var(--black-rgb),.82); color: var(--text-on-dark, var(--white));
  border-radius: var(--radius-pill, 999px); font-size: var(--text-xs); font-weight: var(--weight-semibold);
}
.cspot-body {
  padding: var(--space-3) 0;
  display: flex; flex-direction: column; justify-content: center; gap: var(--space-3); min-width: 0;
}
@media (max-width: 760px) { .cspot-body { padding: var(--space-2) 0 0; } }
.cspot-kicker { font-size: var(--text-xs); font-weight: var(--weight-bold); text-transform: uppercase; letter-spacing: .05em; color: var(--catalog-legacy-primary-fg-strong); }
.cspot[data-color-recipe='tri-region-v1'] .cspot-kicker { color: var(--color-brand); }
.cspot-h { margin: 0; font-family: var(--font-editorial); font-weight: 600; font-size: clamp(1.4rem, 3vw, 2rem); line-height: var(--leading-snug); letter-spacing: -.01em; }
.cspot-rule {
  display: block; width: 30px; height: 2px; border-radius: 2px; margin: var(--space-2) 0 0;
  background: linear-gradient(90deg, var(--catalog-legacy-rule-river) 0%, var(--catalog-legacy-rule-amber) 52%, var(--catalog-legacy-rule-clay) 100%);
}
.dark .cspot-rule { background: linear-gradient(90deg, var(--catalog-legacy-rule-river-dark) 0%, var(--catalog-legacy-rule-amber-dark) 52%, var(--catalog-legacy-rule-clay-dark) 100%); }
.cspot[data-color-recipe='tri-region-v1'] .cspot-rule { background: var(--tri-region-material-accent); }
.cspot-sum { margin: 0; color: var(--color-text-muted); line-height: var(--leading-relaxed); display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden; }
.cspot-badges { display: flex; gap: var(--space-2); flex-wrap: wrap; }
.cspot-badge { font-size: var(--text-xs); font-weight: var(--weight-semibold); padding: var(--space-1) var(--space-2); border-radius: var(--radius-pill, 999px); background: transparent; border: 1px solid currentColor; }
.cspot-badge-peak { color: var(--color-material-clay); }
.cspot-badge-year { color: var(--color-material-river); }
.cspot-badge-pop { color: var(--color-material-amber); }
.dark .cspot-badge-peak { color: var(--clay-400); }
.dark .cspot-badge-year { color: var(--catalog-legacy-rule-river-dark); }
.dark .cspot-badge-pop { color: var(--amber-500); }
.cspot-cta {
  align-self: flex-start;
  margin-top: var(--space-2);
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  min-height: 44px;
  transition: background var(--duration-fast) var(--ease-out), transform var(--duration-fast) var(--ease-out-expo), box-shadow var(--duration-fast) var(--ease-out-expo);
}
.cspot-cta:hover :deep(.line-icon) {
  transform: translateX(2px);
}
.cspot-cta :deep(.line-icon) {
  transition: transform var(--duration-fast) var(--ease-out-expo);
}

.cspot-satellites {
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-4);
}
@media (min-width: 760px) {
  .cspot-satellites {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.cspot-sat-card {
  display: grid;
  grid-template-columns: 108px minmax(0, 1fr) auto;
  align-items: center;
  gap: var(--space-4);
  min-height: 44px;
  padding: var(--space-3);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  text-decoration: none;
  color: var(--color-text);
  transition: border-color 0.2s ease, transform 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}
.cspot-sat-card:hover {
  border-color: var(--color-action);
  transform: translateY(-2px);
}
.cspot-sat-card:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.cspot-sat-thumb {
  width: 108px;
  aspect-ratio: 4 / 3;
  border-radius: var(--radius-control);
  overflow: hidden;
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
}
.cspot-sat-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.cspot-sat-body {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}
.cspot-sat-kicker {
  font-size: var(--text-2xs);
  font-weight: var(--weight-bold);
  text-transform: uppercase;
  letter-spacing: var(--tracking-wide);
  color: var(--color-text-muted);
}
.cspot-sat-title {
  font-family: var(--font-editorial);
  font-size: var(--text-base);
  line-height: 1.3;
  color: var(--color-text);
}
.cspot-sat-sum {
  font-size: var(--text-xs);
  line-height: 1.45;
  color: var(--color-text-muted);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.cspot-sat-arrow {
  color: var(--color-action);
  transition: transform 0.2s ease;
}
.cspot-sat-card:hover .cspot-sat-arrow {
  transform: translateX(3px);
}
@media (max-width: 480px) {
  .cspot-sat-card {
    grid-template-columns: 84px minmax(0, 1fr) auto;
    gap: var(--space-3);
  }
  .cspot-sat-thumb { width: 84px; }
}

@media (prefers-reduced-motion: reduce) {
  .cspot-visual::before { animation: none; }
  .cspot-photo, .cspot-sat-card, .cspot-sat-arrow { transition: none; }
  .cspot-cta :deep(.line-icon) { transform: none !important; }
}
</style>
