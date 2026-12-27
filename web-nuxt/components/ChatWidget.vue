<template>
  <ClientOnly>
    <div v-if="ff('chat_widget') && !isEntityDetail" class="chat-widget">
      <button type="button" class="chat-fab" data-color-role="action" :class="{ open }" @click="open = !open" :aria-expanded="open" aria-controls="chat-panel" aria-label="Hỏi đáp về Vĩnh Long">
        <IconLine :name="open ? 'x' : 'message'" />
      </button>

      <Teleport to="body" :disabled="!isMobileSheet">
        <div
          id="chat-panel"
          ref="panelEl"
          class="chat-panel"
          :class="{ show: open }"
          role="dialog"
          aria-label="Chat hỏi đáp"
          :aria-modal="isMobileSheet ? 'true' : undefined"
        >
          <div class="chat-panel-head">
            <h2>{{ chatTitle }}</h2>
            <button type="button" class="cp-close" aria-label="Đóng khung hỏi đáp" @click="open = false"><IconLine name="x" /></button>
          </div>

        <div ref="messagesEl" class="chat-panel-msgs" aria-live="polite">
          <div v-for="msg in renderedMessages" :key="msg._key" :class="['cmsg', msg.role, { 'cmsg-failed': msg.failed }]">
            <span v-if="msg.role === 'assistant'" class="cmsg-body" v-html="formatMd(msg.content)"></span>
            <span v-else class="cmsg-body">{{ msg.content }}</span>
            <span v-if="msg.retryOf" class="cmsg-retry-state">Đang gửi lại</span>
            <time class="cmsg-time" :datetime="msg.createdAt">{{ formatMessageTime(msg.createdAt) }}</time>
            <button
              v-if="msg.role === 'assistant' && !msg.failed"
              type="button"
              class="cmsg-copy"
              :aria-label="copiedMessageId === msg.id ? 'Đã sao chép câu trả lời' : 'Sao chép câu trả lời'"
              @click="copyAssistantMessage(msg)"
            >
              <IconLine :name="copiedMessageId === msg.id ? 'check' : 'copy'" aria-hidden="true" />
              <span>{{ copiedMessageId === msg.id ? 'Đã sao chép' : 'Sao chép' }}</span>
            </button>
            <button v-if="msg.failed && (msg.role === 'user' || msg.role === 'error')" type="button" class="cmsg-retry" aria-label="Gửi lại" @click="resend(msg)">
              <IconLine name="repeat" class="retry-icon" aria-hidden="true" />
              <span>Thử lại</span>
            </button>
          </div>
          <div v-if="streaming && streamText" class="cmsg assistant">
            <span class="cmsg-body" v-html="formatMd(streamText)"></span>
          </div>
          <div v-else-if="streaming" class="c-typing" role="status" aria-label="Đang trả lời…">
            <span aria-hidden="true"></span><span aria-hidden="true"></span><span aria-hidden="true"></span>
          </div>
          <div v-if="activeSuggestions.length" class="csuggestions">
            <button type="button" v-for="s in activeSuggestions" :key="s" :aria-label="'Gợi ý hỏi: ' + s" @click="sendMessage(s)">{{ s }}</button>
          </div>
        </div>

        <div class="chat-panel-input">
          <input id="chat-widget-input" name="chat_message" autocomplete="off" v-model="inputText" :placeholder="chatPlaceholder" aria-label="Nhập câu hỏi" enterkeyhint="send" :disabled="streaming" maxlength="500" @keyup.enter="sendMessage(inputText)" />
          <button v-if="streaming" type="button" class="cp-btn-stop" aria-label="Dừng trả lời" @click="stopStream">
            <IconLine name="square" aria-hidden="true" />
            <span>Dừng</span>
          </button>
          <button v-else type="button" class="cp-btn-send" aria-label="Gửi tin nhắn" :disabled="!inputText.trim()" @click="sendMessage(inputText)">
            <IconLine name="arrow-up" aria-hidden="true" />
            <span>Gửi</span>
          </button>
        </div>

          <p v-if="chatDisclaimer" class="chat-disclaimer">{{ chatDisclaimer }}</p>
          <span class="chat-live-status" role="status" aria-live="polite">{{ copyAnnouncement }}</span>
        </div>
      </Teleport>
    </div>
  </ClientOnly>
