<template>
  <section class="page threads-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Cộng đồng' }]" :json-ld="true" />

    <header class="catalog-head">
      <h1>{{ pc('hero_title', 'Cộng đồng') }}</h1>
      <p>Chia sẻ trải nghiệm du lịch, đánh giá địa điểm và đặc sản địa phương.</p>
    </header>

    <div class="threads-layout">
      <div class="threads-feed">
        <h2 class="sr-only">Bảng tin cộng đồng</h2>

        <!-- Vệt phù sa mới — bài đăng trong phiên này, im lặng cho tới khi có tín hiệu -->
        <CommunityNewPostHint :show="showNewPostHint" @scroll="scrollToNewest" />

        <!-- Report entity (if from ?report=id) -->
        <CommunityReportCard />

        <!-- Create post (Chronicle compose panel) -->
        <div v-if="isLoggedIn && !ugcUnavailable" id="compose" ref="composeEl" class="threads-compose chronicle-compose-panel" role="form" aria-label="Viết bài mới">
          <div class="compose-left">
            <span class="avatar thread-avatar">{{ userInitial }}</span>
          </div>
          <div class="compose-right">
            <div class="post-type-selector">
              <button type="button"
                v-for="pt in postTypes"
                :key="pt.value"
                :class="['chip chip-sm', { active: newType === pt.value }]"
                :aria-pressed="newType === pt.value"
                @click="newType = pt.value"
              ><IconLine :name="pt.icon" aria-hidden="true" /> <span>{{ pt.label }}</span></button>
            </div>

            <CommunityQuotePreview :post="quotingPost" @cancel="cancelQuote" />

            <div class="compose-mention-wrap">
              <textarea
                id="community-compose-input"
                ref="composeInputEl"
                v-model="newContent"
                name="content"
                class="compose-input"
                :placeholder="typePlaceholder"
                :maxlength="MAX_CHARS"
                rows="2"
                aria-label="Nội dung bài viết (gõ @ để nhắc người dùng hoặc địa điểm)"
                @input="onComposerInput"
                @keydown="onComposerKeydown"
              ></textarea>
              <CommunityMentionDropdown
                :open="mentionOpen"
                :results="mentionResults"
                :active-index="mentionActive"
                @pick="pickMention"
              />
            </div>

            <div v-if="previewImageRows.length" class="img-preview-row">
              <figure
                v-for="row in previewImageRows"
                :key="row.rawIndex"
                class="img-preview-item"
                :data-preview-status="row.status"
                :data-source-class="row.descriptor?.source_class || undefined"
              >
                <div v-if="row.descriptor?.url" class="img-preview-thumb">
                  <img :src="row.descriptor.url" :alt="row.descriptor.alt" :aria-describedby="communityUploadDisclosureId(row.rawIndex)" width="120" height="120" loading="lazy" decoding="async" @error="(e: Event) => ((e.target as HTMLImageElement).style.opacity = '.15')" />
                </div>
                <p v-else class="img-preview-invalid" role="status">{{ row.auditText }}</p>
                <button type="button" class="remove" :aria-label="`Xóa ảnh ${row.rawIndex + 1}`" @click="removeImage(row.rawIndex)"><IconLine name="x" /></button>
                <ImageDisclosure v-if="row.descriptor" :id="communityUploadDisclosureId(row.rawIndex)" :descriptor="row.descriptor" presentation="short" />
              </figure>
            </div>

            <CommunitySchedulePicker
              v-if="!quotingPost"
              v-model="schedulePost"
              v-model:scheduled-at="scheduledAt"
              :min-schedule-date="minScheduleDate"
            />

            <div class="compose-footer composer-toolbar">
              <div class="compose-footer-left">
                <label class="compose-attach" title="Thêm ảnh">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>
                  <input
                    id="community-compose-images"
                    name="images"
                    type="file"
                    accept="image/*"
                    multiple
                    class="sr-only"
                    aria-label="Thêm ảnh"
                    @change="onFileSelect"
                  />
                </label>
                <span v-if="newContent.length > 0" :class="['char-count', { warn: charRatio > .8, full: charRatio >= 1 }]" role="status" aria-live="polite">
                  {{ newContent.length }}/{{ MAX_CHARS }}
                </span>
              </div>
              <button type="button" class="btn btn-primary btn-sm" :disabled="!canSubmit || posting || (schedulePost && !scheduledAt)" @click="submitPost">
                {{ posting ? (schedulePost ? 'Đang lên lịch…' : 'Đang đăng…') : (schedulePost ? 'Lên lịch' : 'Đăng') }}
              </button>
            </div>
          </div>
        </div>

        <!-- Bài đã lên lịch -->
        <CommunityScheduledPosts
          v-if="isLoggedIn && scheduledPosts.length"
          :posts="scheduledPosts"
          @cancel="cancelScheduled"
        />

        <!-- 2-tier feed controls — Feed tabs contracted via :data-tab="tab.key" -->
        <CommunityFeedTabs
          v-if="!ugcUnavailable"
          :visible-feed-tabs="visibleFeedTabs"
          :active-tab="activeTab"
          :loading="loading"
          :active-tag="activeTag"
          :filter-type="filterType"
          :filter-type-options="filterTypeOptions"
          :search-value="searchInput"
          :search-mode="searchMode"
          :show-guest-login="!isLoggedIn && !ugcUnavailable"
          @select-tab="setTab"
          @refresh="refreshFeed"
          @clear-tag="clearTag"
          @select-type="setFilterType"
          @tab-keydown="onFeedTabKeydown"
          @type-keydown="onTypeFilterKeydown"
          @update:search-value="searchInput = $event"
          @search="runSearch"
          @clear-search="clearSearch"
          @login="openAuth()"
        >
          <template #discovery>
            <!-- Mobile discovery strip (sidebar content for small screens) -->
            <CommunityMobileDiscovery
              :top-members="topMembers"
              :trending-tags="trendingTags"
              :search-mode="searchMode"
            />
          </template>
        </CommunityFeedTabs>

        <CommunitySearchSection
          v-model="searchInput"
          :show-input="false"
          :search-mode="searchMode"
          :search-query="searchQuery"
          :display-posts-count="displayPosts.length"
          :search-users="searchUsers"
          :ugc-unavailable="ugcUnavailable"
          @search="runSearch"
          @clear="clearSearch"
        />

        <!-- Posts -->
        <SkeletonGrid v-if="(loading || bookmarksLoading || searchLoading) && !displayPosts.length" :count="3" />

        <TransitionGroup name="post-list" tag="div" class="post-list-container">
          <PostCard
            v-for="post in displayPosts"
            :key="post.id"
            :post="post"
            :has-replies="(post.comments_count || 0) > 0"
            :can-hide="canHidePosts"
            @like="toggleLike"
            @comment="goToPost"
            @bookmark="toggleBookmark"
            @report="reportPost"
            @repost="repostPost"
            @quote="startQuote"
            @edit="(id) => navigateTo(`${postPath(id)}?edit=1`)"
            @delete="deletePost"
            @hide="hidePost"
          />
        </TransitionGroup>

        <EmptyState
          v-if="searchMode && !searchResults.length && !searchLoading"
          icon-name="search" title="Không tìm thấy bài viết"
          :message="`Không có bài viết nào khớp “${searchQuery}”.`"
        />

        <div v-else-if="ugcUnavailable" class="feed-error" data-service-state="503" role="alert" aria-live="assertive">
          <p>Dịch vụ cộng đồng đang tạm thời gián đoạn (503). Vui lòng thử lại sau ít phút.</p>
          <button type="button" class="btn btn-outline btn-sm" @click="fetchFeed(true)">Thử lại</button>
        </div>

        <div v-else-if="feedError && !displayPosts.length" class="feed-error" role="alert" aria-live="assertive">
          <p>Không thể tải bảng tin.</p>
          <button type="button" class="btn btn-outline btn-sm" @click="fetchFeed(true)">Thử lại</button>
        </div>

        <CommunityFeedEmptyStates
          v-if="!ugcUnavailable && !searchMode"
          :active-tab="activeTab"
          :bookmarks-length="bookmarks.length"
          :bookmarks-loading="bookmarksLoading"
          :posts-length="posts.length"
          :loading="loading"
          :feed-error="feedError"
          :is-logged-in="isLoggedIn"
          @focus-composer="focusComposer"
          @login="openAuth()"
        />

        <!-- Cuộn vô hạn: observer tự nạp khi sentinel vào tầm; nút là fallback (no-JS/observer fail) -->
        <div ref="loadSentinel" class="load-sentinel" aria-hidden="true"></div>
        <button type="button" v-if="canLoadMore" class="btn btn-ghost threads-load-more" @click="loadMore">
          Xem thêm
        </button>
        <div v-if="(loading && posts.length) || bookmarksLoading || (searchLoading && searchResults.length)" class="feed-loading" role="status" aria-live="polite" aria-label="Đang tải bài viết"><div class="spinner"></div></div>
      </div>

      <CommunitySidebar
        :feed-stats="displayFeedStats"
        :recent-mentions="recentMentions"
        :top-members="topMembers"
        :suggested-users="suggestedUsers"
        :trending-tags="trendingTags"
        :is-logged-in="isLoggedIn"
        @follow="followSuggested"
      />
    </div>

    <!-- Save momentum & undo-hide notifications (data-testid="hide-undo", data-post-action="undo-hide") -->
    <CommunityFloatingNotices
      :show-bookmark-momentum="showBookmarkMomentum"
      :hidden-notice="hiddenNotice"
      :undoing-hide="undoingHide"
      @view-bookmarks="setTab('bookmarks'); bookmarkBannerDismissed = true"
      @dismiss-bookmark="bookmarkBannerDismissed = true"
      @undo-hide="undoHide"
      @dismiss-hide="dismissHiddenNotice"
    />

    <!-- Scroll to top — uses global ScrollToTop from layout -->

    <!-- declutter-3 T14 (A3c): ReportModal page-level — reportPost (PostCard @report) mở modal này -->
    <ClientOnly><LazyReportModal /></ClientOnly>
  </section>
