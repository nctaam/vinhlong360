<template>
  <section
    class="page thread-detail-page"
    data-color-system="tri-region-v1"
    data-image-surface="post-metadata"
    data-source-class="user-uploaded"
    data-entity-image-policy="no-image-invariant"
  >
    <Breadcrumb :items="breadcrumbItems" :json-ld="true" />
    <h1 class="sr-only">{{ post?.display_name ? `Bài viết của ${post.display_name}` : 'Bài viết' }}</h1>
    <div
      v-if="post"
      class="thread-detail chronicle-post-detail reveal"
      data-image-surface="post-detail-card"
      data-source-class="user-uploaded"
      data-entity-image-policy="no-image-invariant"
    >
      <div v-if="editing" class="post-edit-form">
        <h2 class="pef-title">Sửa bài viết</h2>
        <textarea id="post-edit-content" name="content" v-model="editContent" class="textarea" maxlength="5000" rows="6" aria-label="Nội dung bài viết"></textarea>
        <div class="pef-actions">
          <span class="pef-count">{{ editContent.length }}/5000</span>
          <button type="button" class="btn btn-ghost btn-sm" @click="cancelEdit">Hủy</button>
          <button type="button" class="btn btn-primary btn-sm" :disabled="editSaving || editContent.trim().length < 10" @click="saveEdit">{{ editSaving ? 'Đang lưu…' : 'Lưu' }}</button>
        </div>
      </div>
      <PostCard v-else :post="post" :has-replies="comments.length > 0" @like="toggleLike" @comment="scrollToCompose" @bookmark="toggleBookmark" @report="reportPost" @repost="repost" @quote="quote" @edit="startEdit" @delete="deletePost" />
      <!-- Comment thread -->
      <div class="thread-comments">
        <div class="replies-header">
          <IconLine name="message" class="replies-icon" aria-hidden="true" />
          <span class="replies-label">Trả lời</span>
          <span v-if="comments.length" class="replies-count" :class="{ 'replies-count--active': comments.length > 0 }">{{ comments.length }}</span>
        </div>

        <!-- Comment form (Threads style) -->
        <div v-if="isLoggedIn" ref="composeRef" class="thread-comment-compose" role="form" aria-label="Viết bình luận">
          <div class="compose-left">
            <span class="avatar thread-avatar avatar-sm">{{ userInitial }}</span>
          </div>
          <div class="compose-right">
            <div v-if="replyingTo" class="reply-context">
              <span>Đang trả lời <strong>@{{ replyingTo.author?.display_name || 'Người dùng' }}</strong></span>
              <button type="button" class="reply-context-x" aria-label="Hủy trả lời" @click="cancelReply"><IconLine name="x" /></button>
            </div>
            <div class="comment-mention-wrap">
              <input
                id="comment-compose-input"
                name="comment"
                ref="commentInputEl"
                v-model="commentText"
                class="compose-input-sm"
                maxlength="500"
                :placeholder="replyingTo ? `Trả lời @${replyingTo.author?.display_name || 'Người dùng'}…` : `Trả lời ${post.display_name || 'bài viết'}…`"
                aria-label="Nội dung bình luận (gõ @ để nhắc người dùng hoặc địa điểm)"
                role="combobox"
                aria-autocomplete="list"
                :aria-expanded="mentionOpen && mentionResults.length > 0"
                aria-controls="comment-mention-listbox"
                :aria-activedescendant="mentionOpen && mentionResults[mentionActive] ? `mention-opt-${mentionActive}` : undefined"
                enterkeyhint="send"
                @input="onMentionInput"
                @keydown="onCommentKeydown"
              />
              <ul v-if="mentionOpen && mentionResults.length" id="comment-mention-listbox" class="mention-menu" role="listbox" aria-label="Gợi ý @nhắc">
                <li
                  v-for="(m, mi) in mentionResults"
                  :id="`mention-opt-${mi}`"
                  :key="m.type + m.id"
                  :class="['mention-item', { active: mi === mentionActive }]"
                  role="option"
                  :aria-selected="mi === mentionActive"
                  @mousedown.prevent="pickMention(m)"
                >
                  <span class="mention-ic" aria-hidden="true"><IconLine :name="m.type === 'user' ? 'user' : 'pin'" /></span>
                  <span class="mention-label">{{ m.label }}</span>
                  <span class="mention-sub">{{ m.sub }}</span>
                </li>
              </ul>
            </div>
            <button type="button" class="btn btn-primary btn-sm compose-send" aria-label="Gửi bình luận" :disabled="!commentText.trim() || submitting" @click="submitComment">
              <IconLine v-if="!submitting" name="send" aria-hidden="true" />
              <span v-else class="spinner spinner-sm"></span>
            </button>
          </div>
        </div>
        <div v-else class="thread-comment-guest">
          <button type="button" class="guest-reply-link" @click="openAuth()">Đăng nhập để trả lời</button>
        </div>

        <!-- Comment items as thread replies -->
        <div v-for="(c, idx) in comments" :key="c.id" class="thread-reply">
          <div class="thread-left">
            <NuxtLink v-if="c.author?.id" :to="userPath(c.author?.username || c.author?.id)" class="thread-avatar-link">
              <span class="avatar thread-avatar avatar-sm">{{ (c.author?.display_name || '?').charAt(0).toUpperCase() }}</span>
            </NuxtLink>
            <span v-else class="avatar thread-avatar avatar-sm">{{ (c.author?.display_name || '?').charAt(0).toUpperCase() }}</span>
            <div v-if="idx < comments.length - 1 || (c.replies && c.replies.length)" class="thread-line"></div>
          </div>
          <div class="thread-right">
            <div class="thread-head">
              <NuxtLink v-if="c.author?.id" :to="userPath(c.author?.username || c.author?.id)" class="thread-author">
                {{ c.author?.display_name || 'Người dùng' }}
              </NuxtLink>
              <span v-else class="thread-author">{{ c.author?.display_name || 'Người dùng' }}</span>
              <time class="thread-time" :datetime="c.created_at">{{ timeAgo(c.created_at) }}</time>
            </div>
            <CommentEditable :comment="c" @updated="onCommentUpdated" @deleted="onCommentDeleted">
              <template #actions>
                <button v-if="isLoggedIn" type="button" class="comment-reply-btn" @click="startReply(c)">Trả lời</button>
                <span v-if="isQuestion && c.id === bestAnswerId" class="qa-badge"><IconLine name="check" /> Câu trả lời hay</span>
                <button v-else-if="isQuestion && isQuestionAuthor" type="button" class="qa-pick" @click="setBestAnswer(c.id)">Chọn là câu trả lời hay</button>
              </template>
            </CommentEditable>

            <!-- Replies lồng (threaded, 1 cấp) -->
            <div v-for="r in (c.replies || [])" :key="r.id" class="thread-subreply">
              <NuxtLink v-if="r.author?.id" :to="userPath(r.author?.username || r.author?.id)" class="thread-avatar-link">
                <span class="avatar thread-avatar avatar-xs">{{ (r.author?.display_name || '?').charAt(0).toUpperCase() }}</span>
              </NuxtLink>
              <span v-else class="avatar thread-avatar avatar-xs">{{ (r.author?.display_name || '?').charAt(0).toUpperCase() }}</span>
              <div class="subreply-body">
                <div class="thread-head">
                  <NuxtLink v-if="r.author?.id" :to="userPath(r.author?.username || r.author?.id)" class="thread-author">{{ r.author?.display_name || 'Người dùng' }}</NuxtLink>
                  <span v-else class="thread-author">{{ r.author?.display_name || 'Người dùng' }}</span>
                  <time class="thread-time" :datetime="r.created_at">{{ timeAgo(r.created_at) }}</time>
                </div>
                <CommentEditable :comment="r" @updated="onCommentUpdated" @deleted="onCommentDeleted">
                  <template #actions>
                    <button v-if="isLoggedIn" type="button" class="comment-reply-btn" @click="startReply(r)">Trả lời</button>
                  </template>
                </CommentEditable>
              </div>
            </div>
          </div>
        </div>

        <div v-if="commentError && !loading" class="comment-empty">
          <span class="comment-empty-halo"><span class="comment-empty-icon" aria-hidden="true"><IconLine name="alert-triangle" /></span></span>
          <p>Không thể tải bình luận.</p>
          <button type="button" class="btn btn-outline btn-sm" @click="fetchComments()">Thử lại</button>
        </div>
        <div v-else-if="!comments.length && !loading" class="comment-empty">
          <span class="comment-empty-halo"><span class="comment-empty-icon" aria-hidden="true"><IconLine name="message" /></span></span>
          <p>Chưa có bình luận nào.</p>
          <p class="comment-empty-hint">{{ isLoggedIn ? 'Chưa có phản hồi nào cho bài viết này.' : 'Đăng nhập để bình luận.' }}</p>
        </div>
        <div v-if="loading" class="feed-loading" role="status" aria-label="Đang tải bình luận"><div class="spinner"></div></div>
      </div>


      <!-- Related posts -->
      <ClientOnly>
        <div
          v-if="relatedPosts.length"
          class="related-section"
          data-image-surface="related-post"
          data-source-class="user-uploaded"
          data-entity-image-policy="no-image-invariant"
        >
          <h2 class="related-title">Bài viết liên quan</h2>
          <div class="related-grid">
            <NuxtLink v-for="rp in relatedPosts" :key="rp.id" :to="postPath(rp.id)" class="related-card">
              <div class="related-body">
                <span class="related-author">{{ rp.display_name }}</span>
                <p class="related-text">{{ (rp.content || '').slice(0, 80) }}{{ (rp.content || '').length > 80 ? '…' : '' }}</p>
                <span class="related-meta">{{ rp.like_count || 0 }} thích</span>
              </div>
            </NuxtLink>
          </div>
        </div>
      </ClientOnly>
    </div>

    <div v-else-if="pending" class="thread-detail-skeleton" role="status" aria-label="Đang tải bài viết">
      <SkeletonList :count="1" />
      <div class="thread-detail-skeleton-comments">
        <SkeletonList :count="2" />
      </div>
    </div>

    <div v-else class="empty-state-wrap">
      <EmptyState v-if="postFetchFailed" icon-name="alert-triangle" title="Không thể tải bài viết" :message="postErrorMessage">
        <template #actions>
          <button type="button" class="btn btn-outline btn-sm" @click="refreshPost()">Thử lại</button>
        </template>
      </EmptyState>
      <EmptyState v-else icon-name="search" title="Không tìm thấy bài viết" message="Bài viết có thể đã bị xóa hoặc đường dẫn không đúng.">
        <template #actions>
          <NuxtLink to="/cong-dong" class="btn btn-outline btn-sm">Về Cộng đồng</NuxtLink>
        </template>
      </EmptyState>
    </div>

    <!-- declutter-3 T14 (A3c): ReportModal page-level — reportPost (PostCard @report) mở modal này -->
    <ClientOnly><LazyReportModal /></ClientOnly>
  </section>