</template>

<script setup lang="ts">
import { consumeJsonSseStream } from '~/utils/sse'
import { consumeLifecycleClearInstruction } from '~/composables/useLifecycleClear'
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'

const CHAT_STORAGE_KEY = 'chat_sid'

const route = useRoute()
// declutter-2 A4: ẩn FAB trên trang chi tiết entity — nơi đã có AITravelTips +
// SmartRecommendations inline (2 khối AI đủ); route-name (không regex path — id có %2F).
const isEntityDetail = computed(() => route.name === 'dia-diem-id' || route.meta?.chatFab === 'hidden')
const { get: ss } = useSiteSettings()
const { enabled: ff } = useFeature()
const { authHeaders } = useAuth()
const chatTitle = computed(() => ss('chat.title', PROVINCE_CONFIG.identity.chatTitle))
const chatPlaceholder = computed(() => ss('chat.placeholder', PROVINCE_CONFIG.identity.chatPlaceholder))
const chatDisclaimer = computed(() => ss('chat.disclaimer', 'Thông tin mang tính tham khảo, vui lòng kiểm tra lại trước khi đi.'))
const open = useState<boolean>('vl360-chat-open', () => false)
const inputText = ref('')
interface ChatMessage {
  id: string
  role: 'user' | 'assistant' | 'error'
  content: string
  createdAt: string
  displayTimezone: 'Asia/Ho_Chi_Minh'
  generation: number
  failed: boolean
  retryOf?: string
}

const messages = ref<ChatMessage[]>([])
const seenMessageIds = new Set<string>()
let localMessageCounter = 0
const panelEl = ref<HTMLElement | null>(null)

// Panel này CHỈ là modal thật ở màn hình hẹp. Ở `@media (max-width: 480px)`
// (base.css:956) nó phủ kín viewport — đục, cao 100dvh — nên khoá cuộn, bẫy Tab
// và aria-modal đều ĐÚNG ở đó. Trên ngưỡng đó nó là hộp 400×520 ở góc phải-dưới,
// KHÔNG backdrop, KHÔNG chặn chuột: giữ nguyên bộ hành vi modal tạo ra ba trạng
// thái mâu thuẫn trên cùng một màn hình — chuột bấm được trang phía sau nhưng
// không cuộn được, bàn phím bị nhốt trong panel, còn trình đọc màn hình bị
// aria-modal ẩn mất toàn bộ trang vẫn đang hiển thị.
const MOBILE_SHEET_QUERY = '(max-width: 480px)'
const isMobileSheet = ref(false)
let sheetQuery: MediaQueryList | null = null
function syncSheetMode(event: MediaQueryList | MediaQueryListEvent) {
  isMobileSheet.value = event.matches
}
onMounted(() => {
  consumeLifecycleClearInstruction()
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return
  sheetQuery = window.matchMedia(MOBILE_SHEET_QUERY)
  syncSheetMode(sheetQuery)
  sheetQuery.addEventListener('change', syncSheetMode)
})
onUnmounted(() => sheetQuery?.removeEventListener('change', syncSheetMode))

// Escape-to-close và trả tiêu điểm về nút mở luôn giữ ở CẢ hai chế độ; chỉ bẫy
// Tab và khoá cuộn mới theo viewport.
useModalA11y(open, panelEl, {
  onClose: () => { open.value = false },
  trapFocus: () => isMobileSheet.value,
  lockScroll: () => isMobileSheet.value,
})

// Prefer focusing the text input (not the close button) when the panel opens.
watch(open, (isOpen) => {
  if (isOpen && typeof document !== 'undefined') {
    nextTick(() => panelEl.value?.querySelector<HTMLElement>('input')?.focus())
  }
})

