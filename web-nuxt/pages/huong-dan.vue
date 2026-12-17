<template>
  <div class="guide-layout" data-color-system="tri-region-v1">
    <!-- Sidebar TOC (desktop sticky) -->
    <aside class="guide-sidebar" aria-label="Điều hướng hướng dẫn">
      <div class="sidebar-inner">
        <div class="sidebar-search">
          <input v-model="search" type="search" enterkeyhint="search" placeholder="Tìm trong hướng dẫn…" aria-label="Tìm trong hướng dẫn" class="search-input" />
        </div>
        <nav class="sidebar-nav" aria-label="Mục lục hướng dẫn">
          <a href="#bat-dau" class="snav-link" :class="{ active: activeId === 'bat-dau' }" @click.prevent="scrollTo('bat-dau')"><IconLine name="compass" aria-hidden="true" /> Bắt đầu nhanh</a>
          <template v-for="s in filteredSections" :key="s.id">
            <a :href="`#${s.id}`" class="snav-link" :class="{ active: activeId === s.id }" @click.prevent="scrollTo(s.id)">
              <IconLine :name="s.icon" aria-hidden="true" /> {{ plainCopy(s.title) }}
            </a>
          </template>
          <a href="#khac-phuc" class="snav-link" :class="{ active: activeId === 'khac-phuc' }" @click.prevent="scrollTo('khac-phuc')"><IconLine name="settings" aria-hidden="true" /> Khắc phục sự cố</a>
        </nav>
        <p v-if="search && !filteredSections.length" class="sidebar-empty">Không tìm thấy mục nào.</p>
      </div>
    </aside>

    <!-- Main content -->
    <section class="guide-main">
      <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Hướng dẫn sử dụng' }]" :json-ld="true" />

      <header class="brand-masthead guide-hero">
        <div class="bm-inner">
          <h1>Hướng dẫn sử dụng</h1>
          <p class="bm-sub">Cẩm nang đầy đủ mọi tính năng trên vinhlong360, từ tìm kiếm, bản đồ, lịch trình đến cộng đồng và quản lý tài khoản.</p>
        </div>
      </header>

      <!-- Mobile TOC -->
      <details class="mobile-toc">
        <summary class="mobile-toc-toggle"><IconLine name="list" aria-hidden="true" /> Mục lục ({{ sections.length + 2 }} phần)</summary>
        <div class="mobile-toc-search">
          <input v-model="search" type="search" enterkeyhint="search" placeholder="Tìm trong hướng dẫn…" aria-label="Tìm trong hướng dẫn" class="search-input" />
        </div>
        <nav class="mobile-toc-nav" aria-label="Mục lục hướng dẫn">
          <a href="#bat-dau" @click.prevent="scrollTo('bat-dau')"><IconLine name="compass" aria-hidden="true" /> Bắt đầu nhanh</a>
          <a v-for="s in sections" :key="s.id" :href="`#${s.id}`" @click.prevent="scrollTo(s.id)"><IconLine :name="s.icon" aria-hidden="true" /> {{ plainCopy(s.title) }}</a>
          <a href="#khac-phuc" @click.prevent="scrollTo('khac-phuc')"><IconLine name="settings" aria-hidden="true" /> Khắc phục sự cố</a>
        </nav>
      </details>

      <!-- ==================== BẮT ĐẦU NHANH ==================== -->
      <section id="bat-dau" class="guide-section guide-quickstart sediment-head">
        <h2><IconLine name="compass" class="gs-icon" aria-hidden="true" />Bắt đầu nhanh</h2>
        <p class="section-intro">Lần đầu dùng vinhlong360? Chỉ cần 5 bước để khám phá đầy đủ.</p>
        <ol class="quickstart-steps">
          <li>
            <div class="qs-step">
              <span class="qs-num">1</span>
              <div>
                <strong>Duyệt và tìm kiếm</strong>
                <p>Mở <NuxtLink to="/">trang chủ</NuxtLink>, gõ tên địa điểm trên thanh tìm kiếm hoặc nhấn vào danh mục (Du lịch, Ẩm thực, OCOP…). Không cần đăng ký.</p>
              </div>
            </div>
          </li>
          <li>
            <div class="qs-step">
              <span class="qs-num">2</span>
              <div>
                <strong>Xem chi tiết &amp; lưu yêu thích</strong>
                <p>Nhấn vào bất kỳ địa điểm nào để xem ảnh, liên hệ và mùa vụ. Nhấn <IconLine name="heart" aria-hidden="true" /> để lưu vào danh sách trên trình duyệt, không cần tài khoản.</p>
              </div>
            </div>
          </li>
          <li>
            <div class="qs-step">
              <span class="qs-num">3</span>
              <div>
                <strong>Tạo lịch trình</strong>
                <p>Vào <NuxtLink to="/tao-lich-trinh">Tạo lịch trình</NuxtLink>, chọn điểm dừng từ mục “Đã lưu”, sắp xếp thứ tự, xem bản đồ tuyến rồi lưu lại.</p>
              </div>
            </div>
          </li>
          <li>
            <div class="qs-step">
              <span class="qs-num">4</span>
              <div>
                <strong>Đăng ký tài khoản</strong>
                <p>Nhấn “Đăng nhập”, nhập số điện thoại và mã OTP để hoàn tất. Sau khi đăng nhập, bạn có thể viết bài, đánh giá, theo dõi và đồng bộ danh sách đã lưu giữa các thiết bị.</p>
              </div>
            </div>
          </li>
          <li>
            <div class="qs-step">
              <span class="qs-num">5</span>
              <div>
                <strong>Tham gia cộng đồng</strong>
                <p>Vào <NuxtLink to="/cong-dong">Cộng đồng</NuxtLink> để viết bài đầu tiên, nhận điểm danh tiếng và theo dõi bảng xếp hạng thành viên.</p>
              </div>
            </div>
          </li>
        </ol>
        <div class="tip-box">
          <p class="tip-line"><IconLine name="bulb" class="callout-icon" aria-hidden="true" /> Nhấn nút <IconLine name="message" class="inline-chat-icon" aria-hidden="true" /> góc phải dưới bất kỳ trang nào để hỏi đáp nhanh, nhận thông tin tức thì về ẩm thực, du lịch và mùa vụ.</p>
        </div>
      </section>

      <!-- ==================== SECTIONS ==================== -->
      <section v-for="s in filteredSections" :key="s.id" :id="s.id" class="guide-section sediment-head">
        <h2><IconLine :name="s.icon" class="gs-icon" aria-hidden="true" />{{ plainCopy(s.title) }}</h2>
        <p class="section-intro">{{ plainCopy(s.intro) }}</p>

        <!-- Topics -->
        <details v-for="t in s.topics" :key="t.title" :id="`${s.id}--${slugify(t.title)}`" class="guide-topic" :open="!search">
          <summary class="topic-summary">
            <span class="topic-icon" aria-hidden="true"><IconLine :name="t.icon" /></span>
            <span class="topic-title">{{ plainCopy(t.title) }}</span>
            <IconLine name="chevron-down" class="topic-chevron" aria-hidden="true" />
          </summary>

          <div class="topic-body">
            <p class="topic-desc">{{ plainCopy(t.desc) }}</p>

            <!-- Steps -->
            <ol v-if="t.steps?.length" class="guide-steps">
              <li v-for="(step, i) in t.steps" :key="i">{{ plainCopy(step) }}</li>
            </ol>

            <!-- Sub-topics -->
            <div v-if="t.subtopics?.length" class="subtopics">
              <div v-for="sub in t.subtopics" :key="sub.title" class="subtopic">
                <h3>{{ plainCopy(sub.title) }}</h3>
                <p>{{ plainCopy(sub.desc) }}</p>
                <ol v-if="sub.steps?.length" class="guide-steps guide-steps--sub">
                  <li v-for="(step, i) in sub.steps" :key="i">{{ plainCopy(step) }}</li>
                </ol>
                <div v-if="sub.tips?.length" class="tip-box">
                  <p v-for="(tip, i) in sub.tips" :key="i" class="tip-line"><IconLine name="bulb" class="callout-icon" aria-hidden="true" /> {{ plainCopy(tip) }}</p>
                </div>
              </div>
            </div>

            <!-- Tips -->
            <div v-if="t.tips?.length" class="tip-box">
              <p v-for="(tip, i) in t.tips" :key="i" class="tip-line"><IconLine name="bulb" class="callout-icon" aria-hidden="true" /> {{ plainCopy(tip) }}</p>
            </div>

            <!-- Warnings -->
            <div v-if="t.warnings?.length" class="warn-box">
              <p v-for="(w, i) in t.warnings" :key="i" class="warn-line"><IconLine name="alert-triangle" class="callout-icon" aria-hidden="true" /> {{ plainCopy(w) }}</p>
            </div>

            <!-- Did-you-know -->
            <div v-if="t.didYouKnow" class="dyk-box">
              <p><IconLine name="info" class="callout-icon" aria-hidden="true" /> <strong>Bạn có biết?</strong> {{ plainCopy(t.didYouKnow) }}</p>
            </div>

            <!-- Cross-refs -->
            <div v-if="t.seeAlso?.length" class="see-also">
              <span class="see-also-label">Xem thêm:</span>
              <a v-for="ref in t.seeAlso" :key="ref.href" :href="ref.href" class="see-also-link" @click.prevent="scrollTo(ref.href.replace('#', ''))">{{ plainCopy(ref.label) }}</a>
            </div>

            <!-- Link -->
            <NuxtLink v-if="t.link" :to="t.link" class="topic-link">
              <span>{{ plainCopy(t.linkLabel || 'Đi tới trang') }}</span>
              <IconLine name="arrow-right" class="topic-link-icon" aria-hidden="true" />
            </NuxtLink>
          </div>
        </details>

        <!-- FAQ -->
        <div v-if="s.faqs?.length" class="faq-block">
          <h3 class="faq-heading">Câu hỏi thường gặp: {{ plainCopy(s.title) }}</h3>
          <details v-for="(faq, i) in s.faqs" :key="i" class="faq-item">
            <summary><IconLine name="chevron-right" class="faq-chevron" aria-hidden="true" /><span>{{ plainCopy(faq.q) }}</span></summary>
            <p>{{ plainCopy(faq.a) }}</p>
          </details>
        </div>
      </section>

      <p v-if="search && !filteredSections.length" class="no-results">
        Không tìm thấy nội dung nào cho “{{ search }}”. Thử từ khóa khác hoặc <button type="button" class="link-btn" @click="search = ''">xóa bộ lọc</button>.
      </p>

      <!-- ==================== KHẮC PHỤC SỰ CỐ ==================== -->
      <section id="khac-phuc" class="guide-section sediment-head">
        <h2><IconLine name="settings" class="gs-icon" aria-hidden="true" />Khắc phục sự cố</h2>
        <p class="section-intro">Gặp vấn đề khi sử dụng? Thử các giải pháp dưới đây trước khi liên hệ hỗ trợ.</p>
        <p class="section-intro"><strong>Mẹo nhanh:</strong> phím <kbd>Esc</kbd> đóng trình xem ảnh hoặc khung hỏi đáp, phím <kbd>←</kbd> <kbd>→</kbd> (hoặc vuốt) chuyển ảnh, gõ <kbd>@</kbd> khi soạn bài để gắn thẻ người hoặc địa điểm.</p>

        <details v-for="issue in troubleshooting" :key="issue.title" class="guide-topic" open>
          <summary class="topic-summary">
            <span class="topic-icon" aria-hidden="true"><IconLine :name="issue.icon" /></span>
            <span class="topic-title">{{ plainCopy(issue.title) }}</span>
            <IconLine name="chevron-down" class="topic-chevron" aria-hidden="true" />
          </summary>
          <div class="topic-body">
            <div v-for="(item, i) in issue.items" :key="i" class="troubleshoot-item">
              <p class="ts-symptom"><strong>Triệu chứng:</strong> {{ plainCopy(item.symptom) }}</p>
              <p class="ts-cause"><strong>Nguyên nhân:</strong> {{ plainCopy(item.cause) }}</p>
              <div class="ts-fix">
                <strong>Cách khắc phục:</strong>
                <ol class="guide-steps guide-steps--sub">
                  <li v-for="(step, j) in item.fix" :key="j">{{ plainCopy(step) }}</li>
                </ol>
              </div>
            </div>
          </div>
        </details>

        <div class="tip-box guide-troubleshoot-tip">
          <p class="tip-line"><IconLine name="bulb" class="callout-icon" aria-hidden="true" /> Nếu vẫn gặp sự cố, liên hệ qua trang <NuxtLink to="/lien-he">Liên hệ</NuxtLink>, mô tả lỗi, trình duyệt và thiết bị đang dùng.</p>
        </div>
      </section>

      <p class="guide-support-line">
        <span>Cần thêm giúp đỡ?</span>
        <NuxtLink to="/lien-he">Liên hệ hỗ trợ</NuxtLink>
        <span aria-hidden="true">·</span>
        <NuxtLink to="/huong-dan-thanh-vien">Hệ thống cấp bậc &amp; điểm</NuxtLink>
      </p>

      <p class="guide-updated">Cập nhật: {{ updatedDate }}</p>
    </section>
  </div>
