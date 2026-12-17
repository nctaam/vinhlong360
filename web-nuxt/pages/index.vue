<template>
  <div
    class="home"
    data-home-pilot="clean-utility-v4"
    data-color-system="tri-region-v1"
    data-page-recipe="homepage"
  >
    <div class="sr-only" role="region" data-home-section="context" aria-label="Địa bàn tra cứu">Địa bàn tra cứu: Vĩnh Long</div>

    <!-- 1. Framed Photographic Editorial Hero (bentre.net inspiration) -->
    <section class="home-hero" aria-label="Tìm kiếm và truy cập nhanh" data-home-section="editorial-lead">
      <div class="home-hero-stage" :class="{ 'home-hero-stage--fallback': heroImgError }">
        <NuxtImg
          v-if="!heroImgError && heroShowcase.isRemote"
          :src="heroShowcase.url"
          :alt="heroShowcase.alt"
          class="home-hero-stage__img"
          width="1280"
          height="520"
          sizes="sm:100vw md:100vw lg:1280px"
          fetchpriority="high"
          loading="eager"
          decoding="async"
          @error="heroImgError = true"
        />
        <img
          v-else-if="!heroImgError"
          :src="heroShowcase.url"
          :alt="heroShowcase.alt"
          class="home-hero-stage__img"
          width="1280"
          height="520"
          fetchpriority="high"
          loading="eager"
          decoding="async"
          @error="heroImgError = true"
        />
        <div class="home-hero-stage__scrim" aria-hidden="true" />

        <div class="home-hero__inner">
          <div class="home-hero__content">
            <h1>{{ heroTitle }}</h1>
            <p class="hero-lead">{{ heroSubtitle }}</p>

            <search class="home-hero__search-wrap" aria-label="Tìm kiếm địa điểm">
              <div class="home-hero__search-island">
                <div class="home-hero__search-row">
                  <SearchAutocomplete
                    class="hero-search hero-ac"
                    data-color-role="action-primary"
                    :placeholder="ss('homepage.search_placeholder', 'Tìm điểm đến, đặc sản, lịch trình…')"
                  />
                  <NuxtLink to="/ban-do?near=1" class="hero-nearby">
                    <IconLine name="pin" aria-hidden="true" />
                    <span>Tìm quanh tôi</span>
                  </NuxtLink>
                </div>
              </div>
            </search>

            <nav class="hero-quick-index" aria-label="Lối tắt tra cứu nhanh">
              <NuxtLink
                v-for="item in HERO_QUICK_LINKS"
                :key="item.to"
                :to="item.to"
                class="hero-quick-link"
              >
                <IconLine :name="item.icon" aria-hidden="true" />
                <span>{{ item.label }}</span>
              </NuxtLink>
            </nav>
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

    <!-- 2. 4-Col Visual Hub Strip -->
    <section class="home-section home-hubs" aria-labelledby="home-hubs-title" data-home-section="hubs">
      <div class="home-section__head">
        <div>
          <h2 id="home-hubs-title">Khám phá theo chuyên mục</h2>
          <p class="home-section-sub">Truy cập nhanh các nhóm nội dung trọng tâm của Vĩnh Long.</p>
        </div>
        <NuxtLink class="see-all" to="/dia-diem">
          <span>Xem toàn bộ địa điểm</span>
          <IconLine name="arrow-right" aria-hidden="true" />
        </NuxtLink>
      </div>

      <nav class="home-hub-grid" aria-label="Chuyên mục chính">
        <NuxtLink
          v-for="hub in visualHubs"
          :key="hub.to"
          :to="hub.to"
          class="home-hub-card"
        >
          <div class="home-hub-card__media" :class="{ 'home-hub-card__media--empty': !hub.thumbUrl || hubImgErrors[hub.to] }">
            <NuxtImg
              v-if="hub.thumbUrl && !hubImgErrors[hub.to] && hub.isRemote"
              :src="hub.thumbUrl"
              :alt="hub.thumbAlt"
              loading="lazy"
              width="400"
              height="300"
              sizes="sm:100vw md:50vw lg:320px"
              decoding="async"
              @error="hubImgErrors[hub.to] = true"
            />
            <img
              v-else-if="hub.thumbUrl && !hubImgErrors[hub.to]"
              :src="hub.thumbUrl"
              :alt="hub.thumbAlt"
              loading="lazy"
              width="400"
              height="300"
              decoding="async"
              @error="hubImgErrors[hub.to] = true"
            />
            <span v-else class="home-hub-card__placeholder" aria-hidden="true">
              <IconLine :name="hub.icon" />
            </span>
          </div>
          <div class="home-hub-card__body">
            <h3>{{ hub.title }}</h3>
            <p>{{ hub.desc }}</p>
            <span class="home-hub-card__meta">
              <span v-if="hub.countLabel" class="home-hub-card__count">{{ hub.countLabel }}</span>
              <span v-else>Khám phá</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </span>
          </div>
        </NuxtLink>
      </nav>
    </section>

    <!-- 3-6. 4 Independent Editorial Sections (bentre.net rhythm) -->
    <template v-if="!homeFailed">
      <section v-if="homeLoadingSkeleton" class="home-section" aria-labelledby="home-destinations-title" data-home-section="destinations">
        <div class="home-section__head">
          <div>
            <h2 id="home-destinations-title">Điểm đến nổi bật</h2>
            <p class="home-section-sub">Chùa cổ, cù lao sông nước, điểm sinh thái và làng nghề tiêu biểu.</p>
          </div>
          <NuxtLink class="see-all" to="/du-lich">
            <span>Xem tất cả điểm đến</span>
            <IconLine name="arrow-right" aria-hidden="true" />
          </NuxtLink>
        </div>
        <SkeletonGrid :count="6" />
      </section>

      <template v-else>
        <!-- 3. Điểm đến nổi bật (Bento 1+5) -->
        <section v-if="destinationItems.length" class="home-section" aria-labelledby="home-destinations-title" data-home-section="destinations">
          <div class="home-section__head">
            <div>
              <h2 id="home-destinations-title">Điểm đến nổi bật</h2>
              <p class="home-section-sub">Chùa cổ, cù lao sông nước, điểm sinh thái và làng nghề tiêu biểu.</p>
              <FreshnessLine
                v-if="staleDestinationDate !== null"
                status="stale"
                :updated-label="staleDestinationDate"
              />
            </div>
            <NuxtLink class="see-all" to="/du-lich">
              <span>Xem tất cả điểm đến</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>

          <div :class="['home-bento-1-5', { 'home-bento-1-5--full': destinationItems.length >= 6 }]">
            <EntityCard
              v-for="item in destinationItems"
              :key="item.id"
              :entity="item"
            />
          </div>
        </section>

        <!-- 4. Ẩm thực địa phương (Split 1+3) -->
        <section v-if="cuisineItems.length" class="home-section" aria-labelledby="home-cuisine-title" data-home-section="cuisine">
          <div class="home-section__head">
            <div>
              <h2 id="home-cuisine-title">Ẩm thực địa phương</h2>
              <p class="home-section-sub">Món ngon miệt vườn, đặc sản ẩm thực và quán ăn được yêu thích.</p>
            </div>
            <NuxtLink class="see-all" to="/am-thuc">
              <span>Xem tất cả ẩm thực</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>

          <div :class="['home-split-1-3', { 'home-split-1-3--single': !cuisineStack.length }]">
            <div v-if="cuisineLead" class="home-split-1-3__lead">
              <EntityCard :entity="cuisineLead" />
            </div>
            <div v-if="cuisineStack.length" class="home-split-1-3__stack">
              <EntityCard
                v-for="item in cuisineStack"
                :key="item.id"
                :entity="item"
              />
            </div>
          </div>
        </section>

        <!-- 5. Đặc sản OCOP Vĩnh Long (Grid 4) -->
        <section v-if="ocopItems.length" class="home-section" aria-labelledby="home-ocop-title" data-home-section="ocop">
          <div class="home-section__head">
            <div>
              <h2 id="home-ocop-title">Đặc sản OCOP Vĩnh Long</h2>
              <p class="home-section-sub">Trái cây theo mùa, sản phẩm thủ công và đặc sản đạt chứng nhận OCOP.</p>
            </div>
            <NuxtLink class="see-all" to="/ocop">
              <span>Xem tất cả OCOP</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>

          <div class="home-products-grid">
            <EntityCard
              v-for="item in ocopItems"
              :key="item.id"
              :entity="item"
            />
          </div>
        </section>

        <!-- 6. Lưu trú & Homestay (Grid 2+4) -->
        <section v-if="stayItems.length" class="home-section" aria-labelledby="home-stays-title" data-home-section="stays">
          <div class="home-section__head">
            <div>
              <h2 id="home-stays-title">Lưu trú &amp; Homestay</h2>
              <p class="home-section-sub">Nhà vườn miệt sông, khu nghỉ dưỡng sinh thái và khách sạn trung tâm.</p>
            </div>
            <NuxtLink class="see-all" to="/luu-tru">
              <span>Xem tất cả lưu trú</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>

          <div class="home-stays-layout">
            <div class="home-stays-lead-grid">
              <EntityCard
                v-for="item in stayLeadItems"
                :key="item.id"
                :entity="item"
              />
            </div>
            <div v-if="stayCompactItems.length" class="home-stays-compact-grid">
              <EntityCard
                v-for="item in stayCompactItems"
                :key="item.id"
                :entity="item"
              />
            </div>
          </div>
        </section>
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

