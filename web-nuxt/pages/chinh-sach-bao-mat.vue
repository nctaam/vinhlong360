<template>
  <section class="legal-page about-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Chính sách bảo mật' }]" :json-ld="true" />

    <section class="brand-masthead about-masthead">
      <div class="bm-inner">
        <div class="bm-header-seal">
          <h1>{{ doc.title }}</h1>
          <SourceMark tier="official" />
        </div>
        <p class="bm-sub">{{ cleanLegalText(doc.seo_description) }}</p>
      </div>
    </section>

    <div class="legal-layout">
      <aside class="legal-aside" aria-label="Thông tin và mục lục chính sách">
        <section class="legal-metadata" aria-label="Thông tin kiểm soát chính sách">
          <dl>
            <div><dt>Phiên bản</dt><dd>{{ doc.policyVersion }}</dd></div>
            <div><dt>Cập nhật</dt><dd>{{ doc.updatedDate }}</dd></div>
            <div><dt>Đầu mối</dt><dd>{{ doc.owner }}</dd></div>
            <div><dt>Liên hệ</dt><dd><NuxtLink to="/lien-he" class="legal-contact-link">Liên hệ (mục “Dữ liệu cá nhân”)</NuxtLink></dd></div>
          </dl>
        </section>

        <nav class="legal-toc" aria-label="Mục lục chính sách bảo mật">
          <a v-for="(s, i) in doc.sections" :key="i" :href="`#legal-section-${i + 1}`" class="legal-toc-link">
            {{ String(i + 1).padStart(2, '0') }}. {{ stripNum(s.heading) }}
          </a>
        </nav>
      </aside>

      <div class="legal-main">
        <div class="legal-body editorial-body drop-cap" v-html="introHtml"></div>

        <section
          v-for="(s, i) in doc.sections"
          :key="i"
          :id="`legal-section-${i + 1}`"
          class="legal-section sediment-head"
        >
          <span class="about-section-num" aria-hidden="true">{{ String(i + 1).padStart(2, '0') }}</span>
          <div class="about-section-content">
            <h2>{{ stripNum(s.heading) }}</h2>
            <div class="legal-body editorial-body" v-html="renderLegalBody(s.body)"></div>
          </div>
        </section>

        <section class="legal-disclosure" aria-labelledby="cookie-inventory-title">
          <h2 id="cookie-inventory-title">Cookie và kiểm soát</h2>
          <p class="legal-disclosure-lead">Cookie cần thiết giúp đăng nhập và bảo vệ biểu mẫu. Cookie tùy chọn chỉ lưu khi bạn chọn và có thể xóa trong cài đặt.</p>
          <div class="legal-table-wrap" role="region" tabindex="0" aria-label="Bảng danh mục cookie và kiểm soát">
            <table class="legal-cookie-table" aria-label="Danh mục cookie và kiểm soát">
              <thead><tr><th scope="col">Tên và vai trò</th><th scope="col">Chủ quản và mục đích</th><th scope="col">Thời hạn</th><th scope="col">Bảo vệ</th><th scope="col">Kiểm soát và xóa</th><th scope="col">Lưu giữ</th></tr></thead>
              <tbody>
                <tr v-for="cookie in doc.cookieInventory" :key="cookie.name" :data-runtime-role="cookie.runtimeRole">
                  <th scope="row">{{ cookie.name }}<br><small>{{ cookie.runtimeRole === 'issued' ? 'Đang sử dụng' : 'Tương thích phiên cũ' }}</small></th>
                  <td><strong>{{ cookie.owner }}</strong><br>{{ cookie.purpose }}</td>
                  <td>{{ formatCookieExpiry(cookie.expiry) }}<br><small>{{ cookie.expiryDecision || 'Theo cấu hình hiện hành.' }}</small></td>
                  <td>Chỉ gửi trong cùng trang · {{ cookie.secure === 'production-only' || cookie.secure ? 'Truyền qua kết nối mã hóa HTTPS' : 'Kết nối thông thường' }} · {{ cookie.httpOnly ? 'Trình duyệt không đọc trực tiếp' : 'Hỗ trợ xác thực biểu mẫu' }}</td>
                  <td>{{ cookie.consentControl }}<br><small>Xóa: {{ cookie.deletion.mechanism || 'Gỡ tự động khi đăng xuất hoặc xóa trong trình duyệt.' }}</small></td>
                  <td>{{ cookie.retention }}<br><small>{{ cookie.deprecation || 'Không có lịch ngừng dùng riêng.' }}</small></td>
                </tr>
              </tbody>
            </table>
          </div>
          <h3>Lịch sử thay đổi</h3>
          <ol class="legal-history">
            <li v-for="change in doc.changeHistory" :key="`${change.version}-${change.date}`"><strong>{{ change.version }} · {{ change.date }}</strong>: {{ change.summary }}</li>
          </ol>
        </section>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { mdLite } from '~/utils/mdLite'
