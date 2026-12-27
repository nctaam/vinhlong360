<script setup lang="ts">
// Opening a case with the receipt: reference plus one-time key, once.
//
// Both values travel in a POST body. The page never puts either into the URL,
// so neither reaches history or logs, and a success navigates on to a status
// page that runs entirely on the cookie the exchange set.
import { ref } from 'vue'

import { CaseAccessError, useCorrectionCases } from '../../composables/useCorrectionCases'

const cases = useCorrectionCases()
const router = useRouter()

const reference = ref('')
const capability = ref('')
const busy = ref(false)
const failure = ref('')

async function open() {
  if (busy.value) return
  busy.value = true
  failure.value = ''
  try {
    await cases.exchangeReceipt(reference.value.trim(), capability.value.trim())
    // The key has done its one job; nothing downstream needs it.
    capability.value = ''
    await router.push('/yeu-cau/trang-thai')
  } catch (error) {
    // One message for every way the pair can fail: which half was wrong is
    // exactly what a guesser wants confirmed.
    failure.value = error instanceof CaseAccessError
      ? error.message
      : 'Chưa tra cứu được. Vui lòng thử lại sau ít phút.'
  } finally {
    busy.value = false
  }
}

useSeoMeta({
  title: 'Tra cứu yêu cầu | Vĩnh Long 360',
  description: 'Tra cứu tiến trình xử lý yêu cầu sửa thông tin bằng mã trên biên nhận.',
  robots: 'noindex, nofollow',
  ogTitle: 'Tra cứu yêu cầu | Vĩnh Long 360',
  ogUrl: () => canonicalUrl('/yeu-cau/tra-cuu'),
  twitterCard: 'summary_large_image',
})

useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/yeu-cau/tra-cuu') }],
}))
</script>

<template>
  <section class="case-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Tra cứu yêu cầu' }]" :json-ld="true" />

    <div class="case-shell">
      <header class="case-header">
        <h1>Tra cứu yêu cầu</h1>
        <p class="case-trust-note">Dùng hai mã trên biên nhận bạn đã lưu khi gửi yêu cầu.</p>
      </header>

      <form class="case-lookup" novalidate @submit.prevent="open">
        <p v-if="failure" id="lookup-failure" class="case-failure" role="alert" data-role="lookup-failure">
          {{ failure }}
        </p>

        <div class="case-field">
          <label for="lookup-reference">Mã tra cứu</label>
          <input
            id="lookup-reference"
            name="reference"
            v-model="reference"
            type="text"
            autocomplete="off"
            spellcheck="false"
            required
            :aria-invalid="Boolean(failure) || undefined"
            :aria-describedby="failure ? 'lookup-failure' : undefined"
          >
        </div>
        <div class="case-field">
          <label for="lookup-capability">Mã một lần</label>
          <!-- A password field in behaviour, not in meaning: hidden from
               shoulders, excluded from autofill and password managers. -->
          <input
            id="lookup-capability"
            name="capability"
            v-model="capability"
            type="password"
            autocomplete="off"
            spellcheck="false"
            required
            :aria-invalid="Boolean(failure) || undefined"
            :aria-describedby="failure ? 'lookup-failure' : undefined"
          >
        </div>

        <div class="case-actions">
          <button
            type="submit"
            class="btn btn-primary"
            :disabled="busy || !reference.trim() || !capability.trim()"
          >
            {{ busy ? 'Đang mở…' : 'Mở yêu cầu' }}
          </button>
        </div>
      </form>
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
.case-lookup {
  display: grid;
  gap: var(--space-4);
}
.case-field {
  display: grid;
  gap: var(--space-1h, 6px);
}
.case-field label {
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  color: var(--color-text);
}
.case-field input {
  min-height: 44px;
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--border-input, var(--color-border));
  border-radius: var(--radius-control);
  background: var(--color-surface);
  color: var(--color-text);
  font: inherit;
  font-size: var(--text-base);
  transition: border-color var(--duration-fast) var(--ease-ui, ease);
}
.case-field input:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.case-field input[aria-invalid="true"] {
  border-color: var(--color-error);
}
.case-failure {
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-control);
  border: 1px solid var(--color-error);
  background: color-mix(in srgb, var(--color-error) 8%, transparent);
  color: var(--color-text);
  font-size: var(--text-sm);
}
.case-actions {
  margin-top: var(--space-1);
}
.case-actions .btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: none;
}
.case-actions .btn-primary {
  background: var(--color-action);
  color: var(--color-on-action);
}
.case-actions .btn-primary:hover:not(:disabled) {
  background: var(--color-action-hover);
  box-shadow: none;
}
</style>
