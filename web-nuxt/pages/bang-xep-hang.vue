<template>
  <section class="page bxh-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Cộng đồng', to: '/cong-dong' }, { label: 'Bảng xếp hạng' }]" :json-ld="true" />
    <header class="bxh-head">
      <h1 class="bxh-h1">Thành viên tích cực</h1>
      <p>Xếp hạng theo điểm đóng góp từ đánh giá, bài viết, ảnh và lượt theo dõi. <NuxtLink to="/huong-dan-thanh-vien" class="bxh-guide-link">Cách tính điểm?</NuxtLink></p>
    </header>

    <div class="bxh-filters">
      <input id="bxh-search" name="bxh-search" v-model="q" type="search" enterkeyhint="search" autocomplete="off" placeholder="Tìm thành viên…" aria-label="Tìm thành viên" class="bxh-search" />
      <div class="bxh-filter-groups">
        <div class="bxh-filter-group">
          <span class="bxh-filter-label">Thời gian</span>
          <FilterChips :filters="periodFilters" :model-value="[period]" single-select aria-label="Lọc theo thời gian"
            @update:model-value="v => period = ((v[0] as any) || 'all')" />
        </div>
        <span class="bxh-filter-divider" aria-hidden="true"></span>
        <div class="bxh-filter-group">
          <span class="bxh-filter-label">Hạng mục</span>
          <FilterChips :filters="categoryFilters" :model-value="[category]" single-select aria-label="Lọc theo hạng mục"
            @update:model-value="v => category = ((v[0] as any) || 'total')" />
        </div>
      </div>
    </div>
    <div v-if="selfEntry" class="bxh-self">
      Hạng của bạn: <strong>#{{ selfEntry.rank }}</strong> · {{ selfEntry.points }} điểm
    </div>

    <SkeletonList v-if="pending" :count="6" />

    <EmptyState
      v-else-if="fetchFailed && !leaders.length"
      icon-name="trophy" title="Không thể tải bảng xếp hạng"
      message="Dữ liệu xếp hạng tạm thời chưa khả dụng. Vui lòng thử lại sau."
    >
      <template #actions>
        <button type="button" class="btn btn-outline btn-sm" @click="refreshNuxtData('leaderboard')">Thử lại</button>
      </template>
    </EmptyState>

    <EmptyState
      v-else-if="!leaders.length && q.trim()"
      icon-name="search" title="Không tìm thấy thành viên"
      :message="`Không có thành viên nào khớp với từ khóa “${q.trim()}”.`"
    >
      <template #actions>
        <button type="button" class="btn btn-outline btn-sm" @click="q = ''">
          <IconLine name="repeat" class="icon-inline" /> Xóa tìm kiếm
        </button>
      </template>
    </EmptyState>

    <EmptyState
      v-else-if="!leaders.length"
      icon-name="trophy" title="Chưa có dữ liệu xếp hạng"
      message="Chia sẻ và đánh giá địa điểm để xuất hiện trong bảng xếp hạng."
    >
      <template #actions>
        <NuxtLink to="/cong-dong" class="btn btn-primary btn-sm">Tham gia cộng đồng</NuxtLink>
      </template>
    </EmptyState>

    <template v-else>
      <!-- Bục vinh danh — top 3, biên tập chứ không phải leaderboard game hoá -->
      <ol v-if="podium.length" class="bxh-podium podium-pedestal" :style="{ '--podium-count': podium.length }" aria-label="Ba thành viên tích cực nhất">
        <li v-for="m in podium" :key="m.id" class="podium-card reveal" :class="`podium-${m.rank}`">
          <NuxtLink :to="userPath(m.username || m.id)" class="podium-link">
            <span class="podium-rank" aria-hidden="true">{{ m.rank }}</span>
            <div class="podium-avatar-ring">
              <span class="avatar podium-avatar">{{ (m.display_name || '?').charAt(0).toUpperCase() }}</span>
            </div>
            <span class="podium-name">{{ m.display_name }}</span>
            <span class="podium-level"><IconLine :name="levelIcon(m.level)" aria-hidden="true" /> {{ m.level_label }}</span>
            <span class="podium-points">{{ m.points }}<small>điểm</small></span>
            <span class="podium-quote">{{ podiumQuote(m) }}</span>
          </NuxtLink>
        </li>
      </ol>

      <ol class="bxh-list" :aria-label="podium.length ? 'Hạng 4 trở đi' : 'Bảng xếp hạng'">
        <li v-for="m in rest" :key="m.id" class="bxh-item" :class="{ 'is-self': m.id === currentUser?.id }">
          <NuxtLink :to="userPath(m.username || m.id)" class="bxh-row">
            <span class="bxh-rank" :class="`bxh-rank-${m.rank}`">{{ m.rank }}</span>
            <span class="avatar bxh-avatar">{{ (m.display_name || '?').charAt(0).toUpperCase() }}</span>
            <span class="bxh-main">
              <span class="bxh-name">{{ m.display_name }}</span>
              <span class="bxh-meta">
                <span class="bxh-level"><IconLine :name="levelIcon(m.level)" aria-hidden="true" /> {{ m.level_label }}</span>
                <span class="bxh-sub">{{ m.reviews }} đánh giá · {{ m.posts }} bài</span>
              </span>
            </span>
            <span class="bxh-points">{{ m.points }}<small>điểm</small></span>
          </NuxtLink>
        </li>
      </ol>
    </template>

    <!-- 4 Tiers of Honor: Bốn cấp bậc danh dự cộng đồng (placed below rankings) -->
    <div class="honor-tiers-strip" role="region" aria-label="Bốn cấp bậc danh dự cộng đồng">
      <div class="honor-tier-item tier-1">
        <span class="tier-badge"><IconLine name="sprout" aria-hidden="true" /> Người mới</span>
        <span class="tier-range">0 đến 19 điểm</span>
      </div>
      <div class="honor-tier-item tier-2">
        <span class="tier-badge"><IconLine name="users" aria-hidden="true" /> Người đóng góp</span>
        <span class="tier-range">20 đến 79 điểm</span>
      </div>
      <div class="honor-tier-item tier-3">
        <span class="tier-badge"><IconLine name="award" aria-hidden="true" /> Đóng góp tích cực</span>
        <span class="tier-range">80 đến 199 điểm</span>
      </div>
      <div class="honor-tier-item tier-4">
        <span class="tier-badge"><IconLine name="trophy" aria-hidden="true" /> Đại sứ</span>
        <span class="tier-range">Từ 200 điểm trở lên</span>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
