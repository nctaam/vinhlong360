<script setup lang="ts">
// Reporting a mistake on an entry, and walking away with a receipt.
//
// The page holds the receipt only while it is on screen. The moment the reader
// confirms they saved the one-time key — or navigates away — it is forgotten;
// everything afterwards runs on the HttpOnly cookie the backend set.
import { computed, nextTick, ref } from 'vue'

import CaseReceiptCard from '../../components/cases/CaseReceiptCard.vue'
import CorrectionIntakeForm from '../../components/cases/CorrectionIntakeForm.vue'
import {
  CaseAccessError,
  CorrectionProblemError,
  useCorrectionCases,
} from '../../composables/useCorrectionCases'
import type { CaseReceipt, CorrectionProblemDetail, CorrectionSubmission } from '../../types/cases'
import { apiFetch } from '../../utils/apiFetch'
import { CORRECTION_FIELD_HINTS } from '../../utils/correctionLink'

const route = useRoute()
const cases = useCorrectionCases()
// Deployment-provided; an empty value hides the phone lane entirely.
const assistedHours = String(useRuntimeConfig().public.caseAssistedHours || '')

const entityId = computed(() => {
  const raw = String(route.query.entity ?? '').slice(0, 200)
  return /^[a-z0-9][a-z0-9-]*$/i.test(raw) ? raw : ''
})

// A hint, never data: the form only preselects a field it already offers, and
// the values themselves are typed by the reporter against the live entry.
const fieldHint = computed(() => {
  const raw = String(route.query.field ?? '')
  return CORRECTION_FIELD_HINTS.has(raw) ? raw : null
})

// Name and revision come from the live projection, never from the URL: the
// revision pins which wording the correction was written against.
const { data: entity, error: entityError, refresh: refreshEntity } = await useAsyncData(
  () => entityId.value ? `case-entity:${entityId.value}` : 'case-entity:none',
  async () => {
    if (!entityId.value) return null
    // KHÔNG nuốt lỗi ở đây. `catch { return null }` trước đây gộp hai trạng thái
    // khác hẳn nhau vào một: "chưa chọn địa điểm" và "tải hỏng" cùng rơi vào
    // nhánh .case-missing, nên người đến ĐÚNG đường vẫn bị bảo đi mở trang địa
    // điểm rồi bấm nút — tức bảo họ làm lại đúng việc vừa làm, không nút thử
    // lại, không lời giải thích. Để useAsyncData giữ lỗi thì trang mới phân biệt
    // được hai đường.
    return await apiFetch<{ id: string, name: string, revision: number }>(
      `/api/entities/${encodeURIComponent(entityId.value)}`,
    )
  },
)

const busy = ref(false)
const verificationBusy = ref(false)
const receipt = ref<CaseReceipt | null>(null)
const receiptPanelRef = ref<HTMLElement | null>(null)
const failure = ref('')
const problem = ref<CorrectionProblemDetail | null>(null)
const verificationReceipt = cases.verificationReceipt
const phoneVerified = cases.phoneVerified
const verifiedPhone = cases.verifiedPhone
const verificationError = cases.verificationError

async function submit(submission: CorrectionSubmission) {
  busy.value = true
  failure.value = ''
  problem.value = null
  try {
    receipt.value = await cases.createCorrection(submission)
    await nextTick()
    receiptPanelRef.value?.focus()
  } catch (error) {
    if (error instanceof CorrectionProblemError) {
      problem.value = error.problem
      failure.value = error.problem.detail
    } else {
      failure.value = error instanceof CaseAccessError
        ? error.message
        : 'Chưa gửi được yêu cầu. Vui lòng thử lại sau ít phút.'
    }
  } finally {
    busy.value = false
  }
}

async function startPhoneVerification(phone: string) {
  verificationBusy.value = true
  try {
    await cases.startPhoneVerification(phone)
  } catch (error) {
    // Keep the draft and expose the structured problem through the form.
    if (error instanceof CorrectionProblemError) {
      cases.verificationError.value = error.problem as any
    }
  } finally {
    verificationBusy.value = false
  }
}

