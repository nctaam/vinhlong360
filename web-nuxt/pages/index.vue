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
          <div class="home-hub-card__media" :class="{ 'home-hub-card__media--empty': !hub.thumbUrl }">
            <NuxtImg
              v-if="hub.thumbUrl && hub.isRemote"
              :src="hub.thumbUrl"
              :alt="hub.thumbAlt"
              loading="lazy"
              width="400"
              height="300"
              sizes="sm:100vw md:50vw lg:320px"
              decoding="async"
            />
            <img
              v-else-if="hub.thumbUrl"
              :src="hub.thumbUrl"
              :alt="hub.thumbAlt"
              loading="lazy"
              width="400"
              height="300"
              decoding="async"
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

    <!-- 3. Compact "Lúc này ở Vĩnh Long" Contextual Strip -->
    <section
      v-if="liveContextCards.length || liveBannerContext"
      class="home-section home-live"
      aria-labelledby="home-live-title"
      data-home-section="live-context"
    >
      <div class="home-section__head home-live__head">
        <div>
          <h2 id="home-live-title">Lúc này ở Vĩnh Long</h2>
          <p v-if="liveBannerContext" class="home-live__banner">
            <IconLine :name="liveBannerIcon" aria-hidden="true" />
            <span>{{ liveBannerContext }}</span>
          </p>
        </div>
        <div class="home-live__slots" role="group" aria-label="Gợi ý theo khung giờ">
          <button
            v-for="slot in DAY_PART_SLOTS"
            :key="slot.key"
            type="button"
            :class="['home-live__slot-btn', { active: selectedDayPart === slot.key }]"
            :aria-pressed="selectedDayPart === slot.key"
            @click="selectedDayPart = slot.key"
          >
            {{ slot.label }}
          </button>
        </div>
      </div>

      <div v-if="liveContextCards.length" class="home-live-grid">
        <NuxtLink
          v-for="item in liveContextCards"
          :key="item.id"
          :to="entityPath(item.id)"
          class="home-live-card"
        >
          <div class="home-live-card__thumb" :class="{ 'home-live-card__thumb--empty': !item.thumbUrl }">
            <NuxtImg
              v-if="item.thumbUrl && item.isRemote"
              :src="item.thumbUrl"
              :alt="item.thumbAlt"
              loading="lazy"
              width="64"
              height="64"
              decoding="async"
            />
            <img
              v-else-if="item.thumbUrl"
              :src="item.thumbUrl"
              :alt="item.thumbAlt"
              loading="lazy"
              width="64"
              height="64"
              decoding="async"
            />
            <IconLine v-else :name="item.icon" aria-hidden="true" />
          </div>
          <div class="home-live-card__body">
            <span class="home-live-card__type">{{ item.typeLabel }}</span>
            <h3>{{ item.name }}</h3>
            <p v-if="item.meta">{{ item.meta }}</p>
          </div>
        </NuxtLink>
      </div>
    </section>

    <!-- 4. Featured Showcase with Quick Category Tabs -->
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

    <!-- 5. Sự kiện sắp diễn ra + Làng nghề Editorial Band -->
    <section
      v-if="upcomingEventRows.length || craftHighlightItems.length"
      class="home-section home-events-craft"
      aria-label="Sự kiện sắp diễn ra và làng nghề"
      data-home-section="events-craft"
    >
      <div class="home-events-craft__grid" :class="{ 'home-events-craft__grid--single': !upcomingEventRows.length || !craftHighlightItems.length }">
        <div v-if="upcomingEventRows.length" class="home-events-col">
          <div class="home-section__head">
            <div>
              <h2>Sự kiện sắp diễn ra</h2>
              <p class="home-section-sub">Lịch lễ hội, ngày hội văn hóa và hoạt động cộng đồng sắp tới.</p>
            </div>
            <NuxtLink class="see-all" to="/le-hoi">
              <span>Xem lịch lễ hội</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>
          <ul class="home-event-list">
            <li v-for="ev in upcomingEventRows" :key="ev.id">
              <NuxtLink :to="entityPath(ev.id)" class="home-event-row">
                <span class="home-event-row__when">{{ ev.whenLabel }}</span>
                <span class="home-event-row__body">
                  <strong>{{ ev.name }}</strong>
                  <span v-if="ev.place">{{ ev.place }}</span>
                </span>
                <IconLine name="arrow-right" class="home-event-row__arrow" aria-hidden="true" />
              </NuxtLink>
            </li>
          </ul>
        </div>

        <div v-if="craftHighlightItems.length" class="home-craft-col">
          <div class="home-section__head">
            <div>
              <h2>Làng nghề Vĩnh Long</h2>
              <p class="home-section-sub">Gốm đỏ Mang Thít, chiếu lác, kẹo dừa và nghề thủ công truyền thống.</p>
            </div>
            <NuxtLink class="see-all" to="/kham-pha/lang-nghe">
              <span>Xem làng nghề</span>
              <IconLine name="arrow-right" aria-hidden="true" />
            </NuxtLink>
          </div>
          <div class="home-craft-list">
            <NuxtLink
              v-for="craft in craftHighlightItems"
              :key="craft.id"
              :to="entityPath(craft.id)"
              class="home-craft-card"
            >
              <div class="home-craft-card__thumb" :class="{ 'home-craft-card__thumb--empty': !craft.thumbUrl }">
                <NuxtImg
                  v-if="craft.thumbUrl && craft.isRemote"
                  :src="craft.thumbUrl"
                  :alt="craft.thumbAlt"
                  loading="lazy"
                  width="96"
                  height="72"
                  decoding="async"
                />
                <img
                  v-else-if="craft.thumbUrl"
                  :src="craft.thumbUrl"
                  :alt="craft.thumbAlt"
                  loading="lazy"
                  width="96"
                  height="72"
                  decoding="async"
                />
                <IconLine v-else name="vase" aria-hidden="true" />
              </div>
              <div class="home-craft-card__body">
                <h3>{{ craft.name }}</h3>
                <p v-if="craft.summary">{{ craft.summary }}</p>
                <span v-if="craft.place" class="home-craft-card__place">{{ craft.place }}</span>
              </div>
            </NuxtLink>
          </div>
        </div>
      </div>
    </section>

    <!-- 6. Practical Utility Strip -->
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

    <!-- 7. Compact 124 Xã, Phường Quick-Browse Strip -->
    <section class="home-section home-wards" aria-labelledby="home-wards-title" data-home-section="wards">
      <div class="home-section__head">
        <div>
          <h2 id="home-wards-title">Tra cứu 124 xã, phường tỉnh Vĩnh Long</h2>
          <p class="home-section-sub">Duyệt theo 3 khu vực hoặc mở nhanh trang thông tin xã, phường trọng điểm.</p>
        </div>
        <NuxtLink class="see-all" to="/danh-ba">
          <span>Mở danh bạ 124 xã, phường</span>
          <IconLine name="arrow-right" aria-hidden="true" />
        </NuxtLink>
      </div>

      <div class="home-wards-areas">
        <NuxtLink
          v-for="area in areaQuickCards"
          :key="area.slug"
          :to="`/khu-vuc/${area.slug}`"
          class="home-area-card"
        >
          <div class="home-area-card__head">
            <strong>{{ area.name }}</strong>
            <span class="home-area-card__wards">{{ area.wardCount }} xã, phường</span>
          </div>
          <p>{{ area.blurb }}</p>
          <span v-if="area.entityCount" class="home-area-card__count">{{ area.entityCount }} địa điểm đã lập chỉ mục</span>
        </NuxtLink>
      </div>

      <nav class="home-wards-chips" aria-label="Truy cập nhanh xã, phường">
        <NuxtLink
          v-for="w in FEATURED_WARDS"
          :key="w.id"
          :to="`/xa-phuong/${w.id}`"
          class="home-ward-chip"
        >
          <IconLine name="pin" aria-hidden="true" />
          <span>{{ w.name }}</span>
        </NuxtLink>
      </nav>
    </section>
  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import { computed, ref, watch, onMounted } from 'vue'
