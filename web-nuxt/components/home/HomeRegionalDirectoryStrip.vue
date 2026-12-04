<template>
  <section class="home-regional-strip block reveal" aria-labelledby="home-regional-strip-title" data-material-accent="neutral">
    <div class="home-regional-strip__head section-head">
      <div class="sh-text">
        <span class="home-regional-strip__eyebrow" data-color-role="brand">
          <IconLine name="compass" aria-hidden="true" />
          <span>Địa bàn &amp; Tiện ích công</span>
        </span>
        <h2 id="home-regional-strip-title">Ba tiểu vùng &amp; tiện ích tra cứu nhanh</h2>
        <p class="sh-sub">Lối vào trực tiếp theo 124 xã, phường sau hợp nhất cùng các công cụ đi đường thiết yếu.</p>
      </div>
      <NuxtLink to="/dia-diem" class="see-all">
        <span>Tra cứu toàn tỉnh</span>
        <IconLine name="arrow-right" class="inline-arrow" aria-hidden="true" />
      </NuxtLink>
    </div>

    <div class="home-regional-strip__grid">
      <nav class="home-regional-strip__areas" aria-label="Khám phá theo ba tiểu vùng">
        <NuxtLink
          v-for="region in REGION_SHORTCUTS"
          :key="region.to"
          :to="region.to"
          class="home-regional-card"
        >
          <span class="home-regional-card__badge" :data-material-accent="region.accent">{{ region.kicker }}</span>
          <strong class="home-regional-card__title">{{ region.name }}</strong>
          <span class="home-regional-card__desc">{{ region.desc }}</span>
          <span class="home-regional-card__cta">
            <span>Mở hồ sơ vùng</span>
            <IconLine name="arrow-right" aria-hidden="true" />
          </span>
        </NuxtLink>
      </nav>

      <nav class="home-regional-strip__utilities" aria-label="Tiện ích dân sinh và du lịch">
        <NuxtLink
          v-for="util in CIVIC_UTILITIES"
          :key="util.to"
          :to="util.to"
          class="home-utility-pill"
        >
          <span class="home-utility-pill__icon" aria-hidden="true">
            <IconLine :name="util.icon" aria-hidden="true" />
          </span>
          <span class="home-utility-pill__text">
            <strong>{{ util.label }}</strong>
            <span>{{ util.note }}</span>
          </span>
          <IconLine name="arrow-right" class="home-utility-pill__arrow" aria-hidden="true" />
        </NuxtLink>
      </nav>
    </div>
  </section>
</template>

<script setup lang="ts">
import IconLine from '~/components/IconLine.vue'

const REGION_SHORTCUTS = [
  {
    name: 'Vùng Vĩnh Long',
    kicker: 'Sông Tiền — Cổ Chiên',
    desc: 'Cù lao An Bình, làng gốm Mang Thít & di tích trung tâm tỉnh.',
    to: '/khu-vuc/vinh-long',
    accent: 'clay',
  },
  {
    name: 'Vùng Bến Tre',
    kicker: 'Ba dải cù lao',
    desc: 'Vườn dừa, cây giống Chợ Lách & các cửa biển Thạnh Phú, Bình Đại.',
    to: '/khu-vuc/ben-tre',
    accent: 'leaf',
  },
  {
    name: 'Vùng Trà Vinh',
    kicker: 'Giồng cát & chùa Khmer',
    desc: 'Quần thể chùa Nam tông, biển Ba Động & ẩm thực đặc trưng vùng.',
    to: '/khu-vuc/tra-vinh',
    accent: 'amber',
  },
] as const

const CIVIC_UTILITIES = [
  {
    label: 'Bản đồ địa điểm',
    note: 'Định vị điểm đến, bến phà & cụm lân cận',
    to: '/ban-do',
    icon: 'map',
  },
  {
    label: 'Danh bạ & số khẩn cấp',
    note: 'Đường dây hỗ trợ công an, y tế 124 xã, phường',
    to: '/danh-ba',
    icon: 'phone',
  },
  {
    label: 'Lịch vạn niên & mùa vụ',
    note: 'Đối chiếu ngày âm dương, thủy triều & mùa trái',
    to: '/lich-van-nien',
    icon: 'calendar',
  },
] as const
</script>

<style scoped>
.home-regional-strip {
  max-width: var(--maxw);
  margin-inline: auto;
  padding-inline: var(--space-5);
  padding-block: clamp(var(--space-6), 4vw, var(--space-10));
}

.home-regional-strip__eyebrow {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  color: var(--color-brand);
  font-size: var(--text-xs);
  font-weight: var(--weight-bold);
  text-transform: uppercase;
  letter-spacing: var(--tracking-caps);
  margin-block-end: var(--space-2);
}

.home-regional-strip__grid {
  display: grid;
  gap: var(--space-5);
  margin-block-start: var(--space-5);
}

.home-regional-strip__areas {
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-4);
}

@media (min-width: 720px) {
  .home-regional-strip__areas {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

.home-regional-card {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  min-height: 44px;
  padding: var(--space-5);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface-refined, var(--radius-surface));
  text-decoration: none;
  color: var(--color-text);
  transition: transform 0.22s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s ease, background-color 0.2s ease;
}

.home-regional-card:hover {
  transform: translateY(-2px);
  border-color: var(--color-action);
  background: var(--color-surface-raised);
}

.home-regional-card:active {
  transform: scale(0.98);
}

.home-regional-card:focus-visible,
.home-utility-pill:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.home-regional-card__badge {
  align-self: flex-start;
  padding: 3px var(--space-3);
  border-radius: var(--radius-pill);
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
}

.home-regional-card__title {
  font-family: var(--font-editorial);
  font-size: var(--text-lg);
  line-height: 1.3;
  color: var(--color-text);
}

.home-regional-card__desc {
  font-size: var(--text-sm);
  line-height: 1.5;
  color: var(--color-text-muted);
  flex: 1;
}

.home-regional-card__cta {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  margin-block-start: var(--space-1);
  font-size: var(--text-xs);
  font-weight: var(--weight-bold);
  color: var(--color-action);
}

.home-regional-card:hover .home-regional-card__cta .line-icon {
  transform: translateX(3px);
}

.home-regional-card__cta .line-icon,
.home-utility-pill__arrow {
  transition: transform 0.2s ease;
}

.home-regional-strip__utilities {
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-3);
}

@media (min-width: 720px) {
  .home-regional-strip__utilities {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

.home-utility-pill {
  display: grid;
  grid-template-columns: 40px minmax(0, 1fr) auto;
  align-items: center;
  gap: var(--space-3);
  min-height: 44px;
  padding: var(--space-3) var(--space-4);
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  text-decoration: none;
  color: var(--color-text);
  transition: border-color 0.2s ease, background-color 0.2s ease, transform 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}

.home-utility-pill:hover {
  border-color: var(--color-brand);
  background: var(--color-surface);
}

.home-utility-pill:active {
  transform: scale(0.98);
}

.home-utility-pill:hover .home-utility-pill__arrow {
  transform: translateX(3px);
  color: var(--color-action);
}

.home-utility-pill__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-control);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  color: var(--color-action);
}

.home-utility-pill__text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.home-utility-pill__text strong {
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--color-text);
}

.home-utility-pill__text span {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  line-height: 1.4;
}

@media (prefers-reduced-motion: reduce) {
  .home-regional-card,
  .home-utility-pill,
  .home-regional-card__cta .line-icon,
  .home-utility-pill__arrow {
    transition: none;
  }
}
</style>