async function verifyPhoneCode(code: string) {
  verificationBusy.value = true
  try {
    await cases.verifyPhone(code)
  } catch {
    // The composable retains code/field/correlation/retry metadata for the UI.
  } finally {
    verificationBusy.value = false
  }
}

function onPhoneConsentChanged(consent: boolean) {
  if (!consent) cases.clearPhoneVerification()
}

useSeoMeta({
  title: 'Yêu cầu sửa thông tin | Vĩnh Long 360',
  description: 'Báo thông tin chưa đúng trên Vĩnh Long 360 và nhận mã tra cứu tiến trình xử lý.',
  robots: 'noindex, nofollow',
  ogTitle: 'Yêu cầu sửa thông tin | Vĩnh Long 360',
  ogUrl: () => canonicalUrl('/yeu-cau/sua-thong-tin'),
  twitterCard: 'summary_large_image',
})

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/yeu-cau/sua-thong-tin') }],
}))
</script>

<template>
  <section class="case-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Yêu cầu sửa thông tin' }]" :json-ld="true" />

    <div class="case-shell">
      <header class="case-header">
        <h1>Yêu cầu sửa thông tin</h1>
        <p class="case-trust-note">
          Yêu cầu được ghi nhận có mã tra cứu, có hạn phản hồi, và bạn có thể kiểm tra
          tiến trình bất kỳ lúc nào. Chúng tôi chỉ hỏi những gì cần cho việc sửa.
        </p>
      </header>

      <PageState
        v-if="entityId && entityError"
        :state="{ kind: 'error', retry: { label: 'Thử lại' } }"
        title="Không tải được thông tin địa điểm"
        :retry="refreshEntity"
      />

      <div v-else-if="!entityId || !entity" class="case-missing" aria-live="polite">
        <p>
          Hãy mở trang của địa điểm cần sửa và bấm “Báo thông tin chưa đúng” để bắt đầu,
          nhờ vậy yêu cầu gắn đúng vào trang đó.
        </p>
        <NuxtLink to="/danh-ba" class="btn btn-outline">Tìm địa điểm trong danh bạ</NuxtLink>
      </div>

      <template v-else>
        <p v-if="failure" class="case-failure" role="alert">{{ failure }}</p>
        <div v-if="problem" class="case-problem" data-role="correction-problem" role="status">
          <span>Mã lỗi: {{ problem.code }}</span>
          <span v-if="problem.field">Trường cần kiểm tra: {{ problem.field }}</span>
        </div>

        <div v-if="receipt" ref="receiptPanelRef" class="receipt-panel" tabindex="-1">
          <CaseReceiptCard
            :receipt="receipt"
            @forget="cases.forgetCapability()"
          />
        </div>
        <CorrectionIntakeForm
          v-else
          :entity-id="entity.id"
          :entity-name="entity.name"
          :base-entity-revision="entity.revision"
          :initial-field-path="fieldHint"
          :assisted-hours="assistedHours || null"
          :busy="busy"
          :server-problem="problem"
          :verification-receipt="verificationReceipt"
          :phone-verified="phoneVerified"
          :verified-phone="verifiedPhone"
          :verification-error="verificationError"
          :verification-busy="verificationBusy"
          @submit="submit"
          @request-phone-verification="startPhoneVerification"
          @verify-phone="verifyPhoneCode"
          @phone-consent-changed="onPhoneConsentChanged"
        />
      </template>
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
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-control);
  border: 1px solid var(--color-error);
  background: color-mix(in srgb, var(--color-error) 8%, transparent);
  color: var(--color-text);
  font-size: var(--text-sm);
}
.case-problem {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  background: var(--color-surface);
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}
.case-missing {
  display: grid;
  gap: var(--space-4);
  padding: 0 0 var(--space-5);
  background: transparent;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
}
.case-missing p {
  margin: 0;
  line-height: var(--leading-relaxed);
  color: var(--ink-secondary);
}
.case-missing .btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  justify-self: start;
  box-shadow: none;
}
.receipt-panel {
  display: grid;
  gap: var(--space-4);
  background: transparent;
  border: 0;
  border-radius: 0;
  padding: 0;
}
.receipt-panel:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 4px;
}
</style>
