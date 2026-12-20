<template>
  <div
    class="home"
    data-home-pilot="clean-utility-v4"
    data-color-system="tri-region-v1"
    data-page-recipe="homepage"
  >
    <!-- 1. Framed Photographic Editorial Hero (v12 Tri-Region Showcase) -->
    <section class="home-hero" aria-label="Giới thiệu và tìm kiếm" data-home-section="editorial-lead">
      <div class="home-hero-stage" :class="{ 'home-hero-stage--fallback': activeHeroFailed }">
        <div class="home-hero-stage__backdrop" aria-hidden="true">
          <NuxtImg
            v-if="!activeHeroFailed && activeHero.isRemote"
            :key="activeHero.url"
            ref="heroImgRef"
            :src="activeHero.url"
            :alt="activeHero.alt"
            class="home-hero-stage__img"
            width="1280"
            height="620"
            sizes="sm:100vw md:100vw lg:1280px"
            fetchpriority="high"
            loading="eager"
            decoding="sync"
            @error="markHeroImgFailed(activeHero.url)"
          />
          <img
            v-else-if="!activeHeroFailed"
            :key="activeHero.url"
            ref="heroImgRef"
            :src="activeHero.url"
            :alt="activeHero.alt"
            class="home-hero-stage__img"
            width="1280"
            height="620"
            fetchpriority="high"
            loading="eager"
            decoding="sync"
            @error="markHeroImgFailed(activeHero.url)"
          />
          <div class="home-hero-stage__scrim" aria-hidden="true" />
        </div>

        <div class="home-hero__topbar">
          <div class="home-hero__meta">
            <span v-if="activeHero.regionLabel" class="home-hero__region">{{ activeHero.regionLabel }}</span>
            <span v-if="heroSlides.length > 1" class="home-hero__counter">{{ heroCounterLabel }}</span>
          </div>
          <div v-if="heroSlides.length > 1" class="home-hero__nav">
            <button
              type="button"
              class="home-hero__nav-btn"
              aria-label="Điểm đến trước"
              @click="stepHeroSlide(-1)"
            >
              <IconLine name="chevron-left" aria-hidden="true" />
            </button>
            <button
              type="button"
              class="home-hero__nav-btn"
              aria-label="Điểm đến tiếp theo"
              @click="stepHeroSlide(1)"
            >
              <IconLine name="chevron-right" aria-hidden="true" />
            </button>
          </div>
        </div>

        <div class="home-hero__inner">
          <div class="home-hero__content">
            <h1>{{ heroTitle }}</h1>
            <p class="hero-lead">{{ heroSubtitle }}</p>

            <search class="home-hero__search-wrap" aria-label="Tìm kiếm nội dung">
              <div class="home-hero__search-island">
                <div class="home-hero__search-row">
                  <SearchAutocomplete
                    class="hero-search hero-ac"
                    data-color-role="action-primary"
                    :placeholder="heroSearchPlaceholder"
                  />
                  <NuxtLink to="/ban-do?near=1" class="hero-nearby">
                    <IconLine name="pin" aria-hidden="true" />
                    <span>Gần bạn</span>
                  </NuxtLink>
                </div>
              </div>
            </search>
          </div>

          <NuxtLink
            v-if="activeHero.id && activeHero.name"
            :to="entityPath(activeHero.id)"
            class="home-hero__caption"
          >
            <span class="home-hero__caption-text">
              <strong>{{ activeHero.name }}</strong>
              <span v-if="activeHero.place">{{ activeHero.place }}</span>
              <span v-if="activeHero.summary" class="home-hero__caption-desc">{{ activeHero.summary }}</span>
            </span>
            <IconLine name="arrow-right" aria-hidden="true" />
          </NuxtLink>
        </div>

        <div
          v-if="heroSlides.length > 1"
          class="home-hero__rail"
          role="group"
          aria-label="Điểm đến nổi bật trên ảnh bìa"
        >
          <button
            v-for="(slide, idx) in heroSlides"
            :key="slide.id"
            type="button"
            :class="['home-hero__tile', { 'is-active': idx === activeHeroIndex }]"
            :aria-pressed="idx === activeHeroIndex"
            @click="selectHeroSlide(idx)"
          >
            <span class="home-hero__tile-media">
              <img
                :src="slide.url"
                :alt="slide.alt"
                width="192"
                height="120"
                :loading="idx < 3 ? 'eager' : 'lazy'"
                decoding="async"
              />
            </span>
            <span class="home-hero__tile-body">
              <strong class="home-hero__tile-name">{{ slide.name }}</strong>
              <span v-if="slide.place" class="home-hero__tile-place">{{ slide.place }}</span>
            </span>
          </button>
        </div>
      </div>
    </section>

    <!-- 2-5. 4 Independent Minimalist Editorial Sections (16 cards, 4 distinct grids) -->
    <template v-if="!homeFailed">
      <section v-if="homeLoadingSkeleton" class="home-section" aria-labelledby="home-destinations-title" data-home-section="destinations">
        <div class="home-section__head">
          <h2 id="home-destinations-title">Điểm đến và di tích</h2>
          <NuxtLink class="see-all" to="/du-lich" aria-label="Xem tất cả điểm đến">
            <span>Xem tất cả</span>
            <IconLine name="arrow-right" aria-hidden="true" />
          </NuxtLink>
        </div>
        <SkeletonGrid :count="5" />
      </section>

      <template v-else>
        <!-- 2. Điểm đến và Di tích (Bento 1+4 = 5 cards) -->
        <section v-if="destinationItems.length" class="home-section" aria-labelledby="home-destinations-title" data-home-section="destinations">
          <div class="home-section__head">
            <div>
              <h2 id="home-destinations-title">Điểm đến và di tích</h2>
              <FreshnessLine
                v-if="staleDestinationDate !== null"
                status="stale"
                :updated-label="staleDestinationDate"
              />
            </div>
            <NuxtLink class="see-all" to="/du-lich" aria-label="Xem tất cả điểm đến">
              <span>Xem tất cả</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>

          <div :class="['home-bento-1-4', { 'home-bento-1-4--full': destinationItems.length >= 5 }]">
            <EntityCard
              v-for="item in destinationItems"
              :key="item.id"
              :entity="item"
              surface="home"
            />
          </div>
        </section>

        <!-- 3. Món ngon và Quán ăn (Split 1+3 = 4 cards) -->
        <section v-if="cuisineItems.length" class="home-section" aria-labelledby="home-cuisine-title" data-home-section="cuisine">
          <div class="home-section__head">
            <h2 id="home-cuisine-title">Món ngon và quán ăn</h2>
            <NuxtLink class="see-all" to="/am-thuc" aria-label="Xem tất cả món ngon">
              <span>Xem tất cả</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>

          <div :class="['home-split-1-3', { 'home-split-1-3--single': !cuisineStack.length }]">
            <div v-if="cuisineLead" class="home-split-1-3__lead">
              <EntityCard :entity="cuisineLead" surface="home" />
            </div>
            <div v-if="cuisineStack.length" class="home-split-1-3__stack">
              <EntityCard
                v-for="item in cuisineStack"
                :key="item.id"
                :entity="item"
                surface="home"
              />
            </div>
          </div>
        </section>

        <!-- 4. Đặc sản OCOP (Grid 4-col = 4 cards) -->
        <section v-if="ocopItems.length" class="home-section" aria-labelledby="home-ocop-title" data-home-section="ocop">
          <div class="home-section__head">
            <h2 id="home-ocop-title">Đặc sản OCOP</h2>
            <NuxtLink class="see-all" to="/ocop" aria-label="Xem tất cả đặc sản OCOP">
              <span>Xem tất cả</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>

          <div class="home-products-grid">
            <EntityCard
              v-for="item in ocopItems"
              :key="item.id"
              :entity="item"
              surface="home"
            />
          </div>
        </section>

        <!-- 5. Nơi lưu trú (Trio 3-col = 3 cards) -->
        <section v-if="stayItems.length" class="home-section" aria-labelledby="home-stays-title" data-home-section="stays">
          <div class="home-section__head">
            <h2 id="home-stays-title">Nơi lưu trú</h2>
            <NuxtLink class="see-all" to="/luu-tru" aria-label="Xem tất cả nơi lưu trú">
              <span>Xem tất cả</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>

          <div class="home-stays-trio">
            <EntityCard
              v-for="item in stayItems"
              :key="item.id"
              :entity="item"
              surface="home"
            />
          </div>
        </section>

        <p class="home-media-colophon">
          Hình ảnh trên trang là ảnh minh họa, đang được bổ sung ảnh chụp thực tế.
        </p>
      </template>
    </template>

    <!-- Degraded/error fallback -->
    <section v-else class="home-section" data-home-section="recovery">
      <EmptyState
        :tone="homeError ? 'error' : 'empty'"
        :title="homeError ? 'Không thể tải dữ liệu' : 'Chưa có nội dung'"
        :message="homeError ? 'Kết nối đang chậm. Vui lòng thử tải lại trang.' : 'Nội dung đang được bổ sung.'"
      >
        <template #actions>
          <button v-if="homeError" type="button" class="btn btn-outline" @click="refreshHome()">Tải lại</button>
          <NuxtLink v-else to="/du-lich" class="btn btn-outline">Xem điểm đến</NuxtLink>
        </template>
      </EmptyState>
    </section>

  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { computed, ref, watch, onMounted } from 'vue'