</template>

<script setup lang="ts">
import type { Comment, Post, User } from '~/types'
import { isImeComposing } from '~/utils/ime'
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'
useReveal()
const route = useRoute()
const postId = computed(() => normalizeRouteParam(route.params.id))
const encodedPostId = computed(() => encodePathId(postId.value))
const { isLoggedIn, authHeaders, user, authFetch } = useAuth()
const { openAuth } = useAuthModal()

const { repost, quote } = useRepost()

// Nội dung bình luận nay do <CommentEditable> render (nó cũng dựng ô sửa inline).
const { reportPost } = useReport()
const { show: showToast } = useToast()
const { trackEvent } = useUserEvents()

const breadcrumbItems = computed(() => [
  { label: 'Trang chủ', to: '/' },
  { label: 'Cộng đồng', to: '/cong-dong' },
  { label: post.value?.display_name ? `Bài viết của ${post.value.display_name}` : 'Bài viết' },
])

const commentText = ref('')

interface ThreadComment extends Comment {
  author?: User
  mentions?: Array<{ label?: string; id?: string; type?: string }>
  parent_id?: string
  replies?: ThreadComment[]
}

interface PostDetailResponse {
  post?: Post
}

interface CommentsResponse {
  comments?: ThreadComment[]
}

const comments = ref<ThreadComment[]>([])
const submitting = ref(false)
const loading = ref(true)
const commentError = ref(false)
const replyingTo = ref<ThreadComment | null>(null)