</template>

<script setup lang="ts">
import type {
  GuideSection as Section,
  TroubleshootCategory,
} from '~/utils/guideContent'

const { data: guideData } = useFetch<{ sections: Section[]; troubleshooting: TroubleshootCategory[] }>(
  '/data/guide-content.json',
  { key: 'guide-content', default: () => ({ sections: [], troubleshooting: [] }) },
)
const sections = computed(() => guideData.value?.sections || [])
const troubleshooting = computed(() => guideData.value?.troubleshooting || [])

const updatedDate = '26/06/2026'

const guideAeoEntries = [
  {
    heading: 'Khám phá & Lưu điểm không cần đăng ký',
    text: 'Du khách tự do tra cứu danh bạ địa điểm, xem chỉ đường, mùa vụ và lưu danh sách yêu thích trực tiếp vào trình duyệt cá nhân.',
  },
  {
    heading: 'Công cụ lập lộ trình thông minh',
    text: 'Tự động tính khoảng cách, gợi ý điểm dừng theo tuyến sông Tiền, sông Hậu và tích hợp bản đồ số vệ tinh thời gian thực.',
  },
  {
    heading: 'Đóng góp & Nâng hạng thành viên',
    text: 'Chia sẻ đánh giá chân thực, báo sai thông tin để tích lũy điểm danh tiếng và nhận các huy hiệu danh dự từ cộng đồng.',
  },
]
const search = ref('')
const activeId = ref('')