import { describeEntityImages } from '~/utils/imageDescriptors'
import { ocopBadgeLabel } from '~/utils/ocop'

const { get: ss } = useSiteSettings()

const HERO_OLD_TITLES = new Set([
  'Tra cứu du lịch, ẩm thực và đặc sản Vĩnh Long',
])

const HERO_OLD_PLACEHOLDERS = new Set([
  'Tìm điểm đến, món ngon, lịch trình…',
  'Tìm điểm đến, đặc sản, lịch trình…',
  'Tìm điểm đến, món ăn, xã phường…',
  'Tìm điểm đến, món ăn, xã, phường…',
])

function trimEntityAttributes(attrs: unknown): Record<string, any> | undefined {
  if (!attrs || typeof attrs !== 'object') return undefined
  const src = attrs as Record<string, any>
  const out: Record<string, any> = {}
  for (const key of ['hook', 'highlight', 'famous_for', 'signature_dish', 'heritage_level', 'origin', 'maker', 'ocop_stars', 'ocop_rank', 'date_start', 'date_end']) {
    if (src[key] !== undefined && src[key] !== null && src[key] !== '') out[key] = src[key]
  }
  return Object.keys(out).length ? out : undefined
}

function trimHomepageEntity(entity: any): Entity {
  const rawDesc = typeof entity?.description === 'string' ? entity.description : ''
  const trimmedDesc = rawDesc.length > 400 ? rawDesc.slice(0, 400) : rawDesc
  const out: Record<string, any> = {
    id: entity.id,
    name: entity.name,
    type: entity.type,
  }
  for (const key of ['area', 'place_area', 'place_name', 'placeName', 'summary', 'card_teaser', 'ocop_label', 'ocop_stars', 'images', 'image_descriptor', 'image_descriptors', 'source_freshness']) {
    if (entity[key] !== undefined && entity[key] !== null) out[key] = entity[key]
  }
  if (trimmedDesc) out.description = trimmedDesc
  const attrs = trimEntityAttributes(entity.attributes)
  if (attrs) out.attributes = attrs
  return out as Entity
}

