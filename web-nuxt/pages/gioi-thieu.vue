<template>
  <section class="legal-page about-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Giới thiệu' }]" :json-ld="true" />

    <section class="brand-masthead about-masthead">
      <div class="bm-inner">
        <div class="bm-header-seal">
          <h1>{{ doc.title }}</h1>
          <SourceMark tier="official" />
        </div>
        <p class="bm-sub">Thông tin địa điểm, đặc sản, làng nghề và đời sống địa phương tại tỉnh Vĩnh Long.</p>
      </div>
    </section>

    <div class="about-layout">
      <aside class="about-rail" aria-label="Mục lục giới thiệu">
        <p class="legal-updated">Cập nhật: {{ doc.updated_date }}</p>
        <nav class="about-toc" aria-label="Điều hướng nội dung giới thiệu">
          <a
            v-for="(s, i) in doc.sections"
            :key="i"
            :href="`#gioi-thieu-${i + 1}`"
            class="about-toc-link"
          >
            <span class="about-toc-num">{{ String(i + 1).padStart(2, '0') }}</span>
            <span>{{ stripNum(s.heading) }}</span>
          </a>
          <a href="#ban-bien-tap" class="about-toc-link">
            <span class="about-toc-num">{{ String((doc.sections?.length || 0) + 1).padStart(2, '0') }}</span>
            <span>Tôn chỉ &amp; thẩm định</span>
          </a>
        </nav>
      </aside>

      <div class="about-main">
        <div class="legal-body about-intro editorial-body drop-cap" v-html="introHtml"></div>

        <article
          v-for="(s, i) in doc.sections"
          :key="i"
          :id="`gioi-thieu-${i + 1}`"
          class="legal-section about-section sediment-head"
          :class="{
            'highlight-badge': i < 3,
            'mission-section': i === 0,
            'noncommercial-section': i === 2,
          }"
        >
          <span class="about-section-num" aria-hidden="true">{{ String(i + 1).padStart(2, '0') }}</span>
          <div class="about-section-content">
            <template v-if="i === 0">
              <h2>{{ stripNum(s.heading) }}</h2>
              <blockquote class="pull-quote about-mission-quote">
                {{ missionQuote }}
                <cite>Sứ mệnh vinhlong360</cite>
              </blockquote>
              <div class="legal-body" v-html="cleanBody(missionRest)"></div>
            </template>
            <template v-else>
              <h2>{{ stripNum(s.heading) }}</h2>
              <div class="legal-body" v-html="cleanBody(s.body)"></div>
            </template>
          </div>
        </article>

        <!-- Ban biên tập & Tôn chỉ biên tập -->
        <article id="ban-bien-tap" class="editors-infobox">
          <div class="about-section-content">
            <h2><IconLine name="shield-check" aria-hidden="true" /> Tôn chỉ biên tập &amp; Phương pháp thẩm định thông tin</h2>
            <div class="legal-body">
              <p>Nội dung trên vinhlong360 do <strong>Ban biên tập vinhlong360</strong> độc lập xây dựng và quản trị. Chúng tôi theo đuổi sứ mệnh <strong>phi thương mại bảo tồn di sản và văn hóa sông nước Cửu Long</strong>: không thu phí xếp hạng điểm đến, không bán tour du lịch, không nhận quảng cáo ẩn làm sai lệch thông tin địa phương, và không làm trung gian thương mại.</p>

              <h3>1. Quy trình thẩm định dữ liệu 3 tầng</h3>
              <p>Mỗi mục thông tin về di tích, làng nghề, danh nhân và sản phẩm OCOP đều được đối chiếu qua 3 tầng thẩm định độc lập:</p>
              <ul>
                <li><strong>Tầng 1 (Nguồn thẩm quyền Nhà nước &amp; Pháp lý):</strong> Cổng thông tin điện tử UBND tỉnh và 124 xã, phường mới (<code>.gov.vn</code>), Cục Di sản Văn hóa, hồ sơ xếp hạng di tích lịch sử - văn hóa các cấp và các quyết định công nhận OCOP chính thức.</li>
                <li><strong>Tầng 2 (Khảo cứu địa chí &amp; Học thuật chuyên sâu):</strong> Tư liệu từ Viện Khoa học Xã hội vùng Nam Bộ, Địa chí Vĩnh Long, công trình nghiên cứu văn hóa dân gian Nam Bộ. Dữ liệu chỉ có một nguồn yếu hoặc không rõ xuất xứ sẽ bị loại bỏ thay vì phỏng đoán.</li>
                <li><strong>Tầng 3 (Kiểm tra thực tế &amp; Ý kiến người dân địa phương):</strong> Khảo sát trực tiếp của ban biên tập, ghi nhận vị trí thực tế, trao đổi với nghệ nhân, đại diện hợp tác xã và người dân tại xã, phường.</li>
              </ul>

              <h3>2. Minh bạch kiểm tra thực tế &amp; Nhãn nguồn thông tin</h3>
              <p><strong>“Đã kiểm tra thực tế”</strong> chỉ được ghi nhận khi ban biên tập đã khảo sát trực tiếp và xác nhận tình trạng hoạt động. Nhãn <SourceMark tier="official" compact /> chỉ gắn mốc thời gian khi việc kiểm tra đã hoàn tất tại chỗ. Những địa điểm đang chờ xác nhận được ghi rõ là <em>“Chưa kiểm tra trực tiếp”</em>.</p>
              <p>Chính sách dữ liệu trung thực: khi chưa có nguồn xác nhận hoặc dữ liệu thời gian thực, hệ thống tự động ẩn mục còn thiếu thay vì để khung trống hoặc tự điền số liệu ước đoán.</p>

              <h3>3. Tiếp nhận hiệu đính &amp; Trách nhiệm giải trình</h3>
              <p>Phát hiện thông tin sai sót hoặc có tư liệu bổ sung? Du khách và cư dân có thể gửi góp ý qua <NuxtLink to="/yeu-cau/sua-thong-tin">trang yêu cầu sửa thông tin</NuxtLink> để nhận mã biên nhận tra cứu tiến độ, hoặc <NuxtLink to="/lien-he">liên hệ trực tiếp ban biên tập</NuxtLink>, người thật trực tiếp tiếp nhận và xử lý, không dùng hệ thống trả lời tự động.</p>
            </div>
          </div>
        </article>

        <section class="about-cta">
          <NuxtLink to="/dia-diem" class="btn btn-primary">Khám phá địa điểm</NuxtLink>
          <NuxtLink to="/lien-he" class="btn btn-outline">Liên hệ với chúng tôi</NuxtLink>
        </section>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { mdLite } from '~/utils/mdLite'
