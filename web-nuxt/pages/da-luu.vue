<template>
  <section class="page saved-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Đã lưu' }]" :json-ld="true" />

    <header class="saved-header">
      <div>
        <h1 class="saved-title">Đã lưu</h1>
        <p class="saved-subtitle">Địa điểm, bài viết và lịch trình bạn đã lưu lại để xem nhanh.</p>
      </div>
      <button v-if="isLoggedIn" type="button" class="btn btn-ghost btn-sm" :disabled="activeLoading" @click="refreshCurrentTab">
        {{ activeLoading ? 'Đang đồng bộ…' : 'Đồng bộ' }}
      </button>
      <button v-else type="button" class="btn btn-secondary btn-sm" @click="openAuth()">
        Đăng nhập để đồng bộ
      </button>
    </header>

    <div v-if="!isLoggedIn" class="saved-guest-banner" role="status">
      <div class="saved-guest-banner-text">
        <IconLine name="info" class="saved-guest-banner-icon" />
        <span>Danh sách đang lưu trên trình duyệt này. Đăng nhập để đồng bộ và mở khóa lưu bài viết, lịch trình.</span>
      </div>
      <button type="button" class="btn btn-primary btn-sm" @click="openAuth()">Đăng nhập</button>
    </div>

      <section class="saved-overview" aria-label="Tổng quan đã lưu">
        <div class="saved-overview-item">
          <span>Tổng mục</span>
          <strong>{{ totalSaved }}</strong>
        </div>
        <div class="saved-overview-item">
          <span>Đang xem</span>
          <strong>{{ activeTabMeta.label }}</strong>
        </div>
        <div class="saved-overview-item">
          <span>Kết quả</span>
          <strong>{{ visibleCount }}</strong>
        </div>
      </section>

      <!-- declutter-2 A7: rail chỉ hiện ở EMPTY-state (builder khi trống trả
           "Tìm điểm để lưu"/"Mở bộ lập lịch trình" — đúng vai onboarding); khi đã có
           mục lưu, danh sách chính là nội dung, rail always-on là nhiễu. -->
      <JourneyActionRail
        v-if="totalSaved === 0 && savedJourneyActions.length"
        :actions="savedJourneyActions"
        title="Việc nên làm tiếp"
        compact
        aria-label="Gợi ý hành động cho mục đã lưu"
      />

      <div class="saved-tools">
        <label class="saved-search">
          <span class="sr-only">Tìm trong mục đã lưu</span>
          <input v-model.trim="savedQuery" type="search" placeholder="Tìm trong mục đã lưu" aria-label="Tìm trong mục đã lưu" autocomplete="off" />
        </label>
        <NuxtLink :to="savedMapLink" class="btn btn-secondary btn-sm">Mở bản đồ</NuxtLink>
        <p class="sr-only" role="status" aria-live="polite">
          Hiển thị {{ visibleCount }} mục {{ activeTabMeta.label.toLowerCase() }}
        </p>
      </div>

      <!-- Tabs -->
      <div class="saved-tabs" role="tablist" aria-label="Mục đã lưu" aria-orientation="horizontal" @keydown="onSavedTabKeydown">
        <button v-for="t in tabs" :key="t.key" type="button" role="tab"
                :id="`saved-tab-${t.key}`"
                :class="['saved-tab', { active: tab === t.key }]"
                :aria-selected="tab === t.key"
                :aria-controls="`saved-panel-${t.key}`"
                :tabindex="tab === t.key ? 0 : -1"
                @click="setSavedTab(t.key)">
          {{ t.label }}
          <span v-if="t.count != null" class="saved-tab-count">{{ t.count }}</span>
        </button>
      </div>

      <!-- Saved entities -->
      <div v-if="tab === 'entities'" id="saved-panel-entities" class="saved-panel" role="tabpanel" aria-labelledby="saved-tab-entities">
        <div v-if="entitiesError && !entitiesLoading" class="saved-inline-warning" role="status">
          Không thể đồng bộ từ hệ thống, đang hiển thị dữ liệu khả dụng trên thiết bị này.
        </div>
        <div v-if="entitiesLoading" class="saved-quiet-loading" role="status" aria-live="polite">
          <span class="spinner spinner-sm" aria-hidden="true"></span>
          <span>Đang đồng bộ địa điểm đã lưu…</span>
        </div>
        <div v-else-if="filteredEntities.length" class="saved-grid">
          <SavedEntityCard v-for="item in filteredEntities" :key="item.id" :item="item">
            <template #action>
              <button
                type="button"
                class="saved-remove"
                :aria-label="`Bỏ lưu địa điểm ${item.name || ''}`"
                @click="removeEntity(item.id)"
              >
                <IconLine name="x" />
              </button>
            </template>
          </SavedEntityCard>
        </div>
        <div v-else :class="['saved-empty', { 'saved-empty-catalyst': !savedQuery }]">
          <div v-if="!savedQuery" class="saved-catalyst-box">
            <span class="saved-catalyst-icon" aria-hidden="true"><IconLine name="bookmark" /></span>
            <h3 class="saved-catalyst-title">Bạn chưa lưu địa điểm nào</h3>
            <p class="saved-catalyst-desc">Bấm biểu tượng lưu trên mỗi điểm đến, làng nghề hoặc quán ăn để xem lại nhanh khi cần.</p>
            
            <div class="saved-suggestions-block">
              <span class="saved-suggestions-title">Gợi ý điểm đến nổi bật tại Vĩnh Long:</span>
              <div class="saved-suggestions-grid">
                <NuxtLink to="/dia-diem?q=Mang+Thít" class="saved-sugg-card saved-sugg-lead">
                  <div class="sugg-top">
                    <span class="sugg-badge sugg-clay">Mang Thít</span>
                    <span class="sugg-terroir">Làng nghề gốm đỏ</span>
                  </div>
                  <strong class="sugg-lead-title">Lò gạch gốm đỏ ven kênh Thầy Cai</strong>
                  <p class="sugg-lead-desc">Quần thể di sản lò gạch thủ công nung đỏ truyền thống trải dài bên dòng sông Cổ Chiên và kênh Thầy Cai.</p>
                  <span class="sugg-sub">Di sản làng nghề · ~14km</span>
                </NuxtLink>
                <div class="saved-sugg-secondary">
                  <NuxtLink to="/dia-diem?q=An+Bình" class="saved-sugg-card">
                    <span class="sugg-badge sugg-leaf">Cù lao An Bình</span>
                    <strong>Cù lao An Bình miệt vườn sinh thái</strong>
                    <span class="sugg-sub">Vườn trái cây bốn mùa · 5–10 phút phà An Bình</span>
                  </NuxtLink>
                  <NuxtLink to="/dia-diem?q=Trà+Ôn" class="saved-sugg-card">
                    <span class="sugg-badge sugg-river">Trà Ôn</span>
                    <strong>Chợ nổi ngã ba sông Hậu</strong>
                    <span class="sugg-sub">Văn hóa sông nước Cửu Long · ~38km</span>
                  </NuxtLink>
                </div>
              </div>
            </div>
          </div>
          <p v-else>{{ 'Không tìm thấy địa điểm phù hợp trong mục đã lưu.' }}</p>
          <div class="saved-empty-actions">
            <button v-if="savedQuery" type="button" class="btn btn-ghost btn-sm" @click="savedQuery = ''">
              <IconLine name="repeat" /> Xóa bộ lọc
            </button>
            <NuxtLink :to="savedQuery ? searchLink : '/dia-diem'" class="btn btn-primary btn-sm">
              <IconLine name="compass" /> {{ savedQuery ? 'Tìm trên hệ thống' : 'Xem tất cả địa điểm' }}
            </NuxtLink>
            <NuxtLink v-if="!savedQuery" to="/du-lich" class="btn btn-ghost btn-sm">
              <IconLine name="calendar" /> Cẩm nang theo mùa
            </NuxtLink>
          </div>
        </div>
      </div>

      <!-- Bookmarked posts -->
      <div v-if="tab === 'posts'" id="saved-panel-posts" class="saved-panel" role="tabpanel" aria-labelledby="saved-tab-posts">
        <EmptyState
          v-if="!isLoggedIn"
          icon-name="bookmark"
          title="Đăng nhập để xem bài viết đã lưu"
          message="Các bài viết cộng đồng bạn lưu giữ sẽ hiển thị ở đây sau khi đăng nhập."
          color-recipe="tri-region-v1"
        >
          <template #actions>
            <button type="button" class="btn btn-primary btn-sm" @click="openAuth()">Đăng nhập</button>
          </template>
        </EmptyState>
        <template v-else>
          <div v-if="postsError && !postsLoading" class="saved-inline-warning" role="status">
            Chưa thể tải bài viết đã lưu. Bạn có thể thử đồng bộ lại.
          </div>
          <div v-if="postsLoading" class="saved-quiet-loading" role="status" aria-live="polite">
            <span class="spinner spinner-sm" aria-hidden="true"></span>
            <span>Đang đồng bộ bài viết đã lưu…</span>
          </div>
          <div v-else-if="filteredPosts.length" class="saved-posts-list">
            <div v-for="post in filteredPosts" :key="post.id" class="saved-post card">
              <NuxtLink :to="postPath(post.id)" class="saved-post-link">
                <span class="saved-post-title">{{ post.content?.slice(0, 100) || 'Bài viết' }}{{ post.content?.length > 100 ? '…' : '' }}</span>
                <span class="saved-post-meta">
                  {{ post.author_name || 'Người dùng' }} · {{ timeAgo(post.bookmarked_at || post.created_at) }}
                </span>
              </NuxtLink>
              <button
                type="button"
                class="saved-remove"
                :aria-label="`Bỏ lưu bài viết của ${post.author_name || 'tác giả'}`"
                @click="removeBookmark(post.id)"
              >
                <IconLine name="x" />
              </button>
            </div>
          </div>
          <div v-else class="saved-empty">
            <p>{{ savedQuery ? 'Không tìm thấy bài viết đã lưu phù hợp.' : 'Chưa lưu bài viết nào.' }}</p>
            <div v-if="savedQuery" class="saved-empty-actions">
              <button type="button" class="btn btn-ghost btn-sm" @click="savedQuery = ''">
                <IconLine name="repeat" /> Xóa bộ lọc
              </button>
            </div>
            <NuxtLink v-else to="/cong-dong" class="btn btn-ghost btn-sm">Xem bài viết cộng đồng</NuxtLink>
          </div>
          <button v-if="!savedQuery && postsHasMore && bookmarkedPosts.length" type="button" class="btn btn-secondary saved-load-more" @click="loadMorePosts">
            Xem thêm
          </button>
        </template>
      </div>

      <!-- Itineraries -->
      <div v-if="tab === 'itineraries'" id="saved-panel-itineraries" class="saved-panel" role="tabpanel" aria-labelledby="saved-tab-itineraries">
        <EmptyState
          v-if="!isLoggedIn"
          icon-name="compass"
          title="Đăng nhập để xem lịch trình đã lưu"
          message="Các lịch trình cá nhân hoá được đồng bộ và lưu trữ trong tài khoản của bạn."
          color-recipe="tri-region-v1"
        >
          <template #actions>
            <button type="button" class="btn btn-primary btn-sm" @click="openAuth()">Đăng nhập</button>
          </template>
        </EmptyState>
        <template v-else>
          <div v-if="itinerariesError && !itinerariesLoading" class="saved-inline-warning" role="status">
            Chưa thể tải lịch trình. Bạn có thể thử đồng bộ lại.
          </div>
          <div v-if="itinerariesLoading" class="saved-quiet-loading" role="status" aria-live="polite">
            <span class="spinner spinner-sm" aria-hidden="true"></span>
            <span>Đang đồng bộ lịch trình đã lưu…</span>
          </div>
          <div v-else-if="filteredItineraries.length" class="saved-posts-list">
            <div v-for="plan in filteredItineraries" :key="plan.id" class="saved-post card">
              <NuxtLink :to="itineraryPath(plan.id)" class="saved-post-link">
                <span class="saved-post-title">{{ plan.title || `Lịch trình ${plan.days || ''}` }}</span>
                <span class="saved-post-meta">{{ timeAgo(plan.savedAt || plan.created_at) }}</span>
              </NuxtLink>
              <button
                type="button"
                class="saved-remove"
                :aria-label="`Xóa lịch trình ${plan.title || ''}`"
                @click="removeItinerary(plan.id)"
              >
                <IconLine name="x" />
              </button>
            </div>
          </div>
          <div v-else class="saved-empty">
            <p>{{ savedQuery ? 'Không tìm thấy lịch trình phù hợp.' : 'Chưa có lịch trình nào.' }}</p>
            <div v-if="savedQuery" class="saved-empty-actions">
              <button type="button" class="btn btn-ghost btn-sm" @click="savedQuery = ''">
                <IconLine name="repeat" /> Xóa bộ lọc
              </button>
            </div>
            <NuxtLink v-else to="/lich-trinh" class="btn btn-ghost btn-sm">Tạo lịch trình mới</NuxtLink>
          </div>
        </template>
      </div>
      <NuxtErrorBoundary>
        <ClientOnly>
          <LazySmartRecommendations context="saved" title="Gợi ý thêm cho chuyến đi" :limit="6" />
        </ClientOnly>
      </NuxtErrorBoundary>
    </section>
  </template>

