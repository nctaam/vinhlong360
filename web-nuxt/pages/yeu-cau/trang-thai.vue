<script setup lang="ts">
// The case as the reporter sees it, running entirely on the session cookie.
//
// No credential appears on this page. If the cookie has expired the reader gets
// one neutral message and the way back to the lookup form — never a hint about
// which part of their session went stale.
import { onMounted, ref } from 'vue'

import CaseReceiptCard from '../../components/cases/CaseReceiptCard.vue'
import CaseStatusTimeline from '../../components/cases/CaseStatusTimeline.vue'
import { CaseAccessError, CaseReviewConflictError, useCorrectionCases } from '../../composables/useCorrectionCases'
import type { CaseReceipt } from '../../types/cases'

const cases = useCorrectionCases()
const router = useRouter()

const loading = ref(true)
const actionBusy = ref(false)
const failure = ref('')
const rotated = ref<CaseReceipt | null>(null)
const reviewRequested = ref(false)

async function refresh() {
  loading.value = true
  failure.value = ''
  try {
    await cases.loadStatus()
  } catch (error) {
    failure.value = error instanceof CaseAccessError
      ? error.message
      : 'Chưa tải được trạng thái. Vui lòng thử lại sau ít phút.'
  } finally {
    loading.value = false
  }
}

async function requestReview() {
  if (actionBusy.value) return
  actionBusy.value = true
  try {
    await cases.requestReview('reporter_requested')
    reviewRequested.value = true
    await refresh()
  } catch (error) {
    // CaseReviewConflictError mang lý do THẬT (hồ sơ chưa khép / vừa đổi) và
    // người bấm nút này đã mở được hồ sơ nên mã của họ không hỏng — đừng gộp nó
    // vào câu "kiểm tra lại mã tra cứu".
    failure.value = error instanceof CaseAccessError || error instanceof CaseReviewConflictError
      ? error.message
      : 'Chưa gửi được yêu cầu xem xét lại. Vui lòng thử lại.'
  } finally {
    actionBusy.value = false
  }
}

async function rotate() {
  if (actionBusy.value) return
  actionBusy.value = true
  try {
    // A fresh receipt invalidates the old key: this is the reader's recourse
    // when they suspect the saved code has been seen by somebody else.
    rotated.value = await cases.rotateReceipt()
  } catch (error) {
    failure.value = error instanceof CaseAccessError
      ? error.message
      : 'Chưa đổi được mã. Vui lòng thử lại.'
  } finally {
    actionBusy.value = false
  }
}

async function signOut() {
  if (actionBusy.value) return
  actionBusy.value = true
  try {
    await cases.clearAccess().catch(() => {})
    await router.push('/yeu-cau/tra-cuu')
  } finally {
    actionBusy.value = false
  }
}

onMounted(refresh)

useSeoMeta({
  title: 'Trạng thái yêu cầu | Vĩnh Long 360',
  description: 'Theo dõi tiến trình xử lý yêu cầu sửa thông tin trên Vĩnh Long 360.',
  robots: 'noindex, nofollow',
  ogTitle: 'Trạng thái yêu cầu | Vĩnh Long 360',
  ogUrl: () => canonicalUrl('/yeu-cau/trang-thai'),
  twitterCard: 'summary_large_image',
})

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/yeu-cau/trang-thai') }],
}))
</script>

<template>
  <section class="case-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Trạng thái yêu cầu' }]" :json-ld="true" />

    <div class="case-shell">
      <header class="case-header">
        <h1>Trạng thái yêu cầu</h1>
        <p class="case-trust-note">
          Theo dõi tiến trình xử lý và phản hồi từ ban biên tập Vĩnh Long 360.
        </p>
      </header>

      <p v-if="loading" aria-live="polite">Đang tải trạng thái…</p>

      <template v-else-if="cases.status.value">
        <p v-if="failure" class="case-failure" role="alert">{{ failure }}</p>
        <p v-if="reviewRequested" class="case-note" aria-live="polite" data-role="review-sent">
          Đã ghi nhận yêu cầu xem xét lại. Kết quả sẽ có trong lần cập nhật kế tiếp.
        </p>

        <CaseReceiptCard v-if="rotated" :receipt="rotated" @forget="rotated = null" />

        <CaseStatusTimeline :status="cases.status.value" @request-review="requestReview" />

        <div class="case-session-actions">
          <button type="button" class="btn btn-outline" data-role="rotate" :disabled="actionBusy" @click="rotate">Đổi mã tra cứu mới</button>
          <button type="button" class="btn btn-ghost" data-role="sign-out" :disabled="actionBusy" @click="signOut">Đóng phiên tra cứu</button>
        </div>
      </template>

      <div v-else class="case-missing">
        <p class="case-failure" role="alert">
          {{ failure || 'Phiên tra cứu chưa mở hoặc đã kết thúc.' }}
        </p>
        <NuxtLink to="/yeu-cau/tra-cuu" class="btn btn-outline">Mở lại bằng mã trên biên nhận</NuxtLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.case-page {
  display: grid;
  gap: var(--space-5);
  grid-template-columns: minmax(0, 1fr);
  max-inline-size: var(--maxw);
  margin-inline: auto;
  padding: var(--space-6) var(--container-pad) var(--space-12);
}
.case-page > :deep(.breadcrumb) {
  inline-size: 100%;
  justify-self: stretch;
  margin: 0;
  padding: 0;
}
.case-shell {
  display: grid;
  gap: var(--space-5);
  grid-template-columns: minmax(0, 1fr);
  max-inline-size: var(--measure-read);
  inline-size: 100%;
}
.case-header {
  padding-bottom: var(--space-4);
  border-bottom: 1px solid var(--color-border);
}
.case-header h1 {
  margin: 0 0 var(--space-2);
  font-size: clamp(1.5rem, 2.8vw, 2.15rem);
  line-height: 1.2;
}
.case-trust-note {
  margin: 0;
  color: var(--color-text-muted);
  line-height: var(--leading-relaxed);
}
.case-failure {
  padding: var(--space-3) 0 var(--space-3) var(--space-4);
  border-radius: var(--radius-control);
  border: 0;
  border-inline-start: 2px solid var(--color-error);
  background: transparent;
  color: var(--color-text);
  font-size: var(--text-sm);
}
.case-note {
  margin: 0;
  color: var(--color-source-verified);
}
.case-session-actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-3);
}
.case-session-actions .btn,
.case-missing .btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  justify-self: start;
  box-shadow: none;
}
.case-missing {
  --case-missing-radius: var(--radius-surface);
  display: grid;
  gap: var(--space-4);
  padding: var(--space-5) 0;
  background: transparent;
  border: 0;
  border-block: 1px solid var(--color-border);
  border-radius: 0;
}
</style>