import type { LegalDoc } from '~/lib/legalMerge'
import { mergeAboutDoc } from '~/lib/legalMerge'
import { ABOUT_PAGE } from '~/utils/legalContent'

const { get } = useSiteSettings()
const { data: legalData } = await useFetch<{ about?: LegalDoc }>(
  '/data/legal-content.json',
  { key: 'legal-content', default: () => ({}) },
)
const doc = computed(() => mergeAboutDoc(get('page.about', {}), legalData.value?.about ?? ABOUT_PAGE))
const introHtml = computed(() => cleanBody(doc.value.intro))

function cleanUiDashes(text: string) {
  return text
    .replace(/\*\*\s+[—–]\s+/g, '**: ')
    .replace(/\s+[—–]\s+/g, ', ')
}

function cleanBody(body?: string) {
  if (!body) return ''
  // Strip raw emojis and calques to comply with anti-slop rules, normalize spaces and UI dashes
  const text = cleanUiDashes(
    body
      .replace(/phi lợi nhuận-định-hướng/g, 'phi lợi nhuận')
      .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu, '')
      .replace(/[ \t]{2,}/g, ' '),
  )
  return mdLite(text)
}

// Headings carry their own "N. " prefix; the .about-section-num badge already
// shows the order, so strip the inline number to avoid duplicate numbering.
const stripNum = (h: string) => cleanUiDashes((h || '').replace(/^\s*\d+\.\s*/, ''))

const missionQuote = computed(() => {
  const raw = doc.value.sections?.[0]?.body || ''
  const [first] = raw.split(/\n\s*\n/)
  return cleanUiDashes((first || raw).replace(/\*\*/g, '').trim())
})
const missionRest = computed(() => {
  const raw = doc.value.sections?.[0]?.body || ''
  const parts = raw.split(/\n\s*\n/)
  return parts.slice(1).join('\n\n').trim()
})

useSeoMeta({
  title: () => doc.value.seo_title,
  description: () => doc.value.seo_description,
  ogTitle: () => doc.value.seo_title,
  ogDescription: () => doc.value.seo_description,
  ogUrl: () => canonicalUrl('/gioi-thieu'),
  twitterCard: 'summary_large_image',
})

// Schema.org unified @graph: '@type': 'AboutPage'
// §1.6: areaServed: ['Vĩnh Long'] (một tỉnh sau sáp nhập 7-2025)
const aboutJsonLd = computed(() => buildAboutPageSchemaGraph({
  title: doc.value.seo_title,
  description: doc.value.seo_description,
  updatedDate: doc.value.updated_date,
}))

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/gioi-thieu') }],
  script: [
    { key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(aboutJsonLd) },
  ],
}))
</script>

<style src="~/assets/css/legal.css"></style>
<style scoped>
.legal-page.about-page {
  max-width: var(--maxw);
  margin: 0 auto;
  padding: var(--space-6) var(--container-pad) var(--space-12);
}

.brand-masthead.about-masthead {
  margin-inline: 0;
  padding: clamp(var(--space-5), 3vw, var(--space-8));
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  box-shadow: none;
}

.bm-inner {
  max-width: var(--measure-read);
}

.about-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--space-8);
  align-items: start;
}

@media (min-width: 960px) {
  .about-layout {
    grid-template-columns: 260px minmax(0, 1fr);
    gap: var(--space-10);
  }
  .about-rail {
    position: sticky;
    top: calc(var(--shell-public-header-height, 68px) + var(--space-4));
  }
}

