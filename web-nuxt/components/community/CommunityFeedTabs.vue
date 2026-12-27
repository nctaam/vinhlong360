<template>
  <div class="threads-filter-wrapper">
    <!-- Tier 1: Feed tabs + compact inline search + guest compose CTA (1 row on desktop) -->
    <div class="threads-filter-bar">
      <div class="threads-filter" role="tablist" aria-label="Bộ lọc bảng tin" @keydown="$emit('tab-keydown', $event)">
        <button
          v-for="tab in visibleFeedTabs"
          :key="tab.key"
          type="button"
          role="tab"
          :class="['threads-tab', { active: !searchMode && activeTab === tab.key }]"
          :aria-selected="!searchMode && activeTab === tab.key"
          :tabindex="activeTab === tab.key ? 0 : -1"
          :data-tab="tab.key"
          @click="$emit('select-tab', tab.key)"
        >
          <svg v-if="tab.key === 'bookmarks'" class="icon-inline" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>{{ tab.label }}
        </button>
      </div>

      <div class="threads-toolbar-right">
        <div class="threads-inline-search" role="search">
          <button
            type="button"
            class="tis-submit"
            aria-label="Tìm bài viết"
            @click="$emit('search')"
          >
            <IconLine name="search" aria-hidden="true" />
          </button>
          <input
            id="community-feed-search"
            :value="searchValue"
            name="q"
            class="tis-input"
            type="search"
            enterkeyhint="search"
            maxlength="100"
            placeholder="Tìm bài viết…"
            aria-label="Tìm bài viết trong cộng đồng"
            @input="$emit('update:searchValue', ($event.target as HTMLInputElement).value)"
            @keyup.enter="$emit('search')"
          />
          <button
            v-if="searchMode || searchValue"
            type="button"
            class="tis-clear"
            aria-label="Xóa tìm kiếm"
            @click="$emit('clear-search')"
          >
            <IconLine name="x" aria-hidden="true" />
          </button>
        </div>

        <button
          v-if="showGuestLogin"
          type="button"
          class="btn btn-outline btn-sm threads-guest-cta"
          @click="$emit('login')"
        >
          Đăng nhập để viết bài
        </button>

        <button type="button" class="threads-refresh" :disabled="loading" aria-label="Tải lại bảng tin" @click="$emit('refresh')">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" :class="{ spinning: loading }"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>
        </button>
      </div>
    </div>

    <slot name="discovery" />

    <!-- Đang lọc theo hashtag -->
    <div v-if="activeTag && !searchMode" class="tag-banner" role="status">
      <span>Đang xem <strong>#{{ activeTag }}</strong></span>
      <button type="button" class="tag-clear" @click="$emit('clear-tag')"><IconLine name="x" /> Bỏ lọc</button>
    </div>

    <!-- Tier 2: Post type filter (1 compact row below hairline) -->
    <div v-if="!searchMode && activeTab !== 'bookmarks'" class="type-filter-row" role="tablist" aria-label="Lọc loại bài viết" @keydown="$emit('type-keydown', $event)">
      <button
        v-for="pt in filterTypeOptions"
        :key="pt.value || 'all'"
        type="button"
        role="tab"
        :class="['chip chip-filter', { active: filterType === pt.value }]"
        :aria-selected="filterType === pt.value"
        :tabindex="filterType === pt.value ? 0 : -1"
        :data-type="pt.value || 'all'"
        @click="$emit('select-type', pt.value)"
      ><span>{{ pt.label }}</span></button>
    </div>
  </div>
</template>

<script setup lang="ts">
export type FeedTab = 'latest' | 'trending' | 'following' | 'bookmarks'
export type PostTypeValue = '' | 'share' | 'review' | 'question' | 'recommend'

export interface FeedTabItem {
  key: FeedTab
  label: string
  requiresAuth?: boolean
}

export interface FilterTypeOption {
  value: PostTypeValue
  label: string
  icon?: string
}

withDefaults(defineProps<{
  visibleFeedTabs: FeedTabItem[]
  activeTab: FeedTab
  loading: boolean
  activeTag: string
  filterType: PostTypeValue
  filterTypeOptions: FilterTypeOption[]
  searchValue?: string
  searchMode?: boolean
  showGuestLogin?: boolean
}>(), {
  searchValue: '',
  searchMode: false,
  showGuestLogin: false,
})

defineEmits<{
  (e: 'select-tab', tab: FeedTab): void
  (e: 'refresh'): void
  (e: 'clear-tag'): void
  (e: 'select-type', type: PostTypeValue): void
  (e: 'tab-keydown', event: KeyboardEvent): void
  (e: 'type-keydown', event: KeyboardEvent): void
  (e: 'update:searchValue', val: string): void
  (e: 'search'): void
  (e: 'clear-search'): void
  (e: 'login'): void
}>()
</script>

