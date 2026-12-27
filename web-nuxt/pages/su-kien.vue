<template>
  <div class="page events-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Sự kiện' }]" :json-ld="true" />

    <header class="catalog-head register-su-kien">
      <h1>{{ pc('hero_title') }}</h1>
      <p>{{ pc('hero_subtitle') }}</p>

      <div class="register-toggle" role="group" aria-label="Chuyển đổi lễ hội và sự kiện">
        <!-- aria-current, KHÔNG phải aria-pressed — xem ghi chú ở le-hoi.vue. -->
        <NuxtLink to="/le-hoi" class="register-toggle-tab"><IconLine name="lantern" /> Lễ hội truyền thống</NuxtLink>
        <NuxtLink to="/su-kien" class="register-toggle-tab is-active" aria-current="page"><IconLine name="megaphone" /> Sự kiện và hội chợ</NuxtLink>
      </div>

      <NuxtLink v-if="liveNow" :to="entityPath(liveNow.id)" class="now-banner">
        <span class="now-banner-dot" aria-hidden="true"></span>
        <span class="now-banner-text">
          <strong>{{ isHappeningNow(liveNow) ? 'Đang diễn ra' : 'Sắp diễn ra' }}: {{ liveNow.name }}</strong>
          <template v-if="liveNow.place_name"> · {{ liveNow.place_name }}</template>
        </span>
        <span class="now-banner-countdown">{{ countdownLabel(liveNow) }}</span>
      </NuxtLink>
    </header>

    <!-- Ceremonial ledger: full-width rows ordered strictly by nearness in time -->
    <section v-if="upcoming.length" class="block">
      <div class="sediment-head">
        <h2>Sắp diễn ra</h2>
      </div>
      <ul class="ledger" aria-label="Sự kiện sắp diễn ra, theo thứ tự gần nhất">
        <!-- ul/li: role="listitem" đặt thẳng lên NuxtLink làm thẻ <a> MẤT vai trò
             link (ARIA ghi đè vai trò ngầm) và mất luôn tên khả truy cập, vì
             listitem là name-from-author. Trình đọc màn hình đọc các hàng này là
             "mục danh sách" trống thay vì đọc tên và cho biết bấm được. -->
        <li v-for="e in upcoming" :key="e.id" class="ledger-item">
        <NuxtLink
          :to="entityPath(e.id)"
          class="ledger-row"
        >
          <div class="event-date-badge">
            <span class="edb-month">{{ formatMonth(e) }}</span>
            <span class="edb-day">{{ formatDay(e) }}</span>
          </div>
          <span class="ledger-status" :class="{ 'is-now': isHappeningNow(e) }">
            {{ isHappeningNow(e) ? 'Đang diễn ra' : countdownLabel(e) }}
          </span>
          <h3 class="ledger-name">
            <span v-if="e.attributes?.category === 'mua'" class="cat-badge cat-mua"><IconLine name="sprout" /> Mùa vụ</span>
            {{ e.name }}
          </h3>
        </NuxtLink>
        </li>
      </ul>
      <button type="button" class="ical-bulk-btn" @click="downloadIcalBulk">
        <IconLine name="calendar" /> Lưu lịch sự kiện (.ics)
      </button>
    </section>

    <!-- Controls + Content (unified flat toolbar: search + view + status + non-zero areas) -->
    <section class="block" aria-label="Duyệt tất cả sự kiện">
    <h2 class="sr-only">Danh sách sự kiện</h2>
    <div class="controls">
      <div class="events-toolbar-primary">
        <div class="search-row">
          <input id="su-kien-search" name="su-kien-search" v-model="q" type="search" enterkeyhint="search" autocomplete="off" placeholder="Tìm sự kiện…" aria-label="Tìm sự kiện" />
        </div>
        <div class="view-toggle" role="group" aria-label="Chế độ hiển thị">
          <button type="button" :class="['toggle-btn', { active: view === 'list' }]" :aria-pressed="view === 'list'" @click="view = 'list'"><IconLine name="list" /> Danh sách</button>
          <button type="button" :class="['toggle-btn', { active: view === 'calendar' }]" :aria-pressed="view === 'calendar'" @click="view = 'calendar'"><IconLine name="calendar" /> Lịch</button>
        </div>
      </div>
      <div class="events-toolbar-chips">
        <FilterChips
          :filters="statusFilterOptions"
          :model-value="[statusFilter]"
          single-select
          aria-label="Lọc theo trạng thái"
          @update:model-value="v => { autoFallbackActive = false; statusFilter = v[0] || 'all' }"
        />
        <div v-if="areaCounts.length > 1" class="events-area-chips" role="group" aria-label="Lọc theo khu vực">
          <button
            v-for="area in areaCounts"
            :key="area.key"
            type="button"
            :class="['events-area-chip', { active: areaFilter === area.key }]"
            :aria-pressed="areaFilter === area.key"
            @click="areaFilter = areaFilter === area.key ? 'all' : area.key"
          >
            <span>{{ area.name }}</span>
            <span class="events-area-chip-count">{{ area.count }}</span>
          </button>
        </div>
      </div>
      <div v-if="q.trim() || statusFilter !== defaultStatusFilter || areaFilter !== 'all'" class="active-filter-ledger" role="region" aria-label="Bộ lọc đang áp dụng">
        <span class="afl-heading">Đang lọc:</span>
        <div class="afl-chips">
          <span v-if="q.trim()" class="afl-chip">
            <span class="afl-text">Tìm: “{{ q.trim() }}”</span>
            <button type="button" class="afl-remove" aria-label="Xóa từ khóa tìm kiếm" @click="q = ''"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="statusFilter !== defaultStatusFilter" class="afl-chip">
            <span class="afl-text">{{ statusFilterOptions.find(o => o.key === statusFilter)?.label || statusFilter }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc trạng thái" @click="statusFilter = defaultStatusFilter"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <span v-if="areaFilter !== 'all'" class="afl-chip">
            <span class="afl-text">{{ AREA_META[areaFilter]?.name || areaFilter }}</span>
            <button type="button" class="afl-remove" aria-label="Bỏ lọc khu vực" @click="areaFilter = 'all'"><IconLine name="x" aria-hidden="true" /></button>
          </span>
          <button type="button" class="afl-clear-all" @click="statusFilter = defaultStatusFilter; areaFilter = 'all'; q = ''">Xóa tất cả</button>
        </div>
      </div>
    </div>

    <p v-if="autoFallbackActive && statusFilter === 'all'" class="events-fallback-note" role="status">
      Hiện chưa có sự kiện sắp diễn ra, đang hiển thị tất cả sự kiện đã ghi nhận.
    </p>

    <EmptyState v-if="fetchError" icon-name="alert-triangle" title="Chưa tải được sự kiện" message="Kết nối đang chậm. Vui lòng thử tải lại.">
      <template #actions>
        <button type="button" class="btn btn-outline" @click="refreshNuxtData('events')">Thử lại</button>
      </template>
    </EmptyState>
    <SkeletonList v-else-if="!data && view === 'list'" :count="5" />
    <SkeletonGrid v-else-if="!data" :count="4" />

    <template v-else-if="view === 'list'">
      <p class="result-meta" aria-live="polite">{{ filtered.length }} sự kiện</p>
      <template v-if="filtered.length">
        <div class="event-list">
          <article
            v-for="(e, index) in filtered" :key="e.id"
            class="event-row"
          >
            <div class="event-date-badge">
              <span class="edb-month">{{ formatMonth(e) }}</span>
              <span class="edb-day">{{ formatDay(e) }}</span>
            </div>
            <div class="event-info">
              <span v-if="e.attributes?.category === 'mua'" class="cat-badge cat-mua"><IconLine name="sprout" /> Mùa vụ</span>
              <h3>
                <NuxtLink :to="entityPath(e.id)" class="event-row-link">{{ e.name }}</NuxtLink>
              </h3>
              <p v-if="e.summary" class="event-summary">{{ truncateText(cleanSummary(e.summary), 120) }}</p>
              <div class="event-meta">
                <span v-if="e.place_name" class="event-place"><IconLine name="pin" /> {{ e.place_name }}</span>
                <span v-if="getArea(e)" class="event-area"><IconLine :name="AREA_META[getArea(e)]?.icon || 'pin'" /> {{ AREA_META[getArea(e)]?.name }}</span>
                <span v-if="dateRange(e)" class="event-dates"><IconLine name="calendar" /> {{ dateRange(e) }}</span>
              </div>
            </div>
            <div v-if="eventImageUrl(e)" class="event-media">
              <div class="event-thumb">
                <NuxtImg v-if="isRemoteUrl(eventImageUrl(e)!)" data-event-image :src="eventImageUrl(e)!" :alt="eventImage(e)!.alt" :aria-describedby="eventDisclosureId(e, index)" loading="lazy" decoding="async" width="80" height="60" sizes="80px" @error="fadeEventImageError" />
                <img v-else data-event-image :src="eventImageUrl(e)!" :alt="eventImage(e)!.alt" :aria-describedby="eventDisclosureId(e, index)" loading="lazy" decoding="async" width="80" height="60" @error="fadeEventImageError" />
              </div>
              <span class="event-disclosure sr-only"><ImageDisclosure :id="eventDisclosureId(e, index)" :descriptor="eventImage(e)!" presentation="short" /></span>
            </div>
            <button v-if="e.attributes?.date_start" type="button" class="ical-btn" title="Thêm vào lịch" aria-label="Thêm sự kiện này vào lịch" @click.stop="downloadIcal(e)"><IconLine name="calendar" /></button>
          </article>
        </div>
        <p v-if="filtered.some(e => eventImageUrl(e))" class="page-image-colophon">
          Hình ảnh minh họa trên danh sách đang được bổ sung ảnh chụp thực tế.
        </p>
      </template>
      <EmptyState v-else icon-name="flag" title="Không tìm thấy sự kiện" message="Thử đổi trạng thái, khu vực hoặc từ khóa khác.">
        <template #actions>
          <button type="button" class="btn btn-outline" @click="statusFilter = 'all'; areaFilter = 'all'; q = ''">Xóa bộ lọc</button>
          <button type="button" class="btn btn-outline" @click="view = 'calendar'"><IconLine name="calendar" /> Xem lịch</button>
          <NuxtLink to="/le-hoi" class="btn btn-outline"><IconLine name="lantern" /> Lễ hội</NuxtLink>
        </template>
      </EmptyState>
    </template>

    <template v-else>
      <div class="calendar">
        <div class="cal-header">
          <button type="button" class="cal-nav" @click="calMonth--" aria-label="Tháng trước"><IconLine name="chevron-left" aria-hidden="true" /></button>
          <h2>Tháng {{ displayMonth }} / {{ displayYear }}</h2>
          <button type="button" class="cal-nav" @click="calMonth++" aria-label="Tháng sau"><IconLine name="chevron-right" aria-hidden="true" /></button>
        </div>
        <div class="cal-grid" role="grid" aria-label="Lịch sự kiện">
          <div class="cal-row" role="row" style="display: contents">
            <div v-for="d in ['T2','T3','T4','T5','T6','T7','CN']" :key="d" class="cal-day-label" role="columnheader">{{ d }}</div>
          </div>
          <div v-for="(week, wi) in calendarWeeks" :key="wi" class="cal-row" role="row" style="display: contents">
            <div
              v-for="(cell, ci) in week" :key="`${wi}-${ci}`"
              class="cal-cell"
              role="gridcell"
              :tabindex="cell.events?.length ? 0 : -1"
              :class="{ 'cal-empty': !cell.day, 'cal-today': cell.isToday, 'cal-has-events': cell.events?.length }"
              :aria-label="cell.day ? `Ngày ${cell.day}${cell.events?.length ? `, ${cell.events.length} sự kiện` : ''}` : undefined"
            >
              <div v-if="cell.day" class="cal-day-row">
                <span class="cal-num">{{ cell.day }}</span>
                <span class="cal-lunar" :class="{ 'lunar-first': cell.lunarFirst, 'lunar-mid': cell.lunarMid }">{{ cell.lunar }}</span>
              </div>
              <div v-if="cell.events?.length" class="cal-events">
                <NuxtLink
                  v-for="ev in cell.events.slice(0, 2)" :key="ev.id"
                  :to="entityPath(ev.id)"
                  class="cal-event-dot"
                  :title="ev.name"
                >{{ truncateText(ev.name, 18) }}</NuxtLink>
                <span v-if="cell.events.length > 2" class="cal-more">+{{ cell.events.length - 2 }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
    </section>

    <!-- Editorial -->
    <section v-once class="page-article">
      <div class="sediment-head sediment-head-first"><h2>Sự kiện tại Vĩnh Long</h2></div>
      <p>Ngoài các lễ hội truyền thống, các vùng của tỉnh Vĩnh Long hợp nhất (gồm khu vực Bến Tre và Trà Vinh trước 7-2025) ngày càng có nhiều sự kiện văn hóa, thể thao và du lịch hiện đại. Hội chợ nông sản, lễ hội ẩm thực, giải chạy marathon, triển lãm nghệ thuật và các chương trình xúc tiến du lịch được tổ chức thường xuyên, đặc biệt vào dịp cuối tuần và các ngày lễ lớn.</p>
    </section>

    <!-- Cross-links -->
    <CatalogCrossLinks />
  </div>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import type { ImageDescriptor } from '~/types/image'
import ImageDisclosure from '~/components/ImageDisclosure.vue'
import { AREA_META } from '~/composables/useConstants'
import { solarToLunar, todayInVietnam } from '~/composables/useLunar'
import { describeEntityImages, describeEntityPlaceholder } from '~/utils/imageDescriptors'
import { trimEventEntity } from '~/utils/ssrPayloadTrim'
import { useId } from 'vue'

const { f: pc } = usePageContent('su_kien')

const route = useRoute()
const hasExplicitStatusQuery = Boolean(route.query.trang_thai)
const q = ref('')
const areaFilter = ref('all')
const statusFilter = ref('upcoming')
const autoFallbackActive = ref(false)
const view = ref('list')

useFilterUrl({ vung: areaFilter, trang_thai: statusFilter }, { vung: 'all', trang_thai: 'upcoming' })

const statusFilterOptions = [
  { key: 'upcoming', label: 'Sắp diễn ra', iconName: 'calendar' },
  { key: 'past', label: 'Đã diễn ra', iconName: 'clipboard-list' },
  { key: 'all', label: 'Tất cả' },
]

const vnToday = todayInVietnam()
const todayStr = `${vnToday.year}-${String(vnToday.month).padStart(2, '0')}-${String(vnToday.day).padStart(2, '0')}`
const clientNowMs = ref<number | null>(null)
onMounted(() => { clientNowMs.value = Date.now() })
function eventStatus(e: Entity): 'upcoming' | 'past' | '' {
  const ds = eventStart(e)
  if (!ds) return ''
  const de = eventEnd(e) || ds
  if (todayStr > de) return 'past'
  if (ds >= todayStr) return 'upcoming'
  return ''
}

const { data, error: fetchError } = await useAsyncData('events', () =>
  apiFetch<{ events: Entity[] }>('/api/events?limit=200&include_past=true'),
  {
    transform: (res) => ({
      events: Array.isArray(res?.events) ? res.events.map(trimEventEntity) : [],
    }),
  },
)

const allEvents = computed(() =>
  (data.value?.events || []).filter((e: Entity) => (e.attributes?.category || 'su-kien') !== 'le-hoi')
)

const hasAnyUpcoming = computed(() => allEvents.value.some((e: Entity) => eventStatus(e) === 'upcoming'))
const defaultStatusFilter = computed(() => (allEvents.value.length > 0 && !hasAnyUpcoming.value) ? 'all' : 'upcoming')

if (!hasExplicitStatusQuery && allEvents.value.length > 0 && !hasAnyUpcoming.value) {
  statusFilter.value = 'all'
  autoFallbackActive.value = true
}
watch(allEvents, (list) => {
  if (!hasExplicitStatusQuery && list.length > 0 && !hasAnyUpcoming.value && statusFilter.value === 'upcoming') {
    statusFilter.value = 'all'
    autoFallbackActive.value = true
  }
})

const eventImageDescriptors = computed(() => new Map(
  allEvents.value.map((event: Entity) => [event.id, describeEntityImages(event)[0] || null] as const),
))
const disclosureInstance = useId().replace(/[^A-Za-z0-9_-]+/g, '-')

function eventImage(e: Entity): ImageDescriptor | null {
  return eventImageDescriptors.value.get(e.id) || describeEntityPlaceholder(e)
}

function eventImageUrl(e: Entity): string | null {
  return eventImage(e)?.url || null
}

function eventDisclosureId(e: Entity, index: number): string {
  const token = String(e.id || 'event').trim().replace(/[^A-Za-z0-9_-]+/g, '-').replace(/^-+|-+$/g, '') || 'event'
  return `event-image-disclosure-${token}-${disclosureInstance}-${index}`
}

const areaCountMap = computed(() => {
  const counts: Record<string, number> = {}
  for (const e of allEvents.value) {
    const area = getArea(e)
    if (area) counts[area] = (counts[area] || 0) + 1
  }
  return counts
})

const areaCounts = computed(() =>
  Object.entries(AREA_META)
    .filter(([key]) => areaCountMap.value[key])
    .map(([key, meta]) => ({ key, name: meta.name, count: areaCountMap.value[key] || 0 }))
)

function countByArea(key: string) {
  return areaCountMap.value[key] || 0
}

const upcoming = computed(() => {
  return allEvents.value
    .filter((e: Entity) => {
      const ds = eventStart(e)
      return ds && ds >= todayStr
    })
    // A6 declutter-2: ledger tôn trọng filter đang chọn (đồng bộ với grid).
    .filter((e: Entity) => areaFilter.value === 'all' || getArea(e) === areaFilter.value)
    .filter((e: Entity) => statusFilter.value === 'all' || eventStatus(e) === statusFilter.value)
    .sort((a: Entity, b: Entity) => eventStart(a).localeCompare(eventStart(b)))
    .slice(0, 6)
})

const filtered = computed(() => {
  let list = allEvents.value
  if (statusFilter.value !== 'all') {
    list = list.filter((e: Entity) => eventStatus(e) === statusFilter.value)
  }
  if (areaFilter.value !== 'all') {
    list = list.filter((e: Entity) => getArea(e) === areaFilter.value)
  }
  if (q.value.trim()) {
    const kw = q.value.toLowerCase()
    list = list.filter((e: Entity) => (e.name || '').toLowerCase().includes(kw) || (e.summary || '').toLowerCase().includes(kw))
  }
  return list
})

const getArea = getEntityArea

const formatMonth = formatEventMonth
const formatDay = formatEventDay
const dateRange = eventDateRange

function cleanSummary(text?: string | null): string {
  return (text || '')
    .replace(/^\s*#{1,6}\s+/gm, '')
    .replace(/(\*\*|__)(.+?)\1/g, '$2')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\s*—\s*/g, ', ')
    .replace(/\s{2,}/g, ' ')
    .trim()
}

function fadeEventImageError(ev: Event | string) {
  if (typeof ev === 'string') return
  const target = ev.target as HTMLImageElement | null
  if (target) target.style.opacity = '.15'
}


const { calMonth, displayMonth, displayYear, calendarCells } = useEventCalendar(allEvents)
const calendarWeeks = computed(() => {
  const rows = []
  for (let i = 0; i < calendarCells.value.length; i += 7) {
    rows.push(calendarCells.value.slice(i, i + 7))
  }
  return rows
})

// ── "Đất này giữ lịch riêng" — living-calendar hero devices (additive; does not
// fork eventStatus/filtered above). ──

function eventStart(e: Entity): string {
  return e.attributes?.date_start_iso || e.attributes?.date_start || ''
}
function eventEnd(e: Entity): string {
  return e.attributes?.date_end_iso || e.attributes?.date_end || eventStart(e)
}

const todayLunar = solarToLunar(vnToday.day, vnToday.month, vnToday.year)
const todayLunarLabel = `${todayLunar.day}/${todayLunar.month}${todayLunar.leap ? ' (nhuận)' : ''}`
const todayGregorianLabel = `${String(vnToday.day).padStart(2, '0')}/${String(vnToday.month).padStart(2, '0')}/${vnToday.year}`

/** Countdown text for an upcoming/ongoing entry: "còn N ngày" / "còn N giờ". */
function countdownLabel(e: Entity): string {
  const ds = eventStart(e)
  const de = eventEnd(e) || ds
  if (!ds || clientNowMs.value === null) return ''
  const nowMs = clientNowMs.value
  const startMs = new Date(ds + 'T00:00:00').getTime()
  const endMs = new Date(de + 'T23:59:59').getTime()
  if (nowMs >= startMs && nowMs <= endMs) {
    const hoursLeft = Math.round((endMs - nowMs) / 3600000)
    return hoursLeft <= 24 ? `còn ${Math.max(1, hoursLeft)} giờ` : 'đang diễn ra'
  }
  const daysLeft = Math.ceil((startMs - nowMs) / 86400000)
  return daysLeft <= 0 ? 'hôm nay' : `còn ${daysLeft} ngày`
}

/** Is entry `e` happening right now? (su-kien's own eventStatus() only distinguishes upcoming/past.) */
function isHappeningNow(e: Entity): boolean {
  const ds = eventStart(e)
  if (!ds) return false
  const de = eventEnd(e) || ds
  return todayStr >= ds && todayStr <= de
}

/** The single most imminent live/near-term entry — drives the hero live banner. */
const liveNow = computed(() => {
  if (clientNowMs.value === null) return null
  const nowEntry = allEvents.value.find((e: Entity) => isHappeningNow(e))
  if (nowEntry) return nowEntry
  return upcoming.value.find((e: Entity) => {
    const ds = eventStart(e)
    if (!ds) return false
    const days = Math.ceil((new Date(ds + 'T00:00:00').getTime() - clientNowMs.value!) / 86400000)
    return days <= 3
  }) || null
})

/**
 * Bulk .ics: one VCALENDAR with a VEVENT per upcoming entry — client-side only, no backend change.
 * Line assembly lives in utils/safe.ts so the all-day DTEND rule (exclusive end = last day + 1,
 * RFC 5545 §3.6.1) has a single implementation shared with le-hoi and the per-row button.
 */
function downloadIcalBulk() {
  const items = allEvents.value
    .filter((e: Entity) => {
      const ds = eventStart(e)
      return ds && ds >= todayStr
    })
    .map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      place_name: e.place_name,
      dateStart: eventStart(e),
      dateEnd: eventEnd(e),
    }))
  downloadIcsBundle(items, 'su-kien-sap-toi.ics')
}

