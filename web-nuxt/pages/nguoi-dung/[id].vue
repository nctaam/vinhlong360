<template>
  <section class="page user-profile-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Cộng đồng', to: '/cong-dong' }, { label: profile?.display_name || 'Người dùng' }]" :json-ld="true" />

    <div v-if="profile" class="user-profile reveal">
      <div class="profile-cover">
        <NuxtImg v-if="profile.cover_url && isRemoteUrl(profile.cover_url)" :src="profile.cover_url" :alt="`Ảnh bìa ${profile.display_name}`" class="cover-img" loading="eager" fetchpriority="high" decoding="async" width="960" height="200" sizes="100vw" format="webp" @error="(e: string | Event) => { ((e as Event).target as HTMLImageElement).style.opacity = '.15' }" />
        <img v-else-if="profile.cover_url" :src="profile.cover_url" :alt="`Ảnh bìa ${profile.display_name}`" class="cover-img" loading="eager" fetchpriority="high" decoding="async" width="960" height="200" @error="(e: string | Event) => { ((e as Event).target as HTMLImageElement).style.opacity = '.15' }" />
        <UserCoverPlaceholder v-else />
        <div class="cover-scrim" aria-hidden="true"></div>
        <div class="profile-avatar-wrap">
          <span class="avatar avatar-xl">
            <AvatarPlaceholder :src="profile.avatar" :initial="initial" :alt="profile.display_name || 'Ảnh đại diện'" />
          </span>
        </div>
      </div>

      <div class="profile-info">
        <div class="profile-name-row">
          <h1 class="profile-name">{{ profile.display_name || profile.phone || 'Người dùng' }}</h1>
          <button type="button"
            v-if="isLoggedIn && !isSelf"
            :class="['btn btn-sm', isFollowing ? 'btn-ghost' : 'btn-primary']"
            :disabled="followLoading"
            :aria-busy="followLoading"
            @click="toggleFollow"
          >
            <span v-if="!followLoading">{{ isFollowing ? 'Đang theo dõi' : 'Theo dõi' }}</span>
            <span v-else class="spinner spinner-sm" role="status" aria-label="Đang xử lý"></span>
          </button>
          <div v-if="isLoggedIn && !isSelf" class="profile-more-wrap" @keydown.escape="showMoreMenu = false">
            <button type="button" class="btn btn-ghost btn-sm btn-icon" aria-label="Thêm" aria-haspopup="true" :aria-expanded="showMoreMenu" @click="showMoreMenu = !showMoreMenu"><IconLine name="more-horizontal" /></button>
            <div v-if="showMoreMenu" class="profile-more-menu" @click.self="showMoreMenu = false">
              <button type="button" class="pm-item" @click="toggleBlock">{{ isBlocked ? 'Bỏ chặn' : 'Chặn người này' }}</button>
              <button type="button" class="pm-item pm-danger" @click="reportUser">Báo cáo</button>
            </div>
          </div>
          <NuxtLink v-if="isSelf" to="/cai-dat" class="btn btn-ghost btn-sm">
            <IconLine name="pencil" class="icon-inline" /> Sửa hồ sơ
          </NuxtLink>
          <button type="button" class="btn btn-ghost btn-sm btn-icon" aria-label="Chia sẻ hồ sơ" @click="shareProfile">
            <IconLine name="share" />
          </button>
        </div>
        <div v-if="profileHandle || profile.is_private || isVerifiedContributor || (!isSelf && isFollowing)" class="profile-meta-row" role="group" aria-label="Thông tin nhanh">
          <span v-if="profileHandle" class="profile-handle">{{ profileHandle }}</span>
          <span v-if="profile.is_private" class="profile-chip is-private">Hồ sơ riêng tư</span>
          <span v-if="isVerifiedContributor" class="profile-chip is-verified">
            <IconLine name="shield-check" class="icon-inline" aria-hidden="true" /> Đã xác minh
          </span>
          <span v-if="!isSelf && isFollowing" class="profile-chip is-following">Đang theo dõi</span>
        </div>
        <p v-if="profile.bio" class="profile-bio">{{ profile.bio }}</p>
        <div v-if="profile.reputation" class="profile-reputation">
          <NuxtLink to="/huong-dan-thanh-vien" class="rep-level" :data-level="profile.reputation.level" title="Xem hướng dẫn cấp bậc">
            <IconLine :name="levelIcon(profile.reputation.level)" class="rep-level-icon" aria-hidden="true" /> {{ profile.reputation.level_label }}
          </NuxtLink>
          <span v-for="b in profile.reputation.badges" :key="b.id" class="rep-badge" :title="b.label">
            <IconLine :name="badgeIconName(b.id)" class="rep-badge-icon" aria-hidden="true" /> {{ b.label }}
          </span>
        </div>
        <div v-if="profile.reputation" class="xp-bar-wrap">
          <div class="xp-bar" role="progressbar" :aria-valuenow="xpProgress.pct" aria-valuemin="0" aria-valuemax="100" :aria-label="xpProgress.max ? 'Đã đạt cấp tối đa' : `Tiến độ lên cấp: ${xpProgress.pct}%`"><div class="xp-fill" :style="{ width: xpProgress.pct + '%' }" /></div>
          <span class="xp-label">
            {{ xpProgress.max ? 'Cấp tối đa' : `Còn ${xpProgress.toNext} điểm lên cấp` }}
          </span>
        </div>
        <div v-if="isSelf && (profile.login_streak ?? 0) > 0" class="streak-chip" :class="{ 'streak-milestone': isStreakMilestone }">
          <IconLine name="flame" /> {{ profile.login_streak }} ngày hoạt động liên tiếp
        </div>
        <!-- declutter-3 T6 (chủ duyệt 2026-07-06): showcase collapse mặc định — summary
             "Thành tích (N/M)" chính là CTA mở; tính năng giữ nguyên. -->
        <details v-if="isSelf && achievements.length" class="badge-showcase">
          <summary class="bs-title">Thành tích ({{ achievementsEarned }}/{{ achievements.length }})</summary>
          <div v-for="cat in achievementCategories" :key="cat.key" class="bs-cat">
            <h2 class="bs-cat-title">{{ cat.label }}</h2>
            <div class="bs-grid">
              <div v-for="a in cat.items" :key="a.id"
                   class="bs-card" :class="{ 'bs-earned': a.earned, 'bs-locked': !a.earned }"
                   :title="a.description">
                <span class="bs-icon" aria-hidden="true"><IconLine :name="achievementIconName(a.id)" /></span>
                <div class="bs-info">
                  <strong class="bs-label">{{ a.name }}</strong>
                  <span v-if="a.earned" class="bs-date">{{ a.unlocked_at ? timeAgo(a.unlocked_at) : 'Đã đạt' }}</span>
                  <template v-else>
                    <div class="bs-bar" role="progressbar" :aria-valuenow="Math.min(100, Math.round(a.current / a.target * 100))" aria-valuemin="0" aria-valuemax="100" :aria-label="`Tiến độ thành tích ${a.name}`"><div class="bs-fill" :style="{ width: Math.min(100, Math.round(a.current / a.target * 100)) + '%' }"></div></div>
                    <span class="bs-hint">Còn {{ Math.max(0, a.target - a.current) }} nữa</span>
                  </template>
                </div>
              </div>
            </div>
          </div>
        </details>
        <div class="hairline-phusa" role="presentation" aria-hidden="true"></div>
        <div class="profile-stats">
          <template v-if="!profile.is_private || isSelf">
            <div class="stat-item">
              <strong><CountUp :value="profile.post_count || 0" /></strong>
              <span>bài viết</span>
            </div>
            <div class="stat-item">
              <strong><CountUp :value="profile.review_count || 0" /></strong>
              <span>đánh giá</span>
            </div>
          </template>
          <button type="button" class="stat-item stat-clickable" @click="openFollowModal('followers')">
            <strong>{{ displayFollowerCount }}</strong>
            <span>người theo dõi</span>
          </button>
          <button type="button" class="stat-item stat-clickable" @click="openFollowModal('following')">
            <strong>{{ profile.following_count || 0 }}</strong>
            <span>đang theo dõi</span>
          </button>
          <div class="stat-item">
            <time v-if="profile.created_at" :datetime="profile.created_at"><strong>{{ joinDate }}</strong></time>
            <strong v-else>{{ joinDate }}</strong>
            <span>tham gia</span>
          </div>
        </div>
      </div>

      <div v-if="isSelf && profileCompletion < 100" class="profile-completion">
        <div class="pc-row">
          <span class="pc-label">Hồ sơ hoàn thiện {{ profileCompletion }}%</span>
          <NuxtLink to="/cai-dat" class="pc-link">Hoàn thiện</NuxtLink>
        </div>
        <div class="pc-bar" role="progressbar" :aria-valuenow="profileCompletion" aria-valuemin="0" aria-valuemax="100" :aria-label="`Tiến độ hoàn thiện hồ sơ: ${profileCompletion}%`"><div class="pc-fill" :style="{ width: profileCompletion + '%' }"></div></div>
        <div class="pc-hints">
          <span v-if="!profile.display_name" class="pc-hint">Thêm tên hiển thị</span>
          <span v-if="!profile.avatar" class="pc-hint">Thêm ảnh đại diện</span>
          <span v-if="!profile.cover_url" class="pc-hint">Thêm ảnh bìa</span>
          <span v-if="!profile.bio" class="pc-hint">Viết giới thiệu</span>
          <span v-if="(profile.post_count || 0) === 0" class="pc-hint">Đăng bài đầu tiên</span>
          <span v-if="(profile.review_count || 0) === 0" class="pc-hint">Viết đánh giá</span>
        </div>
      </div>

      <!-- declutter-3 T6: profile-analytics 5-stat đã bỏ — không actionable, trùng
           một phần profile-stats phía trên. -->

      <div v-if="profile.is_private" class="profile-private-notice">
        <p><IconLine name="eye-off" /> Hồ sơ riêng tư. Hãy theo dõi để xem nội dung.</p>
      </div>

      <!-- Lịch sử đóng góp theo ngày trong 1 năm qua -->
      <details v-if="!profile.is_private && heatmap.length" class="heatmap-section">
        <summary class="heatmap-title heatmap-summary">Lịch sử đóng góp · {{ heatmapTotal }} đóng góp trong 1 năm qua</summary>
        <div class="heatmap-grid">
          <div v-for="(week, wi) in heatmapWeeks" :key="wi" class="hm-week">
            <span v-for="(cell, di) in week" :key="di"
                  class="hm-cell" :data-level="cell.level"
                  :title="cell.count ? `Ngày ${cell.date}: ${cell.count} đóng góp` : `Ngày ${cell.date}: chưa có đóng góp`" />
          </div>
        </div>
      </details>

      <div v-if="!profile.is_private" class="profile-tabs" role="tablist" aria-label="Nội dung người dùng" @keydown="onProfileTabKeydown">
        <button type="button" id="profile-tab-posts" role="tab" :class="['profile-tab', { active: tab === 'posts' }]" :aria-selected="tab === 'posts'" aria-controls="profile-panel-posts" :tabindex="tab === 'posts' ? 0 : -1" @click="setProfileTab('posts')">Bài viết</button>
        <button type="button" id="profile-tab-reviews" role="tab" :class="['profile-tab', { active: tab === 'reviews' }]" :aria-selected="tab === 'reviews'" aria-controls="profile-panel-reviews" :tabindex="tab === 'reviews' ? 0 : -1" @click="setProfileTab('reviews')">Đánh giá</button>
        <button type="button" id="profile-tab-timeline" role="tab" :class="['profile-tab', { active: tab === 'timeline' }]" :aria-selected="tab === 'timeline'" aria-controls="profile-panel-timeline" :tabindex="tab === 'timeline' ? 0 : -1" @click="setProfileTab('timeline')">Hoạt động</button>
        <button type="button" id="profile-tab-saved" role="tab" v-if="isSelf" :class="['profile-tab', { active: tab === 'saved' }]" :aria-selected="tab === 'saved'" aria-controls="profile-panel-saved" :tabindex="tab === 'saved' ? 0 : -1" @click="setProfileTab('saved')">
          Đã lưu<ClientOnly><span v-if="savedCount > 0" class="tab-count">{{ savedCount }}</span></ClientOnly>
        </button>
        <button type="button" id="profile-tab-collections" role="tab" v-if="isSelf" :class="['profile-tab', { active: tab === 'collections' }]" :aria-selected="tab === 'collections'" aria-controls="profile-panel-collections" :tabindex="tab === 'collections' ? 0 : -1" @click="setProfileTab('collections')">
          Danh sách<ClientOnly><span v-if="collectionsCount > 0" class="tab-count">{{ collectionsCount }}</span></ClientOnly>
        </button>
      </div>

      <div v-if="!profile.is_private" class="feed-main reveal" role="tabpanel" :id="activePanelId" :aria-labelledby="activeTabId" tabindex="0">
        <!-- Đã lưu (self only, client-only — từ localStorage) -->
        <ClientOnly v-if="tab === 'saved' && isSelf">
          <div v-if="favorites.length" class="saved-grid">
            <SavedEntityCard v-for="fav in favorites" :key="fav.id" :item="fav" />
          </div>
          <div v-if="favorites.length" class="saved-cta">
            <NuxtLink to="/tao-lich-trinh" no-prefetch class="btn btn-primary btn-sm"><IconLine name="list" /> Tạo lịch trình từ danh sách đã lưu</NuxtLink>
          </div>
          <EmptyState
            v-else
            icon-name="heart"
            title="Chưa lưu địa điểm nào"
            message="Lưu địa điểm yêu thích để xem lại nhanh và ghép vào lịch trình."
            hint="Nhấn nút lưu ở bất kỳ địa điểm nào để bắt đầu."
          >
            <template #actions>
              <NuxtLink to="/du-lich" class="btn btn-primary btn-sm">Khám phá địa điểm</NuxtLink>
            </template>
          </EmptyState>
        </ClientOnly>

        <!-- Danh sách (collections, self only, client-only — dữ liệu từ server) -->
        <ClientOnly v-else-if="tab === 'collections' && isSelf">
          <div v-if="collectionsLoading" class="collections-loading" role="status" aria-label="Đang tải"><div class="spinner spinner-sm"></div> Đang tải…</div>
          <template v-else>
            <div class="collections-header">
              <button type="button" class="btn btn-primary btn-sm" @click="showCreateCollection = true">+ Tạo danh sách</button>
            </div>
            <div v-if="userCollections.length" class="saved-grid">
              <div v-for="c in userCollections" :key="c.id" class="card saved-card">
                <div class="card-b">
                  <span class="card-type">{{ c.is_public ? 'Công khai' : 'Riêng tư' }}</span>
                  <h3>{{ c.name }}</h3>
                  <p v-if="c.description" class="place">{{ c.description }}</p>
                  <p class="place">{{ c.item_count || 0 }} bài viết</p>
                </div>
                <button type="button" class="btn btn-ghost btn-sm btn-danger-text" @click="handleDeleteCollection(c.id, c.name)">Xóa</button>
              </div>
            </div>
            <EmptyState
              v-else
              icon-name="bookmark"
              title="Chưa có danh sách nào"
              message="Tạo danh sách để sắp xếp bài viết yêu thích theo chủ đề."
              hint="Nhấn “+ Tạo danh sách” để bắt đầu."
            />
          </template>

          <!-- Tạo danh sách mới -->
          <Teleport to="body">
            <Transition name="modal-fade">
              <div v-if="showCreateCollection" class="modal-overlay show" @click.self="closeCreateCollection">
                <div class="modal" role="dialog" aria-modal="true" aria-labelledby="create-collection-title" ref="createCollectionModalEl">
                  <div class="modal-head">
                    <h2 id="create-collection-title">Tạo danh sách mới</h2>
                    <button type="button" class="modal-close" aria-label="Đóng" @click="closeCreateCollection"><IconLine name="x" /></button>
                  </div>
                  <div class="modal-body">
                    <form @submit.prevent="handleCreateCollection">
                      <label class="sf-field">
                        <span class="sf-label">Tên</span>
                        <input v-model="newCollectionName" type="text" class="sf-input" maxlength="100" required placeholder="VD: Quán ngon Vĩnh Long" aria-label="Tên danh sách bộ sưu tập" />
                      </label>
                      <label class="sf-field">
                        <span class="sf-label">Mô tả (không bắt buộc)</span>
                        <textarea v-model="newCollectionDesc" class="sf-input" maxlength="300" rows="2" aria-label="Mô tả bộ sưu tập"></textarea>
                      </label>
                      <div class="sf-actions">
                        <button type="button" class="btn btn-ghost" @click="closeCreateCollection">Hủy</button>
                        <button type="submit" class="btn btn-primary" :disabled="creatingCollection || !newCollectionName.trim()">{{ creatingCollection ? 'Đang tạo…' : 'Tạo' }}</button>
                      </div>
                    </form>
                  </div>
                </div>
              </div>
            </Transition>
          </Teleport>
        </ClientOnly>

        <!-- Hoạt động (timeline — bài viết, đánh giá, theo dõi) -->
        <template v-else-if="tab === 'timeline'">
          <div v-if="timelineLoading && !timelineItems.length" class="profile-loading" role="status" aria-label="Đang tải">
            <div class="spinner"></div>
          </div>
          <div v-else-if="timelineItems.length" class="timeline-feed">
            <article v-for="item in timelineItems" :key="item.type + '-' + (item.data?.id || item.data?.target_id) + '-' + item.created_at" class="timeline-item">
              <span class="tl-icon" aria-hidden="true"><IconLine :name="timelineIcon(item.type)" /></span>
              <div class="tl-body">
                <p class="tl-text">
                  <template v-if="item.type === 'post'">
                    Đã đăng bài{{ item.data.entity_name ? ` về ${item.data.entity_name}` : '' }}
                  </template>
                  <template v-else-if="item.type === 'review'">
                    Đã đánh giá <strong>{{ item.data.entity_name || 'địa điểm' }}</strong>
                    <span
                  v-if="item.data.rating"
                  class="tl-rating"
                  :aria-label="`Đánh giá ${Math.min(item.data.rating, 5)} trên 5 sao`"
                ><IconLine v-for="n in Math.min(item.data.rating, 5)" :key="n" name="star" /></span>
                  </template>
                  <template v-else-if="item.type === 'follow'">
                    Đã theo dõi <strong>{{ item.data.target_name }}</strong>
                  </template>
                </p>
                <p v-if="item.data?.content" class="tl-preview">{{ item.data.content }}</p>
                <time class="tl-time" :datetime="item.created_at">{{ timeAgo(item.created_at) }}</time>
              </div>
            </article>
          </div>
          <EmptyState v-else icon-name="calendar" title="Chưa có hoạt động" message="Hoạt động sẽ hiện khi người dùng tương tác trên cộng đồng." />
          <div v-if="timelineLoading && timelineItems.length" class="profile-loading" role="status"><div class="spinner"></div></div>
          <div ref="timelineSentinel" class="timeline-sentinel" aria-hidden="true" />
        </template>

        <template v-else>
          <TransitionGroup name="post-list" tag="div">
            <PostCard
              v-for="post in filteredPosts"
              :key="post.id"
              :post="post"
              @like="toggleLike"
              @comment="id => navigateTo(postPath(id))"
              @bookmark="toggleBookmark"
              @report="reportPost"
              @repost="repost"
              @quote="quote"
              @edit="(id) => navigateTo(`${postPath(id)}?edit=1`)"
              @delete="deletePost"
            />
          </TransitionGroup>
          <EmptyState
            v-if="postsFetchFailed && !filteredPosts.length && !loading"
            icon-name="alert-triangle" tone="error" title="Không thể tải bài viết" message="Lỗi kết nối. Vui lòng thử lại."
          >
            <template #actions>
              <button type="button" class="btn btn-outline btn-sm" @click="fetchPosts">Thử lại</button>
            </template>
          </EmptyState>
          <Transition name="fade">
            <EmptyState
              v-if="!postsFetchFailed && !filteredPosts.length && !loading"
              :icon-name="tab === 'reviews' ? 'star' : 'file-text'"
              :title="tab === 'reviews' ? 'Chưa có đánh giá' : 'Chưa có bài viết'"
              :message="tab === 'reviews' ? 'Chưa có đánh giá nào.' : 'Chưa có bài viết nào.'"
              :hint="emptyHint"
            >
              <template #actions>
                <NuxtLink v-if="isSelf" to="/cong-dong" class="btn btn-primary btn-sm">
                  {{ tab === 'reviews' ? 'Viết đánh giá đầu tiên' : 'Viết bài viết đầu tiên' }}
                </NuxtLink>
              </template>
            </EmptyState>
          </Transition>
          <SkeletonList v-if="loading && !posts.length" :count="3" class="profile-skeleton" />
          <div v-else-if="loading" class="profile-loading" role="status" aria-label="Đang tải"><div class="spinner"></div></div>
        </template>
      </div>
    </div>

    <EmptyState v-else-if="profileFetchFailed" :heading-level="1" icon-name="alert-triangle" tone="error" title="Không thể tải trang" message="Lỗi kết nối. Vui lòng thử lại.">
      <template #actions>
        <button type="button" class="btn btn-outline btn-sm" @click="refreshProfile()">Thử lại</button>
      </template>
    </EmptyState>
    <EmptyState v-else-if="profileNotFound" :heading-level="1" icon-name="user" title="Không tìm thấy người dùng" message="Hồ sơ này không tồn tại hoặc đã được đổi tên." />
    <EmptyState v-else :heading-level="1" icon-name="user" title="Không tìm thấy người dùng" message="Hồ sơ này không tồn tại hoặc đã được chuyển sang chế độ riêng tư." />

    <!-- Modal danh sách theo dõi -->
    <Teleport to="body">
      <div v-if="followModalOpen" class="fm-overlay" @click.self="followModalOpen = false" @keydown.escape="followModalOpen = false">
        <div class="fm-dialog" role="dialog" aria-modal="true" aria-label="Danh sách theo dõi" tabindex="-1" ref="followDialogEl">
          <div class="fm-head">
            <div class="fm-tabs" role="tablist" aria-label="Danh sách theo dõi" @keydown="onFollowModalTabKeydown">
              <button
                type="button"
                id="fm-tab-followers"
                role="tab"
                :class="['fm-tab', { active: followModalTab === 'followers' }]"
                :aria-selected="followModalTab === 'followers'"
                aria-controls="fm-panel-followers"
                :tabindex="followModalTab === 'followers' ? 0 : -1"
                @click="followModalTab = 'followers'"
              >Người theo dõi</button>
              <button
                type="button"
                id="fm-tab-following"
                role="tab"
                :class="['fm-tab', { active: followModalTab === 'following' }]"
                :aria-selected="followModalTab === 'following'"
                aria-controls="fm-panel-following"
                :tabindex="followModalTab === 'following' ? 0 : -1"
                @click="followModalTab = 'following'"
              >Đang theo dõi</button>
            </div>
            <button type="button" class="fm-close" aria-label="Đóng" @click="followModalOpen = false"><IconLine name="x" aria-hidden="true" /></button>
          </div>
          <div
            class="fm-body"
            role="tabpanel"
            :id="`fm-panel-${followModalTab}`"
            :aria-labelledby="`fm-tab-${followModalTab}`"
            tabindex="0"
          >
            <div v-if="followLoadingList" class="fm-loading" role="status" aria-label="Đang tải danh sách"><div class="spinner spinner-sm"></div></div>
            <template v-else>
              <ul v-if="followModalList.length" class="fm-list">
                <li v-for="u in followModalList" :key="u.id">
                  <NuxtLink :to="userPath(u.username || u.id)" class="fm-user" @click="followModalOpen = false">
                    <span class="avatar fm-avatar">{{ (u.display_name || '?').charAt(0).toUpperCase() }}</span>
                    <span class="fm-name">{{ u.display_name }}</span>
                  </NuxtLink>
                </li>
              </ul>
              <div v-else class="fm-empty">
                <IconLine name="users" class="fm-empty-icon" aria-hidden="true" />
                <p>{{ followModalTab === 'followers' ? 'Chưa có người theo dõi.' : 'Chưa theo dõi ai.' }}</p>
              </div>
            </template>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- declutter-3 T14 (A3c): ReportModal page-level — trang này là 1 trong 2 consumer thật -->
    <ClientOnly><LazyReportModal /></ClientOnly>
  </section>
