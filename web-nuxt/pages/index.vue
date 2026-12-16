<template>
  <div
    class="home"
    data-home-pilot="clean-utility-v4"
    data-color-system="tri-region-v1"
    data-page-recipe="homepage"
  >
    <div class="sr-only" role="region" data-home-section="context" aria-label="Địa bàn tra cứu">Địa bàn tra cứu: Vĩnh Long</div>

    <!-- 1. Compact Search-First Hero -->
    <section class="home-hero" aria-label="Tìm kiếm và truy cập nhanh" data-home-section="editorial-lead">
      <div class="home-hero__inner">
        <h1>{{ heroTitle }}</h1>
        <p class="hero-lead">{{ heroSubtitle }}</p>

        <search class="home-hero__search-wrap" aria-label="Tìm kiếm địa điểm">
          <SearchAutocomplete
            class="hero-search hero-ac"
            data-color-role="action-primary"
            :placeholder="ss('homepage.search_placeholder', 'Tìm điểm đến, món ngon, đặc sản OCOP, lịch trình…')"
          />
          <div class="home-hero__search-meta">
            <NuxtLink to="/ban-do?near=1" class="hero-nearby">
              <IconLine name="pin" aria-hidden="true" />
              <span>Tìm quanh tôi</span>
            </NuxtLink>
          </div>
        </search>

        <nav class="hero-quick-index" aria-label="Lối tắt chuyên mục">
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
    </section>

    <!-- 2. Featured Showcase with Quick Category Tabs -->
    <section v-if="!homeFailed" class="home-section" aria-labelledby="home-featured-title" data-home-section="featured">
      <div class="home-section__head">
        <div>
          <h2 id="home-featured-title">Nổi bật tại Vĩnh Long</h2>
          <p class="home-section-sub">Chọn nhanh nhóm nội dung phổ biến để xem chi tiết.</p>
          <FreshnessLine
            v-if="staleFeaturedDate !== null"
            status="stale"
            :updated-label="staleFeaturedDate"
          />
        </div>
        <NuxtLink class="see-all" :to="activeCategoryTab.seeAllTo">
          <span>{{ activeCategoryTab.seeAllLabel }}</span>
          <IconLine name="arrow-right" aria-hidden="true" />
        </NuxtLink>
      </div>

      <div class="home-tabs" role="tablist" aria-label="Chọn nhóm nội dung nổi bật">
        <button
          v-for="tab in CATEGORY_TABS"
          :key="tab.key"
          :id="`home-tab-${tab.key}`"
          type="button"
          role="tab"
          :class="['home-tab', { active: activeTab === tab.key }]"
          :aria-selected="activeTab === tab.key"
          :aria-controls="`home-panel-${tab.key}`"
          @click="activeTab = tab.key"
        >
          <IconLine :name="tab.icon" aria-hidden="true" />
          <span>{{ tab.label }}</span>
        </button>
      </div>

      <SkeletonGrid v-if="homeLoadingSkeleton" :count="4" />

      <div
        v-else-if="activeFeaturedItems.length"
        :id="`home-panel-${activeCategoryTab.key}`"
        role="tabpanel"
        :aria-labelledby="`home-tab-${activeCategoryTab.key}`"
        class="grid home-featured-grid"
      >
        <EntityCard
          v-for="item in activeFeaturedItems"
          :key="item.id"
          :entity="item"
        />
      </div>

      <EmptyState
        v-else
        tone="empty"
        title="Đang cập nhật danh mục"
        message="Danh sách cho nhóm này đang được bổ sung."
      >
        <template #actions>
          <NuxtLink :to="activeCategoryTab.seeAllTo" class="btn btn-outline">Xem toàn bộ danh mục</NuxtLink>
        </template>
      </EmptyState>
    </section>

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

    <!-- 3. Practical Utility Strip -->
    <section class="home-section home-utilities" aria-labelledby="home-utilities-title" data-home-section="utilities">
      <div class="home-section__head">
        <div>
          <h2 id="home-utilities-title">Công cụ tra cứu</h2>
          <p class="home-section-sub">Bản đồ vị trí, lịch trình di chuyển, mùa vụ và danh bạ hành chính.</p>
        </div>
      </div>

      <nav class="home-utility-grid" aria-label="Tiện ích tra cứu địa phương">
        <NuxtLink
          v-for="util in UTILITY_LINKS"
          :key="util.to"
          :to="util.to"
          class="home-utility-card"
        >
          <span class="home-utility-card__icon" aria-hidden="true">
            <IconLine :name="util.icon" />
          </span>
          <div class="home-utility-card__body">
            <h3>{{ util.title }}</h3>
            <p>{{ util.desc }}</p>
          </div>
          <IconLine name="arrow-right" class="home-utility-card__arrow" aria-hidden="true" />
        </NuxtLink>
      </nav>
    </section>
  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { computed, ref, watch, onMounted } from 'vue'