// @-mention trong ô bình luận (dùng composable chung)
const commentInputEl = ref<HTMLInputElement | null>(null)
const {
  mentionResults, mentionOpen, mentionActive,
  onInput: onMentionInput, pick: pickMention,
  onKeydown: onMentionKeydown, closeMention: closeMentionComment, reset: resetMention, activeMentions,
} = useMentionAutocomplete(commentText, commentInputEl)

function onCommentKeydown(e: KeyboardEvent) {
  const consumed = onMentionKeydown(e)
  if (consumed) return
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); submitComment(); return }
  if (e.key === 'Enter') {
    e.preventDefault()
    if (isImeComposing(e)) return
    submitComment()
  }
}

// ── Q&A: câu trả lời hay (chủ bài hỏi chọn) ──
const bestAnswerId = ref<string | null>(null)
const isQuestion = computed(() => (post.value as any)?.post_type === 'question')
const isQuestionAuthor = computed(() =>
  isQuestion.value && isLoggedIn.value && String((post.value as any)?.user_id) === String(user.value?.id))
async function setBestAnswer(commentId: string) {
  const prev = bestAnswerId.value
  bestAnswerId.value = commentId
  try {
    await authFetch(`/api/posts/${encodedPostId.value}/best-answer`, { method: 'POST', body: { comment_id: commentId } })
    showToast('Đã chọn câu trả lời hay', 'success')
  } catch (e: unknown) {
    bestAnswerId.value = prev
    if (getStatusCode(e) === 401) { return }
    showToast('Không thể chọn, thử lại', 'error')
  }
}
function deletePost() {
  _delete(postId.value, () => navigateTo('/cong-dong'))
}

const composeRef = ref<HTMLElement>()

function scrollToCompose() {
  composeRef.value?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  nextTick(() => {
    const input = composeRef.value?.querySelector('input')
    input?.focus()
  })
}

