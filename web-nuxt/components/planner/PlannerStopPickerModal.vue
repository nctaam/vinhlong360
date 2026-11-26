<template>
  <div v-if="open" class="picker-backdrop" role="dialog" aria-modal="true" aria-label="Chọn thêm điểm dừng" @click.self="$emit('close')">
    <div class="picker-modal">
      <div class="picker-modal__head">
        <h3>Chọn thêm điểm vào lịch trình</h3>
        <button type="button" class="btn-close-modal" aria-label="Đóng" @click="$emit('close')">
          <IconLine name="x" aria-hidden="true" />
        </button>
      </div>

      <div class="picker-modal__filters">
        <input
          v-model="q"
          type="search"
          class="input"
          placeholder="Tìm điểm tham quan, món ngon, làng nghề..."
          aria-label="Tìm điểm để thêm"
        />
        <div class="picker-cat-row" role="group" aria-label="Lọc danh mục">
          <button
            v-for="cat in CATEGORIES"
            :key="cat.key"
            type="button"
            class="cat-pill"
            :class="{ active: category === cat.key }"
            @click="category = cat.key"
          >
            {{ cat.label }}
          </button>
        </div>
        <div class="picker-pos-row">
          <label>
            <input v-model="openOnly" type="checkbox" />
            <span>Chỉ hiện điểm có giờ mở cửa</span>
          </label>
          <label class="pos-select">
            <span>Vị trí chèn:</span>
            <select v-model.number="insertPos" class="input">
              <option :value="-1">Cuối lịch trình</option>
              <option :value="0">Đầu lịch trình</option>
              <option v-for="n in stopCount" :key="n" :value="n">Sau điểm {{ n }}</option>
            </select>
          </label>
        </div>
      </div>

      <div class="picker-results">
        <button
          v-for="item in filteredEntities"
          :key="item.id"
          type="button"
          class="picker-row"
          :disabled="existingIds.has(item.id)"
          @click="$emit('select', item, insertPos >= 0 ? insertPos : undefined)"
        >
          <div>
            <strong>{{ item.name }}</strong>
            <small>{{ TYPE_META[item.type]?.label || item.type }}<template v-if="item.place_name"> · {{ item.place_name }}</template></small>
          </div>
          <span class="picker-add-tag">{{ existingIds.has(item.id) ? 'Đã có' : '+ Thêm' }}</span>
        </button>
        <p v-if="!filteredEntities.length" class="picker-none">Không tìm thấy điểm phù hợp.</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import IconLine from '~/components/IconLine.vue'
import { TYPE_META } from '~/composables/useConstants'
import type { SmartEntityLite } from '~/utils/smartPlannerEngine'

const props = defineProps<{
  open: boolean
  entities: SmartEntityLite[]
  existingIds: Set<string>
  stopCount: number
}>()

defineEmits<{
  (e: 'close'): void
  (e: 'select', entity: SmartEntityLite, insertIdx?: number): void
}>()

const CATEGORIES = [
  { key: 'all', label: 'Tất cả' },
  { key: 'attraction', label: 'Tham quan' },
  { key: 'history', label: 'Di tích' },
  { key: 'food', label: 'Ẩm thực' },
  { key: 'craft_village', label: 'Làng nghề' },
  { key: 'nature', label: 'Sinh thái' },
  { key: 'accommodation', label: 'Lưu trú' },
]

const q = ref('')
const category = ref('all')
const openOnly = ref(false)
const insertPos = ref(-1)

const filteredEntities = computed(() => {
  const query = q.value.trim().toLowerCase()
  return props.entities
    .filter((e) => {
      if (e.type === 'place') return false
      if (category.value === 'food' && e.type !== 'dish' && e.type !== 'restaurant') return false
      if (category.value !== 'all' && category.value !== 'food' && e.type !== category.value) return false
      if (openOnly.value && !(e.attributes?.hours || e.attributes?.opening_hours)) return false
      if (!query) return true
      return `${e.name} ${e.place_name || ''} ${e.place_area || ''}`.toLowerCase().includes(query)
    })
    .slice(0, 40)
})
</script>

<style>
.picker-backdrop { position: fixed; inset: 0; z-index: var(--z-modal); background: rgba(var(--black-rgb), 0.55); display: grid; place-items: center; padding: var(--space-4); }
.picker-modal, .picker-modal__filters, .picker-results { display: flex; flex-direction: column; gap: var(--space-2); }
.picker-modal { width: min(640px, 100%); max-height: 85vh; background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-surface); padding: var(--space-4); }
.picker-modal__head, .picker-pos-row, .picker-row { display: flex; justify-content: space-between; align-items: center; gap: var(--space-2); flex-wrap: wrap; }
.picker-modal__head h3 { margin: 0; font-family: var(--font-editorial); }
.btn-close-modal, .picker-row, .cat-pill { min-width: 44px; min-height: 44px; border-radius: var(--radius-control); border: 1px solid var(--color-border); background: var(--color-canvas); color: var(--ink); cursor: pointer; }
.picker-cat-row { display: flex; flex-wrap: wrap; gap: 6px; }
.cat-pill { padding: 4px var(--space-3); border-radius: var(--radius-pill, 999px); }
.cat-pill.active { background: var(--color-action); color: var(--color-on-action); border-color: var(--color-action); }
.picker-pos-row, .picker-row small, .picker-add-tag { font-size: var(--text-xs); }
.pos-select { display: inline-flex; align-items: center; gap: 6px; }
.picker-results { overflow-y: auto; }
.picker-row { padding: var(--space-2) var(--space-3); text-align: left; }
.picker-row:disabled { opacity: 0.55; }
.picker-row strong, .picker-row small { display: block; }
.picker-row small, .picker-none { color: var(--muted); }
.picker-add-tag { font-weight: var(--weight-bold); color: var(--color-action); white-space: nowrap; }
.picker-none { text-align: center; padding: var(--space-4); }
</style>