function plainCopy(text?: string) {
  return (text || '').replace(/\s*—\s*/g, ', ').replace(/\s+–\s+/g, ', ').replace(/\s*→\s*/g, ', ')
}

function slugify(s: string) {
  return s.toLowerCase().replace(/[^a-z0-9À-ɏ]+/gi, '-').replace(/(^-|-$)/g, '')
}

function scrollTo(id: string) {
  const el = document.getElementById(id)
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' })
    history.replaceState(null, '', `#${id}`)
  }
}

onMounted(() => {
  if (typeof IntersectionObserver === 'undefined') return
  const observer = new IntersectionObserver(
    entries => {
      for (const e of entries) {
        if (e.isIntersecting) { activeId.value = e.target.id; break }
      }
    },
    { rootMargin: '-80px 0px -60% 0px', threshold: 0 },
  )
  const observeAll = () => {
    const ids = ['bat-dau', ...sections.value.map(s => s.id), 'khac-phuc']
    for (const id of ids) {
      const el = document.getElementById(id)
      if (el) observer.observe(el)
    }
  }
  observeAll()
  watch(sections, () => nextTick(observeAll))
  onUnmounted(() => observer.disconnect())
})

const filteredSections = computed(() => {
  const list = sections.value
  if (!search.value.trim()) return list
  const q = search.value.toLowerCase()
  return list
    .map(s => {
      const topics = s.topics.filter(t =>
        t.title.toLowerCase().includes(q) ||
        t.desc.toLowerCase().includes(q) ||
        t.steps?.some(st => st.toLowerCase().includes(q)) ||
        t.subtopics?.some(sub => sub.title.toLowerCase().includes(q) || sub.desc.toLowerCase().includes(q)),
      )
      if (
        s.title.toLowerCase().includes(q) ||
        s.intro.toLowerCase().includes(q) ||
        s.faqs?.some(f => f.q.toLowerCase().includes(q) || f.a.toLowerCase().includes(q)) ||
        topics.length
      ) {
        return { ...s, topics: topics.length ? topics : s.topics }
      }
      return null
    })
    .filter(Boolean) as Section[]
})