</template>

<script setup lang="ts">
import type { Post } from '~/types'
import ImageDisclosure from '~/components/ImageDisclosure.vue'
import { describePostPreviewRows } from '~/utils/imageDescriptors'
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'
import {
  COMMUNITY_POST_TYPES as postTypes,
  COMMUNITY_FEED_TABS as feedTabs,
  type FeedTab,
  type PostTypeValue,
} from '~/composables/useCommunityFeedNavigation'
const { f: pc } = usePageContent('cong_dong')

const MAX_CHARS = 500
definePageMeta({ chatFab: 'hidden' })

const { isLoggedIn, authHeaders, user, handleSessionExpired } = useAuth()
const { openAuth } = useAuthModal()
const { repost } = useRepost()
function repostPost(postId: string) {
  repost(postId, () => { activeTab.value = 'latest'; fetchFeed(true) })
}
const route = useRoute()
const router = useRouter()

const { show: showToast } = useToast()
const { trackEvent } = useUserEvents()

const privateFeedTabs = new Set<FeedTab>(['following', 'bookmarks'])
const postTypeValues = new Set<string>(postTypes.map(pt => pt.value))

function firstQueryValue(value: unknown) {
  return Array.isArray(value) ? String(value[0] || '') : String(value || '')
}

function normalizeTagQuery(value: unknown) {
  return firstQueryValue(value).trim().replace(/^#/, '').toLowerCase()
}

const userInitial = computed(() => {
  const name = user.value?.display_name || user.value?.phone || '?'
  return name.charAt(0).toUpperCase()
})

// ── Tabs & filtering ──
const activeTab = ref<FeedTab>('latest')
const sort = computed(() => activeTab.value === 'trending' ? 'trending' : 'latest')
const filterType = ref<PostTypeValue>('')
const activeTag = ref(normalizeTagQuery(route.query.tag))
const visibleFeedTabs = computed(() => feedTabs.filter(tab => !tab.requiresAuth || isLoggedIn.value))
const filterTypeOptions = computed<Array<{ value: PostTypeValue; label: string; icon?: string }>>(() => [
  { value: '', label: 'Tất cả' },
  ...postTypes.map(pt => ({ value: pt.value as PostTypeValue, label: pt.label, icon: pt.icon })),
])
const { syncToUrl: syncFeedFiltersToUrl } = useFilterUrl({ tab: activeTab, type: filterType }, { tab: 'latest', type: '' })

function isFeedTab(value: unknown): value is FeedTab {
  return typeof value === 'string' && feedTabs.some(tab => tab.key === value)
}
function isPrivateFeedTab(value: unknown) {
  return isFeedTab(value) && privateFeedTabs.has(value)
}
function normalizeFeedTab(value: unknown): FeedTab {
  if (!isFeedTab(value)) return 'latest'
  if (privateFeedTabs.has(value) && !isLoggedIn.value) return 'latest'
  return value
}
function normalizeFilterType(value: unknown): PostTypeValue {
  const next = typeof value === 'string' ? value : ''
  return (next === '' || postTypeValues.has(next)) ? next as PostTypeValue : ''
}
function normalizeCommunityRouteState() {
  const nextTab = normalizeFeedTab(activeTab.value)
  const nextType = activeTab.value === 'bookmarks' ? '' : normalizeFilterType(filterType.value)
  let changed = false
  if (nextTab !== activeTab.value) { activeTab.value = nextTab; changed = true }
  if (nextType !== filterType.value) { filterType.value = nextType; changed = true }
  if (changed) syncFeedFiltersToUrl()
}
normalizeCommunityRouteState()

watch(() => route.query.tag, (t) => {
  const newTag = normalizeTagQuery(t)
  if (newTag !== activeTag.value) { activeTag.value = newTag; fetchFeed(true) }
})
watch(() => route.query.q, () => applyRouteSearchQuery())
watch(() => route.query.compose, () => focusComposerFromRoute())
function clearTag() {
  activeTag.value = ''
  const { tag: _, ...rest } = route.query
  router.replace({ query: rest })
  fetchFeed(true)
}
type PostListResponse = import('~/composables/useCommunityPostFilters').PostListResponse<Post>
const {
  filterCommunityPosts,
  mergeCommunityPosts,
  extractPostArray,
  responseHasMore,
} = useCommunityPostFilters<Post>()

// ── Bookmarks ──
const {
  bookmarks,
  bookmarksLoading,
  bookmarksPage,
  bookmarksHasMore,
  sessionBookmarked,
  bookmarkBannerDismissed,
  fetchBookmarks,
} = useCommunityBookmarks({
  authHeaders,
  handleSessionExpired,
  showToast,
  filterCommunityPosts,
  mergeCommunityPosts,
  extractPostArray,
  responseHasMore,
})
const showBookmarkMomentum = computed(() =>
  sessionBookmarked.value && !bookmarkBannerDismissed.value && activeTab.value !== 'bookmarks'
)

// ── Tìm bài viết cộng đồng ──
function syncCommunitySearchQuery(q: string) {
  if (!import.meta.client) return
  const query = { ...route.query }
  const term = q.trim()
  if (term) query.q = term
  else delete query.q
  if (firstQueryValue(route.query.q) === firstQueryValue(query.q)) return
  router.replace({ query }).catch(() => {})
}

const {
  searchInput,
  searchQuery,
  searchResults,
  searchPage,
  searchHasMore,
  searchLoading,
  searchMode,
  searchUsers,
  fetchSearch,
  runSearch,
  clearSearch,
  applyRouteSearchQuery,
} = useCommunitySearch({
  authHeaders,
  handleSessionExpired,
  showToast,
  filterCommunityPosts,
  mergeCommunityPosts,
  extractPostArray,
  responseHasMore,
  syncSearchQuery: syncCommunitySearchQuery,
  firstQueryValue,
  getRouteQueryQ: () => route.query.q,
})

const {
  page, posts, hasMore, loading, feedError, ugcUnavailable,
  fetchFeed, refreshFeed, loadMore, abortFeed,
} = useCommunityFeedPagination({
  activeTab, sort, filterType, activeTag, searchMode,
  bookmarks, bookmarksLoading, bookmarksPage, bookmarksHasMore,
  searchLoading, searchPage, searchHasMore,
  authHeaders, showToast, fetchBookmarks, fetchSearch,
  filterCommunityPosts, mergeCommunityPosts, extractPostArray, responseHasMore,
  normalizeCommunityRouteState,
})

const { saveDraft, loadDraft, clearDraft } = useDrafts()
const newContent = ref('')
const newType = ref('share')
const posting = ref(false)
const imageFiles = ref<File[]>([])
const previewImages = ref<string[]>([])
const previewImageRows = computed(() => describePostPreviewRows({
  display_name: user.value?.display_name || 'Bài viết',
  images: previewImages.value,
}))
const charRatio = computed(() => newContent.value.length / MAX_CHARS)
const quotingPost = ref<Record<string, any> | null>(null)

// ── Lên lịch đăng bài ──
const {
  schedulePost,
  scheduledAt,
  minScheduleDate,
  scheduledPosts,
  loadScheduledPosts,
  cancelScheduled,
} = useCommunityScheduledPosts()

// ── Community discovery (stats, leaderboard, trending tags, suggested follows) ──
const {
  communityStats,
  feedStats,
  loadCommunityStats,
  trendingTags,
  loadTrendingTags,
  topMembers,
  loadLeaderboard,
  suggestedUsers,
  loadSuggested,
  followSuggested,
} = useCommunityDiscovery({ openAuth })

// ── Display posts (with type filter) ──
const displayPosts = computed(() => {
  if (searchMode.value) return searchResults.value
  if (activeTab.value === 'bookmarks') return bookmarks.value
  if (!filterType.value) return posts.value
  return posts.value.filter(p => p.post_type === filterType.value)
})

// ── Sổ tay hôm nay & Vệt phù sa mới (Composable useCommunityAlmanac) ──
const {
  hasFreshPost,
  showNewPostHint,
  scrollToNewest,
  recentMentions,
} = useCommunityAlmanac({
  posts,
  activeTab,
  searchMode,
})

const displayFeedStats = computed(() => ({
  postCount: String(feedStats.value?.postCount ?? '0').replace(/—/g, '0'),
  reviewCount: String(feedStats.value?.reviewCount ?? '0').replace(/—/g, '0'),
}))

const canLoadMore = computed(() => {
  if (searchMode.value) return searchHasMore.value && !searchLoading.value
  if (activeTab.value === 'bookmarks') return bookmarksHasMore.value && !bookmarksLoading.value
  return hasMore.value && !loading.value
})

// ── Báo sai dữ liệu địa điểm (?report=<id>) ──
const reportEntityId = computed(() => firstQueryValue(route.query.report).trim())
const reportEntityApiPath = computed(() => reportEntityId.value ? `/api/entities/${encodeURIComponent(reportEntityId.value)}` : '')


const typePlaceholder = computed(() => {
  const map: Record<string, string> = {
    share: 'Kể về trải nghiệm du lịch của bạn…',
    review: 'Đánh giá một địa điểm, sản phẩm…',
    question: 'Bạn muốn hỏi gì về Vĩnh Long?',
    recommend: 'Gợi ý một địa điểm, món ăn…',
  }
  return map[newType.value] || map.share
})

const canSubmit = computed(() => {
  if (newContent.value.length > MAX_CHARS) return false
  if (quotingPost.value) return true   // rỗng = đăng lại, có chữ = trích dẫn
  return newContent.value.trim().length > 0
})

const loadSentinel = ref<HTMLElement | null>(null)
let loadObserver: IntersectionObserver | null = null
let suppressFilterFetch = false

// ── Composer & Quote (Composable useCommunityQuoteAndComposer) ──
const composeInputEl = ref<HTMLTextAreaElement | null>(null)
const {
  mentionResults, mentionOpen, mentionActive,
  onInput: onMentionInput, pick: pickMention,
  onKeydown: onMentionKeydownComposer, closeMention, reset: resetMention, activeMentions,
} = useMentionAutocomplete(newContent, composeInputEl)

const {
  composeEl,
  focusComposer,
  startQuote,
  cancelQuote,
  onComposerKeydown,
  onComposerInput,
  focusComposerFromRoute,
  onClickOutsideMention,
} = useCommunityQuoteAndComposer({
  posts,
  isLoggedIn,
  openAuth,
  authHeaders,
  activeTab,
  schedulePost,
  scheduledAt,
  onMentionInput,
  onMentionKeydownComposer,
  submitPost,
  closeMention,
  mentionOpen,
  firstQueryValue,
  route,
  quotingPost,
})

// Thu nhỏ ảnh trước khi gửi (max 1280px, JPEG q0.82) — base64 nhẹ đi nhiều lần (trước đây
// gửi full-size → payload có thể tới hàng chục MB).
function downscaleImage(file: File, maxDim = 1280, quality = 0.82): Promise<string> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file)
    const img = new Image()
    img.onload = () => {
      URL.revokeObjectURL(url)
      let { width, height } = img
      if (Math.max(width, height) > maxDim) {
        const s = maxDim / Math.max(width, height)
        width = Math.round(width * s); height = Math.round(height * s)
      }
      const canvas = document.createElement('canvas')
      canvas.width = width; canvas.height = height
      const ctx = canvas.getContext('2d')
      if (!ctx) return reject(new Error('no-ctx'))
      ctx.drawImage(img, 0, 0, width, height)
      const result = canvas.toDataURL('image/jpeg', quality)
      canvas.width = 0; canvas.height = 0
      resolve(result)
    }
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('img-load')) }
    img.src = url
  })
}

