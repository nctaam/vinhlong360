<template>
  <div class="page contact-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Liên hệ' }]" :json-ld="true" />

    <section class="brand-masthead contact-masthead">
      <div class="bm-inner">
        <div class="bm-header-seal">
          <h1>{{ pc('hero_title') }}</h1>
          <SourceMark tier="official" />
        </div>
        <p class="bm-sub">{{ (pc('hero_subtitle') || '').replace(/\s*[—–]\s*/g, ': ') }}</p>
        <p class="bm-sla">Người thật đọc từng tin nhắn, không phải hệ thống tự động. Yêu cầu sửa thông tin có mã tra cứu và hạn cập nhật riêng.</p>
      </div>
    </section>

    <blockquote class="pull-quote contact-quote">
      Chúng tôi không bán tour. Chúng tôi giới thiệu vùng đất.
    </blockquote>

    <div class="contact-cards">
      <section v-if="isClaim" class="contact-card card-claim">
        <div class="card-icon" aria-hidden="true"><span class="card-icon-vector"><IconLine name="tag" /></span></div>
        <h2>Đăng ký quản lý trang</h2>
        <p>Bạn là chủ cơ sở kinh doanh, homestay, nhà vườn, hoặc điểm du lịch? Đăng ký để cập nhật thông tin, ảnh, giờ mở cửa và nhận đánh giá từ khách.</p>
        <div class="card-action">
          <a :href="`mailto:${claimEmail}?subject=${encodeURIComponent(claimSubject)}`" class="btn btn-primary"><IconLine name="message" /> Gửi email đăng ký</a>
        </div>
        <p class="card-note">Hoặc nhắn Zalo: <strong>{{ zaloName }}</strong></p>
      </section>

      <!-- Cổng tiếp nhận yêu cầu sửa thông tin -->
      <section class="contact-card card-correction card-correction--prominent">
        <div class="correction-card-header">
          <div class="card-icon" aria-hidden="true"><span class="card-icon-vector"><IconLine name="pencil" /></span></div>
          <span class="correction-status-label">Tiếp nhận &amp; kiểm chứng góp ý</span>
        </div>
        <h2>Sửa thông tin chưa đúng</h2>
        <p>Số điện thoại, địa chỉ, giờ mở cửa… hiển thị sai? Gửi yêu cầu có mã tra cứu để theo dõi từng bước và biết trước khi nào có cập nhật.</p>
        <p class="card-ombudsman-desc">Mọi đề xuất đính chính di tích, vị trí bản đồ, tiện ích du lịch và sản phẩm OCOP đều được kiểm tra nguồn trước khi cập nhật.</p>
        <div class="card-action correction-actions">
          <NuxtLink to="/yeu-cau/sua-thong-tin" class="btn btn-primary"><IconLine name="pencil" /> Gửi yêu cầu sửa thông tin</NuxtLink>
          <NuxtLink to="/yeu-cau/tra-cuu" class="btn btn-outline"><IconLine name="tag" /> Tra cứu tiến độ bằng mã biên nhận</NuxtLink>
        </div>
      </section>

      <section class="contact-card card-general">
        <div class="card-icon" aria-hidden="true"><span class="card-icon-vector"><IconLine name="message" /></span></div>
        <h2>Gửi yêu cầu khác</h2>
        <p>Dữ liệu cá nhân, khiếu nại bản quyền, hoặc việc chưa có kênh riêng. Khiếu nại nội dung và khôi phục tài khoản hiện xử lý qua email, chưa có trang theo dõi trực tuyến.</p>
        <div class="card-action">
          <a :href="`mailto:${contactEmail}`" class="btn btn-primary"><IconLine name="message" /> {{ contactEmail }}</a>
        </div>
      </section>

      <section class="contact-card card-partner">
        <div class="card-icon" aria-hidden="true"><span class="card-icon-vector"><IconLine name="users" /></span></div>
        <h2>Hợp tác quảng bá</h2>
        <p>Đối tác du lịch, OCOP, cơ quan địa phương muốn giới thiệu sản phẩm, điểm đến trên vinhlong360.</p>
        <div class="card-action">
          <a :href="`mailto:${contactEmail}?subject=Hợp tác quảng bá`" class="btn btn-outline"><IconLine name="message" /> Liên hệ hợp tác</a>
        </div>
      </section>

      <section class="contact-card card-report">
        <div class="card-icon" aria-hidden="true"><span class="card-icon-vector"><IconLine name="flag" /></span></div>
        <h2>Báo cáo vi phạm</h2>
        <p>Dùng nút <strong>Báo cáo</strong> ngay trên mỗi bài đăng hoặc bình luận. Đội kiểm duyệt xem xét theo thứ tự tiếp nhận.</p>
      </section>

      <section class="contact-card card-privacy">
        <div class="card-icon" aria-hidden="true"><span class="card-icon-vector"><IconLine name="shield-check" /></span></div>
        <h2>Dữ liệu cá nhân</h2>
        <p>Theo <NuxtLink to="/chinh-sach-bao-mat">Chính sách bảo mật</NuxtLink>: truy cập/chỉnh sửa (10 ngày), rút đồng ý (15 ngày), xoá dữ liệu ({{ accountErasureDeadlineDays }} ngày). Bạn cũng có thể tự xoá tài khoản trong phần tài khoản.</p>
      </section>
    </div>

  </div>