useSeoMeta({
  title: () => pc('seo_title'),
  description: () => pc('seo_description'),
  ogTitle: () => pc('og_title'),
  ogDescription: () => pc('og_description'),
  ogUrl: () => canonicalUrl('/su-kien'),
  twitterCard: 'summary_large_image',
})
useHead(() => {
  const pageUrl = canonicalUrl('/su-kien')
  const schemaGraph = omitGraphFaq(omitGraphBreadcrumb(buildContemporaryEventSchemaGraph({
    events: allEvents.value.map((e: Entity) => ({
      id: e.id,
      name: e.name,
      summary: e.summary,
      place_name: e.place_name,
      date_start: e.attributes?.date_start,
      date_end: e.attributes?.date_end,
    })),
    totalCount: allEvents.value.length,
    todayGregorianLabel,
    todayLunarLabel,
    canonicalUrl: pageUrl,
  })))

  return {
    link: [{ rel: 'canonical', href: pageUrl }],
    script: [
      {
        key: 'site-website-jsonld',
        type: 'application/ld+json',
        innerHTML: safeJsonLd(schemaGraph),
      },
    ],
  }
})
</script>

<!-- events.css nạp theo route (bỏ khỏi global entry.css) — dùng .event-*/.cal-*/.toggle-btn -->
<style src="~/assets/css/events.css"></style>
