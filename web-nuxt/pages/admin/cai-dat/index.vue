<template>
  <div class="admin-settings-shell">
    <div class="admin-head-row">
      <div>
        <h1>Cài đặt trang</h1>
        <p class="cs-subtitle">Quản lý nội dung và hiển thị của website trực tiếp trên giao diện</p>
      </div>
    </div>

    <!-- Quick links: tác vụ hay dùng -->
    <nav class="cs-quick-links settings-nav-rail" aria-label="Lối tắt tác vụ thường dùng">
      <NuxtLink v-for="q in quickLinks" :key="q.slug" :to="`/admin/cai-dat/${q.slug}`" class="cs-chip">
        <span aria-hidden="true"><IconLine :name="q.icon" /></span> {{ q.label }}
      </NuxtLink>
    </nav>

    <!-- Tìm nhanh danh mục -->
    <div class="cs-search-row">
      <div class="cs-search-wrap">
        <span class="cs-search-icon" aria-hidden="true"><IconLine name="search" /></span>
        <input
          ref="searchEl"
          v-model="query"
          type="search"
          class="cs-search-input"
          placeholder="Tìm danh mục cài đặt… (Ctrl+K)"
          aria-label="Tìm danh mục cài đặt"
          @keydown.enter.prevent="onSearchEnter"
          @keydown.esc="query = ''"
        />
        <span v-if="query" class="cs-search-count">{{ flatMatches.length }} kết quả</span>
      </div>
    </div>

    <!-- Trạng thái rỗng khi tìm không thấy -->
    <div v-if="query && flatMatches.length === 0" class="admin-empty-state">
      <span class="admin-empty-state-icon" aria-hidden="true"><IconLine name="search" /></span>
      <span class="admin-empty-state-text">Không tìm thấy danh mục nào khớp “{{ query }}”.</span>
      <span class="admin-empty-state-hint">Thử từ khoá khác hoặc xoá ô tìm kiếm.</span>
    </div>

    <!-- Kết quả tìm kiếm: danh sách phẳng -->
    <section v-else-if="query" aria-label="Kết quả tìm kiếm cài đặt">
      <h2 class="sr-only">Kết quả tìm kiếm cài đặt</h2>
      <div class="cs-grid">
      <NuxtLink
        v-for="(cat, i) in flatMatches"
        :key="cat.slug"
        :to="`/admin/cai-dat/${cat.slug}`"
        class="cs-card"
        :style="{ '--stagger': `${i * 40}ms` }"
      >
        <span class="cs-icon" aria-hidden="true"><IconLine :name="cat.icon" /></span>
        <div>
          <h3>{{ cat.title }}</h3>
          <p>{{ cat.desc }}</p>
        </div>
        <span class="cs-arrow" aria-hidden="true">›</span>
      </NuxtLink>
      </div>
    </section>

    <!-- Mặc định: nhóm theo lĩnh vực -->
    <template v-else>
      <section v-for="grp in groups" :key="grp.key" class="cs-group" :aria-label="grp.title">
        <h2 class="cs-group-title">
          <span class="cs-group-icon" aria-hidden="true"><IconLine :name="grp.icon" /></span>
          {{ grp.title }}
          <span class="cs-group-count">{{ grp.items.length }}</span>
        </h2>
        <div class="cs-grid">
          <NuxtLink
            v-for="(cat, i) in grp.items"
            :key="cat.slug"
            :to="`/admin/cai-dat/${cat.slug}`"
            class="cs-card"
            :style="{ '--stagger': `${i * 40}ms` }"
          >
            <span class="cs-icon" aria-hidden="true"><IconLine :name="cat.icon" /></span>
            <div>
              <h3>{{ cat.title }}</h3>
              <p>{{ cat.desc }}</p>
            </div>
            <span class="cs-arrow" aria-hidden="true">›</span>
          </NuxtLink>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import { isImeComposing } from '~/utils/ime'

definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Cài đặt - Quản trị' })

interface Category { slug: string; icon: string; title: string; desc: string; group: string }

