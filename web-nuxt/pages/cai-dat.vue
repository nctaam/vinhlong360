<template>
  <section class="page settings-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Cài đặt' }]" :json-ld="true" />

    <div v-if="!isLoggedIn" class="settings-guest card">
      <h1 class="settings-title">Cài đặt tài khoản</h1>
      <p>Bạn cần đăng nhập để chỉnh sửa hồ sơ.</p>
      <button type="button" class="btn btn-primary" @click="openAuth()">Đăng nhập</button>
    </div>

    <template v-else>
    <h1 class="settings-title">Cài đặt tài khoản</h1>
    <p class="settings-dek">Quản lý thông tin cá nhân, bảo mật tài khoản và tùy chọn giao diện hiển thị.</p>

    <div class="settings-hash-anchors" aria-hidden="true">
      <span v-for="t in tabsForNavigation.filter(tab => tab.key !== 'khu-vuc-de-xuat')" :id="t.key" :key="`anchor-${t.key}`"></span>
    </div>

    <!-- Tab navigation -->
    <nav class="settings-tabs" role="tablist" aria-label="Cài đặt" aria-orientation="horizontal" @keydown="onTabKeydown">
      <button
        v-for="t in tabsForNavigation" :key="t.key" type="button" role="tab"
        :id="`tab-${t.key}`"
        class="settings-tab" :class="{ active: activeTab === t.key }"
        :aria-selected="activeTab === t.key"
        :aria-controls="t.key === 'khu-vuc-de-xuat' ? t.key : `panel-${t.key}`"
        :tabindex="activeTab === t.key ? 0 : -1"
        @click="setTab(t.key)"
      >
        <IconLine class="settings-tab-icon" :name="t.icon" aria-hidden="true" />
        {{ t.label }}
      </button>
    </nav>

    <!-- Tab: Hồ sơ -->
    <div v-show="activeTab === 'ho-so'" id="panel-ho-so" class="settings-section" role="tabpanel" aria-labelledby="tab-ho-so" :hidden="activeTab !== 'ho-so'" :tabindex="activeTab === 'ho-so' ? 0 : -1">
      <h2>Hồ sơ cá nhân</h2>
      <form class="settings-form" @submit.prevent="save">
        <div class="sf-avatar-section">
          <div class="sf-avatar-preview">
            <img v-if="(avatarPreview || user?.avatar_url) && !avatarBroken" :src="avatarPreview || user?.avatar_url!" alt="Ảnh đại diện" class="sf-avatar-img" width="96" height="96" loading="lazy" decoding="async" @error="avatarBroken = true" />
            <AvatarPlaceholder v-if="avatarBroken || (!avatarPreview && !user?.avatar_url)" :initial="user?.display_name?.[0]?.toUpperCase()" />
          </div>
          <div class="sf-avatar-info">
            <span class="sf-label">Ảnh đại diện</span>
            <span class="sf-hint">JPEG, PNG hoặc WebP. Tối đa 12 MB.</span>
            <button type="button" class="btn btn-ghost btn-sm" :disabled="uploadingAvatar" @click="($refs.avatarInput as HTMLInputElement)?.click()">
              {{ uploadingAvatar ? 'Đang tải…' : 'Đổi ảnh' }}
            </button>
          </div>
          <input id="cd-avatar-input" name="avatar" ref="avatarInput" type="file" accept="image/jpeg,image/png,image/webp" hidden aria-label="Tải lên ảnh đại diện" @change="onAvatarChange" />
        </div>

        <div class="sf-cover-section">
          <div class="sf-cover-preview">
            <img v-if="coverPreview || user?.cover_url" :src="coverPreview || user?.cover_url!" alt="Ảnh bìa" class="sf-cover-img" width="640" height="160" loading="lazy" decoding="async" @error="(e: Event) => ((e.target as HTMLImageElement).style.opacity = '.15')" />
            <div v-else class="sf-cover-placeholder">
              <span>Chưa có ảnh bìa</span>
            </div>
          </div>
          <div class="sf-avatar-info">
            <span class="sf-label">Ảnh bìa</span>
            <span class="sf-hint">Ảnh ngang, tỷ lệ 3:1. Tối đa 12 MB.</span>
            <button type="button" class="btn btn-ghost btn-sm" :disabled="uploadingCover" @click="($refs.coverInput as HTMLInputElement)?.click()">
              {{ uploadingCover ? 'Đang tải…' : 'Đổi ảnh bìa' }}
            </button>
          </div>
          <input id="cd-cover-input" name="cover" ref="coverInput" type="file" accept="image/jpeg,image/png,image/webp" hidden aria-label="Tải lên ảnh bìa" @change="onCoverChange" />
        </div>

        <div class="sf-field sf-readonly-group">
          <span class="sf-label">Số điện thoại <span class="sf-hint">(không thể thay đổi)</span></span>
          <input id="cd-phone" name="phone" type="tel" class="sf-input sf-readonly" :value="user?.phone" readonly tabindex="0" autocomplete="tel" aria-label="Số điện thoại" />
        </div>

        <div class="sf-field sf-readonly-group">
          <span class="sf-label">Tên tài khoản <span class="sf-hint">(không thể thay đổi)</span></span>
          <div class="sf-username-row">
            <span class="sf-username-prefix">vinhlong360.vn/nguoi-dung/</span>
            <input id="cd-username" name="username" type="text" class="sf-input sf-username-input sf-readonly" :value="user?.username || user?.id || 'Chưa đặt'" readonly tabindex="0" autocomplete="username" aria-label="Tên tài khoản" />
          </div>
        </div>

        <label class="sf-field">
          <span class="sf-label">Họ và tên</span>
          <input id="cd-full-name" name="full_name" v-model="fullName" type="text" class="sf-input" autocomplete="name" aria-label="Họ và tên thật" maxlength="100" placeholder="Ví dụ: Nguyễn Minh An" />
        </label>

        <label class="sf-field">
          <span class="sf-label">Tên hiển thị</span>
          <input id="cd-display-name" name="display_name" v-model="displayName" type="text" class="sf-input" autocomplete="nickname" aria-label="Tên bạn muốn hiển thị" enterkeyhint="done" maxlength="50" required :aria-invalid="!!nameError" :aria-describedby="nameError ? 'cd-err-name' : undefined" placeholder="Tên hiển thị trên cộng đồng" />
          <span v-if="nameError" id="cd-err-name" class="sf-error" role="alert">{{ nameError }}</span>
        </label>

        <label class="sf-field">
          <span class="sf-label">Giới thiệu <span class="sf-hint">({{ bio.length }}/300)</span></span>
          <textarea id="cd-bio" name="bio" v-model="bio" class="sf-input sf-textarea" autocomplete="off" maxlength="300" rows="4" placeholder="Đôi dòng về bạn (không bắt buộc)"></textarea>
        </label>

        <label class="sf-field">
          <span class="sf-label">Email</span>
          <input id="cd-email" name="email" v-model="email" type="email" class="sf-input" aria-label="Địa chỉ email" maxlength="200" placeholder="email@example.com" autocomplete="email" spellcheck="false" />
        </label>

        <label class="sf-field">
          <span class="sf-label">Thông tin liên hệ <span class="sf-hint">(Zalo, Facebook, v.v.)</span></span>
          <textarea id="cd-contact-info" name="contact_info" v-model="contactInfo" class="sf-input sf-textarea" autocomplete="off" maxlength="500" rows="2" placeholder="Zalo: 0901234567, Facebook: facebook.com/ten-cua-ban"></textarea>
        </label>

        <div class="sf-actions">
          <button type="submit" class="btn btn-primary" :disabled="saving" :aria-busy="saving">
            <span v-if="saving" class="spinner spinner-sm" aria-hidden="true"></span>
            {{ saving ? 'Đang lưu…' : 'Lưu thay đổi' }}
          </button>
          <NuxtLink v-if="user" :to="userPath(user.username || user.id)" class="btn btn-ghost">Xem hồ sơ</NuxtLink>
        </div>
      </form>
    </div>

    <!-- Tab: Bảo mật -->
    <div v-if="activeTab === 'bao-mat'" id="panel-bao-mat" role="tabpanel" aria-labelledby="tab-bao-mat">
      <div class="settings-section">
        <h2>Mật khẩu</h2>
        <p v-if="hasPasswordKnown && !hasPassword" class="sf-hint">Bạn chưa đặt mật khẩu. Đặt mật khẩu để đăng nhập nhanh hơn.</p>
        <form class="settings-form" @submit.prevent="savePassword">
          <label v-if="hasPassword" class="sf-field">
            <span class="sf-label">Mật khẩu hiện tại</span>
            <input id="cd-current-pw" name="current_password" v-model="currentPw" type="password" class="sf-input" autocomplete="current-password" aria-label="Mật khẩu hiện tại" required />
          </label>
          <label class="sf-field">
            <span class="sf-label">{{ hasPassword ? 'Mật khẩu mới' : 'Đặt mật khẩu' }}</span>
            <input id="cd-new-pw" name="new_password" v-model="newPw" type="password" class="sf-input" minlength="6" autocomplete="new-password" aria-label="Mật khẩu mới" :aria-invalid="Boolean(newPw && newPw.length < 6) || undefined" :aria-describedby="newPw && newPw.length < 6 ? 'cd-err-newpw' : undefined" required />
            <span v-if="newPw && newPw.length < 6" id="cd-err-newpw" class="sf-error" role="alert">Mật khẩu tối thiểu 6 ký tự</span>
            <div v-if="newPw" class="pw-strength" aria-live="polite">
              <div class="pw-bar">
                <span v-for="i in 4" :key="i" :class="['pw-segment', { filled: i <= pwStrength.score }]" :style="i <= pwStrength.score ? { background: pwStrength.color } : {}"></span>
              </div>
              <span class="pw-label" :style="{ color: pwStrength.color }">{{ pwStrength.label }}</span>
            </div>
          </label>
          <label class="sf-field">
            <span class="sf-label">Xác nhận mật khẩu</span>
            <input id="cd-confirm-pw" name="confirm_password" v-model="confirmPw" type="password" class="sf-input" minlength="6" autocomplete="new-password" aria-label="Xác nhận mật khẩu" :aria-invalid="Boolean(confirmPw && confirmPw !== newPw) || undefined" :aria-describedby="confirmPw && confirmPw !== newPw ? 'cd-err-confirmpw' : undefined" required />
            <span v-if="confirmPw && confirmPw !== newPw" id="cd-err-confirmpw" class="sf-error" role="alert">Mật khẩu xác nhận không khớp</span>
          </label>
          <div class="sf-actions">
            <button type="submit" class="btn btn-primary" :disabled="savingPw">
              {{ savingPw ? 'Đang lưu…' : (hasPassword ? 'Đổi mật khẩu' : 'Đặt mật khẩu') }}
            </button>
          </div>
        </form>
      </div>

      <div class="settings-section">
        <h2>Xác thực 2 bước</h2>
        <div v-if="twoFALoading" class="sf-loading" role="status" aria-label="Đang tải trạng thái xác thực 2 bước"><div class="spinner spinner-sm"></div> Đang tải…</div>
        <template v-else-if="recoveryCodes.length">
          <p class="sf-hint">Lưu các mã khôi phục này ở nơi an toàn, mỗi mã dùng một lần khi mất thiết bị.</p>
          <ul class="recovery-list"><li v-for="c in recoveryCodes" :key="c"><code>{{ c }}</code></li></ul>
          <div class="rc-actions">
            <button type="button" class="btn btn-secondary btn-sm" @click="copyRecoveryCodes">Sao chép</button>
            <button type="button" class="btn btn-secondary btn-sm" @click="downloadRecoveryCodes">Tải xuống</button>
            <button type="button" class="btn btn-ghost btn-sm" @click="recoveryCodes = []">Đã lưu, đóng</button>
          </div>
        </template>
        <template v-else-if="twoFA.enabled">
          <p class="sf-hint"><IconLine name="check" aria-hidden="true" /> Đã bật. Còn {{ twoFA.recovery_remaining }} mã khôi phục.</p>
          <label class="sf-field">
            <span class="sf-label">Nhập mã để tắt xác thực 2 bước</span>
            <input id="cd-2fa-disable" name="disable_2fa_code" v-model="disableCode" type="text" autocomplete="one-time-code" spellcheck="false" class="sf-input" placeholder="Mã 6 số hoặc mã khôi phục" aria-label="Mã 6 số hoặc mã khôi phục" />
          </label>
          <button type="button" class="btn btn-danger-text btn-sm" :disabled="securityBusy" @click="withBusy(() => disable2FA())">Tắt xác thực 2 bước</button>
        </template>
        <template v-else-if="setupData">
          <p class="sf-hint">Quét mã QR bằng Google Authenticator / Authy, rồi nhập mã 6 số.</p>
          <img :src="setupData.qr" alt="Mã QR xác thực 2 bước" class="qr-img" width="180" height="180" loading="lazy" decoding="async" />
          <p class="sf-hint">Hoặc nhập khóa thủ công: <code>{{ setupData.secret }}</code></p>
          <label class="sf-field">
            <span class="sf-label">Mã xác nhận</span>
            <input id="cd-2fa-setup" name="setup_2fa_code" v-model="setupCode" type="text" inputmode="numeric" maxlength="6" autocomplete="one-time-code" spellcheck="false" class="sf-input" aria-label="Mã xác nhận 6 chữ số" />
          </label>
          <button type="button" class="btn btn-primary btn-sm" :disabled="securityBusy" @click="withBusy(() => confirm2FASetup())">Xác nhận và bật</button>
        </template>
        <template v-else>
          <p class="sf-hint">Thêm một lớp bảo vệ: yêu cầu mã từ ứng dụng xác thực khi đăng nhập.</p>
          <button type="button" class="btn btn-primary btn-sm" :disabled="securityBusy" @click="withBusy(() => begin2FASetup())">Bật xác thực 2 bước</button>
        </template>
      </div>

      <div class="settings-section">
        <h2>Phiên đăng nhập</h2>
        <div v-if="sessionsLoading" class="sf-loading" role="status" aria-label="Đang tải phiên"><div class="spinner spinner-sm"></div> Đang tải…</div>
        <div v-else-if="sessions.length" class="sessions-list">
          <div v-for="s in sessions" :key="s.id" :class="['session-item', { current: s.is_current }]">
            <div class="session-info">
              <span class="session-ua">{{ shortUA(s.user_agent) }}</span>
              <span class="sf-hint">{{ s.ip_address }} &middot; {{ timeAgo(s.created_at) }}</span>
            </div>
            <span v-if="s.is_current" class="session-badge">Hiện tại</span>
            <button v-else type="button" class="btn btn-ghost btn-sm btn-danger-text" :disabled="securityBusy" @click="withBusy(() => revokeSession(s.id))">Thu hồi</button>
          </div>
        </div>
        <p v-else class="sf-hint">Không có phiên nào.</p>
        <p v-if="hiddenSystemSessions" class="sf-hint session-system-note">
          Chỉ hiển thị các thiết bị bạn đang đăng nhập.
        </p>
      </div>

      <div v-if="twoFA.enabled" class="settings-section">
        <h2>Thiết bị tin cậy</h2>
        <div v-if="trustedDevices.length" class="sessions-list">
          <div v-for="d in trustedDevices" :key="d.id" class="session-item">
            <div class="session-info">
              <span class="session-ua">{{ d.device_name || 'Thiết bị' }}</span>
              <span class="sf-hint">{{ d.ip }} &middot; {{ timeAgo(d.last_used_at) }}</span>
            </div>
            <button type="button" class="btn btn-ghost btn-sm btn-danger-text" :disabled="securityBusy" @click="withBusy(() => removeTrustedDevice(d.id))">Xóa</button>
          </div>
        </div>
        <p v-else class="sf-hint">Chưa có thiết bị tin cậy nào.</p>
      </div>

      <div class="settings-section">
        <h2>Lịch sử đăng nhập</h2>
        <div v-if="loginHistoryLoading" class="sf-loading" role="status" aria-label="Đang tải lịch sử"><div class="spinner spinner-sm"></div> Đang tải…</div>
        <div v-else-if="loginHistory.length" class="sessions-list">
          <div v-for="h in loginHistory" :key="h.id" :class="['session-item', { 'login-fail': !h.success }]">
            <div class="session-info">
              <span class="session-ua">{{ h.method === 'otp' ? 'OTP' : 'Mật khẩu' }} · {{ h.success ? 'Thành công' : 'Thất bại' }}</span>
              <span class="sf-hint">{{ h.ip }} &middot; {{ timeAgo(h.created_at) }}</span>
            </div>
            <IconLine :class="h.success ? 'login-ok' : 'login-bad'" :name="h.success ? 'check' : 'x'" aria-hidden="true" />
          </div>
        </div>
        <p v-else class="sf-hint">Chưa có lịch sử.</p>
      </div>
    </div>

    <!-- Tab: Thông báo -->
    <div v-if="activeTab === 'thong-bao'" id="panel-thong-bao" class="settings-section" role="tabpanel" aria-labelledby="tab-thong-bao">
      <h2>Tùy chọn thông báo</h2>
      <p class="sf-hint sf-hint-spaced">Chọn loại thông báo bạn muốn nhận.</p>
      <div v-if="notifPrefsLoading" class="sf-loading" role="status" aria-label="Đang tải tùy chọn"><div class="spinner spinner-sm"></div> Đang tải…</div>
      <div v-else class="notif-prefs">
        <label v-for="np in NOTIF_TYPES" :key="np.key" class="notif-pref-item">
          <div class="notif-pref-info">
            <IconLine class="notif-pref-icon" :name="np.icon" aria-hidden="true" />
            <div>
              <strong>{{ np.label }}</strong>
              <span class="sf-hint">{{ np.desc }}</span>
            </div>
          </div>
          <input :id="`cd-notif-${np.key}`" :name="`notif_${np.key}`" type="checkbox" role="switch" :checked="notifPrefs[np.pref]" :aria-checked="Boolean(notifPrefs[np.pref])" class="toggle" @change="toggleNotifPref(np.pref)" />
        </label>
      </div>
    </div>

    <!-- Tab: Giao diện -->
    <div v-if="activeTab === 'giao-dien'" id="panel-giao-dien" class="settings-section" role="tabpanel" aria-labelledby="tab-giao-dien">
      <h2>Giao diện</h2>
      <div class="sf-field">
        <span class="sf-label">Chế độ màu</span>
        <div class="theme-options" role="group" aria-label="Chọn chế độ màu">
          <button type="button" :class="['theme-btn', { active: colorMode === 'parchment' }]" :aria-pressed="colorMode === 'parchment'" @click="setColorMode('parchment')">
            <IconLine class="theme-icon" name="sun" aria-hidden="true" /> Nền sáng mặc định
          </button>
          <button type="button" :class="['theme-btn', { active: colorMode === 'nocturne' }]" :aria-pressed="colorMode === 'nocturne'" @click="setColorMode('nocturne')">
            <IconLine class="theme-icon" name="moon" aria-hidden="true" /> Nền tối
          </button>
        </div>
        <span class="sf-hint">Giao diện chỉ đổi khi bạn chọn; hệ thống không tự đổi theo thiết bị hoặc thời gian.</span>
      </div>
      <div class="notif-prefs">
        <label class="notif-pref-item" for="cd-pref-compact">
          <div class="notif-pref-info">
            <IconLine class="notif-pref-icon" name="list" aria-hidden="true" />
            <div>
              <strong>Bố cục gọn hơn</strong>
              <span class="sf-hint">Giảm khoảng đệm để xem được nhiều nội dung hơn trên một màn hình.</span>
            </div>
          </div>
          <input id="cd-pref-compact" name="pref_compact" type="checkbox" role="switch" class="toggle" :checked="accessibility.profile.value.density === 'compact'" :aria-checked="accessibility.profile.value.density === 'compact'" @change="accessibility.setProfile({ density: accessibility.profile.value.density === 'compact' ? 'comfortable' : 'compact' })" />
        </label>
        <label class="notif-pref-item" for="cd-pref-contrast">
          <div class="notif-pref-info">
            <IconLine class="notif-pref-icon" name="sun" aria-hidden="true" />
            <div>
              <strong>Tăng độ tương phản</strong>
              <span class="sf-hint">Làm rõ viền và chữ để dễ đọc hơn dưới ánh sáng mạnh.</span>
            </div>
          </div>
          <input id="cd-pref-contrast" name="pref_high_contrast" type="checkbox" role="switch" class="toggle" :checked="accessibility.profile.value.highContrast" :aria-checked="accessibility.profile.value.highContrast" @change="accessibility.setProfile({ highContrast: !accessibility.profile.value.highContrast })" />
        </label>
        <label class="notif-pref-item" for="cd-pref-motion">
          <div class="notif-pref-info">
            <IconLine class="notif-pref-icon" name="eye-off" aria-hidden="true" />
            <div>
              <strong>Giảm chuyển động</strong>
              <span class="sf-hint">Hạn chế hiệu ứng chuyển cảnh để tránh gây mỏi mắt.</span>
            </div>
          </div>
          <input id="cd-pref-motion" name="pref_reduced_motion" type="checkbox" role="switch" class="toggle" :checked="accessibility.profile.value.reducedMotion" :aria-checked="accessibility.profile.value.reducedMotion" @change="accessibility.setProfile({ reducedMotion: !accessibility.profile.value.reducedMotion })" />
        </label>
      </div>
    </div>

    <!-- Tab: Quyền riêng tư -->
    <div v-if="activeTab === 'rieng-tu'" id="panel-rieng-tu" class="settings-section" role="tabpanel" aria-labelledby="tab-rieng-tu">
      <h2>Quyền riêng tư và dữ liệu</h2>
      <p class="sf-hint sf-hint-spaced">Minh bạch dữ liệu cá nhân, không theo dõi người dùng, tuân thủ Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP.</p>

      <ul class="privacy-list">
        <li class="privacy-list-item">
          <div>
            <strong>Không theo dõi người dùng</strong>
            <p class="sf-hint">Không gắn trình theo dõi, không nhúng mã quảng cáo bên thứ ba và không bán dữ liệu hành vi.</p>
          </div>
        </li>
        <li class="privacy-list-item">
          <div>
            <strong>Kiểm soát cục bộ</strong>
            <p class="sf-hint">Cài đặt cá nhân và dữ liệu tạm được lưu trực tiếp trên trình duyệt của bạn.</p>
          </div>
          <button type="button" class="btn btn-secondary btn-sm" @click="clearLocalData">Xóa bộ nhớ đệm thiết bị</button>
        </li>
        <li class="privacy-list-item">
          <div>
            <strong>Quyền sở hữu dữ liệu (Luật 91/2025/QH15)</strong>
            <p class="sf-hint">Quyền được biết, truy cập, chỉnh sửa và yêu cầu xóa dữ liệu cá nhân bất kỳ lúc nào.</p>
          </div>
          <NuxtLink to="/chinh-sach-bao-mat" class="btn btn-ghost btn-sm">Chính sách bảo mật</NuxtLink>
        </li>
      </ul>

      <h3 class="privacy-subhead">Phạm vi hiển thị cộng đồng</h3>

      <div v-if="privacyLoading" class="sf-loading" role="status" aria-label="Đang tải cài đặt"><div class="spinner spinner-sm"></div> Đang tải…</div>
      <div v-else class="settings-form">
        <div class="sf-field">
          <span class="sf-label">Ai xem được hồ sơ?</span>
          <span class="sf-hint">Kiểm soát ai có thể xem bài viết, hoạt động và danh sách yêu thích.</span>
          <div class="theme-options" role="group" aria-label="Phạm vi xem hồ sơ">
            <button type="button" :class="['theme-btn', { active: privacy.profile_visibility === 'public' }]" :aria-pressed="privacy.profile_visibility === 'public'" @click="setPrivacy('profile_visibility', 'public')">
              Công khai
            </button>
            <button type="button" :class="['theme-btn', { active: privacy.profile_visibility === 'followers' }]" :aria-pressed="privacy.profile_visibility === 'followers'" @click="setPrivacy('profile_visibility', 'followers')">
              Người theo dõi
            </button>
            <button type="button" :class="['theme-btn', { active: privacy.profile_visibility === 'private' }]" :aria-pressed="privacy.profile_visibility === 'private'" @click="setPrivacy('profile_visibility', 'private')">
              Riêng tư
            </button>
          </div>
        </div>
        <label class="notif-pref-item" for="cd-privacy-activity">
          <div class="notif-pref-info">
            <IconLine class="notif-pref-icon" name="chart" aria-hidden="true" />
            <div>
              <strong>Hiển thị hoạt động</strong>
              <span class="sf-hint">Cho người khác xem bạn đã thích, bình luận gì gần đây.</span>
            </div>
          </div>
          <input id="cd-privacy-activity" name="show_activity" type="checkbox" role="switch" class="toggle" :checked="privacy.show_activity" :aria-checked="Boolean(privacy.show_activity)" @change="setPrivacy('show_activity', !privacy.show_activity)" />
        </label>
        <label class="notif-pref-item" for="cd-privacy-saved">
          <div class="notif-pref-info">
            <IconLine class="notif-pref-icon" name="bookmark" aria-hidden="true" />
            <div>
              <strong>Hiển thị danh sách đã lưu</strong>
              <span class="sf-hint">Cho người khác xem địa điểm bạn đã lưu.</span>
            </div>
          </div>
          <input id="cd-privacy-saved" name="show_saved" type="checkbox" role="switch" class="toggle" :checked="privacy.show_saved" :aria-checked="Boolean(privacy.show_saved)" @change="setPrivacy('show_saved', !privacy.show_saved)" />
        </label>
      </div>
    </div>

    <!-- Tab: Khu vực & đề xuất -->
    <SettingsPreferencesTab
      v-if="ff('preference_ui_v1')"
      :active="activeTab === 'khu-vuc-de-xuat'"
    />


    <!-- Tab: Người chặn -->
    <div v-if="activeTab === 'chan'" id="panel-chan" class="settings-section" role="tabpanel" aria-labelledby="tab-chan">
      <h2>Người bị chặn</h2>
      <div v-if="blockedLoading" class="sf-hint">Đang tải…</div>
      <div v-else-if="blockedUsers.length" class="sessions-list">
        <div v-for="b in blockedUsers" :key="b.id" class="session-item">
          <div class="session-info">
            <NuxtLink :to="userPath(b.username || b.id)" class="session-ua">{{ b.display_name || 'Người dùng' }}</NuxtLink>
          </div>
          <button type="button" class="btn btn-ghost btn-sm" :disabled="securityBusy" @click="withBusy(() => unblockUser(b.id, b.display_name))">Bỏ chặn</button>
        </div>
      </div>
      <p v-else class="sf-hint">Bạn chưa chặn ai.</p>
    </div>

    <!-- Tab: Người tắt tiếng -->
    <div v-if="activeTab === 'tat-tieng'" id="panel-tat-tieng" class="settings-section" role="tabpanel" aria-labelledby="tab-tat-tieng">
      <h2>Người bị tắt tiếng</h2>
      <p class="sf-hint sf-hint-spaced">Bài viết và bình luận của người bị tắt tiếng sẽ ẩn khỏi bảng tin của bạn, nhưng họ vẫn có thể xem nội dung của bạn.</p>
      <div v-if="mutedLoading" class="sf-loading" role="status"><div class="spinner spinner-sm"></div> Đang tải…</div>
      <div v-else-if="mutedUsers.length" class="sessions-list">
        <div v-for="m in mutedUsers" :key="m.id" class="session-item">
          <div class="session-info">
            <NuxtLink :to="userPath(m.username || m.id)" class="session-ua">{{ m.display_name || 'Người dùng' }}</NuxtLink>
          </div>
          <button type="button" class="btn btn-ghost btn-sm" :disabled="securityBusy" @click="withBusy(() => unmuteUser(m.id, m.display_name))">Bỏ tắt tiếng</button>
        </div>
      </div>
      <p v-else class="sf-hint">Bạn chưa tắt tiếng ai.</p>
    </div>

    <!-- Tab: Bài đã ẩn -->
    <div v-if="activeTab === 'bai-da-an'" id="panel-bai-da-an" class="settings-section" role="tabpanel" aria-labelledby="tab-bai-da-an">
      <h2>Bài viết đã ẩn</h2>
      <p class="sf-hint sf-hint-spaced">
        Những bài bạn đã ẩn sẽ không xuất hiện trong bảng tin cộng đồng của bạn nữa.
        Đây là lựa chọn riêng của bạn, người khác vẫn thấy bài bình thường.
      </p>
      <div v-if="hiddenLoading && !hiddenPosts.length" class="sf-loading" role="status"><div class="spinner spinner-sm"></div> Đang tải…</div>
      <div v-else-if="hiddenError && !hiddenPosts.length" class="sf-hint" role="alert">
        Không thể tải danh sách bài đã ẩn.
        <button type="button" class="btn btn-ghost btn-sm" @click="loadHiddenPosts(true)">Thử lại</button>
      </div>
      <template v-else-if="hiddenPosts.length">
        <div class="sessions-list">
          <div v-for="p in hiddenPosts" :key="p.id" class="session-item" data-testid="hidden-post-row">
            <div class="session-info">
              <NuxtLink :to="postPath(p.id)" class="session-ua">{{ hiddenPostExcerpt(p) }}</NuxtLink>
              <span class="sf-hint">{{ p.display_name || 'Người dùng' }}<template v-if="p.entity_name"> · {{ p.entity_name }}</template></span>
            </div>
            <button
              type="button" class="btn btn-ghost btn-sm"
              data-post-action="unhide"
              :disabled="unhidingId === p.id"
              @click="unhideHiddenPost(p.id)"
            >{{ unhidingId === p.id ? 'Đang bỏ ẩn…' : 'Bỏ ẩn' }}</button>
          </div>
        </div>
        <button v-if="hiddenHasMore" type="button" class="btn btn-ghost btn-sm" :disabled="hiddenLoading" @click="loadHiddenPosts()">
          {{ hiddenLoading ? 'Đang tải…' : 'Xem thêm' }}
        </button>
      </template>
      <p v-else class="sf-hint">Bạn chưa ẩn bài viết nào.</p>
    </div>

    <!-- Tab: Dữ liệu và pháp lý -->
    <div v-if="activeTab === 'du-lieu'" id="panel-du-lieu" class="settings-section" role="tabpanel" aria-labelledby="tab-du-lieu">
      <h2>Dữ liệu và pháp lý</h2>

      <div class="dl-section">
        <h3>Xuất dữ liệu</h3>
        <p class="sf-hint">Tải toàn bộ dữ liệu tài khoản (hồ sơ, bài viết, bình luận, lưu, theo dõi) dưới dạng JSON.</p>
        <button type="button" class="btn btn-secondary" :disabled="exportLoading" @click="exportData">
          {{ exportLoading ? 'Đang tạo…' : 'Tải dữ liệu' }}
        </button>
      </div>

      <div class="dl-section">
        <h3>Lịch sử đồng ý</h3>
        <p class="sf-hint">Các sự kiện đồng ý điều khoản và chính sách bảo mật.</p>
        <div v-if="consentHistory.length" class="dl-consent-list">
          <div v-for="c in consentHistory" :key="c.id" class="dl-consent-item" :data-consent-id="c.id">
            <span class="dl-consent-ver">{{ c.version || 'Không rõ phiên bản' }}</span>
            <time class="dl-consent-time" :datetime="c.created_at">{{ formatConsentDate(c.created_at) }}</time>
          </div>
        </div>
        <p v-else-if="consentLoaded" class="sf-hint">Chưa có dữ liệu đồng ý.</p>
        <button v-if="!consentLoaded" type="button" class="btn btn-ghost btn-sm" data-action="load-consent-history" @click="loadConsent">Xem lịch sử</button>
      </div>
    </div>

    <!-- Tab: Nguy hiểm -->
    <div v-if="activeTab === 'nguy-hiem'" id="panel-nguy-hiem" class="settings-section settings-danger" role="tabpanel" aria-labelledby="tab-nguy-hiem">
      <h2>Vùng nguy hiểm</h2>
      <div class="danger-actions">
        <div class="danger-item">
          <div>
            <strong>Vô hiệu hóa tài khoản</strong>
            <p class="sf-hint">Tạm khóa tài khoản, đăng nhập lại bằng OTP để kích hoạt.</p>
          </div>
          <button type="button" class="btn btn-ghost btn-danger-text" @click="deactivate">Vô hiệu hóa</button>
        </div>
        <div class="danger-item">
          <div>
            <strong>Xóa tài khoản</strong>
            <p class="sf-hint">Lên lịch xóa vĩnh viễn sau thời gian chờ. Đăng nhập lại bằng OTP trong thời gian này sẽ hủy yêu cầu.</p>
          </div>
          <button type="button" class="btn btn-ghost btn-danger-text" data-action="delete-account" :disabled="deleteBusy" @click="deleteConfirmVisible = true">Xóa tài khoản</button>
        </div>
        <div v-if="deleteConfirmVisible" class="delete-confirm" role="group" aria-labelledby="delete-confirm-title">
          <div>
            <strong id="delete-confirm-title">Xác nhận lên lịch xóa tài khoản?</strong>
            <p>Yêu cầu này không xóa dữ liệu ngay. Máy chủ sẽ trả thời gian chờ và hướng dẫn hủy bằng OTP.</p>
          </div>
          <div class="delete-confirm-actions">
            <button type="button" class="btn btn-ghost" :disabled="deleteBusy" @click="deleteConfirmVisible = false">Giữ tài khoản</button>
            <button type="button" class="btn btn-danger" data-action="confirm-delete-account" :disabled="deleteBusy" @click="deleteAccount">{{ deleteBusy ? 'Đang lên lịch…' : 'Lên lịch xóa' }}</button>
          </div>
        </div>
        <p v-if="accountStatus" class="account-status" role="status" aria-live="polite">{{ accountStatus }}</p>
      </div>
    </div>
    </template>
  </section>