</template>

<script setup lang="ts">
import { useUserProfileCollections } from '~/composables/useUserProfileCollections'
import { useUserProfileActivity } from '~/composables/useUserProfileActivity'
import { useUserProfileSocial } from '~/composables/useUserProfileSocial'
import { useUserProfilePosts } from '~/composables/useUserProfilePosts'
import { useUserProfilePresentation, mapProfileView, type ProfileView } from '~/composables/useUserProfilePresentation'

type ProfilePayload = { profile: ProfileView | null; status: 'ok' | 'not-found' | 'error' }
type ProfileTab = 'posts' | 'reviews' | 'timeline' | 'saved' | 'collections'

useReveal()
const route = useRoute()
const userId = computed(() => {
  const id = route.params.id
  return Array.isArray(id) ? String(id[0] || '') : String(id || '')
})

const { user: currentUser, isLoggedIn, authHeaders, handleSessionExpired } = useAuth()
const { show: showToast } = useToast(), { confirmDialog } = useConfirm()
const { reportPost, openReport } = useReport(), { repost, quote } = useRepost()
const { filterCommunityPosts } = useCommunityPostFilters<any>()
const { favorites, count: savedCount } = useFavorites(), { timeAgo } = useTimeAgo()

const validProfileTabs = new Set<ProfileTab>(['posts', 'reviews', 'timeline', 'saved', 'collections'])
function normalizeProfileTab(value: unknown): ProfileTab {
  const raw = Array.isArray(value) ? value[0] : value
  return validProfileTabs.has(raw as ProfileTab) ? raw as ProfileTab : 'posts'
}
const tab = ref<ProfileTab>(normalizeProfileTab(route.query.tab))