<script setup lang="ts">
import { useJourneyActions } from '~/composables/useJourneyActions'

const { isLoggedIn, authFetch, handleSessionExpired } = useAuth()
const { openAuth } = useAuthModal()
const { timeAgo } = useTimeAgo()
const { favorites, remove: removeFavoriteLocal } = useFavorites()
const { show: showToast } = useToast()
const { trackSave } = useUserEvents()
const { savedWorkspaceActions } = useJourneyActions()
const route = useRoute()
const router = useRouter()

type SavedTab = 'entities' | 'posts' | 'itineraries'

function firstQueryValue(value: unknown) {
  return Array.isArray(value) ? String(value[0] || '') : String(value || '')
}

function normalizeSavedTab(value: unknown): SavedTab {
  const text = firstQueryValue(value)
  return text === 'posts' || text === 'itineraries' ? text : 'entities'
}

const tab = ref<SavedTab>(normalizeSavedTab(route.query.tab))
const savedQuery = ref(firstQueryValue(route.query.q))
const entitiesLoading = ref(true)
const entitiesError = ref(false)
const savedEntities = ref<any[]>([])
const postsLoading = ref(false)
const postsError = ref(false)
const postsLoaded = ref(false)
const bookmarkedPosts = ref<any[]>([])
const postsPage = ref(1)
const postsHasMore = ref(false)
const itinerariesLoading = ref(false)
const itinerariesError = ref(false)
const itinerariesLoaded = ref(false)
const itineraries = ref<any[]>([])

