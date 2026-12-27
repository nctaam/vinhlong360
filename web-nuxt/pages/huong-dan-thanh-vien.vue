<template>
  <section class="guide-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Cộng đồng', to: '/cong-dong' }, { label: 'Hướng dẫn thành viên' }]" :json-ld="true" />

    <header class="guide-hero">
      <span class="guide-hero-icon" aria-hidden="true"><IconLine name="award" /></span>
      <div class="guide-hero-copy">
        <h1>Hướng dẫn thành viên</h1>
        <p>Tìm hiểu hệ thống cấp bậc, điểm danh tiếng và huy hiệu trên Vĩnh Long 360.</p>
      </div>
    </header>

    <!-- Levels -->
    <section class="guide-section sediment-head">
      <h2>Hệ thống cấp bậc</h2>
      <p class="guide-intro editorial-body">Cấp bậc phản ánh mức độ đóng góp tổng thể của bạn. Điểm được tính từ nhiều hoạt động, không thể đạt cấp cao chỉ bằng một loại đóng góp duy nhất.</p>
      <div class="level-grid">
        <div v-for="lv in levels" :key="lv.level" class="level-card" :class="`level-${lv.level}`">
          <span class="lv-icon" aria-hidden="true"><IconLine :name="lv.icon" /></span>
          <div class="lv-info">
            <strong class="lv-name">{{ lv.label }}</strong>
            <span class="lv-req">{{ lv.req }}</span>
          </div>
          <span class="lv-tag">Cấp {{ lv.level }}</span>
        </div>
      </div>
    </section>

    <!-- Points -->
    <section class="guide-section sediment-head">
      <h2>Cách tính điểm danh tiếng</h2>
      <p class="guide-intro editorial-body">Điểm được tính tự động từ các đóng góp đã duyệt. Để tránh lạm phát, mỗi loại hoạt động có <strong>giới hạn tối đa</strong>: điểm giảm dần khi số lượng tăng lên.</p>
      <div class="points-table-wrap" role="region" aria-label="Bảng tính điểm danh tiếng" tabindex="0">
        <table class="points-table" aria-label="Bảng tính điểm danh tiếng">
          <thead>
            <tr>
              <th scope="col">Hoạt động</th>
              <th scope="col">Cách tính</th>
              <th scope="col">Tối đa</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="cat in categories" :key="cat.name">
              <td>
                <span class="cat-icon" aria-hidden="true"><IconLine :name="cat.icon" /></span>
                {{ cat.name }}
              </td>
              <td class="cat-formula">{{ cat.formula }}</td>
              <td class="cat-max">{{ cat.max }}</td>
            </tr>
          </tbody>
          <tfoot>
            <tr>
              <td colspan="2"><strong>Tổng tối đa lý thuyết</strong></td>
              <td class="cat-max"><strong>315</strong></td>
            </tr>
          </tfoot>
        </table>
      </div>
      <div class="guide-note">
        <strong>Ví dụ:</strong> Một thành viên có 8 đánh giá (40 điểm), 3 ảnh đính kèm (9 điểm), 12 người theo dõi (12 điểm), 4 địa điểm khác nhau (8 điểm) và 15 lượt thích (15 điểm) sẽ có <strong>{{ examplePoints }} điểm</strong>, đạt cấp <strong>{{ exampleLevel }}</strong>.
      </div>
    </section>

    <!-- Badges -->
    <section class="guide-section sediment-head">
      <h2>Huy hiệu</h2>
      <p class="guide-intro editorial-body">Huy hiệu ghi nhận thành tích cụ thể. Chúng được trao tự động khi bạn đạt đủ điều kiện.</p>
      <div class="badge-grid">
        <div v-for="b in badges" :key="b.id" class="badge-card">
          <span class="badge-icon" aria-hidden="true"><IconLine :name="b.icon" /></span>
          <div class="badge-info">
            <strong>{{ b.label }}</strong>
            <span class="badge-req">{{ b.req }}</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Tips -->
    <section class="guide-section sediment-head">
      <h2>Mẹo tăng điểm hiệu quả</h2>
      <div class="tips-list">
        <div v-for="(tip, i) in tips" :key="i" class="tip-item">
          <span class="tip-num" aria-hidden="true">{{ i + 1 }}</span>
          <div>
            <strong>{{ tip.title }}</strong>
            <p>{{ tip.desc }}</p>
          </div>
        </div>
      </div>
    </section>

  </section>