const period = ref<'7d' | '30d' | 'all'>('all')
const category = ref<'total' | 'posts' | 'reviews' | 'photos'>('total')
const q = ref('')
const { user: currentUser } = useAuth()

const periodFilters = [
  { key: 'all', label: 'Tất cả' },
  { key: '30d', label: 'Tháng này' },
  { key: '7d', label: 'Tuần này' },
]
const categoryFilters = [
  { key: 'total', label: 'Tổng hợp' },
  { key: 'reviews', label: 'Đánh giá' },
  { key: 'posts', label: 'Bài viết' },
  { key: 'photos', label: 'Ảnh' },
]
const { data, pending, refresh } = await useAsyncData('leaderboard',
  () => apiFetch<any>(`/api/community/leaderboard?limit=50&period=${period.value}&category=${category.value}&q=${encodeURIComponent(q.value)}`)
    .catch(() => ({ leaders: [], self: null, failed: true })),
  { watch: [period, category] })
const fetchFailed = computed(() => data.value?.failed === true)

const { debounced: debouncedRefresh } = useDebounce(() => refresh(), 350)
watch(q, () => debouncedRefresh())

// Danh sách gốc giữ nguyên thứ tự/dữ liệu từ API — chỉ thêm field `rank` hiển thị
// và cắt lát top-3 cho bục vinh danh. Không đổi logic xếp hạng, không gọi thêm API.
const leaders = computed(() => (data.value?.leaders || []).map((m: any, i: number) => ({ ...m, rank: i + 1 })))
const podium = computed(() => leaders.value.slice(0, 3))
const rest = computed(() => leaders.value.slice(3))
const selfEntry = computed(() => data.value?.self || null)