import { AREA_META, TYPE_META } from '~/composables/useConstants'
import { entityStoryTeaser } from '~/composables/useEntityStory'
import { useWeather, WEATHER_MEASURE_POINT } from '~/composables/useWeather'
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

type CategoryTabKey = 'places' | 'food' | 'ocop' | 'stays'
type DayPartKey = 'auto' | 'morning' | 'noon' | 'afternoon' | 'evening'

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

const DAY_PART_SLOTS: readonly { key: DayPartKey; label: string }[] = [
  { key: 'auto', label: 'Tự động' },
  { key: 'morning', label: 'Sáng' },
  { key: 'noon', label: 'Trưa' },
  { key: 'afternoon', label: 'Chiều' },
  { key: 'evening', label: 'Tối' },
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

const AREA_WARD_COUNTS: Record<string, number> = {
  'vinh-long': 35,
  'ben-tre': 48,
  'tra-vinh': 41,
}

const FEATURED_WARDS = [
  { id: 'p-long-chau', name: 'Phường Long Châu' },
  { id: 'xa-an-binh', name: 'Xã An Bình' },
  { id: 'p-tra-on', name: 'Phường Trà Ôn' },
  { id: 'p-ben-tre', name: 'Phường Bến Tre' },
  { id: 'xa-cho-lach', name: 'Xã Chợ Lách' },
  { id: 'p-ba-tri', name: 'Phường Ba Tri' },
  { id: 'p-long-duc', name: 'Phường Long Đức' },
  { id: 'p-duyen-hai', name: 'Phường Duyên Hải' },
] as const

const activeTab = ref<CategoryTabKey>('places')
const selectedDayPart = ref<DayPartKey>('auto')
const clientAutoDayPart = ref<Exclude<DayPartKey, 'auto'> | null>(null)
const heroImgError = ref(false)

const { favorites } = useFavorites()
const { isLoggedIn } = useAuth()
const { show: showToast } = useToast()
const { reading: weatherReading } = useWeather()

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
  const [homepage, stays, crafts, foodFallback] = await Promise.all([
    apiFetch<any>('/api/homepage'),
    apiFetch<{ entities?: Entity[]; total?: number }>('/api/entities?type=accommodation&limit=4').catch(() => ({ entities: [], total: 0 })),
    apiFetch<{ entities?: Entity[]; total?: number }>('/api/entities?type=craft_village&limit=4').catch(() => ({ entities: [], total: 0 })),
    apiFetch<{ entities?: Entity[] }>('/api/entities?type=restaurant,cafe,dish&limit=8').catch(() => ({ entities: [] })),
  ])
  return {
    ...homepage,
    stays: stays?.entities || [],
    staysTotal: typeof stays?.total === 'number' ? stays.total : 0,
    crafts: crafts?.entities || [],
    craftsTotal: typeof crafts?.total === 'number' ? crafts.total : 0,
    foodFallback: foodFallback?.entities || [],
  }
})
const { data: homeData, error: homeError, pending: homePending, refresh: refreshHome } = homeAsyncData

