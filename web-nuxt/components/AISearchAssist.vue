<template>
  <div v-if="searchExpansionEnabled" class="ai-search-assist" :data-color-recipe="colorRecipe || undefined">
    <button type="button" v-if="!aiReply && !loading && !errored" class="ai-toggle-btn ai-toggle-btn-emoji" @click="load"><IconLine name="compass" class="emoji-chip" /> Gợi ý mở rộng cho "{{ query }}"</button>
    <div v-else-if="loading" class="ai-loading ai-loading-padded" role="status" aria-label="Đang tải gợi ý"><div class="spinner spinner-center"></div></div>
    <div v-else-if="errored" class="ai-error" role="status">
      <IconLine name="alert-triangle" class="ai-error-icon" aria-hidden="true" />
      <small>Không thể tải gợi ý lúc này.</small>
      <button type="button" class="ai-retry-btn" @click="retry">
        <IconLine name="repeat" class="retry-icon" aria-hidden="true" />
        <span>Thử lại</span>
      </button>
    </div>
    <template v-else>
      <div class="ai-search-header sediment-head">
        <span class="ai-search-header-text"><span class="ai-search-h3">Gợi ý nhanh</span><span class="ai-label">Sổ tay tìm kiếm</span></span>
        <button type="button" class="ai-toggle-btn" :aria-expanded="expanded" @click="expanded = !expanded">{{ expanded ? 'Thu gọn' : 'Xem thêm' }}</button>
      </div>
      <div v-if="expanded" class="ai-search-body editorial-body" v-html="formatReply(aiReply)"></div>
      <div v-if="suggestions.length && expanded" class="ai-search-suggestions">
        <NuxtLink v-for="s in suggestions" :key="s" :to="`/tim-kiem?q=${encodeURIComponent(s)}`" class="chip">{{ s }}</NuxtLink>
      </div>
      <p v-if="expanded" class="ai-disclaimer">{{ disclaimerText }}</p>
    </template>
  </div>
</template>

<script setup lang="ts">
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'
// GĐ4.3: chỉ gọi LLM khi người dùng bấm "Gợi ý AI" — không auto-fire mỗi lần tìm kiếm.
const props = defineProps<{
  query: string
  colorRecipe?: 'tri-region-v1'
}>()

const { capabilityMode } = useFeature()
const searchExpansionEnabled = computed(() => capabilityMode('searchExpansion') === 'enhanced')

const { get: ss } = useSiteSettings()
const disclaimerText = computed(() => ss('ai.disclaimer_text', 'Kinh nghiệm thực địa mang tính tham khảo.'))

const aiReply = ref('')
const suggestions = ref<string[]>([])
const loading = ref(false)
const errored = ref(false)
const expanded = ref(true)

function sanitize(text: string) {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
}

function formatReply(text: string) {
  const s = sanitize(text)
  return s.replace(/\*\*(.*?)\*\*/g, (_, g) => `<strong>${g}</strong>`).replace(/\n/g, '<br>')
}

function cacheKey(q: string) {
  return `aisearch:${q}`
}

function readCache(q: string): { reply: string; suggestions: string[] } | null {
  if (typeof sessionStorage === 'undefined') return null
  try {
    const raw = sessionStorage.getItem(cacheKey(q))
    if (!raw) return null
    const parsed = JSON.parse(raw)
    return { reply: parsed.reply || '', suggestions: Array.isArray(parsed.suggestions) ? parsed.suggestions : [] }
  } catch { return null }
}

function writeCache(q: string, reply: string, sugg: string[]) {
  if (typeof sessionStorage === 'undefined' || !reply) return
  try { sessionStorage.setItem(cacheKey(q), JSON.stringify({ reply, suggestions: sugg })) } catch { /* quota/disabled — ignore */ }
}

