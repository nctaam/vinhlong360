<template>
  <div
    class="home"
    data-home-pilot="clean-utility-v4"
    data-color-system="tri-region-v1"
    data-page-recipe="homepage"
  >
    <!-- 1. Framed Photographic Editorial Hero -->
    <section class="home-hero" aria-label="Tìm kiếm và truy cập nhanh" data-home-section="editorial-lead">
      <div class="home-hero-stage" :class="{ 'home-hero-stage--fallback': heroImgError }">
        <div class="home-hero-stage__backdrop" aria-hidden="true">
          <NuxtImg
            v-if="!heroImgError && heroShowcase.isRemote"
            ref="heroImgRef"
            :src="heroShowcase.url"
            :alt="heroShowcase.alt"
            class="home-hero-stage__img"
            width="1280"
            height="440"
            sizes="sm:100vw md:100vw lg:1280px"
            fetchpriority="high"
            loading="eager"
            decoding="sync"
            @error="heroImgError = true"
          />
          <img
            v-else-if="!heroImgError"
            ref="heroImgRef"
            :src="heroShowcase.url"
            :alt="heroShowcase.alt"
            class="home-hero-stage__img"
            width="1280"
            height="440"
            fetchpriority="high"
            loading="eager"
            decoding="sync"
            @error="heroImgError = true"
          />
          <div class="home-hero-stage__scrim" aria-hidden="true" />
        </div>

        <div class="home-hero__inner">
          <div class="home-hero__content">
            <h1>{{ heroTitle }}</h1>
            <p class="hero-lead">{{ heroSubtitle }}</p>

            <search class="home-hero__search-wrap" aria-label="Tìm kiếm trên trang">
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
            v-if="heroShowcase.id && heroShowcase.name"
            :to="entityPath(heroShowcase.id)"
            class="home-hero__caption"
          >
            <span class="home-hero__caption-text">
              <strong>{{ heroShowcase.name }}</strong>
              <span v-if="heroShowcase.place">{{ heroShowcase.place }}</span>
            </span>
            <IconLine name="arrow-right" aria-hidden="true" />
          </NuxtLink>
        </div>
      </div>
    </section>

    <!-- 2-5. 4 Independent Minimalist Editorial Sections (16 cards, 4 distinct grids) -->
    <template v-if="!homeFailed">
      <section v-if="homeLoadingSkeleton" class="home-section" aria-labelledby="home-destinations-title" data-home-section="destinations">
        <div class="home-section__head">
          <h2 id="home-destinations-title">Điểm đến và Di tích</h2>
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
              <h2 id="home-destinations-title">Điểm đến và Di tích</h2>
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
            <h2 id="home-cuisine-title">Món ngon và Quán ăn</h2>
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
          Hình ảnh trên trang hiện là ảnh minh họa; ảnh chụp thực tế tại địa phương đang được bổ sung dần.
        </p>
      </template>
    </template>

    <!-- Degraded/error fallback -->
    <section v-else class="home-section" data-home-section="recovery">
      <EmptyState
        :tone="homeError ? 'error' : 'empty'"
        title="Đang cập nhật dữ liệu"
        :message="homeError ? 'Kết nối đang chậm. Vui lòng thử tải lại trang.' : 'Nội dung đang được bổ sung.'"
      >
        <template #actions>
          <button v-if="homeError" type="button" class="btn btn-outline" @click="refreshHome()">Tải lại</button>
          <NuxtLink v-else to="/du-lich" class="btn btn-outline">Khám phá điểm đến</NuxtLink>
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
])

const heroImgError = ref(false)
const heroImgRef = ref<HTMLImageElement | { $el?: HTMLImageElement } | null>(null)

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
    heroImgError.value = true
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

const homeAsyncData = useAsyncData('homepage', () => apiFetch<any>('/api/homepage'))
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

const heroShowcase = computed(() => {
  const leadId = destinationItems.value[0]?.id
  const fromApi = homeData.value?.hero_showcase as Entity | undefined
  const featured = (fromApi && fromApi.id !== leadId && resolveEntityThumb(fromApi).url ? fromApi : null)
    || experiences.value.find(e => e.id !== leadId && !isOcopTagged(e) && e.type !== 'craft_village' && resolveEntityThumb(e).url)
    || experiences.value.find(e => e.id !== leadId && resolveEntityThumb(e).url)
    || experiences.value.find(e => resolveEntityThumb(e).url)
  if (featured) {
    const thumb = resolveEntityThumb(featured)
    return {
      id: featured.id,
      name: featured.name,
      place: cleanPlainText((featured as Record<string, any>).placeName || featured.place_name || ''),
      url: thumb.url || '/img/entities/cu-lao-an-binh.webp',
      alt: thumb.alt || featured.name,
      isRemote: thumb.isRemote,
    }
  }
  return {
    id: 'cu-lao-an-binh',
    name: 'Cù lao An Bình',
    place: 'Xã An Bình, tỉnh Vĩnh Long',
    url: '/img/entities/cu-lao-an-binh.webp',
    alt: 'Khung cảnh sông nước miệt vườn Vĩnh Long',
    isRemote: false,
  }
})

watch(() => heroShowcase.value.url, () => {
  heroImgError.value = false
})

const heroTitle = computed(() => {
  const custom = ss<string>('homepage.hero_title', '').trim()
  if (custom && !HERO_OLD_TITLES.has(custom)) return custom
  return 'Cẩm nang du lịch và đặc sản Vĩnh Long'
})

const heroSubtitle = computed(() => {
  const val = ss<string>('homepage.hero_subtitle', '').trim()
  if (val && !val.startsWith('Tìm điểm đến, món ngon, lễ hội và lịch trình phù hợp')) {
    return val
  }
  return 'Thông tin 124 xã, phường: di tích, món ăn địa phương, sản phẩm OCOP và chỗ nghỉ.'
})

const heroSearchPlaceholder = computed(() => {
  const val = ss<string>('homepage.search_placeholder', '').trim()
  if (val && !HERO_OLD_PLACEHOLDERS.has(val)) return val
  return 'Tìm điểm đến, món ăn, xã, phường…'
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

useSeoMeta({
  title: ss('seo.default_title', 'VinhLong360: Du lịch và sản phẩm địa phương'),
  description: ss('seo.default_description', 'Cổng thông tin du lịch, ẩm thực, sản phẩm OCOP, bản đồ và lịch trình tỉnh Vĩnh Long.'),
  ogTitle: ss('seo.default_title', 'VinhLong360: Du lịch và sản phẩm địa phương'),
  ogDescription: ss('seo.default_description', 'Cổng thông tin du lịch, ẩm thực, sản phẩm OCOP, bản đồ và lịch trình tỉnh Vĩnh Long.'),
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
    ...(!heroImgError.value && heroShowcase.value.url
      ? [{
          rel: 'preload' as const,
          as: 'image' as const,
          href: heroShowcase.value.url,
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