async function onFileSelect(e: Event) {
  const input = e.target as HTMLInputElement
  if (!input.files) return
  const newFiles = Array.from(input.files).slice(0, 5 - imageFiles.value.length)
  for (const file of newFiles) {
    if (!file.type.startsWith('image/') || file.type === 'image/svg+xml') { showToast(`${file.name} không phải ảnh hợp lệ`, 'warning'); continue }
    if (file.size > 10 * 1024 * 1024) { showToast('Ảnh quá lớn (tối đa 10MB)', 'warning'); continue }
    try {
      const dataUrl = await downscaleImage(file)
      imageFiles.value.push(file)
      previewImages.value.push(dataUrl)
    } catch {
      showToast('Không thể đọc ảnh', 'error')
    }
  }
  input.value = ''
}

function removeImage(idx: number) {
  imageFiles.value.splice(idx, 1)
  previewImages.value.splice(idx, 1)
}

function communityUploadDisclosureId(index: number): string {
  return `community-upload-image-${index}-disclosure`
}

function setTab(tab: FeedTab) {
  if (isPrivateFeedTab(tab) && !isLoggedIn.value) {
    activeTab.value = 'latest'
    openAuth()
    return
  }
  const nextTab = normalizeFeedTab(tab)
  if (searchMode.value) clearSearch()
  if (activeTab.value === nextTab) return
  abortFeed()
  cleanupUndoHide()
  activeTab.value = nextTab
  suppressFilterFetch = true
  filterType.value = ''
  nextTick(() => { suppressFilterFetch = false })
  if (nextTab === 'bookmarks') {
    if (!bookmarks.value.length) fetchBookmarks(true)
  } else {
    fetchFeed(true)
  }
  nextTick(() => {
    if (typeof window !== 'undefined') window.scrollTo({ top: 0, behavior: 'smooth' })
  })
}