// ── Sửa bài viết (chủ bài) ──
const editing = ref(false)
const editContent = ref('')
const editSaving = ref(false)
function startEdit() {
  if (!post.value) return
  editContent.value = post.value.content || ''
  editing.value = true
}
function cancelEdit() { editing.value = false }
async function saveEdit() {
  if (editContent.value.trim().length < 10 || editSaving.value) return
  editSaving.value = true
  try {
    const res = await authFetch<any>(`/api/posts/${encodedPostId.value}`, {
      method: 'PATCH', body: { content: editContent.value.trim() },
    })
    if (post.value && res.post) {
      post.value.content = res.post.content
      post.value.hashtags = res.post.hashtags
      post.value.mentions = res.post.mentions
    }
    editing.value = false
    showToast(res.moderation_status === 'pending' ? 'Đã lưu, đang chờ duyệt lại' : 'Đã cập nhật bài viết', 'success')
  } catch (e: unknown) {
    if (getStatusCode(e) === 401) { return }
    showToast(extractErrorMessage(e, 'Không thể lưu bài viết'), 'error')
  } finally {
    editSaving.value = false
  }
}

// ── Threaded reply ──
function startReply(c: ThreadComment) {
  if (!isLoggedIn.value) { openAuth(() => startReply(c)); return }
  replyingTo.value = c
  scrollToCompose()
}
function cancelReply() { replyingTo.value = null }

const userInitial = computed(() => {
  const name = user.value?.display_name || user.value?.phone || '?'
  return name.charAt(0).toUpperCase()
})

const postFetchFailed = ref(false)
const postFetchStatusCode = ref<number | null>(null)
const postErrorMessage = computed(() => {
  if (postFetchStatusCode.value === 429) return 'Hệ thống đang bận. Vui lòng đợi trong giây lát rồi thử lại.'
  if (postFetchStatusCode.value === 503) return 'Dịch vụ đang tạm thời gián đoạn. Vui lòng thử lại sau.'
  if (postFetchStatusCode.value === 404) return 'Không tìm thấy bài viết này.'
  return 'Lỗi kết nối máy chủ. Vui lòng thử lại.'
})

const relatedPosts = ref<any[]>([])
async function fetchRelated() {
  try {
    // declutter-3 T3: 4→2 — related là engagement-driver nhưng 4 card đè phần bình luận
    const params = new URLSearchParams({ limit: '2' })
    const res = await $fetch<any>(`/api/posts/${encodedPostId.value}/related?${params}`)
    relatedPosts.value = res.posts || []
  } catch { /* non-critical */ }
}

function onClickOutsideMention(e: MouseEvent) {
  if (mentionOpen.value && !(e.target as HTMLElement)?.closest('.comment-mention-wrap')) {
    closeMentionComment()
  }
}

function onBeforeUnload(e: BeforeUnloadEvent) {
  if (editing.value && editContent.value !== (post.value?.content || '')) {
    e.preventDefault()
  }
}

const unsubs: Array<() => void> = []

onMounted(() => {
  if (import.meta.client) {
    document.addEventListener('click', onClickOutsideMention)
    window.addEventListener('beforeunload', onBeforeUnload)
    unsubs.push(() => document.removeEventListener('click', onClickOutsideMention))
    unsubs.push(() => window.removeEventListener('beforeunload', onBeforeUnload))
  }
  fetchComments()
  fetchRelated()
  trackCurrentPost()
  // mở editor khi điều hướng từ trang khác: /bai-viet/{id}?edit=1 (chủ bài)
  if (route.query.edit === '1' && isLoggedIn.value && post.value
      && String((post.value as any).user_id) === String(user.value?.id)) {
    startEdit()
  }
})

onUnmounted(() => {
  for (const unsub of unsubs) unsub()
})

const {
  data: postAsyncPayload,
  error: postAsyncError,
  pending,
  refresh: refreshPost,
} = useAsyncData(`post-detail-${postId.value}`, async () => {
  if (!postId.value) return null
  try {
    const res = await apiFetch<PostDetailResponse | Post>(`/api/posts/${encodedPostId.value}`, { headers: authHeaders() })
    postFetchFailed.value = false
    postFetchStatusCode.value = null
    return (res as PostDetailResponse).post || (res as Post)
  } catch (err: unknown) {
    postFetchFailed.value = true
    postFetchStatusCode.value = getStatusCode(err) || 500
    throw err
  }
})

await postAsyncPayload

const post = computed<Post | null>({
  get: () => (postAsyncPayload.value as Post | null) || null,
  set: (val) => {
    postAsyncPayload.value = val
  },
})

watch(
  postAsyncError,
  (err) => {
    if (err) {
      postFetchFailed.value = true
      postFetchStatusCode.value = getStatusCode(err) || 500
    }
  },
  { immediate: true },
)

// (Xoá watcher trùng lặp — onMounted ở dòng 368-369 đã gọi fetchComments()/fetchRelated() khi mount,
// và watch(postId) ở dòng 566-579 đã xử lý đầy đủ khi chuyển bài viết)

