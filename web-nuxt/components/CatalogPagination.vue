<template>
  <nav
    v-if="showNav"
    class="catalog-pagination"
    aria-label="Phân trang danh mục"
  >
    <div class="catalog-pagination__meta">
      <p class="catalog-pagination__summary" aria-live="polite">
        <template v-if="totalPages > 1">
          Trang {{ currentPage }} / {{ totalPages }} ·
        </template>
        Hiển thị {{ rangeStart }}–{{ rangeEnd }} / {{ total }} kết quả
      </p>

      <div class="catalog-per-page" role="group" aria-label="Số mục mỗi trang">
        <span class="catalog-per-page__label">Mỗi trang:</span>
        <button
          v-for="size in PER_PAGE_OPTIONS"
          :key="size"
          type="button"
          :class="['catalog-per-page__btn', { active: perPage === size }]"
          :aria-pressed="perPage === size"
          @click="emit('update:perPage', size)"
        >
          {{ size }}
        </button>
      </div>
    </div>

    <ul v-if="totalPages > 1" class="catalog-pagination__list">
      <li>
        <NuxtLink
          v-if="currentPage > 1"
          :to="buildPageTo(currentPage - 1)"
          custom
          v-slot="{ href }"
        >
          <a
            :href="href ?? undefined"
            class="catalog-page-btn catalog-page-btn--nav"
            aria-label="Trang trước"
            @click.prevent="emit('update:page', currentPage - 1)"
          >
            <IconLine name="chevron-left" aria-hidden="true" />
            <span>Trước</span>
          </a>
        </NuxtLink>
        <span
          v-else
          class="catalog-page-btn catalog-page-btn--nav is-disabled"
          aria-disabled="true"
        >
          <IconLine name="chevron-left" aria-hidden="true" />
          <span>Trước</span>
        </span>
      </li>

      <li v-for="(token, idx) in pageTokens" :key="`p-${token}-${idx}`">
        <span v-if="token === 'ellipsis'" class="catalog-page-ellipsis" aria-hidden="true">…</span>
        <NuxtLink
          v-else
          :to="buildPageTo(token)"
          custom
          v-slot="{ href }"
        >
          <a
            :href="href ?? undefined"
            :class="['catalog-page-btn', { active: token === currentPage }]"
            :aria-current="token === currentPage ? 'page' : undefined"
            :aria-label="`Trang ${token}`"
            @click.prevent="emit('update:page', token)"
          >
            {{ token }}
          </a>
        </NuxtLink>
      </li>

      <li>
        <NuxtLink
          v-if="currentPage < totalPages"
          :to="buildPageTo(currentPage + 1)"
          custom
          v-slot="{ href }"
        >
          <a
            :href="href ?? undefined"
            class="catalog-page-btn catalog-page-btn--nav"
            aria-label="Trang sau"
            @click.prevent="emit('update:page', currentPage + 1)"
          >
            <span>Sau</span>
            <IconLine name="chevron-right" aria-hidden="true" />
          </a>
        </NuxtLink>
        <span
          v-else
          class="catalog-page-btn catalog-page-btn--nav is-disabled"
          aria-disabled="true"
        >
          <span>Sau</span>
          <IconLine name="chevron-right" aria-hidden="true" />
        </span>
      </li>
    </ul>
  </nav>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { RouteLocationRaw } from 'vue-router'

const PER_PAGE_OPTIONS = [12, 24] as const

const props = defineProps<{
  total: number
  currentPage: number
  perPage: 12 | 24
  buildPageTo: (page: number) => RouteLocationRaw
}>()

const emit = defineEmits<{
  'update:page': [page: number]
  'update:perPage': [size: 12 | 24]
}>()

const totalPages = computed(() => Math.max(1, Math.ceil(Math.max(0, props.total) / props.perPage)))
const showNav = computed(() => props.total > 12 || totalPages.value > 1)

const rangeStart = computed(() => {
  if (props.total <= 0) return 0
  return (props.currentPage - 1) * props.perPage + 1
})

const rangeEnd = computed(() => {
  if (props.total <= 0) return 0
  return Math.min(props.total, props.currentPage * props.perPage)
})

const pageTokens = computed<Array<number | 'ellipsis'>>(() => {
  const total = totalPages.value
  const current = props.currentPage
  if (total <= 7) {
    return Array.from({ length: total }, (_, i) => i + 1)
  }
  const tokens: Array<number | 'ellipsis'> = [1]
  const start = Math.max(2, current - 1)
  const end = Math.min(total - 1, current + 1)
  if (start > 2) tokens.push('ellipsis')
  for (let p = start; p <= end; p++) tokens.push(p)
  if (end < total - 1) tokens.push('ellipsis')
  tokens.push(total)
  return tokens
})
</script>