</template>

<script setup lang="ts">
import type { HideablePost } from '~/composables/useHiddenPosts'
import type { AccessibilityTheme } from '~/types/accessibility'
import { useSettingsSecurity } from '~/composables/useSettingsSecurity'
import { useSettingsModeration } from '~/composables/useSettingsModeration'
import { useSettingsAccountLifecycle } from '~/composables/useSettingsAccountLifecycle'
import { getStatusCode } from '~/composables/useFetchError'

const { user, isLoggedIn, authHeaders, fetchMe, handleSessionExpired } = useAuth()
const { enabled: ff } = useFeature()
const { openAuth } = useAuthModal()
const { show: showToast } = useToast()
const { confirmDialog: confirm } = useConfirm()
const { timeAgo } = useTimeAgo()
const colorModeState = useColorMode()
const accessibility = useAccessibilityProfile({ colorMode: colorModeState })
const colorMode = computed(() => accessibility.profile.value.theme)
watch(isLoggedIn, (v) => { if (!v) navigateTo('/') })
function setColorMode(mode: AccessibilityTheme) {
  accessibility.setProfile({ theme: mode })
}
useSeoMeta({
  title: 'Cài đặt | Vĩnh Long 360',
  description: 'Quản lý tài khoản cá nhân, bảo mật hai lớp, quyền riêng tư và tùy chỉnh giao diện trên Vĩnh Long 360.',
  ogTitle: 'Cài đặt | Vĩnh Long 360',
  ogDescription: 'Quản lý tài khoản cá nhân trên Vĩnh Long 360.',
  ogUrl: () => canonicalUrl('/cai-dat'),
  twitterCard: 'summary_large_image',
  robots: 'noindex, nofollow',
})
useHead(() => ({
  title: 'Cài đặt',
  link: [{ rel: 'canonical', href: canonicalUrl('/cai-dat') }],
}))