useReveal()
const { get: ss } = useSiteSettings()

const HERO_QUICK_LINKS = [
  { label: 'Du lịch', to: '/du-lich', icon: 'compass' },
  { label: 'Địa điểm', to: '/dia-diem', icon: 'pin' },
  { label: 'Ẩm thực', to: '/am-thuc', icon: 'bowl' },
  { label: 'Đặc sản OCOP', to: '/ocop', icon: 'gift' },
  { label: 'Lưu trú', to: '/luu-tru', icon: 'home' },
] as const

type CategoryTabKey = 'places' | 'food' | 'ocop' | 'stays'

const CATEGORY_TABS: readonly {
  key: CategoryTabKey
  label: string
  icon: string
  seeAllTo: string
  seeAllLabel: string
}[] = [
  { key: 'places', label: 'Điểm đến du lịch', icon: 'compass', seeAllTo: '/du-lich', seeAllLabel: 'Xem tất cả du lịch' },
  { key: 'food', label: 'Ẩm thực', icon: 'bowl', seeAllTo: '/am-thuc', seeAllLabel: 'Xem tất cả ẩm thực' },
  { key: 'ocop', label: 'Đặc sản OCOP', icon: 'gift', seeAllTo: '/ocop', seeAllLabel: 'Xem tất cả OCOP' },
  { key: 'stays', label: 'Lưu trú', icon: 'home', seeAllTo: '/luu-tru', seeAllLabel: 'Xem tất cả lưu trú' },
]

const UTILITY_LINKS = [
  {
    to: '/ban-do',
    icon: 'map',
    title: 'Bản đồ',
    desc: 'Tìm điểm đến, quán ăn và bến phà theo khu vực.',
  },
  {
    to: '/lich-trinh',
    icon: 'route',
    title: 'Lịch trình',
    desc: 'Xem lộ trình gợi ý hoặc tự sắp xếp điểm dừng.',
  },
  {
    to: '/theo-mua',
    icon: 'calendar',
    title: 'Theo mùa',
    desc: 'Theo dõi mùa trái cây và lịch lễ hội trong năm.',
  },
  {
    to: '/danh-ba',
    icon: 'phone',
    title: 'Danh bạ',
    desc: 'Thông tin 124 xã, phường và số hỗ trợ khẩn cấp.',
  },
] as const

const activeTab = ref<CategoryTabKey>('places')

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
  const [homepage, stays] = await Promise.all([
    apiFetch<any>('/api/homepage'),
    apiFetch<{ entities?: Entity[] }>('/api/entities?type=accommodation&limit=4').catch(() => ({ entities: [] })),
  ])
  return {
    ...homepage,
    stays: stays?.entities || [],
  }
})
const { data: homeData, error: homeError, pending: homePending, refresh: refreshHome } = homeAsyncData

const experiences = computed<Entity[]>(() => homeData.value?.experiences || [])
const topDishes = computed<Entity[]>(() => homeData.value?.top_dishes || [])
const productsAll = computed<Entity[]>(() => homeData.value?.products || [])
const staysAll = computed<Entity[]>(() => homeData.value?.stays || [])
const upcomingEvents = computed<any[]>(() => homeData.value?.upcoming_events || [])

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

const activeCategoryTab = computed(
  () => CATEGORY_TABS.find(t => t.key === activeTab.value) || CATEGORY_TABS[0]!,
)

const activeFeaturedItems = computed<Entity[]>(() => {
  switch (activeTab.value) {
    case 'food':
      return topDishes.value.slice(0, 4)
    case 'ocop':
      return productsAll.value.slice(0, 4)
    case 'stays':
      return staysAll.value.slice(0, 4)
    case 'places':
    default:
      return experiences.value.slice(0, 4)
  }
})

const staleFeaturedDate = computed<string | null>(() => {
  const stale = activeFeaturedItems.value.find(item => item.source_freshness?.freshness_status === 'stale')
  if (!stale) return null
  return String(stale.source_freshness?.updated_at || '').slice(0, 10)
})

const hasHomepageContent = computed(
  () => !!(experiences.value.length || topDishes.value.length || productsAll.value.length || staysAll.value.length),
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
