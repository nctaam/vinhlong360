<template>
  <div
    class="public-shell"
    data-public-shell="nocturne"
  >
    <a href="#main-content" class="skip-link">Vào nội dung chính</a>
    <div class="public-shell-chrome" :class="{ scrolled: topbarScrolled, 'is-home-page': route.path === '/' }">
      <div
        class="sr-only"
        data-public-context-line
        :data-location-mode="envelope.location.mode"
      >
        {{ PROVINCE_CONFIG.identity.provinceFullName }}
      </div>
      <header class="public-shell-header">
        <div class="public-shell-command-row">
          <NuxtLink class="brand" to="/" :aria-label="'Về trang chủ ' + PROVINCE_CONFIG.identity.brandName">
            <span class="logo">{{ brandSitePrefix }}<span class="dot">360</span></span>
            <span class="tld">{{ ss('branding.logo_suffix', PROVINCE_CONFIG.identity.logoSuffix) }}</span>
          </NuxtLink>

          <div class="public-shell-nav-capsule">
            <nav class="public-shell-inline-nav" aria-label="Điều hướng chính">
              <NuxtLink
                v-for="item in primaryNavItems"
                :key="item.to"
                :to="item.to"
                :class="{ active: isPrimaryActive(item.to) }"
                :aria-current="isPrimaryActive(item.to) ? 'page' : undefined"
              >
                {{ item.label }}
              </NuxtLink>
            </nav>

            <div ref="utilitiesRoot" class="public-shell-utilities">
              <button
                ref="utilitiesTriggerRef"
                type="button"
                class="public-shell-utilities-trigger"
                :class="{ 'is-open': utilitiesOpen, active: isUtilityActive }"
                :aria-expanded="utilitiesOpen"
                aria-haspopup="true"
                aria-controls="public-utilities-popover"
                @click="toggleUtilities"
              >
                <span>Tiện ích</span>
                <IconLine name="chevron-down" class="utilities-caret" :class="{ 'is-rotated': utilitiesOpen }" aria-hidden="true" />
              </button>
              <Transition name="popover-fade">
                <div
                  v-if="utilitiesOpen"
                  id="public-utilities-popover"
                  class="public-shell-utilities-popover"
                  role="region"
                  aria-label="Tiện ích tra cứu"
                  @keydown.esc.stop="closeUtilities(true)"
                >
                  <NuxtLink
                    v-for="u in utilityNavItems"
                    :key="u.to"
                    :to="u.to"
                    class="public-shell-utilities-link"
                    :class="{ active: route.path === u.to || route.path.startsWith(u.to + '/') }"
                    :aria-current="route.path === u.to ? 'page' : undefined"
                    @click="closeUtilities(false)"
                  >
                    <IconLine :name="u.icon" aria-hidden="true" />
                    <span class="utilities-link-text">
                      <span class="utilities-link-title">{{ u.label }}</span>
                      <span class="utilities-link-desc">{{ u.desc }}</span>
                    </span>
                  </NuxtLink>
                </div>
              </Transition>
            </div>
          </div>

          <button
            v-if="hasInlinePageSearch"
            type="button"
            class="topbar-search-trigger"
            :class="{ 'is-visible': topbarScrolled }"
            aria-label="Mở tìm kiếm"
            title="Tìm kiếm (phím /)"
            @click="searchDrawerOpen = true"
          >
            <IconLine name="search" aria-hidden="true" />
          </button>
          <search v-else class="topbar-search-landmark" aria-label="Tìm kiếm nhanh">
            <SearchAutocomplete ref="topbarSearchRef" class="topbar-search public-shell-search" placeholder="Tìm kiếm…" shortcut-hint="/" />
          </search>

          <div class="auth-area">
            <ShellThemeModeControl />
            <ShellDisplaySettingsPopover />
            <template v-if="clientReady">
              <template v-if="isLoggedIn">
                <LazyNotificationBell />
                <LazyUserMenu />
              </template>
              <button type="button" v-else class="auth-btn" data-color-role="action-secondary" aria-label="Đăng nhập" @click="showAuth = true">
                <IconLine name="user" aria-hidden="true" />
                <span class="auth-btn-label">Đăng nhập</span>
              </button>
            </template>
            <template v-else-if="authHasCookie">
              <span class="auth-user auth-user-snapshot auth-user-loading" aria-hidden="true">
                <span class="avatar avatar-sm">?</span>
                <span class="auth-user-name">Tài khoản</span>
              </span>
            </template>
            <template v-else>
              <button type="button" class="auth-btn" data-color-role="action-secondary" aria-label="Đăng nhập" @click="showAuth = true">
                <IconLine name="user" aria-hidden="true" />
                <span class="auth-btn-label">Đăng nhập</span>
              </button>
            </template>
          </div>

          <button type="button" class="nav-toggle public-shell-menu-button" :aria-expanded="mobileNav" aria-haspopup="true" aria-controls="main-nav" aria-label="Mở danh mục" @click="mobileNav ? closeNav() : (mobileNav = true)">
            <IconLine :name="mobileNav ? 'x' : 'menu'" />
          </button>
        </div>

        <Teleport to="body">
          <div class="nav-backdrop" :class="{ show: mobileNav }" aria-hidden="true" @click="closeNav()"></div>
          <div
            id="main-nav"
            ref="mobileNavEl"
            class="public-shell-catalog"
            role="dialog"
            aria-modal="true"
            aria-label="Danh mục nội dung"
            :class="{ open: mobileNav }"
            tabindex="-1"
          >
            <div class="public-shell-catalog-head">
              <span class="public-shell-catalog-title">Danh mục</span>
              <button type="button" class="public-shell-catalog-close" aria-label="Đóng danh mục" @click="closeNav()">
                <IconLine name="x" aria-hidden="true" />
              </button>
            </div>
            <nav class="public-shell-catalog-nav" aria-label="Danh mục nội dung">
              <section v-for="g in navGroups" :key="g.label" class="public-shell-catalog-group">
                <NuxtLink v-if="g.to" :to="g.to" class="public-shell-catalog-heading" :class="{ active: isActive(g) }" :aria-current="isActive(g) ? 'page' : undefined" @click="closeAll">{{ g.label }}</NuxtLink>
                <template v-else>
                  <p class="public-shell-catalog-label">{{ g.label }}</p>
                  <NuxtLink v-for="c in g.children" :key="c.to" :to="c.to" :class="{ active: route.path === c.to }" :aria-current="route.path === c.to ? 'page' : undefined" @click="closeAll">{{ c.label }}</NuxtLink>
                </template>
              </section>
              <section class="public-shell-catalog-group public-shell-catalog-assist" aria-label="Hỗ trợ nhanh">
                <p class="public-shell-catalog-label">Hỗ trợ nhanh</p>
                <button type="button" class="public-shell-display-item" @click="openChatFromDrawer">
                  <span>Hỏi đáp Vĩnh Long</span>
                  <IconLine name="message" aria-hidden="true" />
                </button>
              </section>
              <section class="public-shell-catalog-group public-shell-catalog-display" aria-label="Cỡ chữ và hiển thị">
                <p class="public-shell-catalog-label">Cỡ chữ và hiển thị</p>
                <button type="button" class="public-shell-display-item" role="switch" :aria-checked="isElderMode" @click="toggleElderMode()">
                  <span>Chữ lớn dễ đọc</span>
                  <span class="public-shell-display-state">{{ isElderMode ? 'Bật' : 'Tắt' }}</span>
                </button>
                <button type="button" class="public-shell-display-item" role="switch" :aria-checked="isHighGlare" @click="toggleHighGlare()">
                  <span>Tương phản ngoài trời</span>
                  <span class="public-shell-display-state">{{ isHighGlare ? 'Bật' : 'Tắt' }}</span>
                </button>
                <button type="button" class="public-shell-display-item" role="switch" :aria-checked="isEcoTerroir" @click="toggleEcoMode()">
                  <span>Tiết kiệm dữ liệu</span>
                  <span class="public-shell-display-state">{{ isEcoTerroir ? 'Bật' : 'Tắt' }}</span>
                </button>
              </section>
            </nav>
          </div>
        </Teleport>
      </header>
    </div>

    <noscript class="noscript-banner">Trang web này cần JavaScript để hoạt động. Vui lòng bật JavaScript trong trình duyệt.</noscript>

    <ClientOnly>
      <LazyOfflineTerroirPanel v-if="isOffline" :is-offline="isOffline" />
    </ClientOnly>

    <main id="main-content" tabindex="-1">
      <slot />
    </main>

    <template v-if="clientReady">
      <LazyAuthModal v-if="showAuth" :visible="showAuth" @close="showAuth = false" />
      <LazyConfirmDialog v-if="confirmState.open" />
      <LazyScrollToTop />
      <button
        v-if="showChatFab && !chatEverOpened"
        type="button"
        class="chat-fab"
        data-color-role="action"
        aria-label="Hỏi đáp về Vĩnh Long"
        @click="openChatWidget"
      >
        <IconLine name="message" aria-hidden="true" />
      </button>
      <LazyChatWidget v-if="chatEverOpened" />
      <LazyPersonalizeSetupSheet
        v-if="isLoggedIn && personalizeVisible"
        v-model="personalizeVisible"
        @complete="dismissPersonalize"
        @skip="dismissPersonalize"
      />
      <LazyToastContainer v-if="toasts.length > 0" />
      <LazyJourneyBar v-if="favCount > 0" />
      <LazySearchDrawer v-if="searchDrawerOpen" v-model:open="searchDrawerOpen" />
    </template>

    <footer class="site-footer">
      <div class="footer-inner">
        <div class="footer-top">
          <div class="footer-brand">
            <NuxtLink to="/" class="footer-logo">
              <span class="logo">{{ brandSitePrefix }}<span class="dot">360</span></span><span class="tld">{{ ss('branding.logo_suffix', PROVINCE_CONFIG.identity.logoSuffix) }}</span>
            </NuxtLink>
            <p>{{ footerTagline }}</p>
            <nav v-if="socialLinks.length" class="footer-social" aria-label="Mạng xã hội">
              <a v-for="s in socialLinks" :key="s.url" :href="s.url" target="_blank" rel="noopener noreferrer" :aria-label="s.label" :title="s.label">
                <span class="fs-icon" aria-hidden="true">{{ s.icon }}</span>
                <span class="fs-label">{{ s.label }}</span>
              </a>
            </nav>
          </div>
          <div class="footer-nav">
            <section v-for="col in footerColumns" :key="col.title" class="footer-col">
              <h2 class="footer-col-title">{{ col.title }}</h2>
              <nav :aria-label="col.title">
                <NuxtLink v-for="link in col.links" :key="link.to" :to="link.to">{{ link.label }}</NuxtLink>
              </nav>
            </section>
          </div>
        </div>
        <div class="footer-bottom">
          <p class="disclaimer">{{ footerDisclaimer }}</p>
          <div class="footer-bottom-row">
            <p>{{ footerCopyright }}</p>
            <nav class="footer-legal" aria-label="Pháp lý">
              <NuxtLink v-for="link in footerLegalLinks" :key="link.to" :to="link.to">{{ link.label }}</NuxtLink>
            </nav>
          </div>
        </div>
      </div>
    </footer>
    <ShellPublicBottomNav />
  </div>
