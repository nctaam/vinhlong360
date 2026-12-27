<script setup lang="ts">
// Reporting a mistake, one field at a time.
//
// The form asks for exactly what the kernel records: which entry, which field,
// what the page says now, what it should say. Nothing here is a secret, and the
// submit event carries structured fields only — transport, keys and cookies are
// the composable's problem, never this component's.
//
// A phone number is optional and consent-gated: it is a reply address, not an
// identity, and the checkbox says so in the reporter's language.
import { computed, onUnmounted, reactive, ref, watch } from 'vue'
import { PROVINCE_CONFIG } from '../../utils/provinceConfig'

import type {
  CorrectionItemInput,
  CorrectionProblemDetail,
  CorrectionSubmission,
  VerificationError,
  VerificationReceipt,
} from '../../types/cases'

const props = defineProps<{
  entityId: string
  entityName: string
  baseEntityRevision: number
  /** Present only when a Zalo AI conversation handed this form its context. */
  handoffDigest?: string | null
  /** Configured support hours, shown only when the deployment provides them. */
  assistedHours?: string | null
  /** A convenience hint from the entry link; anything unrecognised is ignored. */
  initialFieldPath?: string | null
  busy?: boolean
  serverProblem?: CorrectionProblemDetail | null
  verificationReceipt?: VerificationReceipt | null
  phoneVerified?: boolean
  verifiedPhone?: string
  verificationError?: VerificationError | null
  verificationBusy?: boolean
}>()

const emit = defineEmits<{
  (event: 'submit', submission: CorrectionSubmission): void
  (event: 'request-phone-verification', phone: string): void
  (event: 'verify-phone', code: string): void
  (event: 'phone-consent-changed', consent: boolean): void
}>()

// The fields the kernel accepts, in the reporter's words.
const FIELD_CHOICES = [
  { path: 'attributes.phone', label: 'Số điện thoại' },
  { path: 'attributes.address', label: 'Địa chỉ' },
  { path: 'attributes.opening_hours', label: 'Giờ mở cửa' },
  { path: 'attributes.website', label: 'Trang web' },
  { path: 'attributes.price_range', label: 'Khoảng giá' },
  { path: 'name', label: 'Tên hiển thị' },
  { path: 'summary', label: 'Đoạn giới thiệu ngắn' },
  { path: 'description', label: 'Bài mô tả' },
] as const

interface DraftItem {
  fieldPath: string
  reportedValue: string | null
  reportedValueKnown: boolean
  proposedValue: string
}

const initialField = FIELD_CHOICES.some(choice => choice.path === props.initialFieldPath)
  ? String(props.initialFieldPath)
  : ''
const items = reactive<DraftItem[]>([
  { fieldPath: initialField, reportedValue: '', reportedValueKnown: true, proposedValue: '' },
])
const reporterPrivacy = ref<'anonymous' | 'attributed'>('anonymous')
const optionalPhone = ref('')
const phoneConsent = ref(false)
const handoffConfirmed = ref(false)
const errors = ref<Array<{ anchor: string, message: string }>>([])
// Tra lỗi theo neo, để chính ô nhập nói được nó sai gì thay vì bắt người dùng
// quay lại bảng tóm tắt.
function errorFor(anchor: string): string | undefined {
  return errors.value.find(e => e.anchor === anchor)?.message
}
function hasError(anchor: string): boolean {
  return errors.value.some(e => e.anchor === anchor)
}
const serverErrorAnchor = computed(() => {
  const field = props.serverProblem?.field ?? ''
  const match = /^items\.(\d+)\.(?:reportedValue|reportedValueKnown)$/.exec(field)
  if (!match) return null
  return field.endsWith('reportedValueKnown')
    ? `item-${match[1]}-reported-known`
    : `item-${match[1]}-reported`
})
const errorSummary = ref<HTMLElement | null>(null)
const verificationCode = ref('')
const resendIn = ref(0)
let resendTimer: ReturnType<typeof setInterval> | null = null

const phoneNeedsVerification = computed(() => Boolean(optionalPhone.value.trim() && phoneConsent.value))
const isCurrentPhoneVerified = computed(() => props.phoneVerified === true && props.verifiedPhone === optionalPhone.value.trim())
const canSubmit = computed(() => !phoneNeedsVerification.value || (
  props.phoneVerified === true && props.verifiedPhone === optionalPhone.value.trim()
))