const profileAsyncData = useAsyncData<ProfilePayload>(`public-user-${userId.value}`, async () => {
  const lookup = userId.value.trim()
  if (!lookup) return { profile: null, status: 'not-found' }
  try {
    const res = await apiFetch<Record<string, any>>(`/api/users/${encodeURIComponent(lookup)}`, { headers: authHeaders() })
    const u = (res?.user ?? res) as Record<string, any> | null
    if (!u || (!u.id && !u.username)) return { profile: null, status: 'not-found' }
    return { profile: mapProfileView(u), status: 'ok' }
  } catch (e: unknown) {
    return { profile: null, status: getStatusCode(e) === 404 ? 'not-found' : 'error' }
  }
}, {
  default: (): ProfilePayload => ({ profile: null, status: 'error' }),
})
const profileState = profileAsyncData.data, refreshProfile = profileAsyncData.refresh

const profilePayload = computed(() => profileState.value as ProfilePayload | null | undefined)
const profile = computed(() => profilePayload.value?.profile ?? null)
const profileLoadStatus = computed(() => profilePayload.value?.status ?? 'error')
const profileFetchFailed = computed(() => profileLoadStatus.value === 'error'), profileNotFound = computed(() => profileLoadStatus.value === 'not-found')

const profileSlug = computed(() => profile.value?.username || userId.value)
const publicProfilePath = computed(() => `/nguoi-dung/${encodeURIComponent(profileSlug.value)}`)
const profileId = computed(() => String(profile.value?.id || userId.value)), encodedProfileId = computed(() => encodeURIComponent(profileId.value))
const isSelf = computed(() => {
  const me = currentUser.value
  if (!me) return false
  const profileUsername = profile.value?.username
  return String(me.id) === profileId.value || (!!profileUsername && me.username === profileUsername) || me.username === userId.value
})