useReveal()
const { get: ss } = useSiteSettings()

const HERO_QUICK_LINKS = [
  { label: 'Bản đồ gần tôi', to: '/ban-do?near=1', icon: 'pin' },
  { label: 'Mùa trái cây', to: '/theo-mua', icon: 'fruit' },
  { label: 'Đặc sản OCOP', to: '/ocop', icon: 'gift' },
  { label: '124 xã, phường', to: '/danh-ba', icon: 'building' },
] as const

const heroImgError = ref(false)
const hubImgErrors = ref<Record<string, boolean>>({})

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

const homeAsyncData = useAsyncData('homepage', async () => {
  const [homepage, stays, foodFallback] = await Promise.all([
    apiFetch<any>('/api/homepage'),
    apiFetch<{ entities?: Entity[]; total?: number }>('/api/entities?type=accommodation&limit=6').catch(() => ({ entities: [], total: 0 })),
    apiFetch<{ entities?: Entity[] }>('/api/entities?type=restaurant,cafe,dish&limit=8').catch(() => ({ entities: [] })),
  ])
  return {
    ...homepage,
    stays: stays?.entities || [],
    staysTotal: typeof stays?.total === 'number' ? stays.total : 0,
    foodFallback: foodFallback?.entities || [],
  }
})
const { data: homeData, error: homeError, pending: homePending, refresh: refreshHome } = homeAsyncData