const tabs = computed(() => [
  { key: 'entities' as const, label: 'Địa điểm', count: savedEntities.value.length || favorites.value.length || null },
  { key: 'posts' as const, label: 'Bài viết', count: isLoggedIn.value ? (bookmarkedPosts.value.length || null) : null },
  { key: 'itineraries' as const, label: 'Lịch trình', count: isLoggedIn.value ? (itineraries.value.length || null) : null },
])
const activeTabMeta = computed(() => tabs.value.find(t => t.key === tab.value) || { key: 'entities' as const, label: 'Địa điểm', count: null })
const totalSaved = computed(() => {
  const entityCount = savedEntities.value.length || favorites.value.length
  if (!isLoggedIn.value) return entityCount
  return entityCount + bookmarkedPosts.value.length + itineraries.value.length
})
const activeLoading = computed(() => {
  if (tab.value === 'entities') return entitiesLoading.value
  if (tab.value === 'posts') return postsLoading.value
  return itinerariesLoading.value
})
const normalizedQuery = computed(() => savedQuery.value.trim().toLocaleLowerCase('vi-VN'))
const searchLink = computed(() => `/tim-kiem?q=${encodeURIComponent(savedQuery.value.trim())}`)
const savedMapLink = computed(() => {
  const q = savedQuery.value.trim()
  return q ? `/ban-do?source=saved&q=${encodeURIComponent(q)}` : '/ban-do?source=saved'
})

