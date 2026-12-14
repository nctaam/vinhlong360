<script setup lang="ts">
interface FilterOption {
  key: string
  label: string
  icon?: string
  /** Tên biểu tượng IconLine — thay cho `icon` dạng emoji (B2: thêm đường mới). */
  iconName?: string
  count?: number
  sublabel?: string
}

const props = withDefaults(defineProps<{
  filters: FilterOption[]
  modelValue: string[]
  singleSelect?: boolean
}>(), { singleSelect: false })

const emit = defineEmits<{ 'update:modelValue': [keys: string[]] }>()

function toggle(key: string) {
  if (props.singleSelect) {
    emit('update:modelValue', props.modelValue.includes(key) ? [] : [key])
    return
  }
  const next = props.modelValue.includes(key)
    ? props.modelValue.filter(k => k !== key)
    : [...props.modelValue, key]
  emit('update:modelValue', next)
}

const EMOJI_TO_ICON: Record<string, string> = {
  '\u{1F33E}': 'sprout',
  '\u{1F3FA}': 'vase',
  '\u{1F372}': 'bowl',
  '\u{1F6F6}': 'compass',
  '\u{1F3E1}': 'home',
  '\u2B50': 'star',
  '\u{1F31F}': 'star',
  '\u{1F4CD}': 'pin',
  '\u{1F389}': 'lantern',
  '\u{1F3DB}\uFE0F': 'landmark',
  '\u{1F3DB}': 'landmark',
  '\u{1F333}': 'leaf',
  '\u{1F33F}': 'leaf',
  '\u2615': 'coffee',
  '\u{1F3E8}': 'building',
  '\u{1F381}': 'gift',
  '\u{1F6A4}': 'route',
}

function resolveIcon(f: FilterOption): string | null {
  if (f.iconName) return f.iconName
  if (!f.icon) return null
  const trimmed = f.icon.trim()
  if (/^[a-z0-9-]+$/.test(trimmed)) return trimmed
  return EMOJI_TO_ICON[trimmed] || null
}

const rowRef = ref<HTMLElement | null>(null)
const hasOverflowRight = ref(false)

function updateOverflowHint() {
  const el = rowRef.value
  if (!el) return
  hasOverflowRight.value = el.scrollWidth - el.clientWidth - el.scrollLeft > 4
}

onMounted(() => {
  updateOverflowHint()
  if (typeof window !== 'undefined') {
    window.addEventListener('resize', updateOverflowHint, { passive: true })
  }
})

onBeforeUnmount(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('resize', updateOverflowHint)
  }
})

watch(() => props.filters.length, () => { nextTick(updateOverflowHint) })
</script>

<template>
  <div ref="rowRef" class="fc-row" :data-fade-right="hasOverflowRight ? 'true' : undefined" role="group" @scroll.passive="updateOverflowHint">
    <button
      v-for="f in filters"
      :key="f.key"
      type="button"
      :class="['fc-chip', { active: modelValue.includes(f.key) }]"
      :aria-pressed="modelValue.includes(f.key)"
      @click="toggle(f.key)"
    >
      <span v-if="resolveIcon(f)" class="fc-icon" aria-hidden="true"><IconLine :name="resolveIcon(f)!" /></span>
      <span class="fc-label">{{ f.label }}</span>
      <span v-if="f.sublabel" class="fc-sublabel">{{ f.sublabel }}</span>
      <span v-if="f.count != null" class="fc-count">{{ f.count }}</span>
    </button>
  </div>
</template>

<style scoped>
.fc-row {
  display: flex;
  flex-wrap: wrap;
  gap: var(--chip-gap);
  overflow-x: visible;
  scrollbar-width: none;
  padding: var(--space-1) 0;
  -webkit-mask-image: none;
  mask-image: none;
}
.fc-row::-webkit-scrollbar { display: none; }
@media (max-width: 840px) {
  .fc-row {
    flex-wrap: nowrap;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    -webkit-overflow-scrolling: touch;
  }
  .fc-row[data-fade-right="true"] {
    -webkit-mask-image: linear-gradient(to right, black 0%, black calc(100% - 28px), transparent 100%);
    mask-image: linear-gradient(to right, black 0%, black calc(100% - 28px), transparent 100%);
  }
  .fc-row:focus-within,
  .fc-row:hover {
    -webkit-mask-image: none;
    mask-image: none;
  }
}

.fc-chip {
  flex: 0 0 auto;
  scroll-snap-align: start;
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  height: var(--chip-height);
  padding: 0 var(--space-4);
  border: var(--chip-border);
  border-radius: var(--chip-radius);
  background: transparent;
  color: var(--ink);
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  letter-spacing: .01em;
  cursor: pointer;
  transition: background-color 150ms var(--ease-out), color 150ms var(--ease-out), border-color 150ms var(--ease-out), transform 200ms var(--ease-out-expo), box-shadow 200ms var(--ease-out-expo);
  white-space: nowrap;
  min-height: 44px;
}

.fc-chip:hover {
  background: rgba(var(--color-action-rgb), 0.06);
  border-color: rgba(var(--color-action-rgb), .3);
  transform: translateY(-1px);
}

.fc-chip:active {
  transform: scale(.96);
  transition-duration: .08s;
}

.fc-chip:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

/* active state = a hairline tri-province rule under the label instead of a heavier fill,
   so the selected chip reads as "marked" rather than as a flat app-UI toggle */
.fc-chip.active {
  background: var(--chip-active-bg);
  color: var(--chip-active-text);
  border-color: transparent;
  font-weight: 500;
  box-shadow: var(--shadow-xs);
}

.fc-icon { font-size: 1.1em; }
.fc-icon .line-icon { font-size: inherit; }

.fc-count {
  font-size: var(--text-xs);
  opacity: 0.75;
  font-weight: var(--weight-normal);
  font-variant-numeric: tabular-nums;
  padding: 0 6px;
  min-width: 18px;
  height: 18px;
  line-height: 18px;
  text-align: center;
  border-radius: var(--radius-pill, 999px);
  background: var(--bg-alt);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.fc-chip.active .fc-count {
  opacity: 1;
  background: var(--color-brand-surface);
  color: var(--color-action);
  font-weight: var(--weight-semibold);
}

.fc-sublabel {
  font-size: var(--text-2xs, 10px);
  padding: 1px 6px;
  border-radius: var(--radius-pill, 999px);
  background: var(--color-action-surface);
  color: var(--color-action);
  font-weight: var(--weight-semibold);
  margin-inline-start: var(--space-1);
}
.fc-chip.active .fc-sublabel {
  background: color-mix(in srgb, var(--color-on-action, var(--surface-white)) 22%, transparent);
  color: inherit;
}
@media (prefers-reduced-motion: reduce) {
  .fc-chip { transition: none; transform: none; }
  .fc-chip:hover { transform: none; }
  .fc-chip:active { transform: none; }
}
@media (forced-colors: active) {
  .fc-row { mask-image: none; -webkit-mask-image: none; }
  .fc-chip { border: 1px solid ButtonText; background: ButtonFace; color: ButtonText; }
  .fc-chip.active { border: 2px solid Highlight; background: Highlight; color: HighlightText; }
  .fc-chip.active .fc-count,
  .fc-chip.active .fc-sublabel { background: Highlight; color: HighlightText; }
}
</style>