const experiences = computed<Entity[]>(() => homeData.value?.experiences || [])
const topDishes = computed<Entity[]>(() => homeData.value?.top_dishes || [])
const foodFallbackEntities = computed<Entity[]>(() => homeData.value?.foodFallback || [])
const productsAll = computed<Entity[]>(() => homeData.value?.products || [])
const staysAll = computed<Entity[]>(() => homeData.value?.stays || [])
const upcomingEvents = computed<any[]>(() => homeData.value?.upcoming_events || [])

const heroShowcase = computed(() => {
  const featured = experiences.value.find(e => !isOcopTagged(e) && resolveEntityThumb(e).url)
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
  const custom = ss<string>('homepage.hero_title', '')
  if (custom && custom.trim()) return custom.trim()
  return 'Tra cứu du lịch, ẩm thực và đặc sản Vĩnh Long'
})

const heroSubtitle = computed(() => {
  const val = ss<string>('homepage.hero_subtitle', '')
  if (val && val.trim() && val !== 'Tìm điểm đến, món ngon, lễ hội và lịch trình phù hợp') {
    return val.trim()
  }
  return 'Điểm đến, món ngon, sản phẩm OCOP, bản đồ và lịch trình tại 124 xã, phường tỉnh Vĩnh Long.'
})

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