// ── Composable Domain Extractions ──
const {
  userCollections, collectionsLoading, collectionsCount, showCreateCollection,
  newCollectionName, newCollectionDesc, creatingCollection, createCollectionModalEl,
  closeCreateCollection, handleCreateCollection, handleDeleteCollection, fetchCollections,
} = useUserProfileCollections({ confirmDialog })

const {
  isFollowing, followLoading, displayFollowerCount, checkFollowing, toggleFollow,
  followModalOpen, followModalTab, followLoadingList, followModalList, followDialogEl,
  openFollowModal, onFollowModalTabKeydown,
  isBlocked, syncViewerRelationship, checkBlocked, toggleBlock,
  showMoreMenu, onClickOutsideMore, reportUser, shareProfile, resetSocial,
} = useUserProfileSocial({
  profile, encodedProfileId, profileId, publicProfilePath, isSelf, isLoggedIn,
  authHeaders, handleSessionExpired, showToast, confirmDialog, openReport,
})

const {
  xpProgress, isStreakMilestone,
  timelineItems, timelineLoading, timelineIcon, loadTimeline, timelineSentinel,
  heatmap, heatmapTotal, loadHeatmap, heatmapWeeks,
  achievements, achievementsEarned, loadAchievements, achievementCategories, resetActivity,
} = useUserProfileActivity({
  profile, encodedProfileId, isSelf, tab, authHeaders, handleSessionExpired,
})