const TABS = [
  { key: 'ho-so', label: 'Hồ sơ', icon: 'user' },
  { key: 'bao-mat', label: 'Bảo mật', icon: 'shield' },
  { key: 'thong-bao', label: 'Thông báo', icon: 'bell' },
  { key: 'giao-dien', label: 'Giao diện', icon: 'settings' },
  { key: 'rieng-tu', label: 'Riêng tư', icon: 'shield-check' },
  { key: 'khu-vuc-de-xuat', label: 'Khu vực và đề xuất', icon: 'compass' },
  { key: 'chan', label: 'Chặn', icon: 'eye-off' },
  { key: 'tat-tieng', label: 'Tắt tiếng', icon: 'bell' },
  { key: 'bai-da-an', label: 'Bài đã ẩn', icon: 'eye-off' },
  { key: 'du-lieu', label: 'Dữ liệu', icon: 'clipboard-list' },
  { key: 'nguy-hiem', label: 'Nguy hiểm', icon: 'alert-triangle' },
] as const
type TabKey = typeof TABS[number]['key']

const tabsForNavigation = computed(() => TABS.filter(t => t.key !== 'khu-vuc-de-xuat' || ff('preference_ui_v1')))
const validKeys = computed(() => new Set(tabsForNavigation.value.map(t => t.key)))
const activeTab = ref<TabKey>('ho-so')

