<template>
  <div class="admin-settings-shell admin-page-cai-dat-index">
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
      <span class="admin-empty-state-hint">Thử từ khóa khác hoặc xóa ô tìm kiếm.</span>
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
  { slug: 'dieu-huong', icon: 'compass', title: 'Điều hướng', desc: 'Thanh điều hướng chính (thêm/xóa/sắp xếp)', group: 'structure' },
  { slug: 'footer', icon: 'clipboard-list', title: 'Chân trang', desc: 'Cột chân trang, bản quyền, miễn trừ trách nhiệm', group: 'structure' },
  { slug: 'danh-muc', icon: 'tag', title: 'Danh mục', desc: 'Biểu tượng và nhãn loại, khu vực', group: 'structure' },
  { slug: 'trang-chu', icon: 'home', title: 'Trang chủ', desc: 'Đầu trang, thẻ gợi ý, lối tắt, nút hành động', group: 'content' },
  { slug: 'trang', icon: 'file-text', title: 'Nội dung trang', desc: 'Đầu trang và SEO từng trang', group: 'content' },
  { slug: 'thong-bao', icon: 'megaphone', title: 'Thông báo', desc: 'Thông báo trên đầu trang', group: 'content' },
  { slug: 'chao-mung', icon: 'heart', title: 'Bảng chào mừng', desc: 'Hướng dẫn khách truy cập lần đầu', group: 'content' },
  { slug: 'tinh-nang', icon: 'sliders', title: 'Tính năng', desc: 'Bật/tắt khối nội dung', group: 'features' },
  { slug: 'tuyen-duong', icon: 'route', title: 'Tuyến đường', desc: 'Dữ liệu tuyến gợi ý', group: 'features' },
  { slug: 'chat-ai', icon: 'message', title: 'Hỏi đáp và AI', desc: 'Tiêu đề, gợi ý, minh bạch AI', group: 'features' },
  { slug: 'lien-he', icon: 'send', title: 'Liên hệ', desc: 'Email, Zalo', group: 'legal' },
  { slug: 'phap-ly', icon: 'shield', title: 'Trang pháp lý', desc: 'Chính sách bảo mật, điều khoản', group: 'legal' },
]

const GROUP_META: { key: string; icon: string; title: string }[] = [
  { key: 'brand', icon: 'wand', title: 'Thương hiệu và nhận diện' },
  { key: 'structure', icon: 'archive', title: 'Cấu trúc và điều hướng' },
  { key: 'content', icon: 'pencil', title: 'Nội dung' },
  { key: 'features', icon: 'sliders', title: 'Tính năng' },
  { key: 'legal', icon: 'shield', title: 'Liên hệ và pháp lý' },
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