if (import.meta.server && !post.value && !postFetchFailed.value) {
  throw createError({ statusCode: 404, statusMessage: 'Không tìm thấy bài viết' })
}
bestAnswerId.value = (post.value as any)?.best_answer_id ?? null

function trackCurrentPost() {
  if (!post.value) return
  trackEvent('post_view', {
    context: 'community',
    entity_id: post.value.entity_id,
    entity_name: post.value.entity_name,
    metadata: {
      post_id: postId.value,
      post_type: post.value.post_type,
    },
  }, { dedupeMs: 60_000 })
}

async function fetchComments(): Promise<boolean> {
  loading.value = true
  commentError.value = false
  try {
    const res = await $fetch<CommentsResponse | ThreadComment[]>(`/api/posts/${encodedPostId.value}/comments`)
    comments.value = Array.isArray(res) ? res : (res.comments || [])
    return true
  } catch {
    commentError.value = true
    return false
  } finally {
    loading.value = false
  }
}

// ── Sửa / xoá bình luận của chính mình (CommentEditable phát sự kiện lên) ──

function findComment(id: string): ThreadComment | null {
  for (const c of comments.value) {
    if (c.id === id) return c
    for (const r of c.replies || []) {
      if (r.id === id) return r
    }
  }
  return null
}

/**
 * Sau khi sửa, kiểm duyệt có thể hạ bình luận xuống 'pending' — lúc đó nó biến
 * khỏi danh sách (social.py chỉ trả moderation_status='approved'). PUT
 * /api/comments/{id} NAY trả thẳng moderation_status của bình luận vừa sửa (chỉ
 * cho chủ nó), nên trạng thái là thứ đọc được, không phải thứ suy ra.
 *
 * Vẫn giữ nhánh suy-ra CŨ cho trường hợp không có trường đó (backend cũ hơn
 * frontend, hoặc phản hồi thiếu): còn thấy trong danh sách = đã đăng, biến mất =
 * chờ duyệt; danh sách tải lỗi thì KHÔNG đoán bừa.
 */
async function onCommentUpdated(payload: { id: string; content: string; moderation_status?: string }) {
  const target = findComment(payload.id)
  if (target) target.content = payload.content
  const ok = await fetchComments()

  if (payload.moderation_status) {
    const held = payload.moderation_status !== 'approved'
    showToast(held ? 'Đã lưu, bình luận đang chờ duyệt lại' : 'Đã cập nhật bình luận', held ? 'info' : 'success')
    return
  }
  if (ok && !findComment(payload.id)) {
    showToast('Đã lưu, bình luận đang chờ duyệt lại', 'info')
  } else {
    showToast('Đã cập nhật bình luận', 'success')
  }
}

/** Backend soft-delete kéo theo mọi trả lời con (social.py:2534) — trừ đúng số đó. */
async function onCommentDeleted(id: string) {
  const target = findComment(id)
  const removed = 1 + (target?.replies?.length || 0)
  if (post.value) {
    post.value.comments_count = Math.max(0, (post.value.comments_count || 0) - removed)
  }
  if (replyingTo.value && (replyingTo.value.id === id || replyingTo.value.parent_id === id)) {
    cancelReply()
  }
  await fetchComments()
}

async function submitComment() {
  if (!commentText.value.trim() || submitting.value) return
  submitting.value = true
  try {
    const body: Record<string, any> = { content: commentText.value.trim() }
    const t = replyingTo.value
    const mentions: any[] = [...activeMentions()]   // @-mention người dùng tự gõ
    if (t) {
      // Threading 1 cấp: gắn vào bình-luận-gốc (cha của reply, hoặc chính nó nếu là top-level)
      body.parent_id = t.parent_id || t.id
      // Trả lời 1 reply → @mention tác-giả để giữ ngữ cảnh trong nhánh phẳng
      const replyAuthor = t.author
      if (t.parent_id && replyAuthor?.id && replyAuthor.display_name) {
        const label = replyAuthor.display_name
        if (!body.content.includes(`@${label}`)) body.content = `@${label} ${body.content}`
        if (!mentions.some(x => x.type === 'user' && x.id === replyAuthor.id)) {
          mentions.push({ type: 'user', id: replyAuthor.id, label })
        }
      }
    }
    if (mentions.length) body.mentions = mentions
    await authFetch(`/api/posts/${encodedPostId.value}/comments`, {
      method: 'POST',
      body,
    })
    commentText.value = ''
    replyingTo.value = null
    resetMention()
    showToast(t ? 'Đã gửi trả lời' : 'Đã gửi bình luận', 'success')
    if (post.value) post.value.comments_count = (post.value.comments_count || 0) + 1
    await fetchComments()
  } catch (e: unknown) {
    if (getStatusCode(e) === 401) { return }
    showToast(extractErrorMessage(e, 'Gửi bình luận thất bại, vui lòng thử lại'), 'error')
  } finally {
    submitting.value = false
  }
}