<style scoped>
.threads-filter-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  border-bottom: 1px solid var(--color-border);
  margin-top: var(--space-2);
  margin-bottom: var(--space-2);
  position: sticky;
  top: 78px;
  z-index: var(--z-sticky);
  background: var(--color-canvas);
}
.threads-filter {
  display: flex;
  flex: 0 1 auto;
  min-width: 0;
  gap: var(--space-1);
}
.threads-tab {
  flex: 0 0 auto;
  text-align: center;
  padding: var(--space-3) var(--space-3);
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--muted);
  cursor: pointer;
  min-height: 44px;
  white-space: nowrap;
  transition: color .25s var(--ease-out);
  position: relative;
}
.threads-tab::after {
  content: '';
  position: absolute;
  bottom: -1px;
  left: 12%;
  right: 12%;
  height: 2px;
  background: var(--ink);
  border-radius: 1px;
  transform: scaleX(0);
  transition: transform .25s var(--ease-out-expo);
}
.threads-tab:hover {
  color: var(--ink);
}
.threads-tab:hover::after {
  transform: scaleX(.5);
}
.threads-tab:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.threads-tab.active {
  color: var(--ink);
  border-bottom-color: transparent;
}
.threads-tab.active::after {
  transform: scaleX(1);
}
.dark .threads-tab.active {
  color: var(--ink);
}

.threads-toolbar-right {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex: 1 1 auto;
  justify-content: flex-end;
  min-width: 0;
}
.threads-inline-search {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  flex: 1 1 180px;
  max-width: 240px;
  min-height: 44px;
  padding: 0 var(--space-1);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-control);
  background: var(--color-surface);
  transition: border-color var(--duration-fast) var(--ease-ui);
}
.threads-inline-search:focus-within {
  border-color: var(--color-action);
}
.tis-submit,
.tis-clear {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 44px;
  min-height: 44px;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--color-text-muted);
  cursor: pointer;
}
.tis-submit:hover,
.tis-clear:hover {
  color: var(--color-text);
}
.tis-submit:focus-visible,
.tis-clear:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: -2px;
  border-radius: var(--radius-control);
}
.tis-input {
  flex: 1 1 auto;
  min-width: 0;
  border: 0;
  background: transparent;
  color: var(--color-text);
  font-size: var(--text-sm);
  padding: var(--space-1) 0;
  outline: none;
}
.tis-input:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  border-radius: var(--radius-control);
}
.tis-input::placeholder {
  color: var(--color-text-muted);
}
.threads-guest-cta {
  flex: 0 0 auto;
  white-space: nowrap;
  min-height: 44px;
}

.threads-refresh {
  flex-shrink: 0;
  width: 44px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: .5rem;
  background: none;
  border: none;
  color: var(--muted);
  cursor: pointer;
  transition: color .25s var(--ease-out), background .25s var(--ease-out);
}
.threads-refresh:hover {
  color: var(--ink);
  background: var(--overlay-subtle);
}
.threads-refresh:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.threads-refresh svg {
  display: block;
}
.threads-refresh .spinning {
  animation: spin .8s linear infinite;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* ── Type filter (Tier 2) ── */
.type-filter-row {
  display: flex;
  gap: var(--space-2);
  padding: var(--space-2) 0 var(--space-3);
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;
}
.type-filter-row::-webkit-scrollbar {
  display: none;
}
.chip-filter {
  font-size: var(--text-xs);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-pill);
  border: 1px solid var(--color-border);
  background: transparent;
  color: var(--color-text-muted);
  cursor: pointer;
  white-space: nowrap;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  transition: background .2s, color .2s, border-color .2s, transform .25s var(--ease-out-expo);
}
.chip-filter:hover {
  border-color: var(--color-text);
  color: var(--color-text);
}
.chip-filter:active {
  transform: scale(.95);
  transition-duration: .08s;
}
.chip-filter:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.chip-filter.active {
  background: var(--color-action);
  color: var(--color-on-action);
  border-color: var(--color-action);
  font-weight: var(--weight-semibold);
}

/* ── Tag banner ── */
.tag-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-control);
  margin-top: var(--space-2);
  font-size: var(--text-xs);
  color: var(--color-text);
}
.tag-clear {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  min-height: 44px;
  padding: 0 var(--space-2);
  border-radius: var(--radius-control);
  transition: color .2s, background .2s;
}
.tag-clear:hover {
  color: var(--color-text);
  background: var(--overlay-subtle);
}

@media (max-width: 720px) {
  .threads-filter-bar {
    flex-wrap: wrap;
    padding-bottom: var(--space-2);
    gap: var(--space-2);
  }
  .threads-filter {
    flex: 1 1 100%;
  }
  .threads-toolbar-right {
    flex: 1 1 100%;
    flex-wrap: wrap;
    justify-content: flex-start;
  }
  .threads-inline-search {
    flex: 1 1 calc(100% - 52px);
    max-width: none;
    order: 1;
  }
  .threads-refresh {
    order: 2;
  }
  .threads-guest-cta {
    order: 3;
    width: 100%;
    justify-content: center;
  }
  .tis-input {
    font-size: var(--text-base);
  }
}

@media (prefers-reduced-motion: reduce) {
  .threads-tab::after {
    transition: none;
  }
  .chip-filter:active {
    transform: none;
  }
  .threads-refresh .spinning {
    animation: none;
  }
}
</style>