// ── Feed navigation & A11y phím tắt (Composable useCommunityFeedNavigation) ──
const {
  onFeedTabKeydown,
  onTypeFilterKeydown,
  setFilterType,
} = useCommunityFeedNavigation({
  activeTab,
  filterType,
  visibleFeedTabs,
  filterTypeOptions,
  setTab,
  normalizeFeedTab,
  normalizeFilterType,
})

watch(activeTab, (tab) => {
  const normalized = normalizeFeedTab(tab)
  if (normalized !== tab) { activeTab.value = normalized; return }
  if (normalized === 'bookmarks' && filterType.value) setFilterType('')
})

watch(isLoggedIn, (loggedIn) => {
  if (loggedIn) { loadSuggested(); loadScheduledPosts(); return }
  suggestedUsers.value = []
  scheduledPosts.value = []
  if (isPrivateFeedTab(activeTab.value)) setTab('latest')
})

watch(filterType, (value) => {
  const normalized = normalizeFilterType(value)
  if (normalized !== value) { filterType.value = normalized; return }
  if (suppressFilterFetch || searchMode.value || activeTab.value === 'bookmarks') return
  fetchFeed(true)
})

if (import.meta.client) {
  watch([activeTab, filterType, activeTag], ([tab, type, tag]) => {
    trackEvent('community_view', {
      context: 'community',
      metadata: { tab, type, tag },
    }, { dedupeMs: 30_000 })
  })
}