</template>

<script lang="ts">
const levels = [
  { level: 1, icon: 'sprout', label: 'Người mới', req: '0 đến 19 điểm' },
  { level: 2, icon: 'users', label: 'Người đóng góp', req: '20 đến 79 điểm' },
  { level: 3, icon: 'star', label: 'Đóng góp tích cực', req: '80 đến 199 điểm' },
  { level: 4, icon: 'award', label: 'Đại sứ', req: 'Từ 200 điểm trở lên' },
]

const categories = [
  { icon: 'pencil', name: 'Đánh giá', formula: '10 đầu ×5, 20 tiếp ×3, 20 tiếp ×1', max: 130 },
  { icon: 'file-text', name: 'Bài viết (không tính đánh giá)', formula: '15 đầu ×2, 15 tiếp ×1', max: 45 },
  { icon: 'camera', name: 'Ảnh đính kèm', formula: '10 đầu ×3, 10 tiếp ×1', max: 40 },
  { icon: 'users', name: 'Người theo dõi', formula: '20 đầu ×1', max: 20 },
  { icon: 'pin', name: 'Địa điểm khác nhau', formula: '10 đầu ×2, 10 tiếp ×1', max: 30 },
  { icon: 'heart', name: 'Lượt thích nhận được', formula: '50 đầu ×1', max: 50 },
]

const examplePoints = 40 + 0 + 9 + 12 + 8 + 15
const exampleLevel = examplePoints >= 200 ? 'Đại sứ' : examplePoints >= 80 ? 'Đóng góp tích cực' : examplePoints >= 20 ? 'Người đóng góp' : 'Người mới'

const badges = [
  { id: 'first_review', icon: 'pencil', label: 'Đánh giá đầu tiên', req: '1 đánh giá' },
  { id: 'reviewer_25', icon: 'star', label: 'Nhà phê bình', req: '25 đánh giá' },
  { id: 'photographer', icon: 'camera', label: 'Nhiếp ảnh cộng đồng', req: '10 bài có ảnh' },
  { id: 'explorer', icon: 'compass', label: 'Người khám phá', req: '10 địa điểm khác nhau' },
  { id: 'popular', icon: 'heart', label: 'Được yêu thích', req: '20 người theo dõi' },
  { id: 'quality', icon: 'trophy', label: 'Nội dung chất lượng', req: '50 lượt thích' },
  { id: 'allrounder', icon: 'award', label: 'Đa năng', req: 'Từ 3 địa điểm, 5 đánh giá và 3 ảnh trở lên' },
]

const tips = [
  { title: 'Đa dạng hóa đóng góp', desc: 'Điểm giảm dần khi tập trung một loại. Kết hợp đánh giá, ảnh và khám phá nhiều địa điểm để tăng nhanh nhất.' },
  { title: 'Viết đánh giá chất lượng', desc: 'Đánh giá mang lại nhiều điểm nhất (5 điểm/bài cho 10 bài đầu). Chia sẻ trải nghiệm thực tế, mẹo hay và lưu ý.' },
  { title: 'Đính kèm ảnh', desc: 'Ảnh vừa tăng điểm ảnh (3 điểm/bài), vừa giúp bài viết nhận nhiều lượt thích hơn.' },
  { title: 'Khám phá nhiều nơi', desc: 'Đánh giá ở nhiều địa điểm khác nhau thay vì lặp lại một chỗ; mỗi địa điểm mới mang thêm 2 điểm.' },
]
</script>