function setSavedTab(next: SavedTab) {
  tab.value = next
}

function syncSavedRoute() {
  if (!import.meta.client) return
  const nextQuery = { ...route.query }
  if (tab.value === 'entities') delete nextQuery.tab
  else nextQuery.tab = tab.value
  const q = savedQuery.value.trim()
  if (q) nextQuery.q = q
  else delete nextQuery.q
  const sameTab = firstQueryValue(route.query.tab) === firstQueryValue(nextQuery.tab)
  const sameQ = firstQueryValue(route.query.q) === firstQueryValue(nextQuery.q)
  if (sameTab && sameQ) return
  router.replace({ query: nextQuery }).catch(() => {})
}

watch(() => [route.query.tab, route.query.q], ([tabQuery, qQuery]) => {
  const nextTab = normalizeSavedTab(tabQuery)
  const nextQ = firstQueryValue(qQuery)
  if (nextTab !== tab.value) tab.value = nextTab
  if (nextQ !== savedQuery.value) savedQuery.value = nextQ
})

watch([tab, savedQuery], syncSavedRoute)

function resetSavedRemoteData() {
  savedEntities.value = []
  bookmarkedPosts.value = []
  itineraries.value = []
  postsLoaded.value = false
  itinerariesLoaded.value = false
  postsHasMore.value = false
  postsPage.value = 1
  entitiesLoading.value = false
  postsLoading.value = false
  itinerariesLoading.value = false
  entitiesError.value = false
  postsError.value = false
  itinerariesError.value = false
}

function matchesSavedQuery(parts: Array<unknown>) {
  const q = normalizedQuery.value
  if (!q) return true
  return parts.some(part => String(part || '').toLocaleLowerCase('vi-VN').includes(q))
}

const filteredEntities = computed(() => savedEntities.value.filter(item => matchesSavedQuery([
  item.name, item.type, item.place_name, item.place_area, item.summary,
])))
const filteredPosts = computed(() => bookmarkedPosts.value.filter(post => matchesSavedQuery([
  post.content, post.author_name, post.display_name,
])))
const filteredItineraries = computed(() => itineraries.value.filter(plan => matchesSavedQuery([
  plan.title, plan.days, plan.summary,
])))
const visibleCount = computed(() => {
  if (tab.value === 'entities') return filteredEntities.value.length
  if (tab.value === 'posts') return filteredPosts.value.length
  return filteredItineraries.value.length
})
const savedJourneyActions = computed(() => savedWorkspaceActions({
  entityCount: savedEntities.value.length || favorites.value.length,
  itineraryCount: itineraries.value.length,
  query: savedQuery.value,
  activeTab: tab.value,
}))