</template>

<script setup lang="ts">
import privacyPolicy from '#privacy-policy'

const accountErasureDeadlineDays = privacyPolicy.accountErasureDeadlineDays
const { get: ss } = useSiteSettings()
const { f: pc } = usePageContent('lien_he')
const contactEmail = computed(() => ss('contact.email', 'lienhe@vinhlong360.vn'))
const claimEmail = computed(() => ss('contact.claim_email', 'lienhe@vinhlong360.vn'))
const zaloName = computed(() => ss('contact.zalo', 'vinhlong360'))

const route = useRoute()
const isClaim = computed(() => route.query.ref === 'claim')
const claimEntity = computed(() => {
  if (!route.query.entity) return ''
  const raw = decodeURIComponent(String(route.query.entity)).slice(0, 200)
  return /^[a-z][a-z0-9+\-.]*:/i.test(raw) ? '' : raw
})
const claimSubject = computed(() => {
  const base = 'Đăng ký quản lý trang'
  return claimEntity.value ? `${base}: ${claimEntity.value}` : base
})

useSeoMeta({
  title: () => pc('seo_title'),
  description: () => pc('seo_description'),
  ogTitle: () => pc('og_title'),
  ogDescription: () => pc('og_description'),
  ogUrl: () => canonicalUrl('/lien-he'),
  twitterCard: 'summary_large_image',
})

// Schema.org unified @graph: '@type': 'ContactPage'
const contactJsonLd = computed(() => buildContactPageSchemaGraph({
  title: pc('seo_title'),
  description: pc('seo_description'),
  email: contactEmail.value,
  claimEmail: claimEmail.value,
}))

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/lien-he') }],
  script: [
    { key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(contactJsonLd.value) },
  ],
}))
</script>

<style src="~/assets/css/legal.css"></style>
<style scoped>
.contact-page {
  max-width: var(--maxw);
  margin: 0 auto;
  padding: var(--space-6) var(--container-pad) var(--space-12);
}

.brand-masthead.contact-masthead {
  margin-inline: 0;
  padding: clamp(var(--space-5), 3vw, var(--space-8));
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  box-shadow: none;
}

.bm-inner {
  max-width: var(--measure-read);
}

.bm-sla {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  font-family: var(--font-sans);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--color-action);
  margin: 0;
  line-height: var(--leading-normal);
}

.contact-quote {
  max-width: var(--measure-read);
  margin: 0 0 var(--space-8);
  padding: var(--space-2) 0 var(--space-2) var(--space-5);
  border-block: 0;
  border-inline-start: 2px solid var(--color-brand);
  font-family: var(--font-sans);
  font-style: normal;
  font-size: clamp(1.15rem, 1rem + 0.6vw, 1.45rem);
  font-weight: var(--weight-semibold);
  line-height: var(--leading-snug);
}