function resetComposer() {
  newContent.value = ''; newType.value = 'share'; imageFiles.value = []; previewImages.value = []
  clearDraft(); resetMention(); quotingPost.value = null; schedulePost.value = false; scheduledAt.value = ''
}

async function submitScheduledPost() {
  const draftBody: Record<string, any> = {
    content: newContent.value.trim(),
    post_type: newType.value,
  }
  if (previewImages.value.length) draftBody.images = previewImages.value
  const { draft } = await $fetch<{ draft: { id: string } }>('/api/drafts', {
    method: 'POST',
    headers: authHeaders(),
    body: draftBody,
  })
  const isoScheduledAt = new Date(scheduledAt.value).toISOString()
  await $fetch(`/api/drafts/${encodePathId(draft.id)}/schedule?scheduled_at=${encodeURIComponent(isoScheduledAt)}`, {
    method: 'POST',
    headers: authHeaders(),
  })
  resetComposer()
  showToast('Đã lên lịch đăng bài', 'success')
  await loadScheduledPosts()
}

async function submitPost() {
  if (!canSubmit.value) return
  if (schedulePost.value && !scheduledAt.value) return
  if (draftTimer) { clearTimeout(draftTimer); draftTimer = null }
  posting.value = true
  try {
    if (schedulePost.value) {
      await submitScheduledPost()
      return
    }
    const body: Record<string, any> = {
      content: newContent.value.trim(),
      post_type: newType.value,
    }
    if (quotingPost.value) body.repost_of = quotingPost.value.id
    if (previewImages.value.length) {
      body.images = previewImages.value
    }
    // chỉ gửi mention còn xuất hiện trong nội dung (user có thể đã xoá)
    const mentions = activeMentions()
    if (mentions.length) body.mentions = mentions
    await $fetch('/api/posts', {
      method: 'POST',
      headers: authHeaders(),
      body,
    })
    const wasQuote = !!quotingPost.value
    resetComposer()
    showToast(wasQuote ? 'Đã đăng trích dẫn' : 'Đã đăng bài viết', 'success')
    activeTab.value = 'latest'
    await fetchFeed(true)
  } catch (e: unknown) {
    if (getStatusCode(e) === 401) handleSessionExpired()
    else showToast(extractErrorMessage(e, schedulePost.value ? 'Không thể lên lịch, vui lòng thử lại' : 'Gửi bài thất bại, vui lòng thử lại'), 'error')
  } finally {
    posting.value = false
  }
}