const { toggleLike: _like, toggleBookmark: _bookmark, deletePost: _delete } = usePostActions()

function toggleLike(id: string) {
  if (post.value) _like(id, post.value)
}
function toggleBookmark(id: string) {
  if (post.value) _bookmark(id, post.value)
}

const { timeAgo } = useTimeAgo()

watch(postId, async () => {
  comments.value = []
  relatedPosts.value = []
  loading.value = true
  editing.value = false
  replyingTo.value = null
  commentText.value = ''
  bestAnswerId.value = null
  await refreshPost()
  bestAnswerId.value = (post.value as any)?.best_answer_id ?? null
  fetchComments()
  fetchRelated()
  trackCurrentPost()
})

useHead({
  link: computed(() => [{ rel: 'canonical', href: canonicalUrl(postPath(postId.value)) }]),
})

useSeoMeta({
  ogType: 'article',
  title: () => `${post.value?.display_name || 'Bài viết'} | ${PROVINCE_CONFIG.identity.brandName}`,
  description: () => (post.value?.content || '').substring(0, 160),
  ogTitle: () => `${post.value?.display_name || 'Bài viết'} | ${PROVINCE_CONFIG.identity.brandName}`,
  ogDescription: () => (post.value?.content || '').substring(0, 160),
  ogUrl: () => canonicalUrl(postPath(postId.value)),
  twitterCard: 'summary_large_image',
})

useHead({
  script: computed(() => {
    if (!post.value) return []
    const p = post.value
    const bestAnswer = bestAnswerId.value && comments.value.length
      ? comments.value.find(c => c.id === bestAnswerId.value)
      : null

    // Schema.org unified @graph: p.post_type === 'question' ('@type': 'QAPage' / '@type': 'Question'), 'review' ('Review') hoặc 'discussion' ('DiscussionForumPosting')
    const articleLd = omitGraphBreadcrumb(buildPostDetailSchemaGraph({
      post: p,
      bestAnswer,
      commentsCount: p.comments_count ?? comments.value.length ?? 0,
    }))

    const scripts: Array<{ key?: string; type: 'application/ld+json'; innerHTML: string }> = [
      { key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(articleLd) },
    ]

    // Downstream test & consumer compatibility: standalone Review JSON-LD sink
    if (p.post_type === 'review') {
      scripts.push({
        type: 'application/ld+json',
        innerHTML: safeJsonLd({
          '@context': 'https://schema.org',
          '@type': 'Review',
          headline: p.display_name || 'Bài viết',
          description: (p.content || '').substring(0, 160),
          url: canonicalUrl(postPath(postId.value)),
          datePublished: p.created_at,
          dateModified: p.updated_at || p.created_at,
          author: {
            '@type': 'Person',
            name: p.display_name || 'Người dùng',
            ...(p.user_id ? { url: canonicalUrl(userPath(p.user_id)) } : {}),
          },
          publisher: { '@type': 'Organization', name: PROVINCE_CONFIG.identity.brandName, url: SITE_URL },
          ...(p.rating ? { reviewRating: { '@type': 'Rating', ratingValue: p.rating, bestRating: 5 } } : {}),
        }),
      })
    }

    return scripts
  }),
})
</script>

<style scoped>
.post-edit-form { background: transparent; border: 0; border-block: 1px solid var(--line); border-radius: 0; padding: var(--space-4) 0; margin-bottom: var(--space-3); }
.pef-title { font-family: var(--font-editorial); font-size: var(--text-base); line-height: 1.3; margin: 0 0 var(--space-3); text-wrap: balance; overflow-wrap: break-word; }
.post-edit-form .textarea { width: 100%; resize: vertical; }
.pef-actions { display: flex; align-items: center; justify-content: flex-end; gap: var(--space-3); margin-top: var(--space-3); }
.pef-count { margin-right: auto; font-size: var(--text-xs); color: var(--muted); }
.qa-badge { display: inline-flex; align-items: center; gap: .25rem; font-size: var(--text-xs); font-weight: var(--weight-semibold); padding: .2rem .55rem; border-radius: var(--radius-pill, 999px); background: color-mix(in srgb, var(--color-success) 12%, transparent); color: var(--color-success); border: 1px solid color-mix(in srgb, var(--color-success) 24%, transparent); }
.qa-pick { font-size: var(--text-xs); padding: .2rem .55rem; border: 1px solid var(--border); border-radius: var(--radius-pill, 999px); background: var(--bg); color: var(--ink-700); cursor: pointer; min-height: 44px; display: inline-flex; align-items: center; transition: border-color .2s, color .2s, transform .2s var(--ease-out-expo); }
.qa-pick:hover { border-color: var(--color-action); color: var(--color-action); }
.qa-pick:active { transform: scale(.95); transition-duration: .08s; }
.qa-pick:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* ── Comment actions + threaded replies ── */
.comment-reply-btn { font-size: var(--text-xs); font-weight: var(--weight-semibold); padding: .15rem .1rem; border: none; background: none; color: var(--muted); cursor: pointer; min-height: 44px; min-width: 44px; display: inline-flex; align-items: center; justify-content: center; transition: color .2s, transform .2s var(--ease-out-expo); }
.comment-reply-btn:hover { color: var(--color-action); }
.comment-reply-btn:active { transform: scale(.92); transition-duration: .08s; }
.comment-reply-btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }
.thread-subreply { display: flex; gap: var(--space-2); margin-top: var(--space-3); padding-left: var(--space-2); border-left: 1px solid var(--line); }
.subreply-body { flex: 1; min-width: 0; }
.subreply-body .comment-reply-btn { margin-top: .25rem; }
.avatar-xs { width: 26px; height: 26px; font-size: var(--text-2xs); }
.reply-context { display: flex; align-items: center; justify-content: space-between; gap: var(--space-2); font-size: var(--text-xs); color: var(--ink-700); background: var(--bg-alt); border-radius: var(--radius-control); padding: .3rem .6rem; margin-bottom: var(--space-2); }
.reply-context-x { background: none; border: none; color: var(--muted); font-size: 1.1rem; line-height: 1; cursor: pointer; min-width: 44px; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; transition: color .2s, transform .2s var(--ease-out-expo); }
.reply-context-x:hover { color: var(--ink); }
.reply-context-x:active { transform: scale(.88); transition-duration: .08s; }
.reply-context-x:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }
.thread-detail-page { max-width: 680px; margin: 0 auto; }
.thread-detail { display: flex; flex-direction: column; }