const {
  profileHandle, totalContributions,
  initial, joinDate, profileCompletion, emptyHint,
} = useUserProfilePresentation({ profile, isSelf })

const isVerifiedContributor = computed(() => Boolean(profile.value && (profile.value.is_verified || (profile.value.reputation?.level && profile.value.reputation.level >= 2) || totalContributions.value >= 10)))

const badgeIconMap: Record<string, string> = { first_review: 'pencil', review_master: 'award', photographer: 'camera', explorer: 'compass', popular: 'heart', quality: 'trophy', allrounder: 'award', traveler: 'compass', local: 'home', veteran: 'landmark' }
function badgeIconName(badgeId?: string): string { return (badgeId && badgeIconMap[badgeId]) || 'award' }

const achIconMap: Record<string, string> = { first_post: 'pencil', writer_10: 'file-text', reviewer_5: 'list', review_master: 'award', photographer: 'camera', explorer_5: 'compass', explorer_20: 'map', local_3: 'home', social_10: 'users', social_50: 'heart', helpful_5: 'bulb', streak_7: 'flame', streak_30: 'shield-check', veteran_6m: 'trophy', allrounder: 'award' }
function achievementIconName(achId?: string): string { return (achId && achIconMap[achId]) || 'award' }

const {
  posts, loading, postsFetchFailed, filteredPosts,
  fetchPosts, toggleLike, toggleBookmark, deletePost,
} = useUserProfilePosts({
  profile, encodedProfileId, tab, authHeaders,
  handleSessionExpired, showToast, filterCommunityPosts,
})

const visibleProfileTabs = computed<ProfileTab[]>(() => {
  const tabs: ProfileTab[] = ['posts', 'reviews', 'timeline']
  if (isSelf.value) tabs.push('saved', 'collections')
  return tabs
})
const activeTabId = computed(() => `profile-tab-${tab.value}`), activePanelId = computed(() => `profile-panel-${tab.value}`)

function normalizeVisibleProfileTab(value: unknown): ProfileTab {
  const next = normalizeProfileTab(value)
  return (next === 'saved' || next === 'collections') && !isSelf.value ? 'posts' : next
}

function setProfileTab(next: ProfileTab) {
  tab.value = normalizeVisibleProfileTab(next)
}
function onProfileTabKeydown(event: KeyboardEvent) {
  const keys = ['ArrowLeft', 'ArrowRight', 'Home', 'End']
  if (!keys.includes(event.key)) return
  event.preventDefault()
  const tabs = visibleProfileTabs.value
  const current = Math.max(0, tabs.indexOf(tab.value))
  const firstTab = tabs[0] || 'posts'
  const lastTab = tabs[tabs.length - 1] || firstTab
  const next: ProfileTab = event.key === 'Home'
    ? firstTab
    : event.key === 'End'
      ? lastTab
      : event.key === 'ArrowRight'
        ? tabs[(current + 1) % tabs.length] || firstTab
        : tabs[(current - 1 + tabs.length) % tabs.length] || firstTab
  setProfileTab(next)
  nextTick(() => document.getElementById(`profile-tab-${next}`)?.focus())
}