function trimHomepagePayload(raw: any): Record<string, any> {
  if (!raw || typeof raw !== 'object') return {}
  return {
    hero_showcase: raw.hero_showcase ? trimHomepageEntity(raw.hero_showcase) : null,
    hero_gallery: Array.isArray(raw.hero_gallery) ? raw.hero_gallery.slice(0, 6).map(trimHomepageEntity) : [],
    experiences: Array.isArray(raw.experiences) ? raw.experiences.slice(0, 8).map(trimHomepageEntity) : [],
    top_dishes: Array.isArray(raw.top_dishes) ? raw.top_dishes.slice(0, 4).map(trimHomepageEntity) : [],
    products: Array.isArray(raw.products) ? raw.products.slice(0, 4).map(trimHomepageEntity) : [],
    stays: Array.isArray(raw.stays) ? raw.stays.slice(0, 3).map(trimHomepageEntity) : [],
    upcoming_events: Array.isArray(raw.upcoming_events)
      ? raw.upcoming_events.slice(0, 4).map((ev: any) => ({
          id: ev.id,
          name: ev.name,
          place_name: ev.place_name,
          place_area: ev.place_area,
          attributes: trimEntityAttributes(ev.attributes),
        }))
      : [],
  }
}

interface HeroSlide {
  id: string
  name: string
  place: string
  regionLabel: string
  summary: string
  url: string
  alt: string
  isRemote: boolean
}