async function load() {
  if (!searchExpansionEnabled.value) return
  if (loading.value) return
  const q = props.query.trim()
  if (q.length < 2) return
  const cached = readCache(q)
  if (cached) {
    aiReply.value = cached.reply
    suggestions.value = cached.suggestions
    return
  }
  loading.value = true
  errored.value = false
  try {
    const { aiChat } = useAI()
    const res = await aiChat(`Người dùng tìm kiếm: "${q}". Trả lời ngắn gọn 2-3 câu về kết quả liên quan đến du lịch/đặc sản ${PROVINCE_CONFIG.identity.provinceName}. Nếu không liên quan, nói "Không tìm thấy kết quả phù hợp".`)
    aiReply.value = res.reply
    suggestions.value = res.suggestions
    writeCache(q, res.reply, res.suggestions)
  } catch {
    aiReply.value = ''
    suggestions.value = []
    errored.value = true
  } finally {
    loading.value = false
  }
}

function retry() {
  errored.value = false
  load()
}

// Đổi truy vấn -> reset (hiện lại nút), KHÔNG tự gọi LLM.
watch(() => props.query, () => {
  aiReply.value = ''
  suggestions.value = []
  errored.value = false
  expanded.value = true
})
</script>

<style scoped>
/* .ai-search-header's shared rule (components.css) styles its direct <span>
   children as a bold label (font-weight:700); the heading text here is
   re-wrapped as .ai-search-h3 (still a <span> — no heading rank existed to
   preserve) so the sediment serif treatment can override that shared rule
   (Vue's scoped attribute selector gives these class rules higher
   specificity than the shared plain-descendant rule — no !important
   needed). .sediment-head's shared tick targets h2 only, so the tick is
   re-declared scoped to .ai-search-h3. */
.ai-search-header-text { display: inline-flex; align-items: center; gap: var(--space-3); }
.ai-search-h3 {
  font-family: var(--font-editorial);
  font-weight: 600;
  font-size: var(--text-base);
  line-height: var(--leading-snug);
  letter-spacing: -.01em;
  text-wrap: balance;
  overflow-wrap: break-word;
  position: relative;
  padding-left: var(--space-4);
  color: var(--ink);
}
.ai-search-h3::before {
  content: "";
  position: absolute; left: 0; top: 50%; transform: translateY(-50%);
  width: 2px; height: 1.05em; border-radius: var(--radius-pill, 999px);
  background: var(--sediment-tick);
}
.ai-search-assist[data-color-recipe='tri-region-v1'] .ai-search-h3 {
  border-left: 2px solid var(--color-material-neutral);
}
.ai-search-assist[data-color-recipe='tri-region-v1'] .ai-search-h3::before { content: none; background-image: none; }
/* Quiet "AI-assisted" label — hairline tag, not a decorative badge; overrides
   the shared bold-span styling since this is a secondary meta label. */
.ai-label {
  font-weight: var(--weight-semibold);
  font-size: var(--text-2xs);
  line-height: var(--leading-snug);
  letter-spacing: var(--tracking-caps);
  text-transform: uppercase;
  color: var(--muted);
  white-space: nowrap;
}
.ai-toggle-btn-emoji { display: inline-flex; align-items: center; gap: var(--space-2); }
.ai-loading-padded { padding: var(--space-4); }
.ai-disclaimer { margin: var(--space-2) 0 0; font-size: var(--text-xs); line-height: var(--leading-normal); color: var(--text-muted); }
.ai-error { display: flex; align-items: center; gap: var(--space-2); padding: var(--space-3); font-size: var(--text-sm); color: var(--muted); }
.ai-error-icon { width: 16px; height: 16px; color: var(--color-material-clay); flex-shrink: 0; }
.ai-retry-btn {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--color-action);
  background: none;
  border: none;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 2px;
  padding: var(--space-1) var(--space-2);
  min-height: 44px;
  border-radius: var(--radius-control);
  transition: opacity .2s var(--ease-out-expo), transform .15s var(--ease-out-expo);
}
.ai-retry-btn:hover { opacity: .85; }
.ai-retry-btn:active { transform: scale(.96); }
.ai-retry-btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.retry-icon { width: 13px; height: 13px; flex-shrink: 0; }
.spinner-center { margin: 0 auto; }
.ai-search-body { animation: aiSlideIn .35s var(--ease-out-expo); }
@keyframes aiSlideIn { from { opacity: 0; transform: translateY(-8px) scale(.99); } to { opacity: 1; transform: translateY(0) scale(1); } }
@media (prefers-reduced-motion: reduce) { .ai-search-body { animation: none; } }
</style>