</template>

<script setup lang="ts">
import { useCognitiveTerroir } from '~/composables/useCognitiveTerroir'
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'

const route = useRoute()
const { envelope } = usePublicContextEnvelope()
const { isLoggedIn, user } = useAuth()
const authHasCookie = useState<boolean>('auth-has-cookie', () => false)
const { enabled: ff } = useFeature()
const { get: ss } = useSiteSettings()
const { state: confirmState } = useConfirm()
const { toasts } = useToast()
const { count: favCount } = useFavorites()
const preferences = usePersonalizationPreferences()
const { isOffline, isElderMode, isHighGlare, isEcoTerroir, toggleElderMode, toggleHighGlare, toggleEcoMode } = useCognitiveTerroir()
const searchDrawerOpen = ref(false)
const chatOpen = useState<boolean>('vl360-chat-open', () => false)
const chatEverOpened = ref(false)
const personalizeVisible = ref(false)
const topbarSearchRef = ref<{ focusInput?: () => void } | null>(null)
const showChatFab = computed(() => ff('chat_widget') && route.name !== 'dia-diem-id' && route.meta?.chatFab !== 'hidden')

const INLINE_SEARCH_PATHS = new Set([
  '/',
  '/tim-kiem',
  '/du-lich',
  '/am-thuc',
  '/san-pham',
  '/ocop',
  '/luu-tru',
  '/dia-diem',
])
const hasInlinePageSearch = computed(() =>
  INLINE_SEARCH_PATHS.has(route.path)
  || route.path.startsWith('/kham-pha/')
  || route.path.startsWith('/khu-vuc/'),
)