const AREA_LABELS: Record<string, string> = {
  'vinh-long': 'Vĩnh Long',
  'ben-tre': 'Bến Tre',
  'tra-vinh': 'Trà Vinh',
}

const HERO_STATIC_FALLBACKS: readonly HeroSlide[] = [
  {
    id: 'chua-ang',
    name: 'Chùa Âng',
    place: 'Phường Nguyệt Hóa',
    regionLabel: 'Trà Vinh',
    summary: 'Quần thể chùa Khmer cổ soi bóng bên mặt nước ao sen.',
    url: '/img/entities/chua-ang.webp',
    alt: 'Kiến trúc vàng của Chùa Âng soi bóng mặt nước',
    isRemote: false,
  },
  {
    id: 'con-phu-da',
    name: 'Cồn Phú Đa',
    place: 'Xã Phú Phụng',
    regionLabel: 'Bến Tre',
    summary: 'Con rạch rợp bóng dừa nước cùng xuồng chèo trên sông.',
    url: '/img/entities/con-phu-da.webp',
    alt: 'Xuồng du lịch qua rạch dừa nước Cồn Phú Đa',
    isRemote: false,
  },
  {
    id: 'nha-co-cai-cuong',
    name: 'Nhà cổ Cai Cường',
    place: 'Xã An Bình',
    regionLabel: 'Vĩnh Long',
    summary: 'Ngôi nhà gỗ kết hợp kiến trúc Đông Tây trên cù lao An Bình.',
    url: '/img/entities/nha-co-cai-cuong.webp',
    alt: 'Mặt tiền Nhà cổ Cai Cường trên cù lao An Bình',
    isRemote: false,
  },
]

const failedHeroUrls = ref<Record<string, boolean>>({})
const activeHeroIndex = ref(0)
const heroImgRef = ref<HTMLImageElement | { $el?: HTMLImageElement } | null>(null)

function markHeroImgFailed(url: string) {
  if (!url || failedHeroUrls.value[url]) return
  failedHeroUrls.value = { ...failedHeroUrls.value, [url]: true }
}

function checkHydratedHeroImg() {
  const raw = heroImgRef.value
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
    markHeroImgFailed(el.getAttribute('src') || el.currentSrc)
  }
}

const { favorites } = useFavorites()
const { isLoggedIn } = useAuth()
const { show: showToast } = useToast()

if (import.meta.client) {
  let greeted = false
  watch(isLoggedIn, (now, prev) => {
    if (now && !prev && !greeted) {
      greeted = true
      const n = favorites.value.length
      showToast(n ? `Chào mừng trở lại. Bạn có ${n} mục đã lưu.` : 'Chào mừng trở lại.', 'info')
    }
  })
}

const homeAsyncData = useAsyncData(
  'homepage',
  () => apiFetch<any>('/api/homepage'),
  { transform: trimHomepagePayload },
)
const { data: homeData, error: homeError, pending: homePending, refresh: refreshHome } = homeAsyncData

const experiences = computed<Entity[]>(() => homeData.value?.experiences || [])
const topDishes = computed<Entity[]>(() => homeData.value?.top_dishes || [])
const productsAll = computed<Entity[]>(() => homeData.value?.products || [])
const staysAll = computed<Entity[]>(() => homeData.value?.stays || [])
const upcomingEvents = computed<any[]>(() => homeData.value?.upcoming_events || [])

function cleanPlainText(value: unknown): string {
  return String(value ?? '').replace(/\s*[—–]\s*/g, ' · ').trim()
}

