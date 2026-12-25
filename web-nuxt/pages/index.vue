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
            decoding="async"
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
            decoding="async"
            @error="markHeroImgFailed(activeHero.url)"
          />
          <div class="home-hero-stage__scrim" aria-hidden="true" />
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
                  <span class="home-hero__search-divider" aria-hidden="true" />
                  <NuxtLink to="/ban-do?near=1" class="hero-nearby">
                    <IconLine name="pin" aria-hidden="true" />
                    <span>Gần bạn</span>
                  </NuxtLink>
                </div>
              </div>
            </search>
          </div>
        </div>

        <div class="home-hero__editorial-bar">
          <NuxtLink
            v-if="activeHero.id && activeHero.name"
            :to="entityPath(activeHero.id)"
            class="home-hero__caption"
          >
            <span class="home-hero__caption-text">
              <strong>{{ activeHero.name }}</strong><template v-if="activeHero.place"> · <span>{{ activeHero.place }}</span></template>
            </span>
            <span class="home-hero__caption-arrow" aria-hidden="true">↗</span>
          </NuxtLink>

          <div
            v-if="heroSlides.length > 1"
            class="home-hero__rail"
            role="group"
            aria-label="Chọn ảnh bìa điểm đến"
          >
            <button
              v-for="(slide, idx) in heroSlides"
              :key="slide.id"
              type="button"
              :class="['home-hero__tile', { 'is-active': idx === activeHeroIndex }]"
              :aria-pressed="idx === activeHeroIndex"
              :title="slide.name"
              @click="selectHeroSlide(idx)"
            >
              <span class="home-hero__tile-num">{{ String(idx + 1).padStart(2, '0') }}</span>
              <span class="home-hero__tile-name">{{ heroTileLabel(slide.name) }}</span>
            </button>
          </div>

          <div
            v-if="heroSlides.length > 1"
            class="home-hero__mobile-pager"
            role="group"
            aria-label="Chuyển ảnh bìa điểm đến"
          >
            <button
              type="button"
              class="home-hero__pager-btn"
              aria-label="Ảnh bìa trước"
              @click="selectHeroSlide(activeHeroIndex - 1)"
            >
              <span aria-hidden="true">‹</span>
            </button>
            <span class="home-hero__pager-count">{{ activeHeroIndex + 1 }} / {{ heroSlides.length }}</span>
            <button
              type="button"
              class="home-hero__pager-btn"
              aria-label="Ảnh bìa tiếp theo"
              @click="selectHeroSlide(activeHeroIndex + 1)"
            >
              <span aria-hidden="true">›</span>
            </button>
          </div>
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
          Một số hình ảnh mang tính minh họa và đang được cập nhật ảnh thực tế.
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
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'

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
  const out: Record<string, any> = {
    id: entity.id,
    name: entity.name,
    type: entity.type,
  }
  for (const key of ['area', 'place_area', 'place_name', 'placeName', 'summary', 'card_teaser', 'ocop_label', 'ocop_stars', 'images', 'image_descriptor', 'image_descriptors', 'source_freshness']) {
    if (entity[key] !== undefined && entity[key] !== null) out[key] = entity[key]
  }
  if (!out.card_teaser && !out.summary && typeof entity?.description === 'string' && entity.description.trim()) {
    out.description = entity.description.length > 260 ? entity.description.slice(0, 260) : entity.description
  }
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
  url: string
  alt: string
  isRemote: boolean
}

const HERO_STATIC_FALLBACKS: readonly HeroSlide[] = [
  {
    id: 'chua-ang',
    name: 'Chùa Âng',
    place: 'Phường Long Đức',
    url: '/img/entities/chua-ang.webp',
    alt: 'Kiến trúc vàng của Chùa Âng soi bóng mặt nước',
    isRemote: false,
  },
  {
    id: 'con-phu-da',
    name: 'Cồn Phú Đa',
    place: 'Xã Phú Phụng',
    url: '/img/entities/con-phu-da.webp',
    alt: 'Xuồng du lịch qua rạch dừa nước Cồn Phú Đa',
    isRemote: false,
  },
  {
    id: 'nha-co-cai-cuong',
    name: 'Nhà cổ Cai Cường',
    place: 'Xã An Bình',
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

function heroTileLabel(name: string): string {
  const clean = name.trim()
  if (clean.length <= 28) return clean
  return clean.replace(/^Khu\s+Lưu\s+Niệm\s+Thủ\s+tướng\s+/i, 'Khu lưu niệm ')
}

function toHeroSlide(entity: Entity | undefined): HeroSlide | null {
  if (!entity?.id || !entity?.name) return null
  const thumb = resolveEntityThumb(entity)
  if (!thumb.url) return null
  const rec = entity as Record<string, any>
  return {
    id: String(entity.id),
    name: String(entity.name),
    place: cleanPlainText(rec.placeName || rec.place_name || ''),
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

function selectHeroSlide(index: number) {
  const total = heroSlides.value.length
  if (!total) return
  activeHeroIndex.value = ((index % total) + total) % total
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

const rawHomeSeoTitle = ss('seo.default_title', PROVINCE_CONFIG.identity.seoTitle)
const homeSeoTitle = /^vinh\s*long\s*360\s*:/i.test(rawHomeSeoTitle)
  ? PROVINCE_CONFIG.identity.seoTitle
  : rawHomeSeoTitle.replace(/\bVinhLong360\b/gi, PROVINCE_CONFIG.identity.brandName)
const homeSeoDesc = ss('seo.default_description', 'Cẩm nang du lịch, ẩm thực, đặc sản OCOP và nơi lưu trú tại 124 xã, phường tỉnh Vĩnh Long.')
const homeCanonicalUrl = canonicalUrl('/')
useSeoMeta({
  title: homeSeoTitle,
  description: homeSeoDesc,
  ogTitle: homeSeoTitle,
  ogDescription: homeSeoDesc,
  twitterTitle: homeSeoTitle,
  twitterDescription: homeSeoDesc,
  ogImage: ss('branding.og_image', 'https://vinhlong360.vn/img/og-default.jpg'),
  ogType: 'website',
  ogUrl: homeCanonicalUrl,
  twitterCard: 'summary_large_image',
})

const homeSchema = computed(() => (import.meta.server
  ? buildHomeSchemaGraph({ upcomingEvents: upcomingEvents.value })
  : null))

useHead({
  link: computed(() => [
    { rel: 'canonical' as const, href: homeCanonicalUrl },
    ...(heroSlides.value[0]?.url && !failedHeroUrls.value[heroSlides.value[0].url]
      ? [{
          rel: 'preload' as const,
          as: 'image' as const,
          href: heroSlides.value[0].url,
          fetchpriority: 'high' as const,
        }]
      : []),
  ]),
  script: computed(() => (homeSchema.value
    ? [{
        key: 'site-website-jsonld',
        type: 'application/ld+json',
        innerHTML: safeJsonLd(homeSchema.value),
      }]
    : [])),
})
</script>

<style src="~/assets/css/home-nocturne.css"></style>