watch(chatOpen, (isOpen) => {
  if (isOpen) chatEverOpened.value = true
})

function openChatWidget() {
  chatEverOpened.value = true
  chatOpen.value = true
}

const LS_ONBOARDING = 'vl360_onboarding_seen'
async function maybePromptPersonalization() {
  if (!ff('onboarding') || !ff('preference_ui_v1')) return
  const owner = user.value?.id
  if (!isLoggedIn.value || !owner) return
  const refreshed = await preferences.refresh()
  if (!refreshed || !isLoggedIn.value || user.value?.id !== owner) return
  const snapshot = preferences.snapshot.value
  const hasExplicitPreference = snapshot.location_source === 'manual'
    || !!snapshot.region_id
    || snapshot.explicit_interests.length > 0
  personalizeVisible.value = snapshot.location_reconfirm_required || !hasExplicitPreference
}

function dismissPersonalize() {
  personalizeVisible.value = false
  if (import.meta.client) localStorage.setItem(LS_ONBOARDING, '1')
}

watch(() => isLoggedIn.value, (authenticated) => {
  if (authenticated) void maybePromptPersonalization()
  else personalizeVisible.value = false
})
function compactBrandKey(value: string): string {
  return value
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/gi, 'd')
    .replace(/[^a-z0-9]/gi, '')
    .toLowerCase()
}
const defaultBrandPrefix = PROVINCE_CONFIG.identity.brandName.replace(/(?:\s*360)+$/i, '').trim()
const defaultBrandCompact = compactBrandKey(defaultBrandPrefix)
const defaultBrandWithSpace = defaultBrandPrefix.includes(' ') ? `${defaultBrandPrefix} ` : defaultBrandPrefix
const brandSitePrefix = computed(() => {
  const raw = String(ss('branding.site_name', PROVINCE_CONFIG.identity.brandName) || defaultBrandPrefix).trim()
  const compact = compactBrandKey(raw)
  if (compact === defaultBrandCompact || compact === `${defaultBrandCompact}360`) {
    return defaultBrandWithSpace
  }
  const cleaned = raw
    .replace(/[-–—\s]+$/g, '')
    .replace(/(?:\s*360)+$/i, '')
    .replace(/[-–—\s]+$/g, '')
    .trim()
  if (!cleaned) return defaultBrandWithSpace
  return cleaned.includes(' ') ? `${cleaned} ` : cleaned
})
const { open: showAuth } = useAuthModal()
useSeasonTheme()
const mobileNav = ref(false)
const mobileNavEl = ref<HTMLElement | null>(null)
const clientReady = ref(false)
onMounted(() => {
  clientReady.value = true
  if (isLoggedIn.value) void maybePromptPersonalization()
  if (route.query.login === 'admin') showAuth.value = true
})