/* ── Section rhythm: clear break between post & comments ── */
.thread-comments { display: flex; flex-direction: column; margin-top: var(--space-6); padding-top: var(--space-5); border-top: .5px solid var(--line); }

/* ── Replies header ── */
.replies-header {
  display: flex; align-items: center; gap: var(--space-2);
  padding: 0 0 var(--space-4);
}
.replies-icon { color: var(--color-action); flex-shrink: 0; }
.replies-label { font-size: var(--text-base); font-weight: var(--weight-semibold); color: var(--ink); letter-spacing: .01em; }
.replies-count {
  font-size: var(--text-xs); font-weight: var(--weight-semibold);
  background: var(--bg-alt); color: var(--muted); border-radius: var(--radius-pill, 999px);
  padding: 2px 9px; min-width: 22px; text-align: center; line-height: 1.6;
}
.replies-count--active {
  background: rgba(var(--color-action-rgb), .12); color: var(--color-action);
}

/* ── Comment compose (Threads style) ── */
.thread-comment-compose {
  display: flex; gap: var(--space-3); padding: var(--space-3) 0 var(--space-4);
  border-bottom: .5px solid var(--line);
  transition: border-color .2s;
}
.thread-comment-compose:focus-within { border-bottom-color: var(--ink); }
.thread-comment-compose .compose-left { width: 32px; flex-shrink: 0; display: flex; justify-content: center; }
.thread-comment-compose .compose-right { flex: 1; display: flex; gap: var(--space-2); align-items: center; }
.compose-input-sm {
  flex: 1; border: none; border-bottom: 2px solid transparent; background: transparent; color: var(--ink);
  font-family: var(--font-sans); font-size: var(--text-sm); line-height: var(--leading-relaxed);
  min-height: 44px; padding: 0;
  transition: border-color .2s var(--ease-out);
}
.compose-input-sm::placeholder { color: var(--ink-tertiary, var(--muted)); }
.compose-input-sm:focus { border-bottom-color: var(--color-action); box-shadow: none; }
.compose-input-sm:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }
/* --text-sm clamps to ~14px under ~640px viewport — below the 16px iOS auto-zoom
   threshold. Force 16px on mobile only for this real comment input; desktop keeps
   --text-sm (14px→16px fluid scale) unchanged. */