watch(tab, (t) => {
  if (t === 'collections' && isSelf.value && !userCollections.value.length) fetchCollections()
  if (t === 'timeline' && !timelineItems.value.length) loadTimeline()
  const query = { ...route.query }
  if (t === 'posts') delete query.tab
  else query.tab = t
  navigateTo({ path: route.path, query }, { replace: true })
})
watch(() => route.query.tab, (value) => {
  const next = normalizeVisibleProfileTab(value)
  if (next !== tab.value) setProfileTab(next)
})
watch([isSelf, tab], ([self, active]) => {
  if (!self && (active === 'saved' || active === 'collections')) tab.value = 'posts'
}, { immediate: true })

watch(profile, syncViewerRelationship, { immediate: true })
watch(showMoreMenu, (v) => {
  if (import.meta.client) {
    if (v) setTimeout(() => document.addEventListener('click', onClickOutsideMore), 0)
    else document.removeEventListener('click', onClickOutsideMore)
  }
})

watch(userId, async () => {
  tab.value = 'posts'
  posts.value = []
  loading.value = true
  resetSocial()
  resetActivity()
  await refreshProfile()
  fetchPosts()
  checkFollowing()
  checkBlocked()
  loadHeatmap()
})

onMounted(() => {
  fetchPosts()
  checkFollowing()
  checkBlocked()
  loadHeatmap()
  if (isSelf.value) { loadAchievements() }
  if (tab.value === 'collections' && isSelf.value) fetchCollections()
})
onUnmounted(() => {
  document.removeEventListener('click', onClickOutsideMore)
})

await profileAsyncData
if (import.meta.server && profileNotFound.value) setResponseStatus(404)

useSeoMeta({
  title: () => `${profile.value?.display_name || 'Người dùng'} | Vĩnh Long 360`,
  description: () => `Trang cá nhân của ${profile.value?.display_name || 'thành viên'} trên cộng đồng Vĩnh Long 360.`,
  robots: () => (profile.value?.is_private || profileNotFound.value) ? 'noindex, nofollow' : 'index, follow',
  ogTitle: () => `${profile.value?.display_name || 'Người dùng'} | Vĩnh Long 360`,
  ogDescription: () => `Trang cá nhân của ${profile.value?.display_name || 'thành viên'} trên cộng đồng Vĩnh Long 360.`,
  ogUrl: () => canonicalUrl(publicProfilePath.value),
  ogImage: () => profileOgImage([profile.value?.cover_url || profile.value?.avatar].filter(Boolean) as string[]),
  twitterCard: 'summary_large_image',
})

const userProfileSchema = computed(() => {
  if (!profile.value || profile.value.is_private) return null
  const p = profile.value
  const pageUrl = canonicalUrl(publicProfilePath.value)
  return buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    {
      '@type': 'ProfilePage',
      '@id': `${pageUrl}#profile`,
      url: pageUrl,
      name: `${p.display_name || 'Người dùng'} | Vĩnh Long 360`,
      description: p.bio || `Trang cá nhân của ${p.display_name || 'thành viên'} trên cộng đồng Vĩnh Long 360.`,
      mainEntity: {
        '@type': 'Person',
        '@id': `${pageUrl}#person`,
        name: p.display_name || p.username || 'Thành viên Vĩnh Long 360',
        url: pageUrl,
        ...(p.bio ? { description: p.bio } : {}),
        ...(p.avatar ? { image: p.avatar } : {}),
        ...(p.reputation?.level_label ? { jobTitle: p.reputation.level_label } : {}),
      },
      speakable: buildSpeakableSpecification(['.profile-name', '.profile-bio']),
    },
  ])
})
const profileSchema = userProfileSchema

useHead(() => {
  const pageUrl = canonicalUrl(publicProfilePath.value)
  return {
    link: [{ rel: 'canonical', href: pageUrl }],
    script: profileSchema.value
      ? [{ key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(profileSchema.value) }]
      : [],
  }
})
</script>

<style scoped>
.user-profile-page { max-width: 680px; margin: 0 auto; }

.profile-cover { position: relative; border-radius: var(--radius-sheet); overflow: hidden; margin-bottom: calc(-1 * var(--space-8)); }
.cover-img { width: 100%; height: 200px; object-fit: cover; display: block; background: var(--color-surface-subtle); }
.cover-scrim { position: absolute; inset: 0; pointer-events: none; background: linear-gradient(to bottom, transparent 40%, color-mix(in srgb, var(--color-text) 18%, transparent)); }
.profile-avatar-wrap { position: absolute; bottom: calc(-1 * var(--space-6)); left: var(--space-5); z-index: 1; }
.profile-avatar-wrap .avatar { border: 5px solid var(--color-canvas); box-shadow: 0 0 0 1px var(--color-border); }

.profile-info { padding-top: var(--space-10); }
.profile-name-row { display: flex; align-items: center; gap: var(--space-3); flex-wrap: wrap; }
.profile-name-row h1 { flex: 1; min-width: 0; font-size: clamp(1.25rem, 2.5vw, 1.75rem); line-height: 1.24; letter-spacing: var(--tracking-tight); margin: 0; text-wrap: balance; overflow-wrap: break-word; }
.profile-name { font-family: var(--font-editorial); font-weight: 600; }
.profile-name-row .btn[aria-busy="true"] { pointer-events: none; }
.profile-name-row .btn-primary .spinner-sm { border-color: color-mix(in srgb, var(--color-on-action) 45%, transparent); border-top-color: var(--color-on-action); }

.profile-meta-row { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); margin-top: var(--space-2); }
.profile-handle { color: var(--color-text-muted); font-size: var(--text-sm); font-weight: var(--weight-semibold); overflow-wrap: anywhere; }
.profile-chip { display: inline-flex; align-items: center; gap: var(--space-1); min-height: 26px; padding: 0 var(--space-2); border-radius: var(--radius-pill); border: 1px solid var(--color-border); background: transparent; color: var(--color-text-muted); font-size: var(--text-xs); font-weight: var(--weight-medium); }
.profile-chip.is-private { color: var(--color-warning); }
.profile-chip.is-following { color: var(--color-action); border-color: var(--color-action-border); }
.profile-chip.is-verified { color: var(--color-text); }

.profile-more-wrap { position: relative; }
.btn-icon { min-width: 44px; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; padding: var(--space-1) var(--space-2); }
.profile-more-menu { position: absolute; right: 0; top: 100%; margin-top: var(--space-1); background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-surface); box-shadow: var(--shadow-md); z-index: var(--z-dropdown); min-width: 160px; overflow: hidden; }
.pm-item { display: block; width: 100%; text-align: left; padding: var(--space-2) var(--space-4); border: 0; background: none; font: inherit; font-size: var(--text-sm); color: var(--color-text); cursor: pointer; }
.pm-item:hover { background: var(--color-surface-subtle); }
.pm-item:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; }
.pm-danger { color: var(--color-error); }