const DEFAULT_NAV_GROUPS: Array<{ label: string; to?: string; children?: { to: string; label: string }[] }> = [
  { label: 'Khám phá', children: [
    { to: '/du-lich', label: 'Du lịch' },
    { to: '/dia-diem', label: 'Địa điểm' },
    { to: '/am-thuc', label: 'Ẩm thực' },
    { to: '/luu-tru', label: 'Lưu trú' },
    { to: '/theo-mua', label: 'Đặc sản theo mùa' },
    { to: '/ban-do', label: 'Bản đồ' },
    { to: '/danh-ba', label: 'Danh bạ 124 xã, phường' },
    { to: '/tuyen-duong', label: 'Tuyến đường gợi ý' },
    { to: '/le-hoi', label: 'Lễ hội truyền thống' },
    { to: '/su-kien', label: 'Sự kiện' },
    { to: '/lich-van-nien', label: 'Lịch vạn niên' },
  ] },
  { label: 'Đặc sản', children: [
    { to: '/san-pham', label: 'Sản phẩm địa phương' },
    { to: '/ocop', label: 'Đặc sản OCOP' },
  ] },
  { label: 'Lịch trình', children: [
    { to: '/lich-trinh', label: 'Lịch trình gợi ý' },
    { to: '/tao-lich-trinh', label: 'Tạo lịch trình' },
    { to: '/da-luu', label: 'Đã lưu' },
  ] },
  { label: 'Cộng đồng', children: [
    { to: '/cong-dong', label: 'Bảng tin cộng đồng' },
    { to: '/bang-xep-hang', label: 'Bảng xếp hạng' },
    { to: '/huong-dan', label: 'Hướng dẫn sử dụng' },
  ] },
]
const navGroups = computed(() => {
  const configured = ss('navigation.nav_groups', DEFAULT_NAV_GROUPS) as typeof DEFAULT_NAV_GROUPS
  if (!Array.isArray(configured) || !configured.length) return DEFAULT_NAV_GROUPS
  return configured.map(group => ({
    ...group,
    label: normalizeFooterLabel(group?.label || ''),
    children: Array.isArray(group?.children)
      ? group.children.map(c => ({ ...c, label: normalizeFooterLabel(c?.label || '') }))
      : undefined,
  }))
})
const primaryNavItems = [
  { to: '/du-lich', label: 'Du lịch' },
  { to: '/dia-diem', label: 'Địa điểm' },
  { to: '/am-thuc', label: 'Ẩm thực' },
  { to: '/lich-trinh', label: 'Lịch trình' },
  { to: '/ban-do', label: 'Bản đồ' },
] as const

