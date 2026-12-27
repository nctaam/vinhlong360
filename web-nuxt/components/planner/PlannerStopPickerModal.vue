<template>
  <Teleport to="body">
  <div v-if="open" ref="dialogRef" class="ps-modal" role="dialog" aria-modal="true" aria-labelledby="ps-picker-title" @click.self="emit('close')">
    <div class="ps-card ps-col ps-picker">
      <div class="ps-between">
        <h2 id="ps-picker-title" class="ps-serif">Chọn thêm điểm vào lịch trình</h2>
        <button type="button" class="ps-ctl" aria-label="Đóng hộp thoại chọn điểm dừng" @click="emit('close')">
          <IconLine name="x" aria-hidden="true" />
        </button>
      </div>

      <div class="ps-col ps-g2">
        <input
          id="picker-modal-search"
          v-model="q"
          name="q"
          type="search"
          enterkeyhint="search"
          class="input"
          placeholder="Tìm điểm tham quan, món ngon, làng nghề…"
          aria-label="Tìm điểm để thêm"
        />
        <div class="ps-row" role="group" aria-label="Lọc danh mục">
          <button
            v-for="cat in CATEGORIES"
            :key="cat.key"
            type="button"
            class="ps-ctl ps-pill"
            :class="{ active: category === cat.key }"
            :aria-pressed="category === cat.key"
            @click="category = cat.key"
          >
            {{ cat.label }}
          </button>
        </div>
        <div class="ps-between">
          <label for="picker-modal-open-only">
            <input id="picker-modal-open-only" v-model="openOnly" name="openOnly" type="checkbox" />
            <span>Chỉ hiện điểm có giờ mở cửa</span>
          </label>
          <label for="picker-modal-insert-pos" class="ps-row">
            <span>Vị trí chèn:</span>
            <select id="picker-modal-insert-pos" v-model.number="insertPos" name="insertPos" aria-label="Vị trí chèn" class="input">
              <option :value="-1">Cuối lịch trình</option>
              <option :value="0">Đầu lịch trình</option>
              <option v-for="n in stopCount" :key="n" :value="n">Sau điểm {{ n }}</option>
            </select>
          </label>
        </div>
      </div>

      <div class="ps-col ps-g2 ps-picker-res">
        <button
          v-for="item in filteredEntities"
          :key="item.id"
          type="button"
          class="ps-ctl ps-grow ps-picker-row"
          :disabled="existingIds.has(item.id)"
          @click="$emit('select', item, insertPos >= 0 ? insertPos : undefined)"
        >
          <div>
            <strong class="ps-ell">{{ item.name }}</strong>
            <small class="ps-muted ps-ell">{{ TYPE_META[item.type]?.label || item.type }}<template v-if="item.place_name"> · {{ item.place_name }}</template></small>
          </div>
          <span class="ps-tag">{{ existingIds.has(item.id) ? 'Đã có' : '+ Thêm' }}</span>
        </button>
        <p v-if="!filteredEntities.length" class="ps-muted">Không tìm thấy điểm phù hợp.</p>
      </div>
    </div>
  </div>
  </Teleport>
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

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'select', entity: SmartEntityLite, insertIdx?: number): void
}>()

const dialogRef = ref<HTMLElement | null>(null)
const isOpen = computed(() => props.open)
useModalA11y(isOpen, dialogRef, { onClose: () => emit('close') })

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