const { reportPost } = useReport()

// ── Tương tác bài viết đa bộ sưu tập (Composable useCommunityPostInteractions) ──
const {
  toggleLike,
  toggleBookmark,
  deletePost,
} = useCommunityPostInteractions({
  posts,
  bookmarks,
  searchResults,
  sessionBookmarked,
})

// ── Tự dọn bảng tin: ẩn bài (riêng tư, không phải kiểm duyệt) ──
// CHỈ bật ở tab feed thật (latest / trending / following). Tab "Đã lưu" và chế-độ
// tìm kiếm đọc /api/me/bookmarks và /api/search/posts — hai endpoint KHÔNG lọc
// `user_hidden_posts`, nên bài ẩn ở đó sẽ quay lại sau khi tải lại trang.
const canHidePosts = computed(() => !searchMode.value && activeTab.value !== 'bookmarks')

const {
  hiddenNotice, undoingHide, hidePost, undoHide, dismissHiddenNotice, cleanupUndoHide,
} = useCommunityUndoHide({ posts, bookmarks, searchResults, fetchFeed, showToast })

onUnmounted(dismissHiddenNotice)

function goToPost(postId: string) {
  navigateTo(postPath(postId))
}

let draftTimer: ReturnType<typeof setTimeout> | null = null
watch(newContent, (v) => {
  if (draftTimer) clearTimeout(draftTimer)
  draftTimer = setTimeout(() => {
    try { saveDraft(v, newType.value) } catch { showToast('Không thể lưu bản nháp', 'warning') }
  }, 3000)
})