.profile-bio { color: var(--color-text-muted); font-size: var(--text-sm); line-height: var(--leading-relaxed); margin-top: var(--space-2); max-width: 640px; overflow-wrap: break-word; }

.profile-reputation { display: flex; flex-wrap: wrap; gap: var(--space-2); margin: var(--space-2) 0 var(--space-3); }
.rep-level { display: inline-flex; align-items: center; gap: var(--space-1); min-height: 44px; font-weight: var(--weight-semibold); font-size: var(--text-sm); padding: var(--space-1) var(--space-3); border-radius: var(--radius-pill); background: var(--color-action-surface); color: var(--color-action); text-decoration: none; }
.rep-level:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.rep-level[data-level="4"] { background: color-mix(in srgb, var(--color-warning) 18%, var(--color-surface-subtle)); }
.rep-level-icon { width: 16px; height: 16px; flex-shrink: 0; }
.rep-badge { display: inline-flex; align-items: center; gap: 4px; font-size: var(--text-xs); min-height: 32px; padding: var(--space-1) var(--space-2); border-radius: var(--radius-pill); background: var(--color-surface-subtle); border: 1px solid var(--color-border); color: var(--color-text-muted); }
.rep-badge-icon { width: 13px; height: 13px; flex-shrink: 0; }

.xp-bar-wrap { display: flex; align-items: center; gap: var(--space-2); margin-top: var(--space-1); }
.xp-bar, .pc-bar, .bs-bar { background: var(--color-border); border-radius: var(--radius-pill); overflow: hidden; }
.xp-bar, .pc-bar { flex: 1; height: 6px; }
.xp-fill, .pc-fill, .bs-fill { height: 100%; background: var(--color-action); border-radius: var(--radius-pill); }
.xp-label { font-size: var(--text-2xs); color: var(--color-text-muted); white-space: nowrap; }
.streak-chip { display: inline-flex; align-items: center; gap: var(--space-1); margin-top: var(--space-2); padding: var(--space-1) var(--space-2); background: color-mix(in srgb, var(--color-warning) 12%, transparent); border-radius: var(--radius-pill); font-size: var(--text-xs); font-weight: var(--weight-medium); color: var(--color-text); }

.badge-showcase { margin: var(--space-3) 0; }
.bs-title { font-weight: var(--weight-semibold); font-size: var(--text-sm); cursor: pointer; padding: var(--space-2) 0; color: var(--color-text); }
.bs-cat { margin-top: var(--space-3); }
.bs-cat-title { font-size: var(--text-xs); font-weight: var(--weight-semibold); color: var(--color-text-muted); margin: 0 0 var(--space-2); }
.bs-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 0 var(--space-5); margin-top: var(--space-2); border-block-start: 1px solid var(--color-border); }
.bs-card { display: flex; align-items: flex-start; gap: var(--space-2); padding: var(--space-2) 0; border-block-end: 1px solid var(--color-border); background: transparent; }
.bs-card.bs-earned { border-block-end-color: var(--color-brand); }
.bs-card.bs-locked { opacity: 0.55; }
.bs-icon { font-size: 1.35rem; line-height: 1; flex-shrink: 0; }
.bs-card.bs-locked .bs-icon { filter: grayscale(1); }
.bs-info { min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.bs-label { font-size: var(--text-sm); font-weight: var(--weight-medium); color: var(--color-text); }
.bs-bar { height: 4px; margin-top: var(--space-1); }
.bs-date { font-size: var(--text-2xs); color: var(--color-success); }
.bs-hint { font-size: var(--text-2xs); color: var(--color-text-muted); }

.hairline-phusa { height: 1px; margin: var(--space-4) 0 0; background: var(--color-border); }
.profile-stats { display: flex; flex-wrap: wrap; gap: 0; margin-top: var(--space-4); border-block: 1px solid var(--color-border); }
.stat-item { display: flex; flex-direction: column; align-items: flex-start; gap: 2px; padding: var(--space-3) var(--space-4); background: transparent; border: 0; }
.stat-item + .stat-item { border-inline-start: 1px solid var(--color-border); }
.stat-item:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.stat-item strong { font-family: var(--font-editorial); font-size: var(--text-lg); font-weight: var(--weight-bold); font-variant-numeric: tabular-nums; }
.stat-item span { font-size: var(--text-xs); color: var(--color-text-muted); }
.stat-clickable { cursor: pointer; font: inherit; min-height: 44px; }
.stat-clickable:hover strong { color: var(--color-action); }

.profile-completion { margin: var(--space-3) 0; }
.pc-row { display: flex; align-items: center; justify-content: space-between; margin-bottom: var(--space-1); }
.pc-label { font-size: var(--text-sm); font-weight: 600; color: var(--color-text-muted); }
.pc-link { font-size: var(--text-sm); color: var(--color-action); text-decoration: none; }
.pc-hints { display: flex; flex-wrap: wrap; gap: var(--space-1); margin-top: var(--space-2); }
.pc-hint { font-size: var(--text-2xs); color: var(--color-text-muted); padding: 2px var(--space-2); border: 1px solid var(--color-border); border-radius: var(--radius-pill); }

.profile-private-notice { text-align: center; padding: var(--space-8) var(--space-4); color: var(--color-text-muted); font-size: var(--text-sm); }
.profile-loading { text-align: center; padding: var(--space-5) 0; }
.profile-loading .spinner { margin: 0 auto; }
.profile-skeleton { margin-top: var(--space-2); }

/* Underline tabs — aligned with /su-kien, /cong-dong & /da-luu */
.profile-tabs { display: flex; gap: var(--space-1); margin: var(--space-5) 0 var(--space-4); border-bottom: 1px solid var(--color-border); overflow-x: auto; -webkit-overflow-scrolling: touch; }
.profile-tab {
  min-height: 44px; display: inline-flex; align-items: center; padding: var(--space-2) var(--space-3);
  background: none; border: 0; border-bottom: 2px solid transparent; margin-bottom: -1px;
  cursor: pointer; white-space: nowrap; font-size: var(--text-sm); font-weight: var(--weight-medium); color: var(--color-text-muted);
  transition: color var(--duration-fast) var(--ease-out), border-color var(--duration-fast) var(--ease-out);
}
.profile-tab:hover { color: var(--color-text); }
.profile-tab.active { color: var(--color-action); border-bottom-color: var(--color-action); font-weight: var(--weight-semibold); }
.profile-tab:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; border-radius: var(--radius-control); }
.tab-count { margin-left: var(--space-2); padding: 0 var(--space-2); border-radius: var(--radius-pill); background: var(--color-action-surface); color: var(--color-action); font-size: var(--text-xs); font-weight: var(--weight-semibold); font-variant-numeric: tabular-nums; }