function startResendCountdown(seconds: number) {
  if (resendTimer) clearInterval(resendTimer)
  resendIn.value = Math.max(0, Math.ceil(seconds))
  if (!resendIn.value) return
  resendTimer = setInterval(() => {
    resendIn.value = Math.max(0, resendIn.value - 1)
    if (!resendIn.value && resendTimer) {
      clearInterval(resendTimer)
      resendTimer = null
    }
  }, 1000)
}

watch(() => props.verificationReceipt, receipt => {
  if (receipt) startResendCountdown(receipt.retryAfter)
}, { immediate: true })
watch(optionalPhone, () => {
  verificationCode.value = ''
})
onUnmounted(() => { if (resendTimer) clearInterval(resendTimer) })

const canAddItem = computed(() => items.length < 10)

function addItem() {
  if (canAddItem.value) items.push({ fieldPath: '', reportedValue: '', reportedValueKnown: true, proposedValue: '' })
}

function updateReportedValueKnown(index: number) {
  const item = items[index]
  if (!item) return
  item.reportedValue = item.reportedValueKnown
    ? (item.reportedValue ?? '')
    : null
}

function removeItem(index: number) {
  if (items.length > 1) items.splice(index, 1)
}

function validate(): boolean {
  const found: Array<{ anchor: string, message: string }> = []
  items.forEach((item, index) => {
    if (!item.fieldPath) {
      found.push({ anchor: `item-${index}-field`, message: `Mục ${index + 1}: chọn thông tin cần sửa.` })
    }
    // Điều kiện item.fieldPath là BẮT BUỘC: hai textarea nằm trong
    // `<template v-if="item.fieldPath">`, nên với mục chưa chọn loại thông tin,
    // id `item-N-proposed` KHÔNG có trong DOM — link trong bảng tóm tắt lỗi bấm
    // vào không đi đâu cả. Khi chưa chọn thì lỗi "chọn thông tin cần sửa" ở trên
    // đã đủ và trỏ đúng chỗ.
    if (item.fieldPath && !item.proposedValue.trim()) {
      found.push({ anchor: `item-${index}-proposed`, message: `Mục ${index + 1}: ghi nội dung đúng.` })
    }
  })
  if (optionalPhone.value.trim() && !phoneConsent.value) {
    found.push({
      anchor: 'phone-consent',
      message: 'Đánh dấu đồng ý để chúng tôi được dùng số điện thoại này báo kết quả.',
    })
  }
  if (props.handoffDigest && !handoffConfirmed.value) {
    found.push({
      anchor: 'handoff-confirm',
      message: 'Xác nhận nội dung chuyển từ trợ lý Zalo trước khi gửi.',
    })
  }
  errors.value = found
  if (found.length) {
    // The summary receives focus so a keyboard or screen-reader user lands on
    // the list of what to fix, with links into the fields themselves.
    requestAnimationFrame(() => errorSummary.value?.focus())
  }
  return found.length === 0
}

// WCAG 2.2 SC 3.3.4 Error Prevention (Legal, Financial, Data), Level AA. It is
// triggered here not because money changes hands but because this submission
// modifies user-controllable data in a storage system. The criterion is
// disjunctive — reversible, checked, or confirmed — and a review-and-confirm
// step alone satisfies it. Claiming AA without one would be claiming wrongly.
const reviewing = ref(false)

function requestReview() {
  if (!validate()) return
  reviewing.value = true
}

function submit() {
  if (!validate()) return
  if (!canSubmit.value) return
  const payload: CorrectionItemInput[] = items.map(item => ({
    entityId: props.entityId,
    fieldPath: item.fieldPath,
    reportedValue: item.reportedValueKnown ? (item.reportedValue ?? '').trim() : null,
    reportedValueKnown: item.reportedValueKnown,
    proposedValue: item.proposedValue.trim(),
    baseEntityRevision: props.baseEntityRevision,
  }))
  emit('submit', {
    reporterPrivacy: reporterPrivacy.value,
    items: payload,
    optionalPhone: phoneConsent.value && optionalPhone.value.trim()
      ? optionalPhone.value.trim()
      : null,
    notificationConsent: phoneConsent.value && Boolean(optionalPhone.value.trim()),
    contactReceipt: phoneConsent.value && optionalPhone.value.trim() && props.verificationReceipt?.verified
      ? props.verificationReceipt.receipt
      : null,
    handoffDigest: props.handoffDigest ?? null,
    handoffConfirmed: props.handoffDigest ? handoffConfirmed.value : false,
  })
}
</script>