const utilityNavItems = [
  { to: '/theo-mua', label: 'Đặc sản theo mùa', desc: 'Mùa trái cây và lễ hội theo tháng', icon: 'calendar' },
  { to: '/le-hoi', label: 'Lễ hội truyền thống', desc: 'Lễ hội đình miếu và văn hóa dân gian', icon: 'lantern' },
  { to: '/danh-ba', label: 'Danh bạ 124 xã, phường', desc: 'Thông tin trụ sở và địa bàn hành chính', icon: 'book' },
  { to: '/lich-van-nien', label: 'Lịch vạn niên', desc: 'Âm lịch và ngày lễ địa phương', icon: 'clock' },
  { to: '/tuyen-duong', label: 'Tuyến đường gợi ý', desc: 'Gợi ý cung đường khám phá', icon: 'route' },
] as const

const utilitiesOpen = ref(false)
const utilitiesRoot = ref<HTMLElement | null>(null)
const utilitiesTriggerRef = ref<HTMLButtonElement | null>(null)
const isUtilityActive = computed(() =>
  utilityNavItems.some(u => route.path === u.to || route.path.startsWith(`${u.to}/`)),
)

function toggleUtilities() {
  utilitiesOpen.value = !utilitiesOpen.value
}

function closeUtilities(restoreFocus = false) {
  if (!utilitiesOpen.value) return
  utilitiesOpen.value = false
  if (restoreFocus) {
    nextTick(() => utilitiesTriggerRef.value?.focus())
  }
}

function isPrimaryActive(path: string) {
  if (path === '/am-thuc') {
    return route.path === '/am-thuc' || route.path.startsWith('/am-thuc/')
      || route.path === '/ocop' || route.path.startsWith('/ocop/')
      || route.path === '/san-pham' || route.path.startsWith('/san-pham/')
  }
  if (path === '/lich-trinh') {
    return route.path === '/lich-trinh' || route.path.startsWith('/lich-trinh/')
      || route.path === '/tao-lich-trinh' || route.path.startsWith('/tao-lich-trinh/')
  }
  return route.path === path || route.path.startsWith(`${path}/`)
}