.contact-cards {
  display: flex;
  flex-direction: column;
  gap: var(--space-5);
  counter-reset: contact-channel;
}

/* Wave 9: Open Architectural Contact Ledger — unboxed from 4-sided cards */
.contact-card {
  counter-increment: contact-channel;
  background: transparent;
  border: 0;
  border-block-start: 1px solid var(--color-border);
  border-radius: 0;
  padding: var(--space-5) 0 var(--space-3);
  box-shadow: none;
  transition: border-color .2s var(--ease-ui, ease);
}

.contact-card::before {
  content: "KÊNH " counter(contact-channel, decimal-leading-zero);
  display: block;
  margin-bottom: var(--space-2);
  font-family: var(--font-sans);
  font-style: normal;
  font-weight: var(--weight-semibold);
  font-size: var(--text-2xs);
  letter-spacing: var(--tracking-caps);
  color: var(--color-text-muted);
}

.contact-card:hover {
  border-block-start-color: var(--color-brand);
}

.card-report,
.card-privacy {
  cursor: default;
}

.card-report:hover,
.card-privacy:hover {
  border-block-start-color: var(--color-border);
}

.card-icon {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--space-10, 40px);
  height: var(--space-10, 40px);
  border-radius: var(--radius-control);
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  margin-bottom: var(--space-3);
  transition: border-color .2s var(--ease-ui, ease);
}

.card-icon-vector {
  display: inline-flex;
  font-size: 1.2rem;
  color: var(--color-action);
  transition: color .2s var(--ease-ui, ease);
}

.contact-card:hover .card-icon {
  border-color: var(--color-action);
}

.card-report:hover .card-icon,
.card-privacy:hover .card-icon {
  border-color: var(--color-border);
}

.contact-card h2 {
  font-family: var(--font-sans);
  font-size: var(--text-lg);
  font-weight: var(--weight-semibold);
  margin: 0 0 var(--space-2);
}

.contact-card p {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
  line-height: var(--leading-relaxed);
  margin: 0 0 var(--space-3);
  max-width: var(--measure-read);
}

.contact-card p:last-child {
  margin-bottom: 0;
}

.card-action {
  margin: var(--space-4) 0 var(--space-3);
}

.card-action .btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  box-shadow: none;
  transition: background-color .2s var(--ease-ui, ease), border-color .2s var(--ease-ui, ease);
}

.card-action .btn-primary {
  background: var(--color-action);
  color: var(--color-on-action);
}

.card-action .btn-primary:hover:not(:disabled) {
  background: var(--color-action-hover);
  box-shadow: none;
}

.contact-card .card-note {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  margin: var(--space-2) 0 0;
}

.card-claim {
  border-block-start-color: var(--color-action);
  border-block-start-width: 2px;
  background: transparent;
}

.card-correction--prominent {
  border-block-start-color: var(--color-brand);
  border-block-start-width: 2px;
  background: transparent;
  box-shadow: none;
}

.correction-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  margin-bottom: var(--space-3);
  flex-wrap: wrap;
}

.correction-card-header .card-icon {
  margin-bottom: 0;
}

.correction-status-label {
  font-family: var(--font-sans);
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  color: var(--color-text-muted);
}

.card-ombudsman-desc {
  font-size: var(--text-xs);
  color: var(--ink-secondary);
  line-height: var(--leading-snug);
  margin-bottom: var(--space-3);
}

.correction-actions {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  flex-wrap: wrap;
}

.contact-card .card-note a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
}

@media (min-width: 720px) {
  .contact-cards {
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: var(--space-6);
  }
  .card-claim,
  .card-correction {
    grid-column: 1 / -1;
  }
  .card-general,
  .card-partner,
  .card-report,
  .card-privacy {
    grid-column: span 3;
  }
}

@media (max-width: 600px) {
  .brand-masthead.contact-masthead {
    flex-direction: column;
    align-items: stretch;
    text-align: left;
    padding: var(--space-5);
  }
  .bm-inner {
    max-width: none;
  }
}

.contact-card a:focus-visible,
.card-action .btn:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  border-radius: var(--radius-control);
}
</style>