onMounted(async () => {
  await loadEntities()
})

watch(isLoggedIn, async (loggedIn) => {
  if (!loggedIn) {
    resetSavedRemoteData()
    savedEntities.value = [...favorites.value]
    return
  }
  await loadEntities()
})

watch(favorites, (favs) => {
  if (!isLoggedIn.value) {
    savedEntities.value = [...favs]
  }
}, { deep: true })

watch(tab, (t) => {
  if (!isLoggedIn.value) return
  if (t === 'posts' && !postsLoaded.value && !postsLoading.value) loadPosts()
  if (t === 'itineraries' && !itinerariesLoaded.value && !itinerariesLoading.value) loadItineraries()
})

function onSavedTabKeydown(e: KeyboardEvent) {
  const keys = ['ArrowRight', 'ArrowLeft', 'Home', 'End']
  if (!keys.includes(e.key)) return
  e.preventDefault()
  const current = tabs.value.findIndex(t => t.key === tab.value)
  const nextIndex = e.key === 'Home'
    ? 0
    : e.key === 'End'
      ? tabs.value.length - 1
      : e.key === 'ArrowRight'
        ? (current + 1) % tabs.value.length
        : (current - 1 + tabs.value.length) % tabs.value.length
  const nextKey = tabs.value[nextIndex]!.key
  tab.value = nextKey
  nextTick(() => document.getElementById(`saved-tab-${nextKey}`)?.focus())
}

async function refreshCurrentTab() {
  if (!isLoggedIn.value) {
    savedEntities.value = [...favorites.value]
    return
  }
  if (tab.value === 'entities') await loadEntities()
  else if (tab.value === 'posts') await loadPosts()
  else await loadItineraries()
}

async function loadEntities() {
  entitiesLoading.value = true
  entitiesError.value = false
  if (!isLoggedIn.value) {
    savedEntities.value = [...favorites.value]
    entitiesLoading.value = false
    return
  }
  try {
    const res = await authFetch<{ items: any[] }>('/api/saved')
    savedEntities.value = res.items || []
  } catch (e: unknown) {
    if (getStatusCode(e) === 401) { handleSessionExpired(); return }
    entitiesError.value = true
  } finally {
    if (!savedEntities.value.length && favorites.value.length) {
      savedEntities.value = favorites.value
    }
    entitiesLoading.value = false
  }
}

async function loadPosts() {
  postsLoading.value = true
  postsError.value = false
  try {
    const params = new URLSearchParams({ page: '1', limit: '20' })
    const res = await authFetch<{ items: any[]; total: number }>(`/api/me/bookmarks?${params}`)
    bookmarkedPosts.value = res.items || []
    postsHasMore.value = (res.total || 0) > bookmarkedPosts.value.length
    postsPage.value = 1
  } catch (e: unknown) {
    if (getStatusCode(e) === 401) { handleSessionExpired(); return }
    postsError.value = true
  } finally {
    postsLoaded.value = true
    postsLoading.value = false
  }
}

async function loadMorePosts() {
  postsPage.value++
  postsLoading.value = true
  try {
    const params = new URLSearchParams({ page: String(postsPage.value), limit: '20' })
    const res = await authFetch<{ items: any[]; total: number }>(`/api/me/bookmarks?${params}`)
    const existing = new Set(bookmarkedPosts.value.map(post => String(post.id || '')))
    bookmarkedPosts.value.push(...(res.items || []).filter(post => !existing.has(String(post.id || ''))))
    postsHasMore.value = (res.total || 0) > bookmarkedPosts.value.length
  } catch (e: unknown) {
    postsPage.value--
    if (getStatusCode(e) === 401) { handleSessionExpired(); return }
    postsError.value = true
  } finally {
    postsLoading.value = false
  }
}

async function loadItineraries() {
  itinerariesLoading.value = true
  itinerariesError.value = false
  try {
    const res = await authFetch<{ plans: any[] }>('/api/my-plans')
    itineraries.value = res.plans || []
  } catch (e: unknown) {
    if (getStatusCode(e) === 401) { handleSessionExpired(); return }
    itinerariesError.value = true
  } finally {
    itinerariesLoaded.value = true
    itinerariesLoading.value = false
  }
}