interface FooterColumn {
  title: string
  links: Array<{ to: string; label: string }>
}

const DEFAULT_FOOTER_COLUMNS: FooterColumn[] = [
  {
    title: 'Khám phá',
    links: [
      { to: '/du-lich', label: 'Du lịch' },
      { to: '/dia-diem', label: 'Địa điểm' },
      { to: '/am-thuc', label: 'Ẩm thực' },
      { to: '/ocop', label: 'Đặc sản OCOP' },
      { to: '/luu-tru', label: 'Lưu trú' },
    ],
  },
  {
    title: 'Bản đồ và tiện ích',
    links: [
      { to: '/ban-do', label: 'Bản đồ địa điểm' },
      { to: '/lich-trinh', label: 'Lịch trình gợi ý' },
      { to: '/theo-mua', label: 'Đặc sản theo mùa' },
      { to: '/le-hoi', label: 'Lễ hội truyền thống' },
      { to: '/danh-ba', label: 'Danh bạ 124 xã, phường' },
    ],
  },
  {
    title: 'Hỗ trợ',
    links: [
      { to: '/tuyen-duong', label: 'Tuyến đường gợi ý' },
      { to: '/lich-van-nien', label: 'Lịch vạn niên' },
      { to: '/da-luu', label: 'Đã lưu' },
      { to: '/huong-dan', label: 'Hướng dẫn sử dụng' },
      { to: '/gioi-thieu', label: 'Về chúng tôi' },
      { to: '/lien-he', label: 'Liên hệ' },
    ],
  },
]

function normalizeFooterLabel(label: string): string {
  return String(label || '')
    .replace(/\s*&\s*/g, ' và ')
    .replace(/^Du lịch\s+và\s+trải nghiệm$/i, 'Du lịch')
    .trim()
}

const footerColumns = computed<FooterColumn[]>(() => {
  const configured = ss<FooterColumn[]>('footer.columns', DEFAULT_FOOTER_COLUMNS)
  if (!Array.isArray(configured) || !configured.length) return DEFAULT_FOOTER_COLUMNS
  const cols = configured
    .map(col => ({
      title: normalizeFooterLabel(col?.title || ''),
      links: Array.isArray(col?.links)
        ? col.links
            .filter(l => l && l.to && l.to !== '/admin')
            .map(l => ({ to: l.to, label: normalizeFooterLabel(l.label || '') }))
        : [],
    }))
    .filter(col => col.title && col.links.length)
  return cols.length ? cols : DEFAULT_FOOTER_COLUMNS
})

const PUBLIC_LEGAL_ROUTES = new Set(['/chinh-sach-bao-mat', '/dieu-khoan-su-dung'])
const DEFAULT_FOOTER_LEGAL = [
  { to: '/chinh-sach-bao-mat', label: 'Bảo mật' },
  { to: '/dieu-khoan-su-dung', label: 'Điều khoản' },
]
const footerLegalLinks = computed(() => {
  const links = ss('footer.legal_links', DEFAULT_FOOTER_LEGAL) as typeof DEFAULT_FOOTER_LEGAL
  if (!Array.isArray(links)) return DEFAULT_FOOTER_LEGAL
  const filtered = links.filter(link => link && PUBLIC_LEGAL_ROUTES.has(link.to))
  return filtered.length ? filtered : DEFAULT_FOOTER_LEGAL
})
const footerTagline = computed(() => {
  const raw = String(ss('footer.tagline', PROVINCE_CONFIG.identity.footerTagline) || PROVINCE_CONFIG.identity.footerTagline)
  return raw.replace(/theo cách của người bản địa/gi, 'từ dữ liệu địa phương').replace(/người bản địa/gi, 'người địa phương')
})
const footerDisclaimer = computed(() => {
  const raw = String(ss('footer.disclaimer', 'Thông tin mùa vụ, giá cả và giờ mở cửa chỉ mang tính tham khảo; vui lòng liên hệ cơ sở trước khi đến.'))
  if (raw.includes('giá & địa điểm mang tính tham khảo')) {
    return 'Thông tin mùa vụ, giá cả và giờ mở cửa chỉ mang tính tham khảo; vui lòng liên hệ cơ sở trước khi đến.'
  }
  return raw.replace(/\s*[—–]\s*/g, ', ')
})
const footerCopyright = computed(() => {
  const raw = String(ss('footer.copyright', PROVINCE_CONFIG.identity.copyright) || PROVINCE_CONFIG.identity.copyright)
  return raw.replace(/–/g, '-')
})