// Default per-route suggestion lists (inline fallback — keeps behavior identical
// when no DB seed exists). Keys are route prefixes; 'default' is the catch-all.
const provinceLabel = PROVINCE_CONFIG.identity.provinceName
const secondaryAreaLabel = PROVINCE_CONFIG.areas.items[1]?.name || PROVINCE_CONFIG.identity.provinceName
const defaultSuggestionsByRoute: Record<string, string[]> = {
  '/dia-diem/': ['Nên đi vào mùa nào?', 'Gần đây có gì ăn?', 'Đi cùng gia đình được không?'],
  '/du-lich': ['Nên đi đâu cuối tuần?', 'Trải nghiệm miệt vườn?', 'Lịch trình 1 ngày không cần đặt trước'],
  '/luu-tru': ['Homestay yên tĩnh ở đâu?', 'Chỗ ở gần cù lao?', 'Chỗ nào phù hợp gia đình?'],
  '/lich-trinh': ['Gợi ý lịch trình cuối tuần 2N1Đ', `Đi ${secondaryAreaLabel} 1 ngày nên ghé đâu?`, 'Lịch trình có trẻ em?'],
  '/tao-lich-trinh': ['Gợi ý lịch trình cuối tuần 2N1Đ', `Đi ${secondaryAreaLabel} 1 ngày nên ghé đâu?`, 'Lịch trình có trẻ em?'],
  '/ocop': ['Quà OCOP dưới 200k?', `Mua quà gì ở ${provinceLabel}?`, 'OCOP 5 sao có gì?'],
  '/san-pham': ['Quà OCOP dưới 200k?', `Mua quà gì ở ${provinceLabel}?`, 'OCOP 5 sao có gì?'],
  '/ban-do': ['Quán ăn ngon gần đây?', 'Đi thuyền ở đâu?', `Điểm nổi bật tại ${provinceLabel}`],
  '/khu-vuc/': ['Nên ở đâu ở vùng này?', 'Đặc sản vùng này?', 'Lịch trình 1 ngày ở đây'],
  default: ['Lịch trình 1 ngày không cần đặt trước', `Đặc sản nổi tiếng ở ${provinceLabel}?`, 'Đi đâu cuối tuần này?'],
}

const contextSuggestions = computed<string[]>(() => {
  const p = route.path
  // Empty/unset setting → use the inline default map (so seeding {} is safe).
  const cfg = ss('chat.suggestions_by_route', {}) as Record<string, string[]>
  const map = (cfg && Object.keys(cfg).length) ? cfg : defaultSuggestionsByRoute
  // Match the current path against route-prefix keys, preferring the longest match.
  let best: string[] | null = null
  let bestLen = -1
  for (const key in map) {
    if (key === 'default') continue
    const matches = key.endsWith('/') ? p.startsWith(key) : (p === key || p.startsWith(key + '/'))
    if (matches && key.length > bestLen) {
      best = map[key] ?? null
      bestLen = key.length
    }
  }
  return best ?? map.default ?? defaultSuggestionsByRoute.default ?? []
})

const suggestions = ref<string[]>([])
const streaming = ref(false)
const activeSuggestions = computed<string[]>(() => (
  streaming.value
    ? []
    : (suggestions.value.length ? suggestions.value : (messages.value.length === 0 ? contextSuggestions.value : []))
))
const streamText = ref('')
const abortCtrl = ref<AbortController | null>(null)  // P1-1: cho phép dừng/timeout SSE
function stopStream() { abortCtrl.value?.abort() }
const sessionId = ref('')
if (import.meta.client) {
  try { sessionId.value = sessionStorage.getItem(CHAT_STORAGE_KEY) || '' } catch { /* private/disabled */ }
}

function clearSessionId() {
  sessionId.value = ''
  try { sessionStorage.removeItem(CHAT_STORAGE_KEY) } catch { /* private/disabled */ }
}