// Trích dẫn tự động cho bục vinh danh — dựng từ số liệu sẵn có (đóng góp nổi bật
// nhất), không cần field backend mới. Giọng biên tập, không phải liệt kê KPI.
function podiumQuote(m: any): string {
  const reviews = m.reviews || 0
  const posts = m.posts || 0
  if (reviews && posts) return `${reviews} đánh giá, ${posts} bài viết, đóng góp đều tay`
  if (reviews) return `${reviews} đánh giá để lại cho cộng đồng`
  if (posts) return `${posts} bài viết chia sẻ với cộng đồng`
  return `${m.points || 0} điểm danh tiếng tích lũy`
}

useSeoMeta({
  title: 'Thành viên tích cực | Bảng xếp hạng | Vĩnh Long 360',
  description: 'Bảng xếp hạng thành viên đóng góp tích cực nhất cộng đồng Vĩnh Long 360: đánh giá, bài viết, ảnh và lượt theo dõi.',
  ogTitle: 'Bảng xếp hạng | Vĩnh Long 360',
  ogDescription: 'Thành viên đóng góp tích cực nhất cộng đồng Vĩnh Long 360.',
  ogUrl: () => canonicalUrl('/bang-xep-hang'),
  twitterCard: 'summary_large_image',
})

// Schema graph unified with '@type': 'CollectionPage' and Top Members ItemList
const leaderboardSchema = computed(() =>
  omitGraphFaq(buildLeaderboardSchemaGraph({
    totalCount: leaders.value.length,
    podium: podium.value,
  }))
)

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/bang-xep-hang') }],
  script: [
    { key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(leaderboardSchema.value) },
  ],
}))
</script>

