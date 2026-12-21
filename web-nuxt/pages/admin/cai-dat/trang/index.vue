<template>
  <div class="admin-page-cai-dat-trang-index">
    <div class="admin-head-row">
      <div>
        <NuxtLink to="/admin/cai-dat" class="cs-back"><IconLine name="arrow-left" class="cs-back-icon" /> Cài đặt</NuxtLink>
        <h1>Nội dung trang</h1>
        <p class="cs-subtitle">Sửa tiêu đề, mô tả và SEO của từng trang</p>
      </div>
    </div>

    <div class="cs-grid">
      <NuxtLink v-for="(p, i) in pages" :key="p.slug" :to="`/admin/cai-dat/trang/${p.slug}`" class="cs-card" :style="{ '--stagger': `${Math.min(i, 4) * 30}ms` }">
        <span class="cs-icon" aria-hidden="true"><IconLine :name="p.icon" /></span>
        <div>
          <h2>{{ p.title }}</h2>
          <p>{{ p.route }}</p>
        </div>
        <span class="cs-arrow" aria-hidden="true"><IconLine name="chevron-right" /></span>
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import { PAGE_MANIFEST_LIST } from '~/utils/pageManifest'
definePageMeta({ layout: 'admin', middleware: 'admin' })
useHead({ title: 'Quản lý trang - Quản trị' })
const pages = PAGE_MANIFEST_LIST
</script>
