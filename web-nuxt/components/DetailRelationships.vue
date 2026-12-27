<template>
  <div v-if="relationships.length" class="rel-block reveal" data-detail-region="related">
    <h2 class="sediment-head">{{ ss('labels.detail.relationships_heading', 'Liên kết') }}</h2>
    <ul class="rel-list">
      <li v-for="rel in visibleRelationships" :key="`${rel.target_id}-${rel.rel_type}`">
        <span class="rel-label">{{ rel.label }}</span>
        <span class="rel-main">
          <NuxtLink :to="entityPath(rel.target_id)">{{ rel.target_name }}</NuxtLink>
          <small v-if="rel.distance_km" class="rel-distance">{{ rel.distance_km }} km</small>
        </span>
      </li>
    </ul>
    <button
      v-if="hasMoreRelationships"
      class="rel-more"
      type="button"
      :disabled="loadingRelationships"
      @click="loadMoreRelationships"
    >
      {{ loadingRelationships ? ss('labels.detail.relationships_loading', 'Đang tải…') : `${ss('labels.detail.relationships_more', 'Xem thêm')} ${remainingRelationshipCount}` }}
    </button>
    <p v-if="relError" class="empty" role="alert">{{ relError }}</p>
  </div>
</template>

<script setup lang="ts">
import { TYPE_META, REL_FWD, REL_BWD } from '~/composables/useConstants'
import { encodePathId, entityPath } from '~/utils/routePaths'

interface Props {
  entityId: string
  excludeIds?: string[]
  initialRelationships?: Record<string, any>[]
  initialTotal?: number
}

const props = withDefaults(defineProps<Props>(), {
  excludeIds: () => [],
  initialRelationships: () => [],
  initialTotal: undefined,
})

const { get: ss } = useSiteSettings()

const RELATIONSHIP_BATCH_SIZE = 24
const relationshipRows = ref<Record<string, any>[]>([])
const relationshipTotal = ref(0)
const loadingRelationships = ref(false)
const expandedLocal = ref(false)
const relError = ref('')

watch(
  () => props.entityId,
  () => { expandedLocal.value = false },
)

watch(
  () => [props.initialRelationships, props.initialTotal],
  () => {
    relationshipRows.value = Array.isArray(props.initialRelationships)
      ? [...props.initialRelationships]
      : []
    relationshipTotal.value = Number(props.initialTotal ?? relationshipRows.value.length) || relationshipRows.value.length
  },
  { immediate: true },
)

function rawRelationshipKey(r: Record<string, any>) {
  return `${r.source_id || ''}|${r.target_id || ''}|${r.rel_type || ''}`
}

function normalizeRelationship(r: Record<string, any>) {
  const sourceId = r.source_id
  const targetId = r.target_id
  const relType = r.rel_type
  if (!sourceId || !targetId || !relType || relType === 'located_in') return null
  const isNear = relType === 'near'
  const rawDistance = typeof r.distance_km === 'number' && Number.isFinite(r.distance_km) ? Math.round(r.distance_km * 10) / 10 : null
  if (isNear && (rawDistance === null || rawDistance > 50)) return null
  const distance = !r.coords_approximate && rawDistance !== null && rawDistance >= 0.2 ? rawDistance : null
  const isFwd = sourceId === props.entityId
  const otherId = r.other_id ?? (isFwd ? targetId : sourceId)
  const otherName = r.other_name ?? (isFwd ? (r.target_name ?? r.name) : (r.source_name ?? r.name))
  const otherType = r.other_type ?? ''
  const meta = otherType ? TYPE_META[otherType] : undefined
  let label = isFwd ? (REL_FWD[relType] || relType) : (REL_BWD[relType] || relType)
  let icon = ''
  if (meta) {
    label = meta.label
    icon = meta.icon || ''
  }
  return {
    target_id: otherId,
    target_name: otherName || otherId,
    rel_type: relType,
    distance_km: distance,
    label,
    icon,
  }
}

const relationships = computed(() => {
  const excluded = new Set(props.excludeIds)
  const seen = new Set<string>()
  const out: NonNullable<ReturnType<typeof normalizeRelationship>>[] = []
  for (const row of relationshipRows.value) {
    const rel = normalizeRelationship(row)
    if (!rel || excluded.has(rel.target_id)) continue
    const key = `${rel.target_id}|${rel.rel_type}`
    if (seen.has(key)) continue
    seen.add(key)
    out.push(rel)
  }
  return out.sort((a, b) => Number(a.rel_type === 'near') - Number(b.rel_type === 'near'))
})

const defaultVisibleLimit = computed(() => props.excludeIds.length >= 4 ? 4 : 6)
const visibleRelationships = computed(() => (
  expandedLocal.value ? relationships.value : relationships.value.slice(0, defaultVisibleLimit.value)
))
const hiddenLocalCount = computed(() => Math.max(relationships.value.length - visibleRelationships.value.length, 0))
const remainingUnfetchedCount = computed(() => Math.max(relationshipTotal.value - relationshipRows.value.length, 0))
const remainingRelationshipCount = computed(() => hiddenLocalCount.value + remainingUnfetchedCount.value)
const hasMoreRelationships = computed(() => remainingRelationshipCount.value > 0)

async function loadMoreRelationships() {
  if (loadingRelationships.value || !hasMoreRelationships.value) return
  if (!expandedLocal.value && hiddenLocalCount.value > 0) {
    expandedLocal.value = true
    if (remainingUnfetchedCount.value <= 0) return
  }
  const currentId = props.entityId
  loadingRelationships.value = true
  relError.value = ''
  try {
    const response = await $fetch<{ total?: number; relationships?: Record<string, any>[] }>(`/api/entities/${encodePathId(currentId)}/relationships`, {
      query: {
        limit: RELATIONSHIP_BATCH_SIZE,
        offset: relationshipRows.value.length,
      },
    })
    if (currentId !== props.entityId) return
    relationshipTotal.value = Number(response?.total ?? relationshipTotal.value) || relationshipTotal.value
    const seen = new Set(relationshipRows.value.map(rawRelationshipKey))
    for (const rel of response?.relationships || []) {
      const key = rawRelationshipKey(rel)
      if (!seen.has(key)) {
        relationshipRows.value.push(rel)
        seen.add(key)
      }
    }
  } catch {
    relError.value = ss('labels.detail.relationships_error', 'Không tải thêm được, thử lại sau.')
  } finally {
    loadingRelationships.value = false
  }
}
</script>

<style scoped>
.rel-list .rel-label {
  padding: 0;
  background: transparent;
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  text-transform: none;
  letter-spacing: normal;
  line-height: var(--leading-snug);
  border-radius: 0;
}
.rel-list .rel-distance {
  padding: 0;
  background: transparent;
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-variant-numeric: tabular-nums;
  line-height: var(--leading-snug);
  border-radius: 0;
}
.rel-main a {
  line-height: var(--leading-snug);
  overflow-wrap: break-word;
}
</style>