onMounted(() => {
  document.addEventListener('click', onClickOutsideMention)
  trackEvent('community_view', {
    context: 'community',
    metadata: { tab: activeTab.value, type: filterType.value, tag: activeTag.value },
  })
  const draft = loadDraft()
  if (draft && draft.content) { newContent.value = draft.content; newType.value = draft.postType }
  applyRouteSearchQuery()
  focusComposerFromRoute()
  normalizeCommunityRouteState()
  refreshFeed()
  // Vào thẳng ?tab=following (link chia sẻ, back/forward) — activeTab đã là
  // 'following' TRƯỚC KHI watch(activeTab, …) bên dưới kịp đăng ký (useFilterUrl
  // gán ref đồng bộ lúc setup), nên watcher sẽ không bắt được lần đổi tab đó.
  if (activeTab.value === 'following' && isLoggedIn.value) fetchFeed(true)
  loadCommunityStats(); loadTrendingTags(); loadLeaderboard(); loadSuggested(); loadScheduledPosts()
  // Trích dẫn từ trang khác điều hướng tới: ?quote=<post_id>
  const q = firstQueryValue(route.query.quote).trim()
  if (q) {
    startQuote(q)
    const { quote, ...rest } = route.query
    router.replace({ query: rest })
  }
  // Cuộn vô hạn: tự nạp trang kế khi sentinel gần vào tầm nhìn
  if (typeof IntersectionObserver !== 'undefined' && loadSentinel.value) {
    loadObserver = new IntersectionObserver((entries) => {
      if (entries[0]?.isIntersecting && canLoadMore.value) loadMore()
    }, { rootMargin: '500px' })
    loadObserver.observe(loadSentinel.value as unknown as Element)
  }
})

onUnmounted(() => {
  if (draftTimer) { clearTimeout(draftTimer); draftTimer = null }
  abortFeed()
  loadObserver?.disconnect()
  document.removeEventListener('click', onClickOutsideMention)
})

const communityDesc = computed(() =>
  pc('seo_description', `Bảng tin cộng đồng chia sẻ trải nghiệm du lịch, đánh giá và báo cáo dữ liệu cho tỉnh ${PROVINCE_CONFIG.identity.provinceName} hợp nhất (${PROVINCE_CONFIG.areas.items.length} vùng trước ${PROVINCE_CONFIG.identity.mergedDate}).`)
)
const communityTitle = computed(() => pc('seo_title', `Cộng đồng - ${PROVINCE_CONFIG.identity.brandName}`))

useSeoMeta({
  ogType: 'website',
  title: () => communityTitle.value,
  description: () => communityDesc.value,
  ogTitle: () => pc('og_title', communityTitle.value),
  ogDescription: () => pc('og_description', communityDesc.value),
  ogImage: () => canonicalUrl('/img/og-default.jpg'),
  ogUrl: () => canonicalUrl('/cong-dong'),
  twitterCard: 'summary_large_image',
})

useHead(() => {
  const pageUrl = canonicalUrl('/cong-dong')
  const jsonLdScript = import.meta.server
    ? [{
        key: 'site-website-jsonld',
        type: 'application/ld+json' as const,
        innerHTML: safeJsonLd({
          ...buildCommunityPageSchemaGraph({
            title: communityTitle.value,
            description: communityDesc.value,
            speakableSelectors: ['h1', '.threads-layout h2', '.catalog-aeo-plaque__title', '.catalog-aeo-plaque__dek'],
          }),
        }),
      }]
    : []
  return {
    meta: buildGeoMetaTags(),
    link: [{ rel: 'canonical', href: pageUrl }],
    script: jsonLdScript,
  }
})
</script>

<style scoped>
/* ── Section rhythm & layout ── */
.threads-page { max-width: var(--maxw); margin: 0 auto; }
.threads-layout { display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: var(--space-8); align-items: start; }
.threads-feed { display: flex; flex-direction: column; min-width: 0; }

/* ── Compose (Open Chronicle Compose Ledger — Wave 12) ── */
.threads-compose,
.chronicle-compose-panel {
  display: flex; gap: var(--space-3); border-radius: 0;
  margin: 0 0 var(--space-4);
  padding: var(--space-4) 0;
  background: transparent;
  border: 0;
  border-block: 1px solid var(--color-border);
  box-shadow: none;
  transition: border-color var(--duration-fast) var(--ease-ui);
}
.threads-compose:focus-within,
.chronicle-compose-panel:focus-within {
  background: transparent;
  border-block-color: var(--color-action);
  border-radius: 0;
  box-shadow: none;
}
.compose-left { width: 40px; flex-shrink: 0; display: flex; justify-content: center; }
.compose-right { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: var(--space-2); }
.compose-input {
  width: 100%; border: none; background: transparent; color: var(--color-text);
  font-size: var(--text-base); line-height: var(--leading-body);
  field-sizing: content; height: auto; min-block-size: 3lh; max-block-size: 14lh;
  resize: none; outline: none; font-family: inherit; min-height: 44px; padding: 0;
}
.compose-input:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; }
.compose-input::placeholder { color: var(--color-text-muted); }
.post-type-selector { display: flex; flex-wrap: wrap; gap: var(--space-2); }
.post-type-selector .chip-sm { transition: background-color var(--duration-fast) var(--ease-ui), color var(--duration-fast) var(--ease-ui), border-color var(--duration-fast) var(--ease-ui), transform var(--duration-fast) var(--ease-ui); }
.post-type-selector .chip-sm:active { transform: scale(.97); transition-duration: var(--duration-instant); }
.compose-footer,
.composer-toolbar { display: flex; justify-content: space-between; align-items: center; gap: var(--space-3); padding-top: var(--space-1); }
.composer-toolbar .btn { min-height: 44px; }
.compose-footer-left { display: flex; align-items: center; gap: var(--space-3); }
.compose-attach {
  display: inline-flex; align-items: center; justify-content: center;
  width: 44px; height: 44px; min-width: 44px; min-height: 44px; border-radius: var(--radius-pill);
  cursor: pointer; color: var(--color-text-muted); transition: background-color var(--duration-fast) var(--ease-ui), color var(--duration-fast) var(--ease-ui), transform var(--duration-fast) var(--ease-ui);
}
.compose-attach:hover { background: var(--color-surface-subtle); color: var(--color-text); }
.compose-attach:active { transform: scale(.94); transition-duration: var(--duration-instant); }
.compose-attach:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.char-count { font-size: var(--text-xs); color: var(--color-text-muted); font-variant-numeric: tabular-nums; transition: color var(--duration-fast) var(--ease-ui); }
.char-count.warn { color: var(--color-warning); }
.char-count.full { color: var(--color-error); font-weight: var(--weight-semibold); }
.chip-sm { font-size: var(--text-xs); padding: var(--space-2) var(--space-3); min-height: 44px; display: inline-flex; align-items: center; gap: var(--space-1); }