import type { LegalDoc } from '~/lib/legalMerge'
import { mergeLegalDoc } from '~/lib/legalMerge'
import { LEGAL_PRIVACY } from '~/utils/legalContent'

const { get } = useSiteSettings()
const { data: legalData } = await useFetch<{ privacy?: LegalDoc }>(
  '/data/legal-content.json',
  { key: 'legal-content', default: () => ({}) },
)
const doc = computed(() => mergeLegalDoc(get('legal.privacy', {}), legalData.value?.privacy ?? LEGAL_PRIVACY))

function cleanLegalText(text?: string) {
  return (text || '')
    .replace(/\*\*\s+[—–]\s+/g, '**: ')
    .replace(/\s+[—–]\s+/g, ', ')
}

function formatCookieExpiry(expiry?: string) {
  return (expiry || '').replace(/\s*\(SESSION_EXPIRE_DAYS\)/g, '')
}

const introHtml = computed(() => mdLite(cleanLegalText(doc.value.intro)))
const renderLegalBody = (body?: string) => mdLite(cleanLegalText(body))
const stripNum = (h: string) => cleanLegalText((h || '').replace(/^\s*\d+\.\s*/, ''))

// Schema graph unified with '@type': 'WebPage' and Privacy Policy FAQs
const privacySchema = computed(() =>
  omitGraphFaq(buildPrivacyPolicySchemaGraph({
    title: doc.value.title,
    description: doc.value.seo_description,
  })),
)

useSeoMeta({
  title: () => doc.value.seo_title,
  description: () => doc.value.seo_description,
  ogTitle: () => doc.value.seo_title,
  ogDescription: () => doc.value.seo_description,
  ogUrl: () => canonicalUrl('/chinh-sach-bao-mat'),
  twitterCard: 'summary_large_image',
})

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/chinh-sach-bao-mat') }],
  script: [
    { key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(privacySchema.value) },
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

.legal-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--space-8);
  align-items: start;
}

@media (min-width: 960px) {
  .legal-layout {
    grid-template-columns: 280px minmax(0, 1fr);
    gap: var(--space-10);
  }
  .legal-aside {
    position: sticky;
    top: calc(var(--shell-public-header-height, 68px) + var(--space-4));
  }
}

.legal-metadata {
  margin: 0 0 var(--space-5);
  padding: var(--space-4);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  background: var(--color-surface);
  box-shadow: none;
}

.legal-metadata dl {
  grid-template-columns: minmax(0, 1fr);
  gap: var(--space-3);
}

.legal-metadata dd {
  font-variant-numeric: tabular-nums;
}

.legal-toc {
  margin: 0;
  padding: 0;
  border-block: 1px solid var(--color-border);
}

.legal-toc-link {
  min-height: 44px;
  padding: var(--space-2) 0;
}

.legal-toc-link + .legal-toc-link {
  border-block-start: 1px solid var(--color-border);
}

.legal-main {
  min-width: 0;
}

.legal-section {
  max-width: var(--measure-read);
}

.legal-section h2,
.legal-disclosure h2,
.legal-disclosure h3,
.brand-masthead h1 {
  font-family: var(--font-sans);
}

.legal-section h2 {
  border-bottom: 1px solid var(--color-border);
}

.legal-disclosure {
  margin: var(--space-10) 0 0;
  padding-top: var(--space-6);
  border-top: 1px solid var(--color-border);
}

.legal-disclosure-lead,
.legal-history {
  max-width: var(--measure-read);
}

.legal-table-wrap {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  background: var(--color-surface);
  box-shadow: none;
}

.legal-cookie-table thead th,
.legal-cookie-table tbody tr:not(:last-child) :is(th, td) {
  border-bottom: 1px solid var(--color-border);
}

.legal-contact-link {
  color: var(--color-action);
  text-decoration: underline;
  text-underline-offset: 3px;
}
.legal-contact-link:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  border-radius: var(--radius-control);
}
</style>