function resolveEntityThumb(entity: Entity | undefined): { url: string | null; alt: string; isRemote: boolean } {
  if (!entity) return { url: null, alt: '', isRemote: false }
  const descriptor = describeEntityImages(entity).find(d => d.url !== null)
  if (!descriptor?.url) return { url: null, alt: entity.name || '', isRemote: false }
  return {
    url: descriptor.url,
    alt: descriptor.alt || entity.name || '',
    isRemote: isRemoteUrl(descriptor.url),
  }
}

function isOcopTagged(entity: Entity): boolean {
  if (entity.type === 'product') return true
  if (entity.ocop_label || entity.ocop_stars) return true
  return Boolean(ocopBadgeLabel(entity as any))
}

const destinationItems = computed<Entity[]>(() => {
  const cleanTourism = experiences.value.filter(item => !isOcopTagged(item))
  const preferredTourism = cleanTourism.filter(item => item.type !== 'craft_village')
  const nonProduct = experiences.value.filter(item => item.type !== 'product')
  const seen = new Set<string>()
  const picked: Entity[] = []

  for (const item of [...preferredTourism, ...cleanTourism, ...nonProduct]) {
    if (!item?.id || seen.has(String(item.id))) continue
    seen.add(String(item.id))
    picked.push(item)
    if (picked.length >= 5) break
  }
  return picked
})

const cuisineItems = computed<Entity[]>(() => topDishes.value.slice(0, 4))
const cuisineLead = computed<Entity | null>(() => cuisineItems.value[0] || null)
const cuisineStack = computed<Entity[]>(() => cuisineItems.value.slice(1, 4))

const ocopItems = computed<Entity[]>(() => productsAll.value.slice(0, 4))

const stayItems = computed<Entity[]>(() => staysAll.value.slice(0, 3))

function shortenHeroSummary(value: unknown): string {
  const clean = cleanPlainText(value)
  if (!clean) return ''
  return clean.length > 96 ? `${clean.slice(0, 93).replace(/\s+\S*$/, '')}…` : clean
}

function toHeroSlide(entity: Entity | undefined): HeroSlide | null {
  if (!entity?.id || !entity?.name) return null
  const thumb = resolveEntityThumb(entity)
  if (!thumb.url) return null
  const rec = entity as Record<string, any>
  const rawArea = String(rec.place_area || rec.area || '').trim()
  return {
    id: String(entity.id),
    name: String(entity.name),
    place: cleanPlainText(rec.placeName || rec.place_name || ''),
    regionLabel: AREA_LABELS[rawArea] || '',
    summary: shortenHeroSummary(rec.summary || rec.card_teaser || rec.attributes?.hook),
    url: thumb.url,
    alt: thumb.alt || String(entity.name),
    isRemote: thumb.isRemote,
  }
}

const heroSlides = computed<HeroSlide[]>(() => {
  const apiGallery = Array.isArray(homeData.value?.hero_gallery)
    ? (homeData.value.hero_gallery as Entity[])
    : []
  const apiLead = homeData.value?.hero_showcase as Entity | undefined
  const pool: Entity[] = [
    ...apiGallery,
    ...(apiLead ? [apiLead] : []),
    ...experiences.value.filter(e => !isOcopTagged(e) && e.type !== 'craft_village'),
    ...experiences.value,
  ]
  const seen = new Set<string>()
  const slides: HeroSlide[] = []
  for (const candidate of pool) {
    const slide = toHeroSlide(candidate)
    if (!slide || seen.has(slide.id)) continue
    seen.add(slide.id)
    slides.push(slide)
    if (slides.length >= 6) break
  }
  return slides.length ? slides : [...HERO_STATIC_FALLBACKS]
})

const activeHero = computed<HeroSlide>(() => {
  const list = heroSlides.value
  const safeIndex = activeHeroIndex.value >= 0 && activeHeroIndex.value < list.length ? activeHeroIndex.value : 0
  return list[safeIndex] || HERO_STATIC_FALLBACKS[0]!
})

const activeHeroFailed = computed(() => Boolean(failedHeroUrls.value[activeHero.value.url]))