@media (max-width: 640px) {
  .compose-input-sm { font-size: var(--text-base, 16px); }
}
.compose-send {
  width: 44px; height: 44px; min-height: 44px; padding: 0;
  display: inline-flex; align-items: center; justify-content: center; border-radius: var(--radius-pill, 999px);
  transition: transform .2s var(--ease-out), box-shadow .2s var(--ease-out), background .2s var(--ease-out);
}
.compose-send:hover:not(:disabled) { transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.compose-send:active:not(:disabled) { transform: scale(.95); transition-duration: .08s; }
.compose-send:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.compose-send .spinner-sm { width: 14px; height: 14px; color: var(--color-action); }

.thread-comment-guest { padding: var(--space-3) 0 var(--space-4); border-bottom: .5px solid var(--line); }
.guest-reply-link { display: inline-flex; align-items: center; min-height: 44px; padding: 0 var(--space-1); background: none; border: 0; cursor: pointer; font-size: var(--text-sm); color: var(--color-action); text-decoration: none; font-weight: var(--weight-medium); border-radius: var(--radius-control); }
.guest-reply-link:hover { text-decoration: underline; }
.guest-reply-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* ── Thread replies ── */

.thread-reply {
  display: flex; gap: var(--space-3); padding: var(--space-3) var(--space-2);
  border-bottom: .5px solid var(--line);
  animation: replyIn .3s var(--ease-out) both;
  border-radius: var(--radius-control); margin: 0 calc(var(--space-2) * -1);
  transition: background .3s var(--ease-out);
}
.thread-reply:hover { background: var(--overlay-subtle); }
.thread-reply:last-child { border-bottom: none; }

.thread-reply .thread-left { width: 32px; flex-shrink: 0; display: flex; flex-direction: column; align-items: center; gap: var(--space-2); }
.thread-reply .thread-line { flex: 1; width: 2px; background: var(--line); border-radius: 1px; min-height: 16px; transition: background .3s var(--ease-out); }
.thread-reply:hover .thread-line { background: var(--color-action); }
.thread-reply .thread-right { flex: 1; min-width: 0; }

@keyframes replyIn { from { opacity: 0; transform: translateY(4px); } }

.comment-empty {
  display: flex; flex-direction: column; align-items: center; gap: var(--space-2);
  padding: var(--space-8) var(--space-4); text-align: center;
  background: transparent; border: 0; border-block-end: 1px solid var(--line); border-radius: 0;
}
.comment-empty-halo {
  display: inline-flex; align-items: center; justify-content: center;
  width: 64px; height: 64px; border-radius: var(--radius-pill, 999px);
  background: var(--color-action-surface); margin-bottom: var(--space-1);
}
.comment-empty-icon { font-size: var(--text-2xl); opacity: .8; }
.comment-empty p { margin: 0; color: var(--ink); font-size: var(--text-sm); font-weight: var(--weight-medium); }
.comment-empty-hint { color: var(--muted); font-size: var(--text-xs); font-weight: var(--weight-normal); }
.empty-state-wrap { padding: var(--space-8) 0; text-align: center; }

.feed-loading { text-align: center; padding: var(--space-5); }
.feed-loading .spinner { margin: 0 auto; }

/* ── Post-detail loading skeleton (reduces CLS vs blank) ── */
.thread-detail-skeleton-comments { margin-top: var(--space-6); padding-top: var(--space-5); border-top: .5px solid var(--line); }

.avatar-sm { width: 32px; height: 32px; font-size: var(--text-xs); }

/* ── Reading experience: full content on detail page (no line-clamp) ── */
.thread-detail-page :deep(.thread-content) {
  -webkit-line-clamp: unset; line-clamp: unset; display: block;
  font-size: var(--text-base); line-height: var(--leading-relaxed);
  max-width: 65ch; overflow: visible;
}
.thread-detail-page :deep(.thread-body) { cursor: default; }

/* ── Focus-visible & keyboard nav in replies ── */
.thread-reply .thread-author:focus-visible,
.thread-reply .thread-avatar-link:focus-visible {
  outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control);
}

/* ── Related posts — open editorial dispatch pair ── */
.related-section { margin-top: var(--space-6); padding-top: var(--space-5); border-top: .5px solid var(--line); }
.related-title { font-family: var(--font-editorial); font-size: var(--text-lg); font-weight: 600; line-height: 1.3; margin: 0 0 var(--space-3); text-wrap: balance; overflow-wrap: break-word; }
.related-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 0; border-block: 1px solid var(--line); }
.related-card {
  display: flex; flex-direction: column; background: transparent; border: 0;
  border-inline-start: 1px solid var(--line);
  border-radius: 0; overflow: hidden; text-decoration: none; color: var(--ink);
  transition: background-color .2s var(--ease-out);
}
.related-card:first-child { border-inline-start: 0; }
.related-card:hover { background: color-mix(in srgb, var(--bg-warm) 55%, transparent); }
.related-card:active { transform: scale(.99); }
.related-card:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }
.related-body { padding: var(--space-3) var(--space-4); display: flex; flex-direction: column; gap: .2rem; }
.related-card:first-child .related-body { padding-inline-start: 0; }
.related-author { font-size: var(--text-xs); font-weight: var(--weight-semibold); }
.related-text { margin: 0; font-size: var(--text-xs); color: var(--ink-secondary, var(--ink)); line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; overflow-wrap: break-word; }
.related-meta { font-size: var(--text-xs); color: var(--muted); }
@media (max-width: 480px) { .related-grid { grid-template-columns: 1fr; } }

@media (prefers-reduced-motion: reduce) {
  .thread-reply { animation: none; }
  .compose-input-sm, .compose-send { transition: none; }
  .compose-send:hover:not(:disabled), .compose-send:active:not(:disabled) { transform: none; }
  .qa-pick:active, .comment-reply-btn:active, .reply-context-x:active, .related-card:active { transform: none; }
}
</style>