// ── Delegated Composable Domains ──
const {
  securityBusy, withBusy,
  currentPw, newPw, confirmPw, savingPw, pwStrength, hasPassword, hasPasswordKnown, savePassword,
  sessions, sessionsLoading, hiddenSystemSessions, loadSessions, shortUA, revokeSession,
  loginHistory, loginHistoryLoading, loadLoginHistory,
  twoFA, twoFALoading, setupData, setupCode, recoveryCodes, disableCode, trustedDevices,
  load2FAStatus, begin2FASetup, confirm2FASetup, disable2FA, loadTrustedDevices, removeTrustedDevice,
  copyRecoveryCodes, downloadRecoveryCodes,
} = useSettingsSecurity({ user, authHeaders, fetchMe, handleSessionExpired, showToast })

const {
  privacy, privacyLoading, loadPrivacy, setPrivacy,
  blockedUsers, blockedLoading, loadBlocked, unblockUser,
  mutedUsers, mutedLoading, loadMutedUsers, unmuteUser,
  NOTIF_TYPES, notifPrefs, notifPrefsLoading, loadNotifPrefs, toggleNotifPref,
} = useSettingsModeration({ authHeaders, handleSessionExpired, showToast })

async function clearLocalData() {
  if (!import.meta.client) return
  const ok = await confirm('Thao tác này sẽ xóa dữ liệu lưu tạm trên trình duyệt (phiên đăng nhập và tùy chọn giao diện vẫn được giữ).', {
    title: 'Xóa bộ nhớ đệm thiết bị?',
    confirmText: 'Xóa dữ liệu tạm',
  })
  if (!ok) return
  const keep = new Set(['auth_token', 'user', 'vl360_theme', 'accessibility_profile'])
  const toDel: string[] = []
  for (let i = 0; i < localStorage.length; i++) {
    const k = localStorage.key(i)
    if (k && !keep.has(k)) toDel.push(k)
  }
  toDel.forEach(k => localStorage.removeItem(k))
  showToast('Đã xóa dữ liệu lưu tạm trên thiết bị', 'success')
}