const categories: Category[] = [
  { slug: 'thuong-hieu', icon: 'wand', title: 'Thương hiệu', desc: 'Tên trang, khẩu hiệu, ảnh chia sẻ', group: 'brand' },
  { slug: 'seo', icon: 'search', title: 'SEO', desc: 'Tiêu đề, mô tả, màu giao diện', group: 'brand' },
  { slug: 'giao-dien', icon: 'sliders', title: 'Giao diện', desc: 'Màu sắc tùy chỉnh', group: 'brand' },
  { slug: 'dieu-huong', icon: 'compass', title: 'Điều hướng', desc: 'Thanh điều hướng chính (thêm/xoá/sắp xếp)', group: 'structure' },
  { slug: 'footer', icon: 'clipboard-list', title: 'Chân trang', desc: 'Cột chân trang, bản quyền, miễn trừ trách nhiệm', group: 'structure' },
  { slug: 'danh-muc', icon: 'tag', title: 'Danh mục', desc: 'Biểu tượng & nhãn loại, khu vực', group: 'structure' },
  { slug: 'trang-chu', icon: 'home', title: 'Trang chủ', desc: 'Đầu trang, thẻ gợi ý, lối tắt, nút hành động', group: 'content' },
  { slug: 'trang', icon: 'file-text', title: 'Nội dung trang', desc: 'Đầu trang & SEO từng trang', group: 'content' },
  { slug: 'thong-bao', icon: 'megaphone', title: 'Thông báo', desc: 'Thông báo trên đầu trang', group: 'content' },
  { slug: 'chao-mung', icon: 'heart', title: 'Bảng chào mừng', desc: 'Hướng dẫn khách truy cập lần đầu', group: 'content' },
  { slug: 'tinh-nang', icon: 'sliders', title: 'Tính năng', desc: 'Bật/tắt khối nội dung', group: 'features' },
  { slug: 'tuyen-duong', icon: 'route', title: 'Tuyến đường', desc: 'Dữ liệu tuyến gợi ý', group: 'features' },
  { slug: 'chat-ai', icon: 'message', title: 'Chat & AI', desc: 'Tiêu đề, gợi ý, minh bạch AI', group: 'features' },
  { slug: 'lien-he', icon: 'send', title: 'Liên hệ', desc: 'Email, Zalo', group: 'legal' },
  { slug: 'phap-ly', icon: 'shield', title: 'Trang pháp lý', desc: 'Chính sách bảo mật, điều khoản', group: 'legal' },
]

const GROUP_META: { key: string; icon: string; title: string }[] = [
  { key: 'brand', icon: 'wand', title: 'Thương hiệu & Nhận diện' },
  { key: 'structure', icon: 'archive', title: 'Cấu trúc & Điều hướng' },
  { key: 'content', icon: 'pencil', title: 'Nội dung' },
  { key: 'features', icon: 'sliders', title: 'Tính năng' },
  { key: 'legal', icon: 'shield', title: 'Liên hệ & Pháp lý' },
]

const groups = computed(() =>
  GROUP_META
    .map(g => ({ ...g, items: categories.filter(c => c.group === g.key) }))
    .filter(g => g.items.length > 0)
)

// Lối tắt: 3 tác vụ hay dùng nhất
const quickLinks = [
  { slug: 'trang-chu', icon: 'home', label: 'Sửa đầu trang chủ' },
  { slug: 'seo', icon: 'search', label: 'Mặc định SEO' },
  { slug: 'dieu-huong', icon: 'compass', label: 'Thanh điều hướng' },
]

// Tìm kiếm phía client (khớp tiêu đề + mô tả)
const query = ref('')
const searchEl = ref<HTMLInputElement | null>(null)

function normalize(s: string): string {
  return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd')
}

const flatMatches = computed(() => {
  const q = normalize(query.value.trim())
  if (!q) return categories
  return categories.filter(c => normalize(`${c.title} ${c.desc}`).includes(q))
})

function onSearchEnter(e: KeyboardEvent) {
  if (isImeComposing(e)) return
  gotoFirstMatch()
}

function gotoFirstMatch() {
  const first = flatMatches.value[0]
  if (first) navigateTo(`/admin/cai-dat/${first.slug}`)
}

function onKeydown(e: KeyboardEvent) {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    searchEl.value?.focus()
  }
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<style scoped>
.cs-subtitle { font-size: .85rem; color: var(--muted); margin-top: var(--space-1); }

/* ── Quick-link chips ── */
.cs-quick-links {
  display: flex; gap: var(--space-2); flex-wrap: wrap;
  margin: var(--space-4) 0 var(--space-3);
}
.cs-chip {
  display: inline-flex; align-items: center; gap: 6px;
  min-height: 44px; padding: 6px 14px; border-radius: var(--radius-full);
  background: var(--bg-alt, rgba(var(--black-rgb),.03)); border: .5px solid var(--line);
  color: inherit; text-decoration: none;
  font-size: .8rem; font-weight: 500; line-height: var(--leading-snug);
  transition: transform .2s var(--ease-soft), border-color .2s, background .2s, box-shadow .2s;
}
.cs-chip:hover { border-color: var(--color-action); color: var(--color-action); transform: translateY(-1px); }
.cs-chip:active { transform: scale(.96); transition-duration: .08s; }
.cs-chip:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* ── Search row ── */
.cs-search-row { margin-bottom: var(--space-5); }
.cs-search-wrap { position: relative; display: flex; align-items: center; max-width: 480px; }
.cs-search-icon {
  position: absolute; left: 14px; font-size: .95rem; opacity: .5; pointer-events: none;
}
.cs-search-input {
  width: 100%; min-height: 44px; padding: 10px 14px 10px 40px;
  border-radius: var(--radius-surface); border: .5px solid var(--line);
  background: var(--bg); color: inherit; font-size: .9rem;
  transition: border-color .2s, box-shadow .2s;
}
.cs-search-input::placeholder { color: var(--muted); }
.cs-search-input:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  border-color: var(--color-action);
  box-shadow: 0 0 0 3px color-mix(in oklab, var(--color-action) 18%, transparent);
}
.cs-search-count {
  position: absolute; right: 14px; font-size: .72rem; color: var(--muted);
  pointer-events: none; white-space: nowrap;
}