const experiences = computed<Entity[]>(() => homeData.value?.experiences || [])
const topDishes = computed<Entity[]>(() => homeData.value?.top_dishes || [])
const foodFallbackEntities = computed<Entity[]>(() => homeData.value?.foodFallback || [])
const productsAll = computed<Entity[]>(() => homeData.value?.products || [])
const staysAll = computed<Entity[]>(() => homeData.value?.stays || [])
const craftsAll = computed<Entity[]>(() => homeData.value?.crafts || [])
const seasonalAll = computed<Entity[]>(() => homeData.value?.seasonal || [])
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

const currentMonth = computed(() => Number(homeData.value?.month || new Date().getMonth() + 1))

const liveBannerIcon = computed(() => {
  if (weatherReading.value.status === 'measured') return weatherReading.value.iconName
  return 'calendar'
})

const liveBannerContext = computed(() => {
  if (weatherReading.value.status === 'measured' && weatherReading.value.tempC !== null) {
    const temp = `${Math.round(weatherReading.value.tempC)}°C`
    const desc = weatherReading.value.description ? `, ${weatherReading.value.description}` : ''
    return `${WEATHER_MEASURE_POINT.label}: ${temp}${desc}`
  }
  const tagline = cleanPlainText(homeData.value?.seasonal_tagline)
  if (tagline) return `Tháng ${currentMonth.value}: ${tagline}`
  return ''
})

const effectiveDayPart = computed<Exclude<DayPartKey, 'auto'>>(() => {
  if (selectedDayPart.value !== 'auto') return selectedDayPart.value
  return clientAutoDayPart.value || 'morning'
})