const {
  exportLoading, consentHistory, consentLoaded, deleteConfirmVisible, deleteBusy, accountStatus,
  exportData, loadConsent, formatConsentDate, deactivate, deleteAccount,
} = useSettingsAccountLifecycle({
  authHeaders,
  fetchMe,
  handleSessionExpired,
  showToast,
  confirm,
  navigateTo: (to: string) => { void navigateTo(to) },
})

const {
  displayName, fullName, bio, email, contactInfo,
  savedName, savedFullName, savedBio, savedEmail, savedContactInfo,
  saving, nameError, isDirty,
  uploadingAvatar, avatarPreview, avatarBroken, onAvatarChange,
  uploadingCover, coverPreview, onCoverChange,
  save, loadProfile, cleanupImagePreviews,
} = useSettingsProfileEditor({ user, authHeaders, fetchMe, handleSessionExpired, showToast })

const tabLoaded = reactive(new Set<TabKey>())
async function setTab(key: TabKey): Promise<boolean> {
  if (activeTab.value === key) return true
  if (activeTab.value === 'ho-so' && isDirty.value) {
    const ok = await confirm('Bạn có thay đổi hồ sơ chưa lưu. Rời mục này bây giờ sẽ giữ dữ liệu trên màn hình nhưng chưa cập nhật lên hệ thống.', {
      title: 'Rời mục Hồ sơ?',
      confirmText: 'Rời mục',
    })
    if (!ok) return false
  }
  activeTab.value = key
  if (import.meta.client) window.history.replaceState(null, '', `#${key}`)
  lazyLoadTab(key)
  return true
}
async function onTabKeydown(e: KeyboardEvent) {
  const keys = ['ArrowRight', 'ArrowLeft', 'Home', 'End']
  if (!keys.includes(e.key)) return
  e.preventDefault()
  const navigationTabs = tabsForNavigation.value
  const current = navigationTabs.findIndex(t => t.key === activeTab.value)
  const nextIndex = e.key === 'Home'
    ? 0
    : e.key === 'End'
      ? navigationTabs.length - 1
      : e.key === 'ArrowRight'
        ? (current + 1) % navigationTabs.length
        : (current - 1 + navigationTabs.length) % navigationTabs.length
  const nextKey = navigationTabs[nextIndex]!.key
  const changed = await setTab(nextKey)
  if (changed) nextTick(() => document.getElementById(`tab-${nextKey}`)?.focus())
}
function lazyLoadTab(key: TabKey) {
  if (tabLoaded.has(key)) return
  tabLoaded.add(key)
  if (key === 'bao-mat') { loadSessions(); loadLoginHistory(); load2FAStatus(); loadTrustedDevices() }
  else if (key === 'rieng-tu') loadPrivacy()
  else if (key === 'chan') loadBlocked()
  else if (key === 'tat-tieng') loadMutedUsers()
  else if (key === 'bai-da-an') loadHiddenPosts(true)
  else if (key === 'thong-bao') loadNotifPrefs()
}