<template>
  <form class="intake-form" novalidate @submit.prevent="submit">
    <!-- Safety routing first, in plain words. We are editors, not responders:
         the copy sends danger to the people who answer it, and claims nothing. -->
    <p class="intake-safety" data-role="urgent-routing">
      Nếu có tình huống nguy hiểm hoặc khẩn cấp, hãy gọi cơ quan chức năng
      (113/114/115). Trang này chỉ tiếp nhận sửa thông tin hiển thị trên {{ PROVINCE_CONFIG.identity.brandName }}.
    </p>

    <p v-if="assistedHours" class="intake-assisted" data-role="assisted-hours">
      Cần người hỗ trợ điền thay? Gọi trong giờ hỗ trợ: {{ assistedHours }}.
    </p>

    <div
      v-if="errors.length"
      ref="errorSummary"
      class="intake-errors"
      role="alert"
      tabindex="-1"
      data-role="error-summary"
    >
      <h2 class="intake-errors-title">Cần bổ sung trước khi gửi</h2>
      <ul>
        <li v-for="error in errors" :key="error.anchor">
          <a :href="`#${error.anchor}`">{{ error.message }}</a>
        </li>
      </ul>
    </div>

    <div
      v-if="serverProblem"
      id="intake-server-error"
      class="intake-errors"
      role="alert"
      data-role="server-error"
    >
      <h2 class="intake-errors-title">Vui lòng kiểm tra lại thông tin</h2>
      <p>{{ serverProblem.detail }}</p>
      <a v-if="serverErrorAnchor" :href="`#${serverErrorAnchor}`">
        Đi tới trường cần kiểm tra
      </a>
    </div>

    <fieldset
      v-for="(item, index) in items"
      :key="index"
      class="intake-item"
      :data-role="`item-card-${index}`"
    >
      <legend>Nội dung cần sửa{{ items.length > 1 ? ` ${index + 1}` : '' }}: {{ entityName }}</legend>

      <div class="intake-field">
        <label :for="`item-${index}-field`">Thông tin nào chưa đúng?</label>
        <select
          :id="`item-${index}-field`"
          :name="`item-${index}-field`"
          v-model="item.fieldPath"
          autocomplete="off"
          required
          :aria-invalid="hasError(`item-${index}-field`) || undefined"
          :aria-describedby="hasError(`item-${index}-field`) ? `item-${index}-field-error` : undefined"
        >
          <option value="" disabled>Chọn thông tin</option>
          <option v-for="choice in FIELD_CHOICES" :key="choice.path" :value="choice.path">
            {{ choice.label }}
          </option>
        </select>
        <p
          v-if="hasError(`item-${index}-field`)"
          :id="`item-${index}-field-error`"
          class="intake-field-error"
          role="alert"
        >{{ errorFor(`item-${index}-field`) }}</p>
      </div>

      <!-- Progressive: the value fields appear once the reader has said which
           field is wrong, so the empty form asks one question, not six. -->
      <template v-if="item.fieldPath">
        <div class="intake-field">
          <label :for="`item-${index}-reported-known`" class="intake-consent">
            <input
              :id="`item-${index}-reported-known`"
              :name="`item-${index}-reported-known`"
              v-model="item.reportedValueKnown"
              type="checkbox"
              @change="updateReportedValueKnown(index)"
            >
            Tôi biết trang đang ghi giá trị hiện tại
          </label>
        </div>
        <div class="intake-field">
          <label :for="`item-${index}-reported`">Trang đang ghi (chép lại giúp chúng tôi)</label>
          <textarea
            :id="`item-${index}-reported`"
            :name="`item-${index}-reported`"
            v-model="item.reportedValue"
            rows="2"
            maxlength="2000"
            autocomplete="off"
            :disabled="!item.reportedValueKnown"
            :aria-invalid="serverErrorAnchor === `item-${index}-reported` || undefined"
            :aria-describedby="serverErrorAnchor === `item-${index}-reported` ? 'intake-server-error' : undefined"
          />
        </div>
        <div class="intake-field">
          <label :for="`item-${index}-proposed`">Thông tin đúng là</label>
          <textarea
            :id="`item-${index}-proposed`"
            :name="`item-${index}-proposed`"
            v-model="item.proposedValue"
            rows="2"
            maxlength="2000"
            autocomplete="off"
            required
            :aria-invalid="hasError(`item-${index}-proposed`) || undefined"
            :aria-describedby="hasError(`item-${index}-proposed`) ? `item-${index}-proposed-error` : undefined"
          />
          <!-- Nhảy tới đúng ô mà bản thân ô không nói nó sai gì thì người dùng
               trình đọc màn hình vẫn phải quay lại bảng tóm tắt để biết lý do. -->
          <p
            v-if="hasError(`item-${index}-proposed`)"
            :id="`item-${index}-proposed-error`"
            class="intake-field-error"
            role="alert"
          >{{ errorFor(`item-${index}-proposed`) }}</p>
        </div>
      </template>

      <button v-if="items.length > 1" type="button" class="intake-remove btn btn-ghost btn-sm" @click="removeItem(index)">
        Bỏ mục này
      </button>
    </fieldset>

    <button v-if="canAddItem" type="button" class="intake-add btn btn-outline btn-sm" @click="addItem">
      Thêm nội dung khác của cùng địa điểm
    </button>

    <fieldset class="intake-privacy">
      <legend>Hiển thị người gửi</legend>
      <label>
        <input v-model="reporterPrivacy" type="radio" value="anonymous" name="reporter-privacy">
        Ẩn danh
      </label>
      <label>
        <input v-model="reporterPrivacy" type="radio" value="attributed" name="reporter-privacy">
        Ghi nhận tôi là người gửi
      </label>
    </fieldset>

    <fieldset class="intake-contact">
      <legend>Nhận kết quả (không bắt buộc)</legend>
      <div class="intake-field">
        <label for="optional-phone">Số điện thoại (chỉ để báo kết quả)</label>
        <input
          id="optional-phone"
          name="optional_phone"
          v-model="optionalPhone"
          type="tel"
          inputmode="tel"
          autocomplete="tel"
          maxlength="32"
          :aria-invalid="hasError('phone-consent') || undefined"
          :aria-describedby="hasError('phone-consent') ? 'phone-consent-error' : undefined"
        >
      </div>
      <label v-if="optionalPhone.trim()" id="phone-consent" class="intake-consent">
        <input
          id="phone-consent-checkbox"
          name="phone_consent"
          v-model="phoneConsent"
          type="checkbox"
          :aria-invalid="hasError('phone-consent') || undefined"
          :aria-describedby="hasError('phone-consent') ? 'phone-consent-error' : undefined"
          @change="emit('phone-consent-changed', phoneConsent)"
        >
        Tôi đồng ý cho {{ PROVINCE_CONFIG.identity.brandName }} dùng số này để báo kết quả yêu cầu, và chỉ việc đó.
      </label>
      <p v-if="hasError('phone-consent')" id="phone-consent-error" class="intake-field-error" role="alert">
        {{ errorFor('phone-consent') }}
      </p>
      <button
        v-if="optionalPhone.trim() && phoneConsent"
        type="button"
        class="btn btn-outline btn-sm"
        data-role="verify-phone"
        :disabled="verificationBusy"
        @click="emit('request-phone-verification', optionalPhone.trim())"
      >
        {{ isCurrentPhoneVerified ? 'Xác nhận lại số điện thoại' : 'Gửi mã xác nhận số điện thoại' }}
      </button>
      <div v-if="phoneNeedsVerification" class="intake-phone-verification" data-role="phone-verification">
        <p v-if="isCurrentPhoneVerified" class="intake-verification-success" data-role="verification-success" role="status" aria-live="polite">
          Số điện thoại đã được xác nhận. Mã và nút gửi lại đã được ẩn; hãy bấm “Xác nhận lại số điện thoại” nếu bạn muốn bắt đầu một lần xác nhận mới.
        </p>
        <template v-else>
          <p v-if="verificationReceipt" class="intake-verification-hint">
            Mã có hiệu lực trong thời gian giới hạn. Bạn còn có thể gửi lại sau
            <span data-role="resend-countdown">{{ resendIn }} giây</span>.
          </p>
          <label for="verification-code">Mã xác nhận số điện thoại</label>
          <input
            id="verification-code"
            name="verification_code"
            v-model="verificationCode"
            data-role="verification-code"
            type="text"
            inputmode="numeric"
            autocomplete="one-time-code"
            spellcheck="false"
            maxlength="16"
            :disabled="verificationBusy || !verificationReceipt"
            :aria-invalid="Boolean(verificationError) || undefined"
            :aria-describedby="verificationError ? 'verification-code-error' : undefined"
          >
          <button
            type="button"
            class="btn btn-primary btn-sm"
            data-role="verify-code"
            :disabled="verificationBusy || !verificationReceipt || !verificationCode.trim()"
            @click="emit('verify-phone', verificationCode.trim())"
          >
            {{ verificationBusy ? 'Đang kiểm tra…' : 'Xác nhận mã' }}
          </button>
          <button
            type="button"
            class="btn btn-ghost btn-sm"
            data-role="resend-code"
            :disabled="verificationBusy || resendIn > 0"
            @click="emit('request-phone-verification', optionalPhone.trim())"
          >
            {{ resendIn > 0 ? `Gửi lại mã sau ${resendIn} giây` : 'Gửi lại mã' }}
          </button>
          <p v-if="verificationError" id="verification-code-error" class="intake-field-error" data-role="verification-error" role="alert">
            {{ verificationError.detail }}
          </p>
          <p v-if="phoneNeedsVerification && !isCurrentPhoneVerified" class="intake-field-error" data-role="verification-required">
            Hãy xác nhận số điện thoại trước khi gửi yêu cầu.
          </p>
        </template>
      </div>
    </fieldset>

    <fieldset v-if="handoffDigest" class="intake-handoff" data-role="handoff">
      <legend>Nội dung từ trợ lý Zalo</legend>
      <label id="handoff-confirm" class="intake-consent">
        <input
          id="handoff-confirm-checkbox"
          name="handoff_confirmed"
          v-model="handoffConfirmed"
          type="checkbox"
          :aria-invalid="hasError('handoff-confirm') || undefined"
          :aria-describedby="hasError('handoff-confirm') ? 'handoff-confirm-error' : undefined"
        >
        Tôi xác nhận nội dung trợ lý ghi lại đúng ý tôi. Chưa xác nhận thì chưa gửi.
      </label>
      <p v-if="hasError('handoff-confirm')" id="handoff-confirm-error" class="intake-field-error" role="alert">
        {{ errorFor('handoff-confirm') }}
      </p>
    </fieldset>

    <section
      v-if="reviewing"
      class="intake-review"
      role="group"
      aria-labelledby="review-heading"
      data-role="review-panel"
    >
      <h2 id="review-heading">Xem lại trước khi gửi</h2>
      <ul class="intake-review-list">
        <li v-for="(item, index) in items" :key="`review-${index}`">
          <strong>{{ FIELD_CHOICES.find(f => f.path === item.fieldPath)?.label ?? item.fieldPath }}</strong>
          <span data-role="review-reported">
            Hiện tại: {{ item.reportedValueKnown ? (item.reportedValue?.trim() || '—') : 'Không biết' }}
          </span>
          <span data-role="review-proposed">Sửa thành: {{ item.proposedValue.trim() }}</span>
        </li>
      </ul>
      <p v-if="optionalPhone.trim() && phoneConsent" data-role="review-phone">
        Báo kết quả về số {{ optionalPhone.trim() }}, và chỉ việc đó.
      </p>
      <p v-else data-role="review-no-phone">Không để lại số điện thoại.</p>
      <button type="button" class="btn btn-outline btn-sm" data-role="review-back" @click="reviewing = false">
        Quay lại sửa
      </button>
    </section>

    <!-- A stable action region: the submit button never moves as sections
         reveal, so a thumb mid-reach is never betrayed by a reflow. -->
    <div class="intake-actions">
      <button
        v-if="!reviewing"
        type="button"
        class="btn btn-primary"
        :disabled="busy"
        data-role="review"
        @click="requestReview"
      >
        Xem lại trước khi gửi
      </button>
      <button v-else type="submit" class="btn btn-primary" :disabled="busy || !canSubmit" data-role="submit">
        {{ busy ? 'Đang gửi…' : 'Xác nhận gửi yêu cầu' }}
      </button>
      <p class="intake-promise-note">
        Sau khi gửi, bạn nhận mã tra cứu và mốc cập nhật kế tiếp.
      </p>
    </div>
  </form>