async function openChatStream(
  userMsg: string,
  history: { role: string; content: string }[],
  signal: AbortSignal,
  canRetry = true,
) {
  const hadSelector = Boolean(sessionId.value)
  const body = sessionId.value
    ? { message: userMsg, history, session_id: sessionId.value }
    : { message: userMsg, history }
  const res = await fetch('/chat/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    credentials: 'same-origin',
    body: JSON.stringify(body),
    signal,
  })
  if (res.status === 404 && hadSelector && canRetry) {
    clearSessionId()
    return openChatStream(userMsg, history, signal, false)
  }
  return res
}
const messagesEl = ref<HTMLElement | null>(null)
const renderedMessages = computed(() => {
  // key theo index TUYỆT ĐỐI (start+i) — slice(-50) trượt cửa sổ nên index cục bộ đổi
  // nghĩa giữa các message → :key phải ổn định để tránh Vue tái dùng DOM sai (v-html lẫn).
  const start = Math.max(0, messages.value.length - 50)
  return messages.value.slice(start).map((m, i) => ({ ...m, _key: start + i }))
})

function nextLocalMessageId() {
  localMessageCounter += 1
  return `local-${Date.now()}-${localMessageCounter}`
}

function messageMetadata(data: Record<string, unknown> = {}) {
  const displayTimezone = data.display_timezone === 'Asia/Ho_Chi_Minh'
    ? 'Asia/Ho_Chi_Minh' as const
    : 'Asia/Ho_Chi_Minh' as const
  return {
    id: String(data.message_id ?? nextLocalMessageId()),
    createdAt: String(data.created_at ?? new Date().toISOString()),
    displayTimezone,
    generation: Number.isSafeInteger(data.generation) ? Number(data.generation) : 0,
  }
}

function formatMessageTime(value: string) {
  const timestamp = Date.parse(value)
  if (!Number.isFinite(timestamp)) return 'Thời gian không xác định'
  return new Intl.DateTimeFormat('vi-VN', {
    dateStyle: 'short', timeStyle: 'short', timeZone: 'Asia/Ho_Chi_Minh',
  }).format(timestamp)
}

function appendMessage(message: ChatMessage) {
  if (seenMessageIds.has(message.id)) return false
  seenMessageIds.add(message.id)
  messages.value.push(message)
  return true
}

function sanitize(t: string) {
  return t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
}

function formatMd(text: string) {
  const s = sanitize(text)
  return s.replace(/\*\*(.*?)\*\*/g, (_, g) => `<strong>${g}</strong>`).replace(/\n/g, '<br>')
}

async function resend(msg: ChatMessage) {
  if (streaming.value) return
  const original = msg.role === 'user'
    ? msg
    : messages.value.find(candidate => candidate.id === msg.retryOf && candidate.role === 'user')
  if (!original) return
  original.failed = false
  delete original.retryOf
  // Remove every stale failure bubble linked to this turn before retrying.
  for (const candidate of [...messages.value]) {
    if (candidate.role === 'error' && candidate.retryOf === original.id) {
      const idx = messages.value.indexOf(candidate)
      if (idx !== -1) {
        messages.value.splice(idx, 1)
        seenMessageIds.delete(candidate.id)
      }
    }
  }
  // The original user bubble remains in the chronology; keep its identity
  // registered while allowing removed failure IDs to be reused by the server.
  seenMessageIds.add(original.id)
  await sendMessage(original.content, original.id)
}

let scrollRaf: number | null = null
function scrollBottom() {
  if (scrollRaf) return
  scrollRaf = requestAnimationFrame(() => {
    scrollRaf = null
    if (messagesEl.value) messagesEl.value.scrollTop = messagesEl.value.scrollHeight
  })
}