<style scoped>
.bxh-page { max-width: var(--maxw); margin: 0 auto; }
.bxh-head {
  padding-block: var(--space-4) var(--space-3);
  border-bottom: 1px solid var(--color-border);
  margin-bottom: var(--space-5);
}
.bxh-head h1 {
  margin: 0 0 var(--space-2);
  font-family: var(--font-sans);
  font-size: clamp(1.5rem, 2.8vw, 2.15rem);
  font-weight: var(--weight-bold);
  line-height: var(--leading-heading);
  letter-spacing: var(--tracking-tight);
  color: var(--color-text);
}
.bxh-head p { color: var(--color-text-muted); margin: 0; max-width: var(--measure-read); line-height: var(--leading-normal); }
.bxh-guide-link {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding-inline: var(--space-1);
  color: var(--color-action);
  font-weight: var(--weight-medium);
  text-decoration: underline;
  text-decoration-color: transparent;
  text-underline-offset: 2px;
  border-radius: var(--radius-control);
  transition: text-decoration-color var(--duration-fast) var(--ease-ui);
}
.bxh-guide-link:hover { text-decoration-color: var(--color-action); }
.bxh-guide-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.bxh-filters { display: flex; flex-direction: column; gap: var(--space-3); margin-bottom: var(--space-4); }
.bxh-filter-groups { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-3); }
.bxh-filter-group { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); }
.bxh-filter-label { font-size: var(--text-xs); font-weight: var(--weight-semibold); color: var(--color-text-muted); text-transform: uppercase; letter-spacing: var(--tracking-caps); white-space: nowrap; }
.bxh-filter-divider { width: 1px; height: 24px; background: var(--color-border-strong); flex-shrink: 0; }
@media (max-width: 720px) { .bxh-filter-divider { display: none; } }
.bxh-search {
  width: 100%;
  max-width: 360px;
  min-height: 44px;
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--border-input);
  border-radius: var(--radius-control);
  background: var(--color-surface);
  color: var(--color-text);
  font: inherit;
  font-size: var(--text-sm);
  transition: border-color var(--duration-fast) var(--ease-ui);
}
.bxh-search:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.bxh-page :deep(.empty-rule) { background: var(--color-border); }
.bxh-page :deep(.btn-primary),
.bxh-page :deep(.btn-outline) { background-image: none; box-shadow: none; min-height: 44px; }
.bxh-page :deep(.btn-primary) { background-color: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); }
.bxh-page :deep(.btn-primary:hover:not(:disabled)) { background-color: var(--color-action-hover); border-color: var(--color-action-hover); }
.bxh-self { padding: var(--space-2) var(--space-3); background: var(--color-brand-surface); border: 1px solid var(--color-border); border-radius: var(--radius-control); margin-bottom: var(--space-3); font-size: var(--text-sm); color: var(--color-text); }
.bxh-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; border-block-start: 1px solid var(--color-border); }
.bxh-list li.is-self .bxh-row { outline: 2px solid var(--color-focus); outline-offset: -1px; }
.bxh-row { display: flex; align-items: center; gap: var(--space-3); padding: var(--space-3) var(--space-2); min-height: 56px; background: transparent; border-block-end: 1px solid var(--color-border); text-decoration: none; color: var(--ink); transition: background-color var(--duration-fast) var(--ease-ui), border-color var(--duration-fast) var(--ease-ui); }
.bxh-row:hover { background: var(--color-surface-subtle); border-block-end-color: var(--color-brand); }
.bxh-row:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.bxh-rank { flex-shrink: 0; width: 28px; text-align: center; font-family: var(--font-sans); font-style: normal; font-variant-numeric: tabular-nums; font-size: var(--text-base); font-weight: var(--weight-semibold); color: var(--muted); }
.bxh-rank-1, .bxh-rank-2, .bxh-rank-3 {
  display: inline-flex; align-items: center; justify-content: center;
  width: 28px; height: 28px; border-radius: 50%;
  font-size: var(--text-base); color: var(--medal-ink);
}
.bxh-rank-1 { background: var(--medal-gold); }
.bxh-rank-2 { background: var(--medal-silver); }
.bxh-rank-3 { background: var(--medal-bronze); }
.bxh-avatar { width: 44px; height: 44px; display: inline-flex; align-items: center; justify-content: center; border-radius: 50%; background: var(--color-brand); color: var(--color-on-action); font-weight: var(--weight-semibold); flex-shrink: 0; }
.bxh-main { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: .1rem; }
.bxh-name { font-family: var(--font-sans); font-weight: var(--weight-semibold); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--color-text); }
.bxh-meta { display: flex; flex-wrap: wrap; gap: var(--space-2); font-size: var(--text-xs); color: var(--color-text-muted); min-width: 0; }
.bxh-level { color: var(--color-text-muted); display: inline-flex; align-items: center; gap: 4px; white-space: nowrap; }
.bxh-sub { white-space: nowrap; }
.bxh-points { flex-shrink: 0; font-size: var(--text-lg); font-weight: var(--weight-bold); color: var(--color-brand); display: flex; flex-direction: column; align-items: center; line-height: 1.24; font-variant-numeric: tabular-nums; }
.bxh-points small { font-size: var(--text-xs); font-weight: var(--weight-normal); color: var(--color-text-muted); }
@media (max-width: 480px) {
  .bxh-row { padding: var(--space-3) var(--space-2); gap: var(--space-2); }
  .bxh-name { font-size: var(--text-sm); }
}

/* ── 4 Honor Tiers Strip ── */
.honor-tiers-strip {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  margin-block: var(--space-4);
  padding-block: var(--space-3);
  border-block: 1px solid var(--color-border);
  counter-reset: honor-tier;
}
@media (min-width: 640px) {
  .honor-tiers-strip {
    grid-template-columns: repeat(4, 1fr);
  }
}
.honor-tier-item {
  counter-increment: honor-tier;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
  padding: var(--space-2) var(--space-3);
  border-inline-start: 1px solid var(--color-border);
}
.honor-tier-item:first-child {
  border-inline-start: 0;
  padding-inline-start: 0;
}
.honor-tier-item::before {
  content: "BẬC " counter(honor-tier, decimal-leading-zero);
  font-family: var(--font-sans);
  font-style: normal;
  font-variant-numeric: tabular-nums;
  font-weight: var(--weight-semibold);
  font-size: var(--text-xs);
  letter-spacing: 0.04em;
  color: var(--color-brand);
}
.tier-badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-sm);
  font-weight: var(--weight-bold);
  color: var(--color-text);
}
.tier-range {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}
.tier-4 .tier-badge {
  color: var(--color-brand);
}