</template>

<style scoped>
.intake-form {
  display: grid;
  gap: 1rem;
  /* One column always: at 320px and 200% text there is nothing to collapse. */
  grid-template-columns: minmax(0, 1fr);
}
.intake-safety {
  margin: 0;
  padding: 0.35rem 0 0.35rem 0.75rem;
  border-radius: 0;
  border-inline-start: 2px solid var(--color-brand);
  background: transparent;
}
.intake-errors {
  border: 0;
  border-inline-start: 2px solid var(--color-error);
  border-radius: 0;
  padding: 0.5rem 0 0.5rem 1rem;
  background: transparent;
}
.intake-errors-title {
  margin: 0 0 0.4rem;
  font-size: var(--text-base);
  font-weight: var(--weight-semibold);
}
.intake-errors ul {
  margin: 0;
  padding-left: 1.1rem;
}
fieldset {
  border: 0;
  border-block-start: 1px solid var(--border, var(--line));
  border-radius: 0;
  padding: 0.9rem 0 0.25rem;
  margin: 0;
  display: grid;
  gap: 0.7rem;
  min-inline-size: 0;
}
.intake-review {
  border-block: 1.5px solid var(--color-brand);
  padding: 1rem 0;
  display: grid;
  gap: 0.75rem;
}
.intake-review-list {
  list-style: none;
  margin: 0;
  padding: 0;
  border-block-start: 1px solid var(--border, var(--line));
}
.intake-review-list li {
  display: grid;
  gap: 0.2rem;
  padding: 0.65rem 0;
  border-block-end: 1px solid var(--border, var(--line));
  font-size: var(--text-sm);
}
.intake-field-error {
  margin: var(--space-1) 0 0;
  font-size: var(--text-xs);
  color: var(--color-error);
}
.intake-field :is(select, input, textarea)[aria-invalid="true"] {
  border-color: var(--color-error);
}
.intake-field {
  display: grid;
  gap: 0.25rem;
}
.intake-field select,
.intake-field textarea,
.intake-field input {
  max-inline-size: 100%;
  min-height: 44px;
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--border-input, var(--line));
  border-radius: var(--radius-control);
  background: var(--surface);
  color: var(--ink);
  font: inherit;
  font-size: var(--text-base);
  transition: border-color var(--duration-fast) var(--ease-out);
}
.intake-field textarea {
  min-height: 88px;
  resize: vertical;
}
.intake-field select:focus-visible,
.intake-field textarea:focus-visible,
.intake-field input:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 1px;
}
.intake-consent,
.intake-privacy label {
  display: flex;
  gap: 0.25rem;
  align-items: center;
  min-height: 44px;
  cursor: pointer;
}
.intake-consent input,
.intake-privacy input {
  appearance: none;
  -webkit-appearance: none;
  flex-shrink: 0;
  inline-size: 44px;
  block-size: 44px;
  min-inline-size: 44px;
  min-block-size: 44px;
  margin: 0;
  padding: 0;
  border: 0;
  background: transparent;
  display: inline-grid;
  place-items: center;
  cursor: pointer;
}
.intake-consent input::before,
.intake-privacy input::before {
  content: '';
  grid-area: 1 / 1;
  inline-size: 20px;
  block-size: 20px;
  border: 1.5px solid var(--border-input, var(--line));
  background: var(--surface);
  transition: border-color var(--duration-fast) var(--ease-out), background-color var(--duration-fast) var(--ease-out);
}
.intake-consent input::before {
  border-radius: var(--radius-control);
}
.intake-privacy input::before {
  border-radius: 50%;
}
.intake-consent input:checked::before {
  border-color: var(--color-action);
  background: var(--color-action);
}
.intake-consent input:checked::after {
  content: '';
  grid-area: 1 / 1;
  inline-size: 6px;
  block-size: 10px;
  border-inline-end: 2px solid var(--color-on-action);
  border-block-end: 2px solid var(--color-on-action);
  transform: translateY(-1px) rotate(45deg);
}
.intake-privacy input:checked::before {
  border-color: var(--color-action);
}
.intake-privacy input:checked::after {
  content: '';
  grid-area: 1 / 1;
  inline-size: 10px;
  block-size: 10px;
  border-radius: 50%;
  background: var(--color-action);
}
.intake-consent input:focus-visible,
.intake-privacy input:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: -4px;
  border-radius: var(--radius-control);
}
.intake-actions {
  position: sticky;
  bottom: calc(var(--shell-public-bottom-nav-reserved-height) + 0.5rem);
  display: grid;
  gap: 0.3rem;
  background: var(--bg);
  padding-block: 0.5rem;
}
.intake-promise-note {
  margin: 0;
  font-size: 0.85rem;
  color: var(--muted);
}

@media (prefers-reduced-motion: no-preference) {
  .intake-item {
    animation: card-reveal 200ms ease-out both;
  }
  @keyframes card-reveal {
    from {
      opacity: 0;
      transform: translateY(4px);
    }
    to {
      opacity: 1;
      transform: none;
    }
  }
}
</style>