<script setup lang="ts">
// Schema graph unified with '@type': 'WebPage' and Member Guide FAQs
const guideSchema = computed(() => omitGraphFaq(buildMemberGuideSchemaGraph()))

useSeoMeta({
  title: 'Hướng dẫn thành viên: Hệ thống cấp bậc và điểm danh tiếng | Vĩnh Long 360',
  description: 'Tìm hiểu cách tính điểm danh tiếng, cấp bậc thành viên và huy hiệu trên cộng đồng Vĩnh Long 360.',
  ogTitle: 'Hướng dẫn thành viên | Vĩnh Long 360',
  ogDescription: 'Cách tính điểm danh tiếng, cấp bậc và huy hiệu trên Vĩnh Long 360.',
  ogUrl: () => canonicalUrl('/huong-dan-thanh-vien'),
  twitterCard: 'summary_large_image',
})
useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/huong-dan-thanh-vien') }],
  script: [{
    key: 'site-website-jsonld',
    type: 'application/ld+json',
    innerHTML: safeJsonLd(guideSchema.value),
  }],
}))
</script>

<style scoped>
.guide-page {
  max-width: var(--maxw);
  margin: 0 auto;
  padding: var(--space-6) var(--container-pad) var(--space-12);
}

.guide-hero {
  display: flex;
  align-items: flex-start;
  gap: var(--space-4);
  padding: var(--space-4) 0 var(--space-5);
  margin-bottom: var(--space-8);
  background: transparent;
  border-radius: 0;
  border: 0;
  border-block-end: 1px solid var(--color-border);
}

.guide-hero-icon {
  font-size: 1.75rem;
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--color-brand);
  margin-top: var(--space-1);
}

.guide-hero-copy {
  max-width: var(--measure-read);
  min-width: 0;
}

.guide-hero h1 {
  margin: 0 0 var(--space-1);
  font-family: var(--font-sans);
  font-size: clamp(1.5rem, 2.8vw, 2.15rem);
  font-weight: var(--weight-bold);
  line-height: 1.2;
  letter-spacing: var(--tracking-tight);
}

.guide-hero p {
  margin: 0;
  color: var(--color-text-muted);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
}

.guide-section {
  margin-bottom: var(--space-10);
}

.guide-section h2 {
  font-size: var(--text-xl);
  font-weight: var(--weight-bold);
  margin: 0 0 var(--space-2);
  padding-bottom: var(--space-2);
  border-bottom: 1px solid var(--color-border);
}

.guide-intro {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
  margin: 0 0 var(--space-5);
  line-height: var(--leading-relaxed);
  max-width: var(--measure-read);
}

/* Levels — Open Architectural 4-Tier Honor Strip */
.level-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  overflow: hidden;
  background: var(--color-surface);
}

.level-card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--space-2);
  padding: var(--space-4);
  border-radius: 0;
  border: 0;
  border-block-start: 2px solid var(--level-color, var(--color-brand));
  border-inline-start: 1px solid var(--color-border);
  background: transparent;
}

.level-card:first-child {
  border-inline-start: 0;
}

.lv-icon {
  font-size: 1.35rem;
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--level-color, var(--color-brand));
}

.lv-info {
  flex: 1;
  min-width: 0;
}

.lv-name {
  display: block;
  font-family: var(--font-sans);
  font-weight: var(--weight-semibold);
  color: var(--color-text);
}

.lv-req {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  font-variant-numeric: tabular-nums;
}

.lv-tag {
  font-family: var(--font-sans);
  font-style: normal;
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--level-color, var(--color-action));
  white-space: nowrap;
}

.level-1 { --level-color: var(--color-success); }
.level-2 { --level-color: var(--color-action); }
.level-3 { --level-color: var(--color-warning); }
.level-4 { --level-color: var(--color-brand); }

/* Points table */
.points-table-wrap {
  overflow-x: auto;
  margin-bottom: var(--space-4);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  background: var(--color-surface);
}