// ── Bài đã ẩn (GET/POST /api/posts/hidden|unhide) ──
// Nơi DUY NHẤT xem lại và hoàn tác thao tác "Ẩn bài này" ở bảng tin cộng đồng.
// Ẩn là riêng tư: chỉ ảnh hưởng bảng tin của chính người này, không gỡ bài của ai.
const { fetchHiddenPosts, unhidePost } = useHiddenPosts()
const hiddenPosts = ref<HideablePost[]>([])
const hiddenLoading = ref(false)
const hiddenError = ref(false)
const hiddenHasMore = ref(false)
const hiddenPage = ref(1)
const unhidingId = ref('')

function hiddenPostExcerpt(p: HideablePost) {
  const content = String(p.content || '').trim()
  if (!content) return 'Bài viết không có nội dung văn bản'
  return content.length > 90 ? `${content.slice(0, 90)}…` : content
}

async function loadHiddenPosts(reset = false) {
  if (hiddenLoading.value) return
  if (reset) { hiddenPage.value = 1; hiddenPosts.value = []; hiddenError.value = false }
  hiddenLoading.value = true
  try {
    const res = await fetchHiddenPosts(hiddenPage.value, 20)
    hiddenPosts.value = reset ? res.posts : [...hiddenPosts.value, ...res.posts]
    hiddenHasMore.value = res.has_more
    if (res.has_more) hiddenPage.value += 1
    hiddenError.value = false
  } catch (e: unknown) {
    if (getStatusCode(e) === 401) { handleSessionExpired(); return }
    // Lỗi phải THẤY ĐƯỢC — danh sách rỗng vì mạng hỏng khác hẳn "chưa ẩn bài nào".
    hiddenError.value = true
    showToast('Không thể tải danh sách bài đã ẩn', 'error')
  } finally {
    hiddenLoading.value = false
  }
}