// Social links — empty by default (no row shown until an admin adds links).
const socialLinks = computed(() => ss('social.links', [] as { icon: string; label: string; url: string }[]))

const themeOverrideCss = computed(() => {
  const vars: string[] = []
  const primary = ss('theme.primary_color', '') as string
  const accent = ss('theme.accent_color', '') as string
  const secondary = ss('theme.secondary_color', '') as string
  const radius = ss('theme.radius', '') as string
  const fontScale = ss('theme.font_scale', '') as string
  // P0-5: chỉ nhận mã hex hợp lệ → chặn CSS-injection qua site_settings (vd "red;}body{...")
  const isHex = (c: string) => /^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/.test(c)
  if (isHex(primary)) vars.push(`--color-brand: ${primary}`)
  if (isHex(accent)) {
    vars.push(`--color-material-amber: ${accent}`)
    vars.push(`--accent: ${accent}`)
  }
  if (isHex(secondary)) {
    vars.push(`--color-material-leaf: ${secondary}`)
    vars.push(`--secondary: ${secondary}`)
  }
  // Validate radius is a plain CSS length (blocks any CSS injection via the setting).
  if (/^\d{1,3}(\.\d+)?(px|rem|em|%)$/.test(radius)) vars.push(`--radius: ${radius}`)
  let css = vars.length ? `:root { ${vars.join('; ')} }` : ''
  // Font scale: a bounded multiplier (0.8–1.3) applied to the root font size.
  const fs = parseFloat(fontScale)
  if (!Number.isNaN(fs) && fs >= 0.8 && fs <= 1.3) css += ` html { font-size: calc(100% * ${fs}); }`
  return css
})
useHead({ style: [{ innerHTML: themeOverrideCss }] })

function closeNav() {
  if (!mobileNav.value) return
  mobileNav.value = false
}

function openChatFromDrawer() {
  closeNav()
  openChatWidget()
}

useModalA11y(mobileNav, mobileNavEl, { onClose: closeNav, inertBackground: true })

function closeAll() {
  utilitiesOpen.value = false
  searchDrawerOpen.value = false
  closeNav()
}
function isActive(g: { to?: string; children?: { to: string }[] }) {
  if (g.to) return route.path === g.to
  return !!g.children?.some(c => route.path === c.to || route.path.startsWith(c.to + '/'))
}

watch(() => route.fullPath, () => {
  closeAll()
})

useScrollFade()

const topbarScrolled = ref(false)
let scrollRaf = 0
function onPageScroll() {
  if (isEcoTerroir.value) {
    if (scrollRaf) {
      cancelAnimationFrame(scrollRaf)
      scrollRaf = 0
    }
    topbarScrolled.value = window.scrollY > 8
    return
  }
  if (!scrollRaf) scrollRaf = requestAnimationFrame(() => { scrollRaf = 0; topbarScrolled.value = window.scrollY > 8 })
}

function isEditableFocused(): boolean {
  if (typeof document === 'undefined') return false
  const el = document.activeElement as HTMLElement | null
  if (!el) return false
  const tag = el.tagName.toLowerCase()
  return tag === 'input' || tag === 'textarea' || tag === 'select' || el.isContentEditable
}