useSeoMeta({
  title: 'Hướng dẫn sử dụng | vinhlong360',
  description: 'Hướng dẫn đầy đủ cách sử dụng vinhlong360: tìm kiếm, bản đồ số, lịch trình, cộng đồng, hỏi đáp nhanh, cài đặt tài khoản và nhiều tính năng khác.',
  ogTitle: 'Hướng dẫn sử dụng | vinhlong360',
  ogDescription: 'Hướng dẫn đầy đủ cách sử dụng vinhlong360: tìm kiếm, bản đồ số, lịch trình, cộng đồng, hỏi đáp nhanh, cài đặt tài khoản và nhiều tính năng khác.',
  ogUrl: () => canonicalUrl('/huong-dan'),
  ogType: 'website',
  twitterCard: 'summary_large_image',
})

const coreGuideFaqs = computed(() => {
  const items = sections.value.flatMap(s => s.faqs ?? [])
  return items.length ? items : guideAeoEntries.map(e => ({ q: e.heading, a: e.text }))
})

// Schema.org unified @graph: WebPage, Organization, WebSite, FAQPage (no BreadcrumbList duplicate)
const guideSchema = computed(() =>
  buildGuideSchemaGraph({
    title: 'Hướng dẫn sử dụng vinhlong360',
    description: 'Hướng dẫn đầy đủ cách sử dụng vinhlong360: tìm kiếm, bản đồ số, lịch trình, cộng đồng, hỏi đáp nhanh, cài đặt tài khoản và nhiều tính năng khác.',
    faqs: coreGuideFaqs.value,
  }),
)