/* ── Post list transitions & controls ── */
.post-list-container { display: flex; flex-direction: column; margin-top: var(--space-1); }
.post-list-enter-active { transition: opacity var(--duration-fast) var(--ease-ui), transform var(--duration-fast) var(--ease-ui); }
.post-list-leave-active { transition: opacity var(--duration-fast) var(--ease-ui); }
.post-list-enter-from { opacity: 0; transform: translateY(8px); }
.post-list-leave-to { opacity: 0; }
.post-list-move { transition: transform var(--duration-normal) var(--ease-ui); }
.threads-load-more {
  width: 100%; margin-top: var(--space-3); min-height: 44px; font-weight: var(--weight-semibold);
  box-shadow: none;
  transition: background-color var(--duration-fast) var(--ease-ui), transform var(--duration-fast) var(--ease-ui);
}
.threads-load-more:hover { transform: translateY(-1px); box-shadow: none; }
.threads-load-more:active { transform: scale(.98); transition-duration: var(--duration-instant); }
.threads-load-more:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

.img-preview-row { display: flex; gap: var(--space-2); flex-wrap: wrap; }
.img-preview-item { position: relative; width: 120px; margin: 0; display: flex; flex-direction: column; gap: var(--space-1); }
.img-preview-thumb { position: relative; width: 88px; height: 88px; border-radius: var(--radius-control); overflow: hidden; border: 1px solid var(--color-border); }
.img-preview-thumb img { width: 100%; height: 100%; object-fit: cover; }
.img-preview-invalid { min-height: 64px; margin: 0; padding: var(--space-2) var(--space-10) var(--space-2) var(--space-2); border: 1px solid var(--color-border); border-radius: var(--radius-control); color: var(--color-error); font-size: var(--text-xs); line-height: 1.35; background: var(--color-surface-subtle); }
.img-preview-item .remove { position: absolute; top: 4px; right: 4px; width: 44px; height: 44px; min-width: 44px; min-height: 44px; border-radius: var(--radius-pill); background: var(--color-shell-scrim); color: var(--color-on-action); border: 1px solid var(--color-border); cursor: pointer; font-size: var(--text-xs); display: flex; align-items: center; justify-content: center; padding: 0; transition: background-color var(--duration-fast) var(--ease-ui), transform var(--duration-fast) var(--ease-ui); }
.img-preview-item .remove:hover { background: var(--color-error); }
.img-preview-item .remove:focus-visible { outline: 2px solid var(--color-on-action); outline-offset: 1px; }

.threads-page :deep(.btn-primary),
.threads-page :deep(.btn-outline) { background-image: none; box-shadow: none; }
.threads-page :deep(.btn-primary) { background-color: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); }
.threads-page :deep(.btn-primary:hover:not(:disabled)) { background-color: var(--color-action-hover); border-color: var(--color-action-hover); }
.feed-error {
  text-align: center;
  padding: var(--space-5);
  margin-block: var(--space-4);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  color: var(--color-text);
}
.feed-error p { margin: 0 0 var(--space-3); color: var(--color-text-muted); }
.feed-error .btn { min-height: 44px; }
.feed-loading { text-align: center; padding: var(--space-5); }
.feed-loading .spinner { margin: 0 auto; }

/* ── Responsive ── */
@media (max-width: 820px) {
  .threads-layout { grid-template-columns: 1fr; }
  .threads-page { max-width: 100%; }
  .threads-feed { padding-inline: 0; }
  .threads-compose { padding-inline: 0; }
  .compose-input { min-height: 48px; font-size: var(--text-base); }
}
@media (prefers-reduced-motion: reduce) {
  .post-list-enter-active, .post-list-leave-active, .post-list-move { transition: none; }
  .compose-attach:hover, .compose-attach:active,
  .post-type-selector .chip-sm:active,
  .threads-load-more:hover, .threads-load-more:active { transform: none; }
}
</style>
