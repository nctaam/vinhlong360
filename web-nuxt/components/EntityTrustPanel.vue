<template>
  <section class="entity-trust-panel" data-entity-trust-panel aria-labelledby="entity-trust-title">
    <div class="entity-trust-panel__head">
      <h2 id="entity-trust-title">Độ tin cậy dữ liệu</h2>
      <SourceMark :tier="tier" />
    </div>
    <FreshnessLine :status="freshnessStatus" :updated-label="updatedLabel" />
    <a v-if="sourceHref" data-source-link :href="sourceHref" target="_blank" rel="noopener nofollow">{{ displaySourceTitle }}</a>
    <span v-else data-source-label>{{ displaySourceTitle }}</span>
    <p>{{ note }}</p>
    <dl v-if="conflicts.length" class="entity-trust-panel__conflicts" data-source-conflicts>
      <div v-for="(conflict, index) in conflicts" :key="`${conflict.label}-${index}`">
        <dt>{{ conflict.label }}</dt>
        <dd>{{ conflictText(conflict) }}</dd>
      </div>
    </dl>
    <NuxtLink class="quality-report" data-report-action :to="reportTo">Báo sai hoặc bổ sung nguồn</NuxtLink>
  </section>
</template>

<script setup lang="ts">
import type { DetailTrustConflict } from '../utils/detailExperience'
import type { FreshnessStatus, SourceTier } from '../utils/regionalColor'
import { safeUrl } from '~/utils/safe'

const props = withDefaults(defineProps<{
  tier: SourceTier
  sourceTitle: string
  sourceUrl?: string
  freshnessStatus: FreshnessStatus
  updatedLabel: string
  note: string
  reportTo: string
  conflicts?: DetailTrustConflict[]
}>(), {
  sourceUrl: undefined,
  conflicts: () => [],
})

const INTERNAL_SOURCE_RE = /auto-learn|auto_learn|seed|import|vinhlong360/i

const sourceHref = computed(() => {
  const raw = props.sourceUrl?.trim()
  if (!raw) return ''
  const safe = safeUrl(raw)
  return safe === '#' ? '' : safe
})

const displaySourceTitle = computed(() => {
  const raw = props.sourceTitle?.trim() || ''
  if (!sourceHref.value && (!raw || INTERNAL_SOURCE_RE.test(raw))) {
    return 'Đang bổ sung nguồn đối chiếu'
  }
  return raw
})

function sanitizeSourceLabel(label?: string) {
  const raw = label?.trim() || ''
  return raw && INTERNAL_SOURCE_RE.test(raw) ? 'Đang bổ sung nguồn đối chiếu' : raw
}

function conflictText(conflict: DetailTrustConflict) {
  return [conflict.value, sanitizeSourceLabel(conflict.sourceTitle), conflict.updatedLabel]
    .map(value => value?.trim())
    .filter(Boolean)
    .join(' · ')
}
</script>

<style scoped>
/* Wave 10: Open Architectural Provenance Ledger — unboxed inside detail & ward sidebars */
.entity-trust-panel {
  display: grid;
  gap: var(--space-3);
  margin: var(--space-4) 0;
  padding: var(--space-4) 0 0;
  color: var(--color-text);
  border: 0;
  border-block-start: 1px solid var(--color-border);
  border-radius: 0;
  background: transparent;
}

.entity-trust-panel__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-3);
}

.entity-trust-panel h2,
.entity-trust-panel p {
  margin: 0;
}

.entity-trust-panel h2 {
  font-family: var(--font-editorial);
  font-size: var(--text-base);
  line-height: var(--leading-snug);
  text-wrap: balance;
  overflow-wrap: break-word;
}

.entity-trust-panel p,
[data-source-conflicts],
[data-source-label],
[data-source-link],
[data-report-action] {
  font-size: var(--text-sm);
  line-height: var(--leading-normal);
}

[data-source-label],
.entity-trust-panel p {
  color: var(--color-text-muted);
}

.entity-trust-panel__conflicts {
  display: grid;
  gap: var(--space-2);
  margin: 0;
}

.entity-trust-panel__conflicts > div {
  padding-inline-start: var(--space-3);
  border-inline-start: 2px solid var(--color-error);
}

.entity-trust-panel__conflicts dt {
  color: var(--color-text);
  font-weight: var(--weight-semibold);
  line-height: var(--leading-snug);
  overflow-wrap: break-word;
}

.entity-trust-panel__conflicts dd {
  margin: var(--space-1) 0 0;
  color: var(--color-text-muted);
  overflow-wrap: break-word;
}

[data-source-link],
[data-report-action] {
  color: var(--color-action);
  overflow-wrap: anywhere;
  text-underline-offset: 2px;
}

[data-report-action] {
  width: fit-content;
  font-weight: var(--weight-semibold);
}

:is([data-source-link], [data-report-action]):focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
</style>