useHead({
  link: [{ rel: 'canonical', href: canonicalUrl('/huong-dan') }],
  script: [
    {
      key: 'site-website-jsonld',
      type: 'application/ld+json',
      innerHTML: safeJsonLd(guideSchema.value),
    },
  ],
})
</script>

<style scoped>
/* Layout: 1280px unified shell (sidebar + reading column) */
.guide-layout { display: flex; gap: var(--space-8); max-width: var(--maxw); margin: 0 auto; padding: var(--space-6) var(--container-pad) var(--space-12); }
.guide-main { flex: 1; min-width: 0; }

/* Sidebar */
.guide-sidebar { width: 260px; flex-shrink: 0; }
.sidebar-inner { position: sticky; top: 72px; max-height: calc(100vh - 88px); max-height: calc(100dvh - 88px); overflow-y: auto; overscroll-behavior: contain; padding: var(--space-2) 0; }
.sidebar-search { margin-bottom: var(--space-3); }
.search-input {
  width: 100%; min-height: 44px; padding: var(--space-2) var(--space-3);
  border: 1px solid var(--border-input, var(--color-border)); border-radius: var(--radius-control);
  font-size: var(--text-sm); background: var(--color-surface); color: var(--color-text); outline: none;
  transition: border-color .15s var(--ease-ui, ease);
}
.search-input:focus { border-color: var(--color-action); }
.search-input:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.sidebar-nav { display: flex; flex-direction: column; gap: 2px; }
.snav-link {
  display: flex; align-items: center; gap: var(--space-2); min-height: 44px; padding: var(--space-2) var(--space-3);
  font-size: var(--text-xs); color: var(--color-text-muted); text-decoration: none; border-radius: var(--radius-control);
  transition: background-color .15s var(--ease-ui, ease), color .15s var(--ease-ui, ease);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.snav-link:hover { background: var(--color-surface-subtle); color: var(--color-text); }
.snav-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.snav-link.active { background: var(--color-action-surface); color: var(--color-action); font-weight: var(--weight-semibold); }
.sidebar-empty { font-size: var(--text-xs); color: var(--color-text-muted); padding: var(--space-2) var(--space-3); }

.mobile-toc { display: none; }
.mobile-toc-search { padding: var(--space-2) var(--space-3); }

/* Hero */
.guide-hero.brand-masthead {
  display: flex; align-items: center; gap: var(--space-6); padding: clamp(var(--space-5), 3vw, var(--space-6));
  margin-bottom: var(--space-6); background: var(--color-surface); border-radius: var(--radius-surface);
  border: 1px solid var(--color-border); box-shadow: none;
}
.bm-inner { flex: 1 1 auto; min-width: 0; max-width: var(--measure-read); }
.guide-hero h1 { font-family: var(--font-sans); font-weight: var(--weight-bold); margin: 0 0 var(--space-1); font-size: clamp(1.5rem, 2.8vw, 2.15rem); line-height: 1.2; letter-spacing: var(--tracking-tight); color: var(--color-text); }
.bm-sub { margin: 0; font-family: var(--font-sans); color: var(--color-text-muted); font-size: var(--text-base); line-height: var(--leading-normal); max-width: var(--measure-read); }

/* Quickstart — open 5-chapter editorial ledger */
.quickstart-steps { list-style: none; padding: 0; margin: 0 0 var(--space-4); max-width: var(--measure-read); border-block-start: 1px solid var(--color-border); }
.quickstart-steps > li + li { margin-top: 0; }
.qs-step { display: flex; gap: var(--space-4); align-items: baseline; padding: var(--space-4) 0; background: transparent; border: 0; border-block-end: 1px solid var(--color-border); }
.qs-num { min-width: 2rem; flex-shrink: 0; font-family: var(--font-sans); font-weight: var(--weight-bold); font-variant-numeric: tabular-nums; font-size: var(--text-lg); line-height: 1.4; color: var(--color-brand); }
.qs-step strong { display: block; margin-bottom: var(--space-1); font-family: var(--font-sans); font-size: var(--text-base); font-weight: var(--weight-semibold); color: var(--color-text); }
.qs-step p { margin: 0; font-size: var(--text-sm); color: var(--color-text-muted); line-height: var(--leading-relaxed); }

.guide-section { margin-bottom: var(--space-8); scroll-margin-top: calc(var(--header-h) + 0.5rem); }
.guide-section > h2 { display: flex; align-items: center; font-size: var(--text-xl); margin: 0 0 var(--space-2); padding-bottom: var(--space-2); border-bottom: 1px solid var(--color-border); }
.gs-icon { display: inline-flex; align-items: center; justify-content: center; width: 1.25em; height: 1.25em; margin-right: var(--space-2); color: var(--color-brand); flex-shrink: 0; line-height: 1; }
.section-intro { color: var(--color-text-muted); font-size: var(--text-sm); line-height: var(--leading-relaxed); margin: 0 0 var(--space-5); max-width: var(--measure-read); }

/* Topics (collapsible) */
.guide-topic { max-width: var(--measure-read); margin-bottom: 0; border: 0; border-block-end: 1px solid var(--color-border); border-radius: 0; background: transparent; scroll-margin-top: calc(var(--header-h) + 0.5rem); }
.topic-summary { display: flex; align-items: center; gap: var(--space-2); min-height: 44px; padding: var(--space-3) var(--space-1); cursor: pointer; list-style: none; font-size: var(--text-sm); font-weight: var(--weight-bold); user-select: none; border-radius: var(--radius-control); }
.topic-summary:focus-visible, .faq-item > summary:focus-visible, .mobile-toc-toggle:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.topic-summary::-webkit-details-marker { display: none; }
.topic-icon { display: inline-flex; align-items: center; justify-content: center; width: 1.25rem; height: 1.25rem; flex-shrink: 0; color: var(--color-brand); }
.topic-title { flex: 1; }
.topic-chevron { width: 14px; height: 14px; color: var(--color-text-muted); transition: transform .2s var(--ease-ui, ease); flex-shrink: 0; }
.guide-topic[open] > .topic-summary .topic-chevron { transform: rotate(180deg); }
.topic-body { padding: 0 var(--space-1) var(--space-4) var(--space-6); }
.topic-desc { color: var(--color-text-muted); font-size: var(--text-sm); line-height: var(--leading-relaxed); margin: 0 0 var(--space-3); }

.guide-steps { margin: var(--space-3) 0; padding: 0 0 0 var(--space-5); font-size: var(--text-sm); line-height: var(--leading-relaxed); counter-reset: step; list-style: none; }
.guide-steps > li { position: relative; padding: var(--space-2) 0 var(--space-2) var(--space-5); counter-increment: step; }
.guide-steps > li::before {
  content: counter(step); position: absolute; left: 0; top: var(--space-2); width: 1.5rem; height: 1.5rem;
  border-radius: var(--radius-pill); background: var(--color-brand); color: var(--color-on-action);
  font-size: var(--text-xs); font-weight: var(--weight-bold); font-variant-numeric: tabular-nums;
  display: flex; align-items: center; justify-content: center;
}
.guide-steps--sub > li::before { background: var(--color-text-muted); }
.guide-steps > li + li { border-top: 1px dashed var(--color-border); }

.subtopics { margin: var(--space-3) 0; border-block-start: 1px solid var(--color-border); }
.subtopic { padding: var(--space-3) 0; background: transparent; border: 0; border-block-end: 1px solid var(--color-border); }
.subtopic > h3 { font-size: var(--text-sm); font-weight: var(--weight-bold); margin: 0 0 var(--space-1); }
.subtopic > p { font-size: var(--text-sm); color: var(--color-text-muted); margin: 0; line-height: var(--leading-relaxed); }

/* Callouts */
.tip-box, .warn-box, .dyk-box { max-width: var(--measure-read); margin-top: var(--space-3); padding: var(--space-2) 0 var(--space-2) var(--space-4); border: 0; border-radius: 0; font-size: var(--text-sm); background: transparent; }
.tip-box { border-inline-start: 2px solid var(--color-material-amber); }
.warn-box { border-inline-start: 2px solid var(--color-material-clay); }
.dyk-box { border-inline-start: 2px solid var(--color-material-river); }
.tip-line, .warn-line { margin: 0; line-height: var(--leading-relaxed); color: var(--color-text); }
.tip-line + .tip-line, .warn-line + .warn-line { margin-top: var(--space-2); }
.dyk-box p { margin: 0; line-height: var(--leading-relaxed); }
.callout-icon { margin-right: var(--space-1); vertical-align: -0.15em; font-size: 1.1em; }
.tip-box .callout-icon { color: var(--color-material-amber); }
.warn-box .callout-icon { color: var(--color-material-clay); }
.dyk-box .callout-icon { color: var(--color-material-river); }
.inline-chat-icon { width: 15px; height: 15px; vertical-align: -0.15em; color: var(--color-action); margin: 0 2px; }

.see-also { margin-top: var(--space-3); display: flex; flex-wrap: wrap; gap: var(--space-2); align-items: center; font-size: var(--text-xs); }
.see-also-label { color: var(--color-text-muted); font-weight: var(--weight-semibold); }
.see-also-link { color: var(--color-action); text-decoration: none; padding: var(--space-2) var(--space-3); min-height: 44px; display: inline-flex; align-items: center; background: var(--color-action-surface); border-radius: var(--radius-control); }
.see-also-link:hover, .topic-link:hover { text-decoration: underline; }
.see-also-link:focus-visible, .topic-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }
.topic-link { display: inline-flex; align-items: center; gap: var(--space-1); min-height: 44px; margin-top: var(--space-3); padding: var(--space-2) 0; font-size: var(--text-sm); font-weight: var(--weight-semibold); color: var(--color-action); text-decoration: none; }
@media (pointer: coarse) { .see-also-link, .topic-link { min-height: 44px; padding: var(--space-2) var(--space-3); } }
.topic-link-icon { width: 14px; height: 14px; transition: transform .2s var(--ease-ui, ease); }
.topic-link:hover .topic-link-icon { transform: translateX(3px); }