.legal-updated {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
  margin: 0 0 var(--space-3);
  font-variant-numeric: tabular-nums;
}

.about-toc {
  display: flex;
  flex-direction: column;
  border-block-start: 1px solid var(--color-border);
}

.about-toc-link {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-height: 44px;
  padding: var(--space-2) 0;
  border-block-end: 1px solid var(--color-border);
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  color: var(--color-text-muted);
  text-decoration: none;
  transition: color .2s var(--ease-ui, ease);
}

.about-toc-link:hover {
  color: var(--color-action);
  text-decoration: none;
}

.about-toc-link:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  border-radius: var(--radius-control);
}

.about-toc-num {
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  font-variant-numeric: tabular-nums;
  color: var(--color-brand);
  flex-shrink: 0;
}

.about-main {
  min-width: 0;
  max-width: var(--measure-read);
}

.about-intro {
  margin-bottom: var(--space-8);
}

.about-section {
  display: flex;
  align-items: flex-start;
  gap: var(--space-5);
  margin: var(--space-6) 0 0;
  padding: var(--space-5) 0 0;
  border-block-start: 1px solid var(--color-border);
}

.about-section h2 {
  font-family: var(--font-sans);
  font-size: var(--text-lg);
  margin: 0 0 var(--space-3);
}

.highlight-badge {
  background: transparent;
  border-block-start: 1.5px solid var(--color-brand);
  padding: var(--space-5) 0 0;
  margin-top: var(--space-6);
}

.mission-section {
  border-block-start: 2px solid var(--color-action);
  background: transparent;
}

.about-mission-quote {
  font-family: var(--font-sans);
  font-style: normal;
  font-size: clamp(1.15rem, 1rem + 0.6vw, 1.4rem);
  line-height: var(--leading-snug);
  font-weight: var(--weight-semibold);
  border-block: 0;
  border-inline-start: 2px solid var(--color-brand);
  padding: var(--space-2) 0 var(--space-2) var(--space-5);
  margin: var(--space-4) 0 var(--space-5);
}

.about-mission-quote :deep(cite) {
  font-style: normal;
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  margin-top: var(--space-2);
}

.noncommercial-section :deep(.legal-body > p:first-child) {
  font-weight: var(--weight-semibold);
  color: var(--color-brand);
}

.noncommercial-section :deep(.legal-body ul) {
  list-style: none;
  padding-inline-start: 0;
}

.noncommercial-section :deep(.legal-body li) {
  position: relative;
  padding-inline-start: var(--space-6);
}

.noncommercial-section :deep(.legal-body li)::before {
  content: '';
  position: absolute;
  inset-inline-start: 0.25em;
  top: 0.42em;
  width: 0.3em;
  height: 0.58em;
  border: 0 solid var(--color-action);
  border-inline-end-width: 2px;
  border-block-end-width: 2px;
  transform: rotate(45deg);
}

.editors-infobox {
  margin: var(--space-8) 0;
  padding: var(--space-6) 0;
  background: transparent;
  border: 0;
  border-block-start: 2px solid var(--color-brand);
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
  box-shadow: none;
}

.editors-infobox h2 {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-family: var(--font-sans);
  font-size: var(--text-xl);
  font-weight: var(--weight-bold);
  color: var(--color-text);
  margin: 0 0 var(--space-4);
  padding-bottom: var(--space-3);
  border-bottom: 1px solid var(--color-border);
}

.editors-infobox h3 {
  font-family: var(--font-sans);
  font-size: var(--text-base);
  font-weight: var(--weight-semibold);
  color: var(--color-text);
  margin: var(--space-5) 0 var(--space-2);
}

.editors-infobox .legal-body p {
  font-size: var(--text-sm);
  line-height: var(--leading-relaxed);
}

.editors-infobox .legal-body ul {
  margin: var(--space-2) 0 var(--space-4);
  padding-inline-start: var(--space-5);
}

.editors-infobox .legal-body li {
  margin: var(--space-2) 0;
  font-size: var(--text-sm);
}

.editors-infobox .legal-body code {
  font-family: var(--font-mono);
  font-size: 0.85em;
  background: var(--color-surface-subtle);
  padding: 1px 4px;
  border-radius: var(--radius-control);
}

.about-cta {
  display: flex;
  gap: var(--space-3);
  justify-content: flex-start;
  flex-wrap: wrap;
  padding-bottom: var(--space-4);
}

.about-cta .btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: none;
  transition: background-color .2s var(--ease-ui, ease), border-color .2s var(--ease-ui, ease);
}

.about-cta .btn-primary {
  background: var(--color-action);
  color: var(--color-on-action);
}

.about-cta .btn-primary:hover:not(:disabled) {
  background: var(--color-action-hover);
  box-shadow: none;
}

.about-cta .btn:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.legal-page :deep(p) {
  font-size: var(--text-sm);
}

.about-intro :deep(p) {
  font-size: inherit;
  color: inherit;
}

@media (max-width: 600px) {
  .about-section {
    flex-direction: column;
    gap: var(--space-2);
  }
}
</style>
