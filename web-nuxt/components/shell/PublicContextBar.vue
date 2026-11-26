<template>
  <div
    class="public-context-bar"
    data-public-context-line
    :data-location-mode="envelope.location.mode"
    role="region"
    aria-label="Ngữ cảnh khu vực"
  >
    <div class="public-context-inner">
      <div class="public-context-copy">
        <span class="public-context-pulse" aria-hidden="true">●</span>
        <strong class="public-context-current">{{ currentRegionLabel }}</strong>
      </div>

      <label class="public-context-control">
        <IconLine class="public-context-mobile-icon" name="locate" aria-hidden="true" />
        <span class="sr-only">Đổi khu vực ưu tiên</span>
        <select v-model="selectedRegion" aria-label="Đổi khu vực ưu tiên">
          <option v-for="option in regionOptions" :key="option.value" :value="option.value">
            {{ option.label }}
          </option>
        </select>
        <IconLine class="public-context-chevron" name="chevron-down" aria-hidden="true" />
      </label>
    </div>
  </div>
</template>

<script setup lang="ts">
import { AREA_META } from '~/composables/useConstants'
import type { RegionSlug } from '~/composables/useRegionPref'
import { PROVINCE_CANONICAL_AREA_SLUG, PROVINCE_CONFIG } from '~/utils/provinceConfig'

const { region, setRegion } = useRegionPref()
const { envelope } = usePublicContextEnvelope()
const allRegionsSummary = `Toàn tỉnh ${PROVINCE_CONFIG.identity.provinceName}`

// Prefix "Vùng" distinguishes the province choice from the whole-province option.
const zoneLabel = (slug: RegionSlug, fallback: string) =>
  `Vùng ${AREA_META[slug]?.name || fallback}`

const regionOptions = computed<Array<{ value: RegionSlug; label: string; summary: string }>>(() => [
  { value: 'all', label: 'Tất cả khu vực', summary: allRegionsSummary },
  {
    value: PROVINCE_CANONICAL_AREA_SLUG as RegionSlug,
    label: zoneLabel(PROVINCE_CANONICAL_AREA_SLUG as RegionSlug, PROVINCE_CONFIG.identity.provinceName),
    summary: zoneLabel(PROVINCE_CANONICAL_AREA_SLUG as RegionSlug, PROVINCE_CONFIG.identity.provinceName),
  },
])

const selectedRegion = computed<RegionSlug>({
  get: () => region.value || 'all',
  set: value => setRegion(value),
})

const currentRegionLabel = computed(() =>
  regionOptions.value.find(option => option.value === selectedRegion.value)?.summary || allRegionsSummary,
)
</script>