/* FAQ */
.faq-block { max-width: var(--measure-read); margin-top: var(--space-4); }
.faq-heading { font-size: var(--text-sm); font-weight: var(--weight-semibold); color: var(--color-text); margin: 0 0 var(--space-3); }
.faq-item { border: 0; border-block-end: 1px solid var(--color-border); border-radius: 0; }
.faq-item:first-of-type { border-block-start: 1px solid var(--color-border); }
.faq-item > summary { padding: var(--space-3) 0; min-height: 44px; cursor: pointer; font-size: var(--text-sm); font-weight: var(--weight-semibold); list-style: none; display: flex; align-items: center; gap: var(--space-2); }
.faq-chevron { width: 14px; height: 14px; color: var(--color-text-muted); flex-shrink: 0; transition: transform .2s var(--ease-ui, ease); }
.faq-item[open] > summary .faq-chevron { transform: rotate(90deg); }
.faq-item > summary::-webkit-details-marker { display: none; }
.faq-item > p { padding: 0 0 var(--space-4) var(--space-5); margin: 0; font-size: var(--text-sm); color: var(--color-text-muted); line-height: var(--leading-relaxed); }

.troubleshoot-item { padding: var(--space-3) 0; }
.troubleshoot-item + .troubleshoot-item { border-top: 1px dashed var(--color-border); }
.ts-symptom, .ts-cause { font-size: var(--text-sm); margin: 0 0 var(--space-1); }
.ts-fix { font-size: var(--text-sm); }
.ts-fix > strong { display: block; margin-bottom: var(--space-1); }