function navigateSection(direction: 'next' | 'prev') {
  if (typeof document === 'undefined') return
  const sections = Array.from(document.querySelectorAll<HTMLElement>('main#main-content section, main#main-content article.block, main#main-content [data-catalog-section]'))
    .filter(s => s.offsetHeight > 0)
  if (!sections.length) return

  const currentScroll = window.scrollY + 80
  let targetSection: HTMLElement | undefined

  if (direction === 'next') {
    targetSection = sections.find(s => s.offsetTop > currentScroll)
  } else {
    targetSection = sections.findLast(s => s.offsetTop < currentScroll - 120)
  }

  if (targetSection) {
    targetSection.scrollIntoView({ behavior: 'smooth', block: 'start' })
    if (!targetSection.hasAttribute('tabindex')) {
      targetSection.setAttribute('tabindex', '-1')
    }
    targetSection.focus({ preventScroll: true })
  } else if (direction === 'prev') {
    window.scrollTo({ top: 0, behavior: 'smooth' })
    const main = document.getElementById('main-content')
    main?.focus({ preventScroll: true })
  }
}

function isElementVisible(el: HTMLElement | null): el is HTMLElement {
  if (!el) return false
  if (el.offsetParent !== null) return true
  const rect = el.getBoundingClientRect()
  return rect.width > 0 && rect.height > 0
}

function focusVisibleInlineSearch(): boolean {
  if (typeof document === 'undefined') return false
  const mainInputs = Array.from(
    document.querySelectorAll<HTMLInputElement>('main#main-content input[type="search"], main#main-content [role="search"] input, main#main-content search input'),
  )
  const inlineMain = mainInputs.find(input => !input.disabled && isElementVisible(input))
  if (inlineMain) {
    inlineMain.focus()
    inlineMain.select()
    return true
  }
  const topbarInput = document.querySelector<HTMLInputElement>('.public-shell-header .topbar-search input[type="search"]')
  if (topbarInput && !topbarInput.disabled && isElementVisible(topbarInput)) {
    if (topbarSearchRef.value?.focusInput) {
      topbarSearchRef.value.focusInput()
    } else {
      topbarInput.focus()
      topbarInput.select()
    }
    return true
  }
  return false
}

const onDoc = (e: MouseEvent) => {
  const target = e.target as HTMLElement | null
  if (utilitiesOpen.value && utilitiesRoot.value && !utilitiesRoot.value.contains(target)) {
    utilitiesOpen.value = false
  }
}

const onGlobalKeydown = (e: KeyboardEvent) => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    if (!focusVisibleInlineSearch()) {
      searchDrawerOpen.value = true
    }
    return
  }
  if (e.key === 'Escape') {
    closeUtilities(utilitiesOpen.value)
    closeNav()
    searchDrawerOpen.value = false
    return
  }

  if (!e.defaultPrevented && e.altKey && !e.ctrlKey && !e.metaKey) {
    if (e.key === 'e' || e.key === 'E' || e.code === 'KeyE') {
      e.preventDefault()
      toggleElderMode()
      return
    }
    if (e.key === 's' || e.key === 'S' || e.code === 'KeyS') {
      e.preventDefault()
      toggleHighGlare()
      return
    }
  }

  if (!isEditableFocused() && !e.ctrlKey && !e.altKey && !e.metaKey) {
    if (e.key === 'j' || e.key === 'J') {
      e.preventDefault()
      navigateSection('next')
    } else if (e.key === 'k' || e.key === 'K') {
      e.preventDefault()
      navigateSection('prev')
    } else if (e.key === '/') {
      e.preventDefault()
      if (!focusVisibleInlineSearch()) {
        searchDrawerOpen.value = true
      }
    }
  }
}

onMounted(() => {
  document.addEventListener('click', onDoc)
  document.addEventListener('keydown', onGlobalKeydown)
  window.addEventListener('scroll', onPageScroll, { passive: true })
  topbarScrolled.value = window.scrollY > 8
})
onUnmounted(() => {
  document.removeEventListener('click', onDoc)
  document.removeEventListener('keydown', onGlobalKeydown)
  window.removeEventListener('scroll', onPageScroll)
  cancelAnimationFrame(scrollRaf)
})

</script>