/* Follow modal */
.fm-overlay { position: fixed; inset: 0; z-index: var(--z-modal-high); background: color-mix(in srgb, var(--color-text) 45%, transparent); display: flex; align-items: center; justify-content: center; padding: var(--space-4); }
.fm-dialog { background: var(--color-surface); border-radius: var(--radius-sheet); width: 100%; max-width: 420px; max-height: 80vh; max-height: 80dvh; display: flex; flex-direction: column; box-shadow: var(--shadow-lg); overflow: hidden; }
.fm-head { display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid var(--color-border); padding-right: var(--space-2); }
.fm-tabs { display: flex; }
.fm-tab { flex: 1; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; padding: var(--space-3) var(--space-4); border: 0; border-bottom: 2px solid transparent; background: none; cursor: pointer; font-size: var(--text-sm); font-weight: var(--weight-semibold); color: var(--color-text-muted); }
.fm-tab.active { color: var(--color-text); border-bottom-color: var(--color-action); }
.fm-tab:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; }
.fm-close { border: 0; background: none; font-size: 1.4rem; cursor: pointer; color: var(--color-text-muted); min-width: 44px; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; border-radius: var(--radius-control); }
.fm-close:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.fm-body { overflow-y: auto; overscroll-behavior: contain; padding: var(--space-2); }
.fm-loading { display: flex; justify-content: center; padding: var(--space-5); }
.fm-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: var(--space-1); }
.fm-user { display: flex; align-items: center; gap: var(--space-3); min-height: 44px; padding: var(--space-2) var(--space-3); border-radius: var(--radius-surface); text-decoration: none; color: var(--color-text); }
.fm-user:hover { background: var(--color-surface-subtle); }
.fm-user:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.fm-avatar { width: 38px; height: 38px; display: inline-flex; align-items: center; justify-content: center; border-radius: var(--radius-pill); background: var(--color-brand); color: var(--color-on-action); font-weight: var(--weight-semibold); flex-shrink: 0; }
.fm-name { font-size: var(--text-sm); font-weight: var(--weight-medium); }
.fm-empty { display: flex; flex-direction: column; align-items: center; gap: var(--space-2); text-align: center; color: var(--color-text-muted); padding: var(--space-8) var(--space-4); font-size: var(--text-sm); }
.fm-empty-icon { font-size: 1.75rem; opacity: .5; }
.fm-empty p { margin: 0; }

/* Saved, Collections, Modal Form */
.saved-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: var(--space-4); margin-top: var(--space-2); }
.saved-cta { text-align: center; margin-top: var(--space-5); }
.collections-header { display: flex; justify-content: flex-end; margin-bottom: var(--space-4); }
.collections-loading { display: flex; align-items: center; gap: var(--space-2); justify-content: center; padding: var(--space-8) 0; color: var(--color-text-muted); font-size: var(--text-sm); }
.saved-card .card-b .place { overflow-wrap: break-word; }
.btn-danger-text { align-self: flex-start; min-height: 44px; display: inline-flex; align-items: center; color: var(--color-error); }
.btn-danger-text:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

.sf-field { display: flex; flex-direction: column; gap: var(--space-2); margin-bottom: var(--space-4); }
.sf-label { font-weight: var(--weight-semibold); font-size: var(--text-sm); color: var(--color-text); }
.sf-input { width: 100%; padding: var(--space-3); border: 1px solid var(--border-input); border-radius: var(--radius-control); background: var(--color-surface); color: var(--color-text); font: inherit; font-size: var(--text-sm); resize: vertical; }
.sf-input:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-color: var(--color-action); }
.sf-actions { display: flex; justify-content: flex-end; gap: var(--space-3); margin-top: var(--space-2); }

/* Timeline & Heatmap */
.timeline-feed { display: flex; flex-direction: column; border-block-start: 1px solid var(--color-border); }
.timeline-item { display: flex; gap: var(--space-3); padding: var(--space-3) 0; border-block-end: 1px solid var(--color-border); background: transparent; }
.tl-icon { font-size: 1.2rem; flex-shrink: 0; width: 2rem; text-align: center; color: var(--color-text-muted); }
.tl-body { flex: 1; min-width: 0; }
.tl-text { margin: 0; color: var(--color-text); font-size: var(--text-sm); }
.tl-preview { margin: var(--space-1) 0 0; color: var(--color-text-muted); font-size: var(--text-sm); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tl-time { font-size: var(--text-xs); color: var(--color-text-muted); }
.tl-rating { margin-left: var(--space-1); }
.timeline-sentinel { height: 1px; }

.heatmap-section { margin: var(--space-3) 0; }
.heatmap-title { font-size: var(--text-xs); font-weight: 600; color: var(--color-text-muted); margin-bottom: var(--space-2); }
.heatmap-summary { cursor: pointer; list-style: none; }
.heatmap-summary::-webkit-details-marker { display: none; }
.heatmap-summary::before { content: "▸ "; display: inline-block; }
details[open] > .heatmap-summary::before { content: "▾ "; }
.heatmap-grid { display: flex; gap: 3px; overflow-x: auto; padding-bottom: var(--space-1); }
.hm-week { display: flex; flex-direction: column; gap: 3px; }
.hm-cell { width: 11px; height: 11px; border-radius: 2px; background: var(--color-border); }
.hm-cell[data-level="1"] { background: color-mix(in srgb, var(--color-success) 30%, var(--color-border)); }
.hm-cell[data-level="2"] { background: color-mix(in srgb, var(--color-success) 55%, transparent); }
.hm-cell[data-level="3"] { background: color-mix(in srgb, var(--color-success) 78%, transparent); }
.hm-cell[data-level="4"] { background: var(--color-success); }

.post-list-enter-active, .fade-enter-active { transition: opacity .25s var(--ease-out); }
.post-list-leave-active, .fade-leave-active { transition: opacity .15s var(--ease-out); }
.post-list-enter-from, .post-list-leave-to, .fade-enter-from, .fade-leave-to { opacity: 0; }

@media (max-width: 640px) {
  .sf-input { font-size: var(--text-base, 16px); }
}
@media (max-width: 480px) {
  .profile-name-row { flex-direction: column; align-items: flex-start; }
  .profile-name-row .btn:not(.btn-icon) { width: 100%; justify-content: center; }
  .profile-stats { gap: var(--space-3); overflow-x: auto; -webkit-overflow-scrolling: touch; }
}
@media (prefers-reduced-motion: reduce) {
  .post-list-enter-active, .post-list-leave-active, .fade-enter-active, .fade-leave-active, .profile-tab { transition: none; }
}
</style>