async function sendMessage(text: string, retryOf?: string) {
  if (!text.trim() || streaming.value) return
  const userMsg = text.trim()
  inputText.value = ''
  suggestions.value = []
  const history = messages.value.slice(-10)
    .filter(m => m.id !== retryOf)
    .filter((m): m is ChatMessage & { role: 'user' | 'assistant' } => m.role === 'user' || m.role === 'assistant')
    .map(m => ({ role: m.role, content: m.content }))
  const localUser = messageMetadata({ message_id: nextLocalMessageId() })
  if (!retryOf) {
    appendMessage({
      ...localUser,
      role: 'user',
      content: userMsg,
      failed: false,
    })
  }
  scrollBottom()

  streaming.value = true
  streamText.value = ''

  abortCtrl.value?.abort()
  const controller = new AbortController()
  abortCtrl.value = controller
  const timeoutId = setTimeout(() => controller.abort(), 45000)
  let reader: ReadableStreamDefaultReader<Uint8Array> | null = null
  let readerCompleted = false
  let terminalEvent: Record<string, unknown> | null = null
  let streamError: Record<string, unknown> | null = null
  try {
    const res = await openChatStream(userMsg, history, controller.signal)
    if (!res.ok || !res.body) {
      const userMsg2 = messages.value.findLast(m => m.role === 'user')
      if (userMsg2) userMsg2.failed = true
      appendMessage({
        ...messageMetadata(), role: 'error',
        content: 'Xin lỗi, không thể kết nối. Vui lòng thử lại.', failed: true,
        ...(userMsg2 ? { retryOf: userMsg2.id } : {}),
      })
      streaming.value = false
      streamText.value = ''
      scrollBottom()
      return
    }
    reader = res.body.getReader()
    let fullText = ''

    await consumeJsonSseStream(reader, (data) => {
      if (data.type === 'text' && typeof data.content === 'string') {
        fullText += data.content
        streamText.value = fullText
        scrollBottom()
      } else if (data.type === 'done') {
        terminalEvent = data
        // A terminal frame can carry the failure itself. Record it before
        // the post-stream fallback branch so failed completions never become
        // a fabricated assistant reply.
        if (data.failed === true && !streamError) streamError = data
        if (typeof data.session_id === 'string' && data.session_id) {
          sessionId.value = data.session_id
          try { sessionStorage.setItem(CHAT_STORAGE_KEY, data.session_id) } catch { /* */ }
        }
        if (Array.isArray(data.suggestions) && data.suggestions.length) {
          suggestions.value = data.suggestions.filter((value): value is string => typeof value === 'string')
        }
      } else if (!streamError && (data.type === 'error' || data.failed === true)) {
        streamError = data
      }
    })
    readerCompleted = true

    const errorEvent = streamError as Record<string, unknown> | null
    const metadata = messageMetadata(errorEvent ?? terminalEvent ?? {})
    if (errorEvent) {
      const userMsg2 = messages.value.findLast(m => m.role === 'user')
      if (userMsg2) userMsg2.failed = true
      appendMessage({
        ...metadata, role: 'error', retryOf: userMsg2?.id,
        content: String(errorEvent.content ?? 'Xin lỗi, có lỗi xảy ra.'), failed: true,
      })
    } else {
      appendMessage({
        ...metadata, role: 'assistant',
        content: fullText || 'Không có phản hồi.', failed: false,
      })
    }
  } catch {
    const aborted = controller.signal.aborted
    const userMsg2 = messages.value.findLast(m => m.role === 'user')
    if (userMsg2 && !aborted) userMsg2.failed = true
    appendMessage({
      ...messageMetadata(),
      role: 'error',
      content: aborted ? 'Đã dừng hoặc quá thời gian chờ.' : 'Xin lỗi, có lỗi xảy ra.',
      failed: true,
      ...(userMsg2 ? { retryOf: userMsg2.id } : {}),
    })
  } finally {
    clearTimeout(timeoutId)
    if (reader) {
      if (!readerCompleted) {
        try { await reader.cancel() } catch { /* preserve the original stream failure */ }
      }
      try { reader.releaseLock() } catch { /* reader may already be detached */ }
    }
    abortCtrl.value = null
    streaming.value = false
    streamText.value = ''
    if (messages.value.length > 200) messages.value = messages.value.slice(-100)
    scrollBottom()
  }
}

const copiedMessageId = ref('')
const copyAnnouncement = ref('')
let copyFeedbackTimer: ReturnType<typeof setTimeout> | null = null