/* ── Group sections ── */
.cs-group { margin-bottom: var(--space-7); }
.cs-group-title {
  display: flex; align-items: center; gap: var(--space-2);
  font-size: .82rem; font-weight: 700; line-height: var(--leading-snug); letter-spacing: .04em; text-transform: uppercase; text-wrap: balance; overflow-wrap: break-word;
  color: var(--muted); margin: 0 0 var(--space-3);
}
.cs-group-icon { font-size: 1rem; }
.cs-group-count {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 20px; height: 20px; padding: 0 6px; border-radius: var(--radius-full);
  background: var(--bg-alt, rgba(var(--black-rgb),.05)); border: .5px solid var(--line);
  font-size: .7rem; font-weight: 600; letter-spacing: 0; color: var(--muted);
  font-variant-numeric: tabular-nums;
}

.cs-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: var(--space-4);
}
.cs-card {
  display: flex; align-items: center; gap: var(--space-4);
  padding: var(--space-5); border-radius: var(--radius-surface);
  background: var(--bg); border: .5px solid var(--line);
  text-decoration: none; color: inherit; min-height: 80px;
  animation: cs-fade-in .4s var(--ease-soft) both;
  animation-delay: var(--stagger, 0ms);
  transition: transform .3s var(--ease-soft), box-shadow .3s, border-color .3s;
}
.cs-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(var(--black-rgb),.06);
  border-color: var(--color-action);
}
.cs-card:active { transform: scale(.98); }
.cs-card:focus-visible {
  outline: 2px solid var(--color-focus); outline-offset: 2px;
  box-shadow: 0 0 0 5px color-mix(in oklab, var(--color-action) 14%, transparent);
}
.cs-icon { font-size: 1.8rem; flex-shrink: 0; width: 40px; text-align: center; }
.cs-card div { flex: 1; min-width: 0; }
.cs-card h3 { margin: 0; font-size: .95rem; font-weight: 600; line-height: var(--leading-snug); text-wrap: balance; overflow-wrap: break-word; }
.cs-card p { margin: var(--space-1) 0 0; font-size: .78rem; color: var(--muted); line-height: 1.4; }
.cs-arrow {
  font-size: 1.4rem; font-weight: 300; color: var(--muted); flex-shrink: 0;
  opacity: .4; transition: opacity .2s, transform .2s var(--ease-soft);
}
.cs-card:hover .cs-arrow { opacity: .8; transform: translateX(3px); }

@keyframes cs-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ── Dark ── */
.dark .cs-chip { background: rgba(var(--white-rgb),.05); border-color: rgba(var(--white-rgb),.06); }
.dark .cs-chip:hover { background: rgba(var(--white-rgb),.08); }
.dark .cs-search-input { background: var(--card); border-color: rgba(var(--white-rgb),.06); }
.dark .cs-group-count { background: rgba(var(--white-rgb),.06); border-color: rgba(var(--white-rgb),.08); }
.dark .cs-card { background: var(--card); border-color: rgba(var(--white-rgb),.06); }
.dark .cs-card:hover {
  box-shadow: 0 6px 20px rgba(var(--black-rgb),.3);
  border-color: rgba(var(--white-rgb),.18);
}

/* ── Reduced motion ── */
@media (prefers-reduced-motion: reduce) {
  .cs-card { animation: none; }
  .cs-card:hover, .cs-card:active,
  .cs-chip:hover, .cs-chip:active { transform: none; }
  .cs-card:hover .cs-arrow { transform: none; }
}

/* ── Mobile ── */
@media (max-width: 600px) {
  .cs-search-wrap { max-width: 100%; }
}

/* Sàn 16px cho ô nhập trên thiết bị cảm ứng. Khối sàn chung ở
   base.css dùng bộ chọn TRẦN (input/select/textarea, độ đặc hiệu
   0,0,1) nên mọi quy tắc theo lớp — kể cả quy tắc ngay trên — đều
   thắng nó. Dưới 16px thì iOS Safari tự phóng to khi chạm vào ô và
   không tự thu lại. max() giữ nguyên ý định cỡ chữ ở màn hình chuột. */
@media (pointer: coarse) {
  .cs-search-input { font-size: max(16px, .9rem); }
}
</style>