async function unhideHiddenPost(postId: string) {
  if (unhidingId.value) return
  unhidingId.value = postId
  try {
    // Lạc quan + hoàn nguyên nằm trong useHiddenPosts: lỗi thì dòng quay lại
    // danh sách kèm toast, không im lặng.
    const ok = await unhidePost(postId, [hiddenPosts])
    if (ok) showToast('Đã bỏ ẩn bài viết', 'success')
  } finally {
    unhidingId.value = ''
  }
}

function onBeforeUnload(e: BeforeUnloadEvent) {
  if (isDirty.value) e.preventDefault()
}
function onPopState() {
  const hash = window.location.hash.slice(1) as TabKey
  if (hash && validKeys.value.has(hash)) {
    activeTab.value = hash
    lazyLoadTab(hash)
  }
}
function syncHashTabSoon() {
  onPopState()
  nextTick(onPopState)
  window.setTimeout(onPopState, 250)
}

onMounted(async () => {
  const hash = window.location.hash.slice(1) as TabKey
  if (hash && validKeys.value.has(hash)) {
    activeTab.value = hash
  }
  lazyLoadTab(activeTab.value)
  if (!user.value) return
  await loadProfile()

  if (import.meta.client) {
    window.addEventListener('beforeunload', onBeforeUnload)
    window.addEventListener('popstate', onPopState)
    window.addEventListener('hashchange', onPopState)
    syncHashTabSoon()
  }
})

onUnmounted(() => {
  if (import.meta.client) {
    window.removeEventListener('beforeunload', onBeforeUnload)
    window.removeEventListener('popstate', onPopState)
    window.removeEventListener('hashchange', onPopState)
  }
  cleanupImagePreviews()
})
</script>

<style scoped>
.settings-page { max-width: 820px; margin: 0 auto; }
.settings-title { font-family: var(--font-editorial); font-weight: 600; font-size: var(--text-xl); margin: 0 0 var(--space-1); }
.settings-dek { color: var(--color-text-muted); font-size: var(--text-sm); max-width: 56ch; margin: 0 0 var(--space-5); line-height: var(--leading-relaxed); }
.settings-hash-anchors { position: relative; height: 0; overflow: hidden; }
.settings-hash-anchors span { position: absolute; top: -96px; width: 1px; height: 1px; }

.settings-guest { max-width: 34rem; margin: var(--space-8) auto; padding: var(--space-6) 0; text-align: center; border: 0; background: transparent; box-shadow: none; }
.settings-guest h1 { margin: 0 0 var(--space-3); font-family: var(--font-editorial); font-weight: 600; font-size: var(--text-xl); }
.settings-guest p { color: var(--color-text-muted); margin-bottom: var(--space-4); }
.settings-guest .btn { display: inline-flex; margin-inline: auto; }

.settings-tabs { display: flex; flex-wrap: wrap; gap: var(--space-1) var(--space-2); margin-bottom: var(--space-6); border-bottom: 1px solid var(--color-border); }
.settings-tab {
  display: inline-flex; align-items: center; gap: 6px; min-height: 44px; padding: var(--space-2) var(--space-3);
  border: 0; border-bottom: 2px solid transparent; margin-bottom: -1px; background: none;
  font-size: var(--text-sm); font-weight: 500; color: var(--color-text-muted); cursor: pointer; white-space: nowrap;
  transition: color var(--duration-fast) var(--ease-out), border-color var(--duration-fast) var(--ease-out);
}
.settings-tab:hover { color: var(--color-text); }
.settings-tab.active { color: var(--color-action); border-bottom-color: var(--color-action); font-weight: 600; }
.settings-tab:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; border-radius: var(--radius-control); }
.settings-tab-icon { font-size: 1rem; }

.settings-section { padding: 0; border: 0; background: transparent; }
.settings-section + .settings-section { margin-top: var(--space-7); padding-top: var(--space-6); border-top: 1px solid var(--color-border); }
.settings-section h2 { margin: 0 0 var(--space-4); font-family: var(--font-editorial); font-size: var(--text-lg); font-weight: 600; padding-bottom: var(--space-2); border-bottom: 1px solid var(--color-border); }

.settings-form { display: flex; flex-direction: column; gap: var(--space-5); }
.sf-field { display: flex; flex-direction: column; gap: var(--space-1); }
.sf-label { font-weight: 600; font-size: var(--text-sm); }
.sf-hint { font-weight: 400; color: var(--color-text-muted); font-size: var(--text-sm); }
.sf-hint-spaced { margin: 0 0 var(--space-4); }
.sf-input {
  width: 100%; padding: var(--space-2) var(--space-3); min-height: 44px;
  border: 1px solid var(--border-input); border-radius: var(--radius-control);
  background: var(--color-surface); color: var(--color-text); font: inherit;
  transition: border-color var(--duration-fast) var(--ease-out);
}
.sf-input:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 1px; border-color: var(--color-action); }
.sf-textarea { resize: vertical; min-height: 90px; }
.sf-error { color: var(--color-error); font-size: var(--text-sm); }
.sf-loading { display: flex; align-items: center; gap: var(--space-2); color: var(--color-text-muted); font-size: var(--text-sm); padding: var(--space-4) 0; }
.sf-actions { display: flex; gap: var(--space-3); align-items: center; }
.sf-readonly { opacity: .65; cursor: not-allowed; background: var(--color-surface-subtle); }
.sf-readonly-group { margin-bottom: var(--space-1); }
.sf-username-row { display: flex; align-items: center; border: 1px solid var(--border-input); border-radius: var(--radius-control); }
.sf-username-prefix { padding: var(--space-2) var(--space-3); background: var(--color-surface-subtle); color: var(--color-text-muted); font-size: var(--text-sm); white-space: nowrap; border-right: 1px solid var(--border-input); border-start-start-radius: var(--radius-control); border-end-start-radius: var(--radius-control); flex-shrink: 0; }
.sf-username-input { border: 0; border-radius: 0 var(--radius-control) var(--radius-control) 0; flex: 1; min-width: 0; }