.points-table-wrap:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  border-radius: var(--radius-surface);
}

.points-table {
  width: 100%;
  border-collapse: collapse;
  font-size: var(--text-sm);
}

.points-table th {
  text-align: left;
  padding: var(--space-3) var(--space-4);
  font-weight: var(--weight-semibold);
  color: var(--color-text-muted);
  background: var(--color-surface-subtle);
  border-bottom: 1px solid var(--color-border);
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: .04em;
}

.points-table td {
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.points-table tbody tr:hover {
  background: var(--color-surface-subtle);
}

.cat-icon {
  margin-right: var(--space-2);
  display: inline-flex;
  align-items: center;
  vertical-align: middle;
  color: var(--color-action);
}

.cat-formula {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-variant-numeric: tabular-nums;
}

.cat-max {
  text-align: right;
  font-weight: var(--weight-semibold);
  font-variant-numeric: tabular-nums;
  color: var(--color-brand);
}

.points-table tfoot td {
  border-bottom: none;
  padding: var(--space-3) var(--space-4);
}

.guide-note {
  max-width: var(--measure-read);
  background: transparent;
  border-radius: 0;
  padding: var(--space-3) 0 var(--space-3) var(--space-4);
  font-size: var(--text-sm);
  color: var(--ink-secondary, var(--color-text));
  line-height: var(--leading-relaxed);
  border: 0;
  border-inline-start: 2px solid var(--color-material-amber);
}

/* Badges — Open Architectural Merit Ledger */
.badge-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 0 var(--space-6);
  counter-reset: badge-ledger;
  border-block-start: 1px solid var(--color-border);
}

.badge-card {
  display: flex;
  align-items: baseline;
  gap: var(--space-3);
  padding: var(--space-3h, 0.875rem) 0;
  border-radius: 0;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  background: transparent;
  counter-increment: badge-ledger;
}

.badge-card::before {
  content: counter(badge-ledger, decimal-leading-zero);
  font-family: var(--font-sans);
  font-style: normal;
  font-weight: var(--weight-semibold);
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  font-variant-numeric: tabular-nums;
  flex-shrink: 0;
}

.badge-icon {
  font-size: 1.15rem;
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--color-brand);
  transform: translateY(2px);
}

.badge-info {
  flex: 1;
  min-width: 0;
}

.badge-info strong {
  display: block;
  font-size: var(--text-sm);
  color: var(--color-text);
}

.badge-req {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}

/* Tips */
.tips-list {
  display: flex;
  flex-direction: column;
  gap: 0;
  max-width: var(--measure-read);
  border-block-start: 1px solid var(--color-border);
}

.tip-item {
  display: grid;
  grid-template-columns: 2.5rem minmax(0, 1fr);
  gap: var(--space-3);
  align-items: baseline;
  padding: var(--space-4) 0;
  border-radius: 0;
  background: transparent;
  border: 0;
  border-block-end: 1px solid var(--color-border);
}

.tip-num {
  display: inline-block;
  color: var(--color-brand);
  font-family: var(--font-sans);
  font-style: normal;
  font-size: var(--text-lg);
  font-weight: var(--weight-bold);
  font-variant-numeric: tabular-nums;
  line-height: 1;
}

.tip-item strong {
  display: block;
  margin-bottom: var(--space-1);
  font-family: var(--font-sans);
  color: var(--color-text);
}

.tip-item p {
  margin: 0;
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  line-height: var(--leading-relaxed);
}

@media (max-width: 820px) {
  .level-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .level-card:nth-child(3) {
    border-inline-start: 0;
  }
}

@media (max-width: 600px) {
  .guide-hero {
    flex-direction: column;
    text-align: left;
    padding: var(--space-4) 0;
  }
  .level-grid,
  .badge-grid {
    grid-template-columns: 1fr;
  }
  .level-card {
    border-inline-start: 0;
  }
  .points-table {
    font-size: var(--text-xs);
  }
}
</style>