function markMessageCopied(id: string) {
  copiedMessageId.value = id
  copyAnnouncement.value = 'Đã sao chép câu trả lời vào bộ nhớ tạm'
  if (copyFeedbackTimer) clearTimeout(copyFeedbackTimer)
  copyFeedbackTimer = setTimeout(() => {
    copiedMessageId.value = ''
    copyAnnouncement.value = ''
  }, 2500)
}

async function copyAssistantMessage(msg: ChatMessage) {
  const text = msg.content.trim()
  if (!text) return
  try {
    if (typeof navigator !== 'undefined' && navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text)
      markMessageCopied(msg.id)
      return
    }
  } catch {
    // Fall through to execCommand fallback below.
  }
  if (typeof document === 'undefined') return
  const ta = document.createElement('textarea')
  ta.value = text
  ta.setAttribute('readonly', '')
  ta.style.position = 'fixed'
  ta.style.opacity = '0'
  document.body.appendChild(ta)
  ta.select()
  try {
    if (document.execCommand('copy')) markMessageCopied(msg.id)
  } catch {
    // Clipboard unavailable in restricted browser context.
  } finally {
    document.body.removeChild(ta)
  }
}

onBeforeUnmount(() => {
  abortCtrl.value?.abort()
  if (scrollRaf) cancelAnimationFrame(scrollRaf)
  if (copyFeedbackTimer) clearTimeout(copyFeedbackTimer)
})
</script>

<style scoped>
.chat-disclaimer {
  margin: 0;
  padding: 6px var(--space-3) 10px;
  font-size: var(--text-2xs);
  line-height: 1.4;
  color: var(--text-muted, var(--muted));
  text-align: center;
}
.cmsg-body { overflow-wrap: break-word; }
.cmsg-failed { opacity: .85; border: 1px solid var(--error-border, color-mix(in srgb, var(--error) 40%, transparent)); background: color-mix(in srgb, var(--error) 6%, transparent); border-radius: var(--radius-control); padding: var(--space-2); }
.cmsg-retry {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  margin-top: var(--space-1);
  font-size: var(--text-2xs);
  line-height: var(--leading-snug);
  color: var(--color-action);
  background: none;
  border: none;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 2px;
  padding: 2px 4px;
  min-height: 44px;
  border-radius: var(--radius-control);
  transition: opacity .2s, color .2s;
}
.cmsg-retry .retry-icon {
  font-size: 1.1em;
  transition: transform .4s var(--ease-out-expo);
}
.cmsg-retry:hover .retry-icon {
  transform: rotate(180deg);
}
.cmsg-retry:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.cmsg-copy {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  margin-top: var(--space-1);
  padding: 2px var(--space-2);
  min-height: 44px;
  font-size: var(--text-2xs);
  line-height: var(--leading-snug);
  color: var(--text-muted, var(--muted));
  background: transparent;
  border: 1px solid var(--color-border, var(--line));
  border-radius: var(--radius-control);
  cursor: pointer;
  transition: color .2s, border-color .2s;
}
.cmsg-copy:hover {
  color: var(--color-action);
  border-color: var(--color-action);
}
.cmsg-copy:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.chat-live-status {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
.cp-close {
  width: 44px;
  height: 44px;
  min-width: 44px;
  min-height: 44px;
  flex-shrink: 0;
}
.csuggestions button { min-width: 44px; min-height: 44px; padding: var(--space-2) var(--space-3); line-height: var(--leading-snug); overflow-wrap: break-word; }
.chat-panel-input button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-1);
  min-width: 44px;
  min-height: 44px;
  height: 44px;
  flex-shrink: 0;
}
.chat-panel-input button .line-icon {
  font-size: 1.05em;
  transition: transform .25s var(--ease-out-expo);
}
.cp-btn-send:not(:disabled):hover .line-icon {
  transform: translateY(-1.5px);
}
.cp-btn-stop:hover .line-icon {
  transform: scale(1.12);
}
</style>