.sf-avatar-section, .sf-cover-section { display: flex; align-items: center; gap: var(--space-4); }
.sf-avatar-preview { width: 80px; height: 80px; border-radius: var(--radius-pill); overflow: hidden; flex-shrink: 0; border: 1px solid var(--color-border); }
.sf-cover-preview { width: 200px; height: 68px; border-radius: var(--radius-surface); overflow: hidden; flex-shrink: 0; border: 1px solid var(--color-border); }
.sf-avatar-img, .sf-cover-img { width: 100%; height: 100%; object-fit: cover; display: block; }
.sf-cover-placeholder { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; background: var(--color-surface-subtle); color: var(--color-text-muted); font-size: var(--text-sm); }
.sf-avatar-info { display: flex; flex-direction: column; gap: var(--space-1); align-items: flex-start; }

.pw-strength { display: flex; align-items: center; gap: var(--space-2); margin-top: var(--space-1); }
.pw-bar { display: flex; gap: 3px; flex: 1; max-width: 160px; }
.pw-segment { height: 4px; flex: 1; border-radius: var(--radius-control); background: var(--color-border); }
.pw-label { font-size: var(--text-xs); font-weight: 500; min-width: 80px; }

.sessions-list, .notif-prefs, .dl-consent-list, .privacy-list {
  display: flex; flex-direction: column; list-style: none; padding: 0; margin: 0;
  border-top: 1px solid var(--color-border);
}
.session-item, .notif-pref-item, .dl-consent-item, .privacy-list-item {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-3);
  padding: var(--space-3) 0; border-bottom: 1px solid var(--color-border);
}
.session-item.current { border-bottom-color: var(--color-action); background: var(--color-action-surface); padding-inline: var(--space-3); }
.session-info { flex: 1; display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.session-ua, .dl-consent-ver { font-weight: 600; font-size: var(--text-sm); }
.session-badge { font-size: var(--text-xs); font-weight: 600; color: var(--color-action); background: var(--color-action-surface); padding: 2px var(--space-2); border-radius: var(--radius-pill); }
.session-system-note { margin: var(--space-3) 0 0; }
.privacy-list { margin-bottom: var(--space-5); }
.privacy-list-item p { margin: 2px 0 0; }
.privacy-subhead { font-size: var(--text-base); font-weight: 600; margin: 0 0 var(--space-3); }

.recovery-list { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(2, 1fr); gap: var(--space-1); margin: var(--space-2) 0; }
.recovery-list code { font-size: var(--text-sm); letter-spacing: 0.05em; }
.rc-actions { display: flex; gap: var(--space-2); flex-wrap: wrap; }
.qr-img { display: block; margin: var(--space-2) 0; border-radius: var(--radius-control); background: var(--color-surface); padding: var(--space-2); }

.notif-pref-item { cursor: pointer; }
.notif-pref-item:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.notif-pref-info { display: flex; align-items: center; gap: var(--space-3); }
.notif-pref-icon { font-size: 1.15rem; flex-shrink: 0; color: var(--color-text-muted); }
.notif-pref-info strong { display: block; font-size: var(--text-sm); }
.toggle {
  appearance: none; width: 44px; min-width: 44px; height: 44px; min-height: 44px; padding: 11px 0;
  box-sizing: border-box; background: var(--color-text-muted); background-clip: content-box;
  border-radius: var(--radius-pill); position: relative; cursor: pointer; flex-shrink: 0; margin: 0;
  transition: background-color var(--duration-fast) var(--ease-out);
}
.toggle::after {
  content: ''; position: absolute; top: 13px; left: 2px; width: 18px; height: 18px;
  background: var(--color-on-action); border-radius: var(--radius-pill);
  transition: transform var(--duration-fast) var(--ease-out);
}
.toggle:checked { background: var(--color-action); background-clip: content-box; }
.toggle:checked::after { transform: translateX(22px); }
.toggle:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

.theme-options { display: flex; gap: var(--space-2); flex-wrap: wrap; }
.theme-btn {
  display: inline-flex; align-items: center; gap: var(--space-2); padding: var(--space-2) var(--space-4); min-height: 44px;
  border: 1px solid var(--border-input); border-radius: var(--radius-control);
  background: var(--color-surface); color: var(--color-text-muted); cursor: pointer; font-size: var(--text-sm);
}
.theme-btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.theme-btn.active { border-color: var(--color-action); background: var(--color-action-surface); color: var(--color-text); font-weight: 600; }
.theme-icon { font-size: 1.05rem; }

.dl-section { margin-bottom: var(--space-5); }
.dl-section h3 { font-size: var(--text-base); margin: 0 0 var(--space-1); }
.dl-consent-list { margin-top: var(--space-2); }
.dl-consent-time { font-size: var(--text-xs); color: var(--color-text-muted); }
[data-action="load-consent-history"] { min-height: 44px; }

.settings-danger h2 { color: var(--color-error); }
.danger-actions { display: flex; flex-direction: column; gap: 0; border-top: 1px solid var(--color-border); }
.danger-item { display: flex; align-items: center; justify-content: space-between; gap: var(--space-4); padding: var(--space-3) 0; border-bottom: 1px solid var(--color-border); }
.danger-item p { margin: 2px 0 0; }
.btn-danger-text { color: var(--color-error); }
.delete-confirm {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-4);
  margin-top: var(--space-3); padding: var(--space-4);
  border: 1px solid color-mix(in srgb, var(--color-error) 35%, var(--color-border));
  border-radius: var(--radius-surface); background: color-mix(in srgb, var(--color-error) 5%, transparent);
}
.delete-confirm p { margin: 2px 0 0; color: var(--color-text-muted); font-size: var(--text-xs); }
.delete-confirm-actions { display: flex; gap: var(--space-2); flex-shrink: 0; }
.delete-confirm .btn { min-height: 44px; }
.delete-confirm .btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.account-status { margin: var(--space-3) 0 0; padding: var(--space-3); border: 1px solid var(--color-border); border-radius: var(--radius-control); background: var(--color-surface-subtle); color: var(--color-text-muted); font-size: var(--text-sm); }

.login-fail { border-bottom-color: color-mix(in srgb, var(--color-error) 40%, var(--color-border)); }
.login-ok { color: var(--color-success); font-weight: 600; }
.login-bad { color: var(--color-error); font-weight: 600; }

@media (max-width: 768px) {
  .settings-tabs { flex-wrap: nowrap; overflow-x: auto; overflow-y: hidden; -webkit-overflow-scrolling: touch; scrollbar-width: none; }
  .settings-tabs::-webkit-scrollbar { display: none; }
}
@media (max-width: 600px) {
  .settings-page { padding: var(--space-4) var(--space-3); }
  .sf-avatar-section, .sf-cover-section, .danger-item, .privacy-list-item, .delete-confirm { flex-direction: column; align-items: flex-start; }
  .delete-confirm-actions { width: 100%; flex-direction: column-reverse; }
  .delete-confirm-actions .btn { width: 100%; }
  .settings-tabs { gap: 0; }
  .settings-tab { padding: var(--space-2) var(--space-3); font-size: var(--text-xs); }
  .sf-input { font-size: var(--text-base, 16px); }
  .sf-username-prefix { font-size: var(--text-xs); padding: var(--space-2); }
}
@media (prefers-reduced-motion: reduce) {
  .settings-tab, .sf-input, .toggle, .toggle::after { transition: none; transform: none; }
}
</style>