const liveContextCards = computed(() => {
  const byPart: Record<Exclude<DayPartKey, 'auto'>, Entity[]> = {
    morning: [
      ...experiences.value.filter(e => e.type === 'attraction' || e.type === 'experience'),
      ...topDishes.value,
      ...seasonalAll.value,
    ],
    noon: [
      ...topDishes.value,
      ...seasonalAll.value,
      ...experiences.value,
    ],
    afternoon: [
      ...craftsAll.value,
      ...experiences.value.filter(e => e.type === 'nature' || e.type === 'experience' || e.type === 'craft_village'),
      ...productsAll.value,
    ],
    evening: [
      ...staysAll.value,
      ...topDishes.value,
      ...upcomingEvents.value,
    ],
  }

  const primaryPool = byPart[effectiveDayPart.value]
  const fallbackPool = [...experiences.value, ...topDishes.value, ...seasonalAll.value, ...staysAll.value, ...productsAll.value]
  const seen = new Set<string>()
  const picked: Entity[] = []

  for (const item of [...primaryPool, ...fallbackPool]) {
    if (!item?.id || !item?.name || seen.has(String(item.id))) continue
    seen.add(String(item.id))
    picked.push(item)
    if (picked.length >= 4) break
  }

  return picked.map((item) => {
    const thumb = resolveEntityThumb(item)
    const metaInfo = TYPE_META[item.type] || { label: item.type || 'Địa điểm', icon: 'pin' }
    const place = cleanPlainText((item as Record<string, any>).placeName || item.place_name || item.attributes?.hours || '')
    return {
      id: item.id,
      name: item.name,
      typeLabel: metaInfo.label,
      icon: metaInfo.icon,
      meta: place,
      thumbUrl: thumb.url,
      thumbAlt: thumb.alt || item.name,
      isRemote: thumb.isRemote,
    }
  })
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
    default: {
      const cleanTourism = experiences.value.filter(item => !isOcopTagged(item))
      const preferredTourism = cleanTourism.filter(item => item.type !== 'craft_village')
      if (preferredTourism.length >= 4) return preferredTourism.slice(0, 4)
      if (cleanTourism.length >= 4) return cleanTourism.slice(0, 4)
      const nonProduct = experiences.value.filter(item => item.type !== 'product')
      return (cleanTourism.length ? [...cleanTourism, ...nonProduct.filter(item => !cleanTourism.includes(item))] : nonProduct).slice(0, 4)
    }
  }
})

const upcomingEventRows = computed(() =>
  upcomingEvents.value.slice(0, 4).map((ev) => {
    let whenLabel = 'Sắp diễn ra'
    if (ev.days_until === 0) whenLabel = 'Hôm nay'
    else if (ev.days_until === 1) whenLabel = 'Ngày mai'
    else if (typeof ev.days_until === 'number' && ev.days_until > 1) whenLabel = `Còn ${ev.days_until} ngày`
    else if (ev.attributes?.date_start) whenLabel = String(ev.attributes.date_start)

    return {
      id: ev.id,
      name: ev.name || ev.title || '',
      whenLabel,
      place: cleanPlainText(ev.placeName || ev.place_name || ev.attributes?.address || ''),
    }
  }).filter(ev => ev.id && ev.name),
)

const craftHighlightItems = computed(() => {
  const pool = craftsAll.value.length
    ? craftsAll.value
    : experiences.value.filter(e => e.type === 'craft_village')
  return pool.slice(0, 3).map((item) => {
    const thumb = resolveEntityThumb(item)
    const rawSummary = entityStoryTeaser(item) || item.summary || ''
    return {
      id: item.id,
      name: item.name,
      summary: cleanPlainText(rawSummary),
      place: cleanPlainText((item as Record<string, any>).placeName || item.place_name || ''),
      thumbUrl: thumb.url,
      thumbAlt: thumb.alt || item.name,
      isRemote: thumb.isRemote,
    }
  })
})

const areaQuickCards = computed(() => {
  const counts = (homeData.value?.area_counts || {}) as Record<string, number>
  return (['vinh-long', 'ben-tre', 'tra-vinh'] as const).map((slug) => {
    const meta = AREA_META[slug]
    const entityCount = Number(counts[slug] || 0)
    return {
      slug,
      name: meta?.name || slug,
      blurb: cleanPlainText(meta?.blurb || ''),
      wardCount: AREA_WARD_COUNTS[slug] || 0,
      entityCount: entityCount > 0 ? entityCount : 0,
    }
  })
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
  const hour = new Date().getHours()
  if (hour >= 5 && hour < 11) clientAutoDayPart.value = 'morning'
  else if (hour >= 11 && hour < 14) clientAutoDayPart.value = 'noon'
  else if (hour >= 14 && hour < 18) clientAutoDayPart.value = 'afternoon'
  else clientAutoDayPart.value = 'evening'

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
