<template>
  <!-- Food & Craft specialties (dish, drink, product, craft_village, restaurant, cafe) -->
  <div v-if="foodSpecialties.length" class="food-specialties reveal">
    <h2 class="section-subtitle sediment-head">{{ sectionTitle }}</h2>
    <ul class="fs-list">
      <li v-for="item in foodSpecialties" :key="item.label" class="fs-item">
        <div class="fs-content">
          <strong>{{ item.label }}</strong>
          <span>{{ item.value }}</span>
        </div>
      </li>
    </ul>
  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'

interface Props {
  entity: Entity
}

const props = defineProps<Props>()

const sectionTitle = computed(() => {
  if (props.entity?.type === 'craft_village') return 'Nghề truyền thống và sản phẩm'
  if (props.entity?.type === 'product') return 'Đặc sản và quà tặng'
  return 'Hương vị và đặc sản'
})

type DedupeGroup = 'dish' | 'ingredients'

const SPECIALTY_FIELDS: readonly { key: string; label: string; group?: DedupeGroup }[] = [
  { key: 'must_order', label: 'Phải thử', group: 'dish' },
  { key: 'signature_dish', label: 'Món đặc trưng', group: 'dish' },
  { key: 'best_dish', label: 'Món hay gọi nhất', group: 'dish' },
  { key: 'specialty', label: 'Đặc sản', group: 'dish' },
  { key: 'flavor_profile', label: 'Hương vị đặc trưng' },
  { key: 'terroir_ingredients', label: 'Nguyên liệu địa phương', group: 'ingredients' },
  { key: 'ingredients', label: 'Nguyên liệu', group: 'ingredients' },
  { key: 'raw_material', label: 'Nguyên liệu chính', group: 'ingredients' },
  { key: 'broth_style', label: 'Nước dùng và chế biến' },
  { key: 'noodle_type', label: 'Sợi bánh và cốt bánh' },
  { key: 'toppings', label: 'Ăn kèm' },
  { key: 'cooking_method', label: 'Phương pháp chế biến' },
  { key: 'serving_suggestion', label: 'Cách dùng món' },
  { key: 'origin', label: 'Xuất xứ' },
  { key: 'brand', label: 'Cơ sở sản xuất' },
  { key: 'weight/unit', label: 'Quy cách' },
  { key: 'where_to_eat', label: 'Nơi tìm ăn' },
  { key: 'what_to_buy', label: 'Nên mua làm quà' },
  { key: 'households', label: 'Quy mô làng nghề' },
  { key: 'recognition_date', label: 'Mốc công nhận' },
  { key: 'gi_certification', label: 'Chỉ dẫn địa lý' },
  { key: 'shelf_life', label: 'Hạn sử dụng' },
]

const ALLOWED_TYPES = new Set(['dish', 'drink', 'product', 'craft_village', 'restaurant', 'cafe'])

function normalizeValue(value: string): string {
  return value.trim().replace(/\s+/g, ' ').toLocaleLowerCase('vi')
}

const foodSpecialties = computed(() => {
  const a = props.entity?.attributes
  const t = props.entity?.type
  if (!a || !t || !ALLOWED_TYPES.has(t)) return []
  const items: { label: string; value: string }[] = []
  const seenByGroup = new Map<DedupeGroup, Set<string>>()

  for (const { key, label, group } of SPECIALTY_FIELDS) {
    const raw = a[key]
    if (raw == null) continue
    const value = (Array.isArray(raw) ? raw.filter(Boolean).join(', ') : String(raw)).trim()
    if (!value) continue
    if (group) {
      const normalized = normalizeValue(value)
      let seen = seenByGroup.get(group)
      if (!seen) {
        seen = new Set<string>()
        seenByGroup.set(group, seen)
      }
      if (seen.has(normalized)) continue
      seen.add(normalized)
    }
    items.push({ label, value })
  }

  return items
})
</script>

<style scoped>
.fs-list {
  grid-template-columns: 1fr;
  gap: 0;
}
.fs-item {
  display: block;
  padding: var(--space-2h, 10px) 0;
}
.fs-item:hover {
  transform: none;
}
.fs-content {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--space-1);
  align-items: baseline;
}
@media (min-width: 520px) {
  .fs-content {
    grid-template-columns: minmax(132px, 34%) minmax(0, 1fr);
    gap: var(--space-4);
  }
}
.fs-content strong {
  font-weight: var(--weight-medium);
  color: var(--color-text-muted);
  line-height: var(--leading-snug);
  overflow-wrap: break-word;
}
.fs-content span {
  color: var(--color-text);
  line-height: var(--leading-normal);
  overflow-wrap: break-word;
}
</style>