.no-results { max-width: var(--measure-read); padding: var(--space-6) 0; color: var(--color-text-muted); font-size: var(--text-sm); }
.no-results .link-btn { min-height: 44px; display: inline-flex; align-items: center; padding: 0 var(--space-2); background: none; border: 0; color: var(--color-action); font: inherit; font-weight: var(--weight-semibold); text-decoration: underline; cursor: pointer; }
.guide-support-line { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); max-width: var(--measure-read); color: var(--color-text-muted); font-size: var(--text-sm); margin-top: var(--space-6); }
.guide-support-line a { display: inline-flex; align-items: center; min-height: 44px; color: var(--color-action); font-weight: var(--weight-semibold); }
.guide-updated { color: var(--ink-tertiary); font-size: var(--text-xs); margin-top: var(--space-4); font-variant-numeric: tabular-nums; }

@media (prefers-reduced-motion: reduce) {
  .topic-chevron, .faq-chevron, .topic-link:hover .topic-link-icon { transition: none; transform: none; }
}

@media (max-width: 900px) {
  .guide-sidebar { display: none; }
  .mobile-toc { display: block; margin-bottom: var(--space-5); border: 1px solid var(--color-border); border-radius: var(--radius-surface); background: var(--color-surface); }
  .mobile-toc-toggle { display: flex; align-items: center; gap: var(--space-2); min-height: 44px; padding: var(--space-3) var(--space-4); cursor: pointer; list-style: none; font-size: var(--text-sm); font-weight: var(--weight-semibold); }
  .mobile-toc-toggle::-webkit-details-marker { display: none; }
  .mobile-toc-nav { display: flex; flex-direction: column; gap: 2px; padding: 0 var(--space-3) var(--space-3); }
  .mobile-toc-nav a { display: flex; align-items: center; gap: var(--space-2); min-height: 44px; padding: var(--space-2) var(--space-3); font-size: var(--text-sm); color: var(--color-text); text-decoration: none; border-radius: var(--radius-control); }
  .mobile-toc-nav a:hover { background: var(--color-surface-subtle); }
  .guide-layout { padding: var(--space-4) var(--container-pad) var(--space-10); }
  .guide-hero.brand-masthead { flex-direction: column; text-align: left; padding: var(--space-5); }
  .guide-hero .bm-inner { max-width: none; }
  .qs-step { gap: var(--space-3); }
  .topic-body { padding: 0 0 var(--space-3); }
  .subtopic { padding: var(--space-2) 0 var(--space-2) var(--space-3); }
}

.guide-troubleshoot-tip { margin-top: var(--space-4); }
</style>