function removeEntity(id: string) {
  const removed = savedEntities.value.find(e => e.id === id)
  savedEntities.value = savedEntities.value.filter(e => e.id !== id)
  removeFavoriteLocal(id)
  if (removed) trackSave(removed, false, 'saved')
  showToast('Đã bỏ lưu địa điểm', 'success')
}

async function removeBookmark(postId: string) {
  const prev = [...bookmarkedPosts.value]
  bookmarkedPosts.value = bookmarkedPosts.value.filter(p => p.id !== postId)
  try {
    await authFetch(`/api/posts/${encodePathId(postId)}/bookmark`, { method: 'DELETE' })
    showToast('Đã bỏ lưu bài viết', 'success')
  } catch (e: unknown) {
    bookmarkedPosts.value = prev
    if (getStatusCode(e) === 401) { handleSessionExpired(); return }
    showToast('Không thể bỏ lưu bài viết', 'error')
  }
}

async function removeItinerary(planId: string) {
  const prev = [...itineraries.value]
  itineraries.value = itineraries.value.filter(p => p.id !== planId)
  try {
    await authFetch(`/api/my-plans/${encodePathId(planId)}`, { method: 'DELETE' })
    showToast('Đã xóa lịch trình', 'success')
  } catch (e: unknown) {
    itineraries.value = prev
    if (getStatusCode(e) === 401) { handleSessionExpired(); return }
    showToast('Không thể xóa lịch trình', 'error')
  }
}

useSeoMeta({
  title: 'Mục đã lưu - Kho cá nhân - vinhlong360',
  description: 'Kho nội dung cá nhân: địa điểm, bài viết và lịch trình đã lưu trên vinhlong360.',
  ogTitle: 'Mục đã lưu - vinhlong360',
  ogDescription: 'Kho nội dung cá nhân trên vinhlong360.',
  ogUrl: () => canonicalUrl('/da-luu'),
  twitterCard: 'summary_large_image',
  robots: 'noindex, nofollow',
})

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/da-luu') }],
}))
</script>

<style scoped>
.saved-page { max-width: var(--maxw); margin: 0 auto; }
.saved-guest-banner {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  background: var(--color-action-surface);
  border: 1px solid var(--color-action-border);
  border-radius: var(--radius-surface);
  margin-bottom: var(--space-4);
}
.saved-guest-banner-text {
  display: flex; align-items: center; gap: var(--space-2);
  font-size: var(--text-sm); color: var(--color-text);
}
.saved-guest-banner-icon {
  flex-shrink: 0; color: var(--color-action); width: 18px; height: 18px;
}
.saved-header .btn,
.saved-guest-banner .btn,
.saved-tools .btn,
.saved-empty .btn,
.saved-empty-actions .btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  background-image: none;
  box-shadow: none;
}
.saved-page .btn-primary,
.saved-page :deep(.btn-primary) {
  background-color: var(--color-action);
  color: var(--color-on-action);
  border-color: var(--color-action);
}
.saved-page .btn-primary:hover:not(:disabled),
.saved-page :deep(.btn-primary:hover:not(:disabled)) {
  background-color: var(--color-action-hover);
  border-color: var(--color-action-hover);
}
.saved-page :deep(.save-btn-sm) {
  box-shadow: none;
  min-width: 44px;
  min-height: 44px;
}
@media (max-width: 640px) {
  .saved-guest-banner { flex-direction: column; align-items: stretch; gap: var(--space-2); }
}
.saved-header {
  display: flex; justify-content: space-between; align-items: flex-start; gap: var(--space-4);
  padding-block: var(--space-4) var(--space-3);
  border-bottom: 1px solid var(--color-border);
  margin-bottom: var(--space-4);
}
.saved-title {
  margin: 0 0 var(--space-1);
  font-family: var(--font-sans);
  font-size: clamp(1.5rem, 2.8vw, 2.15rem);
  font-weight: var(--weight-bold);
  line-height: var(--leading-heading);
  letter-spacing: var(--tracking-tight);
  color: var(--color-text);
  text-wrap: balance;
  overflow-wrap: break-word;
}
.saved-subtitle {
  margin: 0;
  color: var(--color-text-muted);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  max-width: var(--measure-read);
}
.saved-overview {
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0; margin-bottom: var(--space-5);
  border-block: 1px solid var(--color-border);
}
.saved-overview-item {
  padding: var(--space-3) var(--space-4);
  border-inline-start: 1px solid var(--color-border);
  background: transparent;
  display: flex; flex-direction: column; gap: var(--space-1);
}
.saved-overview-item:first-child { border-inline-start: 0; padding-inline-start: 0; }
.saved-overview-item span { color: var(--color-text-muted); font-size: var(--text-xs); font-weight: var(--weight-semibold); }
.saved-overview-item strong { font-family: var(--font-sans); font-style: normal; font-variant-numeric: tabular-nums; font-size: var(--text-xl); font-weight: var(--weight-bold); line-height: 1.24; color: var(--color-text); text-wrap: balance; overflow-wrap: break-word; }
.saved-tools { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: var(--space-3); align-items: center; margin-bottom: var(--space-4); }
.saved-search input {
  width: 100%; min-height: 44px; padding: var(--space-2) var(--space-3); border: 1px solid var(--border-input);
  border-radius: var(--radius-control); background: var(--color-surface); color: var(--color-text); font: inherit;
}
.saved-search input:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 1px; }

