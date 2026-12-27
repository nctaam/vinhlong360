<template>
  <ol class="planner-steps" aria-label="Các bước tạo lịch trình">
    <li :class="['planner-step', 'planner-wizard-step', { active: currentStep === 1, done: currentStep > 1 || stopCount > 0 }]">
      <button type="button" class="planner-step-btn" :aria-current="currentStep === 1 ? 'step' : undefined" @click="$emit('select-step', 1)" @keydown.space.prevent="$emit('select-step', 1)">
        <span class="step-dot" aria-hidden="true">1</span><span class="step-label">Chọn điểm</span>
      </button>
    </li>
    <li class="planner-step-sep" aria-hidden="true"></li>
    <li :class="['planner-step', 'planner-wizard-step', { active: currentStep === 2, done: currentStep > 2 || stopCount >= 2 }]">
      <button type="button" class="planner-step-btn" :aria-current="currentStep === 2 ? 'step' : undefined" @click="$emit('select-step', 2)" @keydown.space.prevent="$emit('select-step', 2)">
        <span class="step-dot" aria-hidden="true">2</span><span class="step-label">Sắp xếp</span>
      </button>
    </li>
    <li class="planner-step-sep" aria-hidden="true"></li>
    <li :class="['planner-step', 'planner-wizard-step', { active: currentStep === 3, done: currentStep === 3 && stopCount >= 2 }]">
      <button type="button" class="planner-step-btn" :aria-current="currentStep === 3 ? 'step' : undefined" @click="$emit('select-step', 3)" @keydown.space.prevent="$emit('select-step', 3)">
        <span class="step-dot" aria-hidden="true">3</span><span class="step-label">Xem và lưu</span>
      </button>
    </li>
  </ol>
</template>

<script setup lang="ts">
const props = withDefaults(defineProps<{
  stopCount: number
  activeStep?: number
}>(), {
  activeStep: 1
})

defineEmits<{
  (e: 'select-step', step: number): void
}>()

const currentStep = computed(() => props.activeStep || (props.stopCount >= 2 ? 3 : (props.stopCount > 0 ? 2 : 1)))
</script>

<style scoped>
.planner-steps {
  list-style: none; margin: 0 0 var(--space-5); padding: 0;
  display: flex; align-items: center; gap: var(--space-2);
  flex-wrap: wrap;
}
.planner-step {
  display: inline-flex; align-items: center;
  color: var(--muted); font-size: var(--text-sm);
}
.planner-step-btn {
  display: inline-flex; align-items: center; gap: var(--space-2);
  min-height: 44px; padding: var(--space-1) var(--space-2);
  border: 0; background: transparent; color: inherit; font: inherit;
  border-radius: var(--radius-pill, 999px);
  cursor: pointer;
  transition: color .2s cubic-bezier(0.16, 1, 0.3, 1), transform .16s cubic-bezier(0.16, 1, 0.3, 1);
}
.planner-step-btn:active { transform: scale(0.98); }
.planner-step-btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.planner-step .step-dot {
  width: 26px; height: 26px; border-radius: var(--radius-pill, 999px);
  display: inline-flex; align-items: center; justify-content: center;
  font-size: var(--text-xs); font-weight: var(--weight-bold);
  font-variant-numeric: tabular-nums;
  background: var(--bg-alt); color: var(--muted);
  border: .5px solid var(--line);
  transition: background .3s var(--ease-out), color .3s var(--ease-out), border-color .3s var(--ease-out), box-shadow .3s var(--ease-out-expo), transform .35s var(--ease-out-expo);
}
.planner-step.active { color: var(--ink); font-weight: var(--weight-semibold); }
.planner-step.active .step-dot { background: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); box-shadow: 0 0 0 4px rgba(var(--color-action-rgb), .18); transform: scale(1.05); }
.planner-step.done .step-dot { background: rgba(var(--color-success-rgb), .14); color: var(--color-success); border-color: rgba(var(--color-success-rgb), .3); }
.planner-step.done .step-label { color: var(--ink); }
.planner-step-sep { flex: 1 1 18px; min-width: 18px; max-width: 48px; height: 2px; border-radius: var(--radius-pill, 999px); background: var(--line); }

@media (max-width: 480px) {
  .planner-steps { flex-wrap: nowrap; white-space: nowrap; gap: var(--space-1); overflow-x: auto; scrollbar-width: none; }
  .planner-steps::-webkit-scrollbar { display: none; }
  .planner-step-btn { padding-inline: var(--space-1); gap: var(--space-1); font-size: var(--text-xs); }
  .planner-step-sep { flex: 0 0 12px; min-width: 8px; }
}

@media (prefers-reduced-motion: reduce) {
  .planner-step-btn,
  .planner-step-btn:active,
  .planner-step .step-dot,
  .planner-step.active .step-dot { transition: none; transform: none; }
}
</style>
