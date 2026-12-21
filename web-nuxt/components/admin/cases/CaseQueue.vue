<script setup lang="ts">
// The queue, in the grammar the work is triaged by:
// queue → promise health → owner → next action. Risk is never colour alone —
// every state carries its words, so a monochrome screen reads the same.
import type { AdminQueueItem } from '../../../composables/useAdminCases'

import {
  CASE_HEALTH_LABEL as HEALTH_LABEL,
  CASE_KIND_LABEL as KIND_LABEL,
} from '../../../utils/caseLabels'

defineProps<{
  items: AdminQueueItem[]
  selectedCaseId?: string | null
}>()

const emit = defineEmits<{ (event: 'open', item: AdminQueueItem): void }>()

</script>

<template>
  <section class="case-queue" aria-label="Hàng đợi yêu cầu">
    <h2>Hàng đợi</h2>
    <p v-if="!items.length" class="queue-empty">Không có việc đang chờ.</p>
    <ol v-else class="queue-list">
      <li v-for="item in items" :key="item.work_item_id">
        <button
          type="button"
          class="queue-row"
          :aria-current="item.case_id === selectedCaseId ? 'true' : undefined"
          :data-risk="item.risk_class"
          @click="emit('open', item)"
        >
          <!-- The grammar, in reading order: next action, promise health,
               owner, then the identifiers. All words, no colour-only state. -->
          <span class="queue-kind">{{ KIND_LABEL[item.kind] ?? item.kind }}</span>
          <span class="queue-health" :data-health="item.promise_health">
            {{ HEALTH_LABEL[item.promise_health ?? 'on_track'] ?? item.promise_health }}
          </span>
          <span class="queue-owner">
            {{ item.owner_ref ? `Người giữ: ${item.owner_ref}` : 'Chưa ai nhận' }}
          </span>
          <span class="queue-risk">Mức rủi ro {{ item.risk_class }}</span>
          <span class="queue-case">{{ item.case_id.slice(0, 8) }}…</span>
        </button>
      </li>
    </ol>
  </section>
</template>