/* Sổ vàng cộng đồng */
.bxh-h1 { font-family: var(--font-sans); font-weight: var(--weight-bold); line-height: var(--leading-heading); text-wrap: balance; overflow-wrap: break-word; }

/* ── Bục vinh danh (podium strip) ── */
.bxh-podium { list-style: none; max-width: 720px; margin: 0 auto var(--space-5); padding: 0; display: grid; grid-template-columns: repeat(var(--podium-count, 3), minmax(0, 1fr)); gap: var(--space-4); align-items: end; }
.podium-card { position: relative; }
.podium-link {
  display: flex; flex-direction: column; align-items: center; text-align: center; gap: var(--space-1);
  padding: var(--space-5) var(--space-4) var(--space-4); border-radius: var(--radius-surface);
  background: var(--color-surface); border: 1px solid var(--color-border); text-decoration: none; color: var(--color-text);
  box-shadow: none;
  transition: border-color var(--duration-fast) var(--ease-ui), background-color var(--duration-fast) var(--ease-ui), transform var(--duration-fast) var(--ease-ui);
}
.podium-link:hover { border-color: var(--color-action); background: var(--color-surface-subtle); transform: translateY(-2px); box-shadow: none; }
.podium-link:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.podium-link:active { transform: translateY(1px) scale(.98); transition-duration: var(--duration-instant); }
.podium-1 { order: 2; }
.podium-2 { order: 1; }
.podium-3 { order: 3; }
.podium-1 .podium-link {
  padding-top: var(--space-6);
  border: 1px solid var(--color-action);
  box-shadow: none;
  background: var(--color-surface);
}
.podium-rank {
  font-family: var(--font-sans); font-size: var(--text-2xl); font-weight: var(--weight-bold); line-height: 1.2;
  font-variant-numeric: tabular-nums; color: var(--color-text-muted);
}
.podium-1 .podium-rank, .podium-2 .podium-rank, .podium-3 .podium-rank {
  display: inline-flex; align-items: center; justify-content: center;
  width: 40px; height: 40px; border-radius: 50%;
  font-size: var(--text-xl); color: var(--medal-ink);
}
.podium-1 .podium-rank { background: var(--medal-gold); width: 46px; height: 46px; font-size: var(--text-2xl); }
.podium-2 .podium-rank { background: var(--medal-silver); }
.podium-3 .podium-rank { background: var(--medal-bronze); }
.podium-avatar-ring {
  display: inline-flex;
  padding: 2px;
  border-radius: 50%;
  border: 2px solid var(--color-border-strong);
  background: transparent;
}
.podium-avatar { width: 56px; height: 56px; font-size: var(--text-lg); }
.podium-1 .podium-avatar { width: 68px; height: 68px; font-size: var(--text-xl); }
.podium-name { font-family: var(--font-sans); font-size: var(--text-base); font-weight: var(--weight-semibold); line-height: var(--leading-snug); overflow-wrap: anywhere; color: var(--color-text); }
.podium-level { font-size: var(--text-xs); color: var(--color-text-muted); display: inline-flex; align-items: center; gap: 4px; }
.podium-points { font-size: var(--text-lg); font-weight: var(--weight-bold); color: var(--color-brand); line-height: 1.24; font-variant-numeric: tabular-nums; margin-top: var(--space-1); }
.podium-points small { font-size: var(--text-xs); font-weight: var(--weight-normal); color: var(--color-text-muted); margin-left: 2px; }
.podium-quote {
  font-family: var(--font-sans); font-style: normal; font-size: var(--text-xs);
  color: var(--color-text-muted); line-height: var(--leading-snug); margin-top: var(--space-2);
}

@media (max-width: 620px) {
  .bxh-podium { grid-template-columns: 1fr; gap: var(--space-3); }
  .podium-1, .podium-2, .podium-3 { order: initial; }
  .podium-1 .podium-link { padding-top: var(--space-5); }
}

@media (prefers-reduced-motion: reduce) {
  .bxh-row:hover, .bxh-row:active { transform: none; }
  .podium-link:hover, .podium-link:active { transform: none; }
}
</style>