const heroCounterLabel = computed(() => {
  const total = heroSlides.value.length
  const current = Math.min(activeHeroIndex.value, Math.max(total - 1, 0)) + 1
  return `${String(current).padStart(2, '0')} / ${String(total).padStart(2, '0')}`
})

function selectHeroSlide(index: number) {
  const total = heroSlides.value.length
  if (!total) return
  activeHeroIndex.value = ((index % total) + total) % total
}

function stepHeroSlide(delta: number) {
  selectHeroSlide(activeHeroIndex.value + delta)
}

watch(
  () => heroSlides.value.length,
  (len) => {
    if (activeHeroIndex.value >= len) activeHeroIndex.value = 0
  },
)

const heroTitle = computed(() => {
  const custom = ss<string>('homepage.hero_title', '').trim()
  if (custom && !HERO_OLD_TITLES.has(custom)) return custom
  return 'Cẩm nang du lịch và đặc sản Vĩnh Long'
})

const heroSubtitle = computed(() => {
  const val = ss<string>('homepage.hero_subtitle', '').trim()
  if (
    val
    && !val.startsWith('Tìm điểm đến, món ngon, lễ hội và lịch trình phù hợp')
    && !val.startsWith('Thông tin 124 xã, phường:')
  ) {
    return val
  }
  return 'Di tích, món ngon, đặc sản OCOP và nơi lưu trú khắp 124 xã, phường tỉnh Vĩnh Long.'
})

const heroSearchPlaceholder = computed(() => {
  const val = ss<string>('homepage.search_placeholder', '').trim()
  if (val && !HERO_OLD_PLACEHOLDERS.has(val)) return val
  return 'Tìm địa điểm, món ngon, OCOP…'
})

const staleDestinationDate = computed<string | null>(() => {
  const stale = destinationItems.value.find(item => item.source_freshness?.freshness_status === 'stale')
  if (!stale) return null
  return String(stale.source_freshness?.updated_at || '').slice(0, 10)
})

const hasHomepageContent = computed(
  () => !!(experiences.value.length || topDishes.value.length || productsAll.value.length || staysAll.value.length),
)
const homeFailed = computed(() => !homePending.value && (!!homeError.value || (!!homeData.value && !hasHomepageContent.value)))
const homeLoadingSkeleton = computed(() => !hasHomepageContent.value && !homeFailed.value)

onMounted(() => {
  checkHydratedHeroImg()
  if (homeError.value || !hasHomepageContent.value) refreshHome()
})

await homeAsyncData

const homeSeoTitle = ss('seo.default_title', 'VinhLong360: Du lịch và đặc sản Vĩnh Long')
const homeSeoDesc = ss('seo.default_description', 'Cẩm nang du lịch, ẩm thực, đặc sản OCOP và nơi lưu trú tại 124 xã, phường tỉnh Vĩnh Long.')
useSeoMeta({
  title: homeSeoTitle,
  description: homeSeoDesc,
  ogTitle: homeSeoTitle,
  ogDescription: homeSeoDesc,
  twitterTitle: homeSeoTitle,
  twitterDescription: homeSeoDesc,
  ogImage: ss('branding.og_image', 'https://vinhlong360.vn/img/og-default.jpg'),
  ogType: 'website',
  ogUrl: 'https://vinhlong360.vn/',
  twitterCard: 'summary_large_image',
})

const homeSchema = computed(() => buildHomeSchemaGraph({
  upcomingEvents: upcomingEvents.value,
}))

useHead({
  link: computed(() => [
    { rel: 'canonical' as const, href: canonicalUrl('/') },
    ...(heroSlides.value[0]?.url && !failedHeroUrls.value[heroSlides.value[0].url]
      ? [{
          rel: 'preload' as const,
          as: 'image' as const,
          href: heroSlides.value[0].url,
          fetchpriority: 'high' as const,
        }]
      : []),
  ]),
  script: computed(() => [
    {
      key: 'site-website-jsonld',
      type: 'application/ld+json',
      innerHTML: safeJsonLd(homeSchema.value),
    },
  ]),
})
</script>

<style src="~/assets/css/home-nocturne.css"></style>