/* Tabs */
.saved-tabs {
  display: flex; gap: var(--space-1); margin-bottom: var(--space-5);
  border-bottom: 1px solid var(--color-border); padding-bottom: 0;
  overflow-x: auto; -webkit-overflow-scrolling: touch;
}
.saved-tab {
  min-height: 44px; display: inline-flex; align-items: center;
  padding: var(--space-2) var(--space-4); background: none; border: none; cursor: pointer;
  font-weight: var(--weight-medium); font-size: var(--text-sm); color: var(--color-text-muted);
  border-bottom: 2px solid transparent; margin-bottom: -1px;
  white-space: nowrap;
  transition: color var(--duration-fast) var(--ease-ui),
              border-color var(--duration-fast) var(--ease-ui),
              transform var(--duration-fast) var(--ease-ui);
}
.saved-tab:hover { color: var(--color-text); }
.saved-tab:active { transform: scale(.98); }
.saved-tab:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; border-radius: var(--radius-control); }
.saved-tab.active { color: var(--color-action); border-bottom-color: var(--color-action); font-weight: var(--weight-semibold); }
.saved-tab-count {
  display: inline-block; margin-left: var(--space-2);
  background: var(--color-surface-subtle); padding: 0 6px; border-radius: var(--radius-pill);
  font-size: var(--text-xs); font-weight: var(--weight-semibold); color: var(--color-text-muted);
  white-space: nowrap;
}
.saved-tab.active .saved-tab-count { background: var(--color-action-surface); color: var(--color-action); }

/* Entity grid */
.saved-grid { display: flex; flex-direction: column; gap: var(--space-2); }
.saved-remove {
  flex-shrink: 0; width: 44px; height: 44px; min-width: 44px; min-height: 44px;
  display: inline-flex; align-items: center; justify-content: center;
  border: 1px solid transparent; background: transparent;
  color: var(--color-text-muted); cursor: pointer; font-size: var(--text-sm);
  border-radius: var(--radius-pill);
  transition: background-color var(--duration-fast) var(--ease-ui),
              color var(--duration-fast) var(--ease-ui),
              transform var(--duration-fast) var(--ease-ui);
}
.saved-remove:hover { background: var(--color-surface-subtle); color: var(--color-error); }
.saved-remove:active { transform: scale(.92); }
.saved-remove:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* Posts list — open numbered personal dossier ledger */
.saved-posts-list { display: flex; flex-direction: column; gap: 0; counter-reset: saved-ledger; border-block-start: 1px solid var(--color-border); }
.saved-post {
  counter-increment: saved-ledger;
  padding: var(--space-3) 0; display: flex; align-items: center; gap: var(--space-3);
  background: transparent; border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0; box-shadow: none;
  transition: background-color var(--duration-fast) var(--ease-ui);
}
.saved-post::before {
  content: counter(saved-ledger, decimal-leading-zero);
  font-family: var(--font-sans); font-style: normal; font-weight: var(--weight-semibold); font-variant-numeric: tabular-nums;
  font-size: var(--text-base); color: var(--color-brand); min-width: 1.8rem;
}
.saved-post:hover {
  background: var(--color-surface-subtle);
}
.saved-post-link {
  text-decoration: none; color: var(--color-text); display: flex; flex-direction: column; justify-content: center;
  flex: 1; min-width: 0; min-height: 44px;
  border-radius: var(--radius-control);
  transition: opacity var(--duration-fast) var(--ease-ui);
}
.saved-post-link:hover { opacity: .85; }
.saved-post-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 3px; }
.saved-post-title { display: block; font-weight: var(--weight-medium); font-size: var(--text-sm); line-height: 1.4; }
.saved-post-meta { display: block; font-size: var(--text-xs); color: var(--color-text-muted); margin-top: 2px; }
.saved-load-more { margin-top: var(--space-3); width: 100%; min-height: 44px; }
.saved-inline-warning {
  margin-bottom: var(--space-3); padding: var(--space-3); border-radius: var(--radius-control);
  background: var(--color-action-surface);
  color: var(--color-text-muted); border: 1px solid var(--color-border); font-size: var(--text-sm); line-height: 1.4;
}