const visualHubs = computed(() => {
  const productsCount = Number(homeData.value?.products_total || 0)
  const staysCount = Number(homeData.value?.staysTotal || 0)

  const placesSample = experiences.value.find(e => !isOcopTagged(e) && resolveEntityThumb(e).url) || experiences.value[0]
  const foodSample = topDishes.value.find(e => resolveEntityThumb(e).url)
    || foodFallbackEntities.value.find(e => resolveEntityThumb(e).url)
    || productsAll.value.find(e => resolveEntityThumb(e).url)
    || topDishes.value[0]
    || foodFallbackEntities.value[0]
  const ocopSample = productsAll.value.find(e => resolveEntityThumb(e).url) || productsAll.value[0]
  const staySample = staysAll.value.find(e => resolveEntityThumb(e).url) || staysAll.value[0]

  return [
    {
      title: 'Điểm đến & Di tích',
      desc: 'Chùa cổ, cù lao sông nước, khu du lịch và làng nghề truyền thống.',
      to: '/du-lich',
      icon: 'compass',
      countLabel: '',
      sample: placesSample,
    },
    {
      title: 'Ẩm thực',
      desc: 'Bún nước lèo, cá tai tượng, bánh xèo và quán ngon địa phương.',
      to: '/am-thuc',
      icon: 'bowl',
      countLabel: '',
      sample: foodSample,
    },
    {
      title: 'Đặc sản OCOP',
      desc: 'Trái cây theo mùa, sản vật địa phương và sản phẩm đạt chứng nhận sao.',
      to: '/ocop',
      icon: 'gift',
      countLabel: productsCount > 0 ? `${productsCount} sản phẩm` : '',
      sample: ocopSample,
    },
    {
      title: 'Lưu trú',
      desc: 'Homestay nhà vườn, khu nghỉ dưỡng ven sông và khách sạn trung tâm.',
      to: '/luu-tru',
      icon: 'home',
      countLabel: staysCount > 0 ? `${staysCount} cơ sở` : '',
      sample: staySample,
    },
  ].map((hub) => {
    const thumb = resolveEntityThumb(hub.sample)
    return {
      ...hub,
      thumbUrl: thumb.url,
      thumbAlt: thumb.alt || hub.title,
      isRemote: thumb.isRemote,
    }
  })
})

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
    if (picked.length >= 6) break
  }
  return picked
})

const cuisineItems = computed<Entity[]>(() => {
  const seen = new Set<string>()
  const picked: Entity[] = []

  for (const item of [...topDishes.value, ...foodFallbackEntities.value]) {
    if (!item?.id || seen.has(String(item.id))) continue
    seen.add(String(item.id))
    picked.push(item)
    if (picked.length >= 4) break
  }
  return picked
})

const cuisineLead = computed<Entity | null>(() => cuisineItems.value[0] || null)
const cuisineStack = computed<Entity[]>(() => cuisineItems.value.slice(1, 4))

const ocopItems = computed<Entity[]>(() => productsAll.value.slice(0, 4))

const stayItems = computed<Entity[]>(() => staysAll.value.slice(0, 6))
const stayLeadItems = computed<Entity[]>(() => stayItems.value.slice(0, 2))
const stayCompactItems = computed<Entity[]>(() => stayItems.value.slice(2, 6))

const staleDestinationDate = computed<string | null>(() => {
  const stale = destinationItems.value.find(item => item.source_freshness?.freshness_status === 'stale')
  if (!stale) return null
  return String(stale.source_freshness?.updated_at || '').slice(0, 10)
})

const hasHomepageContent = computed(
  () => !!(experiences.value.length || topDishes.value.length || foodFallbackEntities.value.length || productsAll.value.length || staysAll.value.length),
)
const homeFailed = computed(() => !homePending.value && (!!homeError.value || (!!homeData.value && !hasHomepageContent.value)))
const homeLoadingSkeleton = computed(() => !hasHomepageContent.value && !homeFailed.value)

onMounted(() => {
  if (homeError.value || !hasHomepageContent.value) refreshHome()
})

await homeAsyncData

useSeoMeta({
  title: ss('seo.default_title', 'vinhlong360 - Du lịch & Sản phẩm địa phương'),
  description: ss('seo.default_description', 'Cổng thông tin du lịch, ẩm thực, sản phẩm OCOP, bản đồ và lịch trình tỉnh Vĩnh Long.'),
  ogTitle: ss('seo.default_title', 'vinhlong360 - Du lịch & Sản phẩm địa phương'),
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
  link: [
    { rel: 'canonical', href: canonicalUrl('/') },
  ],
  script: computed(() => [
    {
      key: 'site-website-jsonld',
      type: 'application/ld+json',
      innerHTML: safeJsonLd({
        ...homeSchema.value,
        areaServed: 'Tỉnh Vĩnh Long',
      }),
    },
  ]),
})
</script>

<style src="~/assets/css/home-nocturne.css"></style>