/* Quiet loading & empty */
.saved-quiet-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-6) var(--space-4);
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}
.saved-empty { color: var(--color-text-muted); font-size: var(--text-sm); text-align: center; padding: var(--space-6) var(--space-4); display: flex; flex-direction: column; align-items: center; gap: var(--space-3); }
.saved-empty p { margin: 0; }

.saved-empty-catalyst {
  padding: var(--space-6) var(--space-5);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sheet);
  box-shadow: none;
  width: 100%;
  margin: 0 auto;
}
.saved-catalyst-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-3);
  text-align: center;
}
.saved-catalyst-icon {
  font-size: 1.5rem;
  color: var(--color-brand);
  background: var(--color-brand-surface);
  width: 48px;
  height: 48px;
  border-radius: var(--radius-pill);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.saved-catalyst-title {
  font-family: var(--font-sans);
  font-size: var(--text-lg);
  font-weight: var(--weight-semibold);
  line-height: 1.24;
  color: var(--color-text);
  margin: 0;
  text-wrap: balance;
  overflow-wrap: break-word;
}
.saved-catalyst-desc {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  max-width: var(--measure-read);
  line-height: var(--leading-body);
}
.saved-suggestions-block {
  width: 100%;
  margin-top: var(--space-4);
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}
.saved-suggestions-title {
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--color-text-muted);
  text-align: left;
}
.saved-suggestions-grid {
  display: grid;
  grid-template-columns: 1.35fr 1fr;
  gap: var(--space-3);
  width: 100%;
  align-items: stretch;
}
.saved-sugg-secondary {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}
.saved-sugg-lead {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  border-left: 3px solid var(--color-brand);
}
.sugg-top {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}
.sugg-terroir {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  font-weight: var(--weight-medium);
}
.sugg-lead-title {
  font-family: var(--font-sans);
  font-size: var(--text-base);
  font-weight: var(--weight-semibold);
  color: var(--color-text);
  line-height: 1.35;
  margin-top: var(--space-1);
}
.sugg-lead-desc {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  line-height: 1.5;
  margin: var(--space-1) 0;
}
.saved-sugg-card {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-height: 44px;
  padding: var(--space-4);
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  text-decoration: none;
  text-align: left;
  box-shadow: none;
  transition: transform var(--duration-fast) var(--ease-ui),
              border-color var(--duration-fast) var(--ease-ui),
              background-color var(--duration-fast) var(--ease-ui);
}
.saved-sugg-card:hover {
  transform: translateY(-2px);
  border-color: var(--color-action);
  background: var(--color-surface);
  box-shadow: none;
}
.saved-sugg-card:active {
  transform: scale(.98);
}
.saved-sugg-card:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.saved-sugg-card strong {
  font-size: var(--text-sm);
  color: var(--color-text);
  line-height: 1.35;
}
.sugg-sub {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}
.sugg-badge {
  align-self: flex-start;
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  padding: 2px var(--space-2);
  border-radius: var(--radius-pill);
}
.sugg-clay { background: transparent; border: 1px solid var(--color-action-border); color: var(--color-brand); }
.sugg-leaf { background: transparent; border: 1px solid var(--color-success); color: var(--color-success); }
.sugg-river { background: transparent; border: 1px solid var(--color-action-border); color: var(--color-action); }
.saved-empty-actions {
  display: flex;
  gap: var(--space-3);
  margin-top: var(--space-3);
  flex-wrap: wrap;
  justify-content: center;
}

/* Dark */
.dark .saved-search input { background: var(--color-surface-raised); border-color: var(--color-border); color: var(--color-text); }

/* Mobile */
@media (max-width: 600px) {
  .saved-page { padding: var(--space-4) var(--space-3); }
  .saved-header { flex-direction: column; }
  .saved-header .btn { width: 100%; justify-content: center; }
  .saved-overview { grid-template-columns: 1fr; }
  .saved-overview-item { border-inline-start: 0; border-block-start: 1px solid var(--color-border); padding-inline: 0; }
  .saved-overview-item:first-child { border-block-start: 0; }
  .saved-tools { grid-template-columns: 1fr; }
  .saved-tools .btn { width: 100%; justify-content: center; }
  .saved-tab { padding: var(--space-2) var(--space-3); font-size: var(--text-xs); }
  .saved-suggestions-grid { grid-template-columns: 1fr; }
}
@media (prefers-reduced-motion: reduce) {
  .saved-tab,
  .saved-remove,
  .saved-post,
  .saved-post-link,
  .saved-sugg-card {
    transition: none !important;
    transform: none !important;
  }
}
</style>
