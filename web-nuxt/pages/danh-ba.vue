<template>
  <section class="page dir-page" data-color-system="tri-region-v1">
    <Breadcrumb :items="[{ label: 'Trang chủ', to: '/' }, { label: 'Danh bạ' }]" :json-ld="true" />

    <!-- Hero -->
    <section class="catalog-hero cat-directory">
      <div class="catalog-hero-inner">
        <span class="catalog-hero-icon" aria-hidden="true"><IconLine name="landmark" /></span>
        <div>
          <h1>{{ pc('hero_title') }}</h1>
          <p>{{ pc('hero_subtitle') }}</p>
        </div>
      </div>
      <div v-if="totalWards" class="catalog-stats">
        <div class="stat-item">
          <CountUp :value="totalWards" class="stat-num" />
          <span class="stat-label">xã, phường toàn tỉnh</span>
        </div>
        <div class="stat-item">
          <span class="stat-num">1</span>
          <span class="stat-label">{{ PROVINCE_CONFIG.identity.provinceFullName }} thống nhất</span>
        </div>
      </div>
    </section>

    <!-- 24/7 Emergency Tourism Rescue Hotlines (Authoritative Priority Layout) -->
    <section class="block dir-emergency emergency-hotline-strip reveal" aria-labelledby="dir-emergency-title" data-dir-emergency>
      <div class="section-head dir-emergency-head">
        <div class="dir-emergency-badge">
          <IconLine name="shield" aria-hidden="true" />
          <span>Hỗ trợ khẩn cấp 24/7</span>
        </div>
        <h2 id="dir-emergency-title" class="sediment-head">Cứu hộ Du lịch &amp; Đường dây nóng Khẩn cấp 24/7</h2>
        <p class="dir-emergency-dek">
          Đầu mối cứu hộ đường thủy, cấp cứu y tế, an ninh trật tự và hỗ trợ du khách luôn túc trực phục vụ người dân và khách tham quan.
        </p>
      </div>

      <div class="dir-emergency-priority-layout">
        <!-- Lead Critical Emergency Hotlines -->
        <div class="dir-emergency-leads">
          <article
            v-for="item in priorityHotlines"
            :key="item.id"
            class="dir-emergency-card dir-emergency-card--lead"
          >
            <div class="dir-emergency-card-top">
              <span class="dir-emergency-icon dir-emergency-icon--priority" aria-hidden="true">
                <IconLine :name="item.icon" />
              </span>
              <span class="dir-emergency-tag dir-emergency-tag--priority">{{ item.badge }}</span>
            </div>

            <h3 class="dir-emergency-card-name">{{ item.name }}</h3>
            <p class="dir-emergency-card-desc">{{ item.desc }}</p>

            <a
              :href="telHref(item.phone)"
              class="dir-emergency-call dir-emergency-call--priority"
              data-emergency-action="phone"
              data-contact-surface="directory-emergency"
              :data-contact-entity-id="item.id"
              :aria-label="`Gọi trực tiếp ${item.name}: ${item.phone}`"
              @click="trackContactView(item.id, 'phone')"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>{{ item.phone }}</span>
            </a>
          </article>
        </div>

        <!-- Secondary Support Channels -->
        <div class="dir-emergency-support">
          <article
            v-for="item in secondaryHotlines"
            :key="item.id"
            class="dir-emergency-card dir-emergency-card--support"
          >
            <div class="dir-emergency-card-top">
              <span class="dir-emergency-icon" aria-hidden="true">
                <IconLine :name="item.icon" />
              </span>
              <span class="dir-emergency-tag">{{ item.badge }}</span>
            </div>

            <h3 class="dir-emergency-card-name">{{ item.name }}</h3>
            <p class="dir-emergency-card-desc">{{ item.desc }}</p>

            <a
              :href="telHref(item.phone)"
              class="dir-emergency-call"
              data-emergency-action="phone"
              data-contact-surface="directory-emergency"
              :data-contact-entity-id="item.id"
              :aria-label="`Gọi trực tiếp ${item.name}: ${item.phone}`"
              @click="trackContactView(item.id, 'phone')"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>{{ item.phone }}</span>
            </a>
          </article>
        </div>
      </div>
    </section>

    <!-- Monocle Gazetteer Segmented Navigation -->
    <section class="block gazetteer-nav-block reveal">
      <div class="section-head gazetteer-head">
        <p class="gazetteer-kicker">Danh bạ Vĩnh Long</p>
        <h2 class="sediment-head">Tra cứu danh bạ địa phương</h2>
        <p class="gazetteer-dek">
          Thông tin liên hệ của nghệ nhân làng nghề, chủ vườn nông sản, đầu mối giao thông đường thủy và 124 cơ quan hành chính xã, phường.
        </p>
      </div>

      <div class="gazetteer-tabs" role="tablist" aria-label="Danh mục danh bạ địa phương">
        <button
          v-for="(t, idx) in gazetteerTabs"
          :key="t.id"
          type="button"
          role="tab"
          class="gazetteer-tab"
          :class="{ active: activeGazetteerTab === t.id }"
          :aria-selected="activeGazetteerTab === t.id"
          :tabindex="activeGazetteerTab === t.id ? 0 : -1"
          :aria-controls="`gazetteer-panel-${t.id}`"
          @click="activeGazetteerTab = t.id"
          @keydown="onGazetteerTabKeydown($event, idx)"
        >
          <IconLine :name="t.icon" aria-hidden="true" />
          <span>{{ t.label }}</span>
          <span class="gazetteer-tab-badge">{{ t.count }}</span>
        </button>
      </div>
    </section>

    <!-- Panel 1: Traditional Craft Artisans -->
    <section
      v-if="activeGazetteerTab === 'artisans'"
      id="gazetteer-panel-artisans"
      class="block gazetteer-panel reveal"
      role="tabpanel"
      aria-label="Nghệ nhân & Làng nghề truyền thống"
    >
      <div class="gazetteer-panel-header">
        <h3 class="gazetteer-panel-title">Di sản, làng nghề và ẩm thực lâu đời</h3>
        <p class="gazetteer-panel-dek">
          Hồ sơ liên lạc của các di tích lịch sử - văn hóa cấp quốc gia, nghệ nhân làng nghề gốm Mang Thít (gốm đỏ) và các cơ sở ẩm thực truyền thống hoạt động lâu năm tại địa phương.
        </p>
      </div>

      <div class="gazetteer-card-grid">
        <article v-for="item in craftArtisans" :key="item.id" class="gazetteer-entry-card">
          <div class="entry-header">
            <span class="entry-tag">{{ item.tag }}</span>
            <SourceMark tier="official" compact />
          </div>
          <div class="entry-title-row">
            <img :src="gazetteerThumb(item.id)" :alt="item.name" class="entry-thumb" loading="lazy" decoding="async" width="52" height="52" />
            <h4 class="entry-title">{{ item.name }}</h4>
          </div>
          <p class="entry-lead"><strong>Nghệ nhân / Đại diện:</strong> {{ item.lead }}</p>
          <p class="entry-locality"><IconLine name="pin" aria-hidden="true" /> {{ item.locality }}</p>
          <p class="entry-address">{{ item.address }}</p>
          <p class="entry-notes">{{ item.notes }}</p>
          <div class="entry-actions">
            <a
              :href="telHref(item.phone)"
              class="gazetteer-call-btn"
              :aria-label="`Gọi liên hệ ${item.name}: ${item.phone}`"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>{{ item.phone }}</span>
            </a>
            <NuxtLink
              class="gazetteer-report-link"
              :to="correctionIntakeLink(item.id, { source: 'danh-ba' })"
              :aria-label="`Báo thông tin chưa đúng của ${item.name}`"
            >
              <IconLine name="alert-triangle" aria-hidden="true" /> Báo thông tin chưa đúng
            </NuxtLink>
          </div>
        </article>
      </div>
    </section>

    <!-- Panel 2: Orchard Owners -->
    <section
      v-if="activeGazetteerTab === 'orchards'"
      id="gazetteer-panel-orchards"
      class="block gazetteer-panel reveal"
      role="tabpanel"
      aria-label="Chủ vườn & Cây ăn trái địa phương"
    >
      <div class="gazetteer-panel-header">
        <h3 class="gazetteer-panel-title">Chủ vườn cây ăn trái và chỉ dẫn địa lý</h3>
        <p class="gazetteer-panel-dek">
          Danh mục vườn bưởi Năm Roi Hoàng Gia, sầu riêng Ri6, chôm chôm cù lao và vựa cam sành sông Mang Thít.
        </p>
      </div>

      <div class="gazetteer-card-grid">
        <article v-for="item in orchardOwners" :key="item.id" class="gazetteer-entry-card">
          <div class="entry-header">
            <span class="entry-tag entry-tag--orchard">{{ item.tag }}</span>
            <SourceMark tier="official" compact />
          </div>
          <div class="entry-title-row">
            <img :src="gazetteerThumb(item.id)" :alt="item.name" class="entry-thumb" loading="lazy" decoding="async" width="52" height="52" />
            <h4 class="entry-title">{{ item.name }}</h4>
          </div>
          <p class="entry-lead"><strong>Chủ vườn / Hợp tác xã:</strong> {{ item.lead }}</p>
          <p class="entry-locality"><IconLine name="pin" aria-hidden="true" /> {{ item.locality }}</p>
          <p class="entry-address">{{ item.address }}</p>
          <p class="entry-notes">{{ item.notes }}</p>
          <div class="entry-actions">
            <a
              :href="telHref(item.phone)"
              class="gazetteer-call-btn"
              :aria-label="`Gọi nhà vườn ${item.name}: ${item.phone}`"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>{{ item.phone }}</span>
            </a>
            <NuxtLink
              class="gazetteer-report-link"
              :to="correctionIntakeLink(item.id, { source: 'danh-ba' })"
              :aria-label="`Báo thông tin chưa đúng của ${item.name}`"
            >
              <IconLine name="alert-triangle" aria-hidden="true" /> Báo thông tin chưa đúng
            </NuxtLink>
          </div>
        </article>
      </div>
    </section>

    <!-- Panel 3: Boat Piers & Ferries -->
    <section
      v-if="activeGazetteerTab === 'piers'"
      id="gazetteer-panel-piers"
      class="block gazetteer-panel reveal"
      role="tabpanel"
      aria-label="Bến phà & Bến tàu du lịch"
    >
      <div class="gazetteer-panel-header">
        <h3 class="gazetteer-panel-title">Bến phà và bến tàu vượt sông Cổ Chiên</h3>
        <p class="gazetteer-panel-dek">
          Đầu mối bến bãi giao thông thủy nội địa, bến đò, phà An Bình vượt sông và bến tàu trên tuyến sông Tiền.
        </p>
      </div>

      <div class="gazetteer-card-grid">
        <article v-for="item in boatPiers" :key="item.id" class="gazetteer-entry-card">
          <div class="entry-header">
            <span class="entry-tag entry-tag--pier">{{ item.tag }}</span>
            <SourceMark tier="official" compact />
          </div>
          <div class="entry-title-row">
            <img :src="gazetteerThumb(item.id)" :alt="item.name" class="entry-thumb" loading="lazy" decoding="async" width="52" height="52" />
            <h4 class="entry-title">{{ item.name }}</h4>
          </div>
          <p class="entry-lead"><strong>Đơn vị vận hành:</strong> {{ item.lead }}</p>
          <p class="entry-locality"><IconLine name="compass" aria-hidden="true" /> {{ item.locality }}</p>
          <p class="entry-address">{{ item.address }}</p>
          <p class="entry-notes">{{ item.notes }}</p>
          <div class="entry-actions">
            <a
              :href="telHref(item.phone)"
              class="gazetteer-call-btn"
              :aria-label="`Gọi điều phối bến ${item.name}: ${item.phone}`"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>{{ item.phone }}</span>
            </a>
            <NuxtLink
              class="gazetteer-report-link"
              :to="correctionIntakeLink(item.id, { source: 'danh-ba' })"
              :aria-label="`Báo thông tin chưa đúng của ${item.name}`"
            >
              <IconLine name="alert-triangle" aria-hidden="true" /> Báo thông tin chưa đúng
            </NuxtLink>
          </div>
        </article>
      </div>
    </section>

    <!-- Panel 4: Administrative Facilities -->
    <section
      v-if="activeGazetteerTab === 'facilities'"
      id="gazetteer-panel-facilities"
      class="block gazetteer-panel reveal"
      role="tabpanel"
      :aria-label="`Cơ quan hành chính ${PROVINCE_CONFIG.identity.wardCount} xã/phường`"
    >
      <!-- Error state -->
      <EmptyState v-if="placesError && !places?.length" icon-name="alert-triangle" title="Không thể tải dữ liệu" message="Vui lòng thử lại sau.">
        <template #actions>
          <button type="button" class="btn btn-outline btn-sm" @click="refreshNuxtData('dir-places')">Thử lại</button>
        </template>
      </EmptyState>

      <!-- Region quick-picks -->
      <section v-if="!placesError" class="block band reveal">
        <div class="section-head">
          <h3 class="sediment-head">Địa bàn tỉnh {{ PROVINCE_CONFIG.identity.provinceName }}</h3>
        </div>
        <div class="quick-picks region-quick-picks district-filter-tabs" role="group" :aria-label="`Địa bàn tỉnh ${PROVINCE_CONFIG.identity.provinceName}`">
          <button type="button"
            v-for="g in wardGroups" :key="g.area"
            :class="['quick-pick', { active: selectedArea === g.area }]"
            :style="{ '--AREA-rgb': getProvinceAreaRgb(g.area) }"
            :aria-pressed="selectedArea === g.area"
            @click="selectedArea = selectedArea === g.area ? '' : g.area"
          >
            <span class="quick-pick-icon" aria-hidden="true"><IconLine :name="AREA_META[g.area]?.icon || 'pin'" /></span>
            <span class="quick-pick-label">{{ g.label }}</span>
            <span class="quick-pick-count">{{ g.wards.length }} xã/phường</span>
          </button>
        </div>
      </section>

      <!-- Ward picker -->
      <section ref="wardSection" class="block reveal">
        <label class="ward-pick">
          <span class="control-label">Chọn xã, phường ({{ PROVINCE_CONFIG.identity.wardCount }} xã/phường toàn tỉnh):</span>
          <select v-model="wardId" aria-label="Chọn xã/phường">
            <option value="">— Chọn trong {{ PROVINCE_CONFIG.identity.wardCount }} xã/phường —</option>
            <optgroup v-for="g in filteredGroups" :key="g.area" :label="`${PROVINCE_CONFIG.identity.provinceFullName} — ${g.label}`">
              <option v-for="w in g.wards" :key="w.id" :value="w.id">{{ w.name }}</option>
            </optgroup>
          </select>
        </label>
        <p class="ward-caveat">Sau sáp nhập, toàn bộ {{ PROVINCE_CONFIG.identity.wardCount }} xã/phường thuộc 1 tỉnh {{ PROVINCE_CONFIG.identity.provinceName }} thống nhất — thông tin đang được cập nhật liên tục từ cổng hành chính chính thống.</p>
      </section>

      <p class="sr-only" role="status" aria-live="polite">{{ statusAnnouncement }}</p>

      <p class="dir-report-link"><NuxtLink to="/lien-he">Báo thông tin sai</NuxtLink>.</p>

      <div v-if="!wardId" class="empty-hint">
        <span class="empty-hint-halo" aria-hidden="true"><span class="empty-hint-icon"><IconLine name="building" /></span></span>
        <h3 class="empty-hint-title">Chọn một xã/phường</h3>
        <p>Chọn khu vực rồi chọn xã/phường ở trên để xem danh bạ cơ quan hành chính.</p>
      </div>
      <template v-else>
        <p class="ward-hub-link">
          <NuxtLink :to="`/xa-phuong/${wardId}`"><IconLine name="home" /> Xem trang đầy đủ xã/phường này (du lịch · lưu trú · đặc sản) <IconLine name="arrow-right" class="danhba-arrow" /></NuxtLink>
        </p>
        <div v-if="loading && !facilitiesError" class="fac-loading" role="status" aria-label="Đang tải dữ liệu" aria-busy="true">
          <div class="spinner"></div>
          <span>Đang tải danh bạ cơ quan…</span>
        </div>
        <ul v-else-if="facilities.length" class="fac-list">
          <li v-for="f in facilities" :key="f.id" class="fac">
            <div class="fac-head">
              <span class="fac-kind"><IconLine :name="kindMeta(f).icon" aria-hidden="true" /> {{ kindMeta(f).label }}</span>
              <strong>{{ f.name }}</strong>
            </div>
            <div v-if="attr(f, 'address')" class="fac-row"><IconLine name="pin" /> {{ attr(f, 'address') }}</div>
            <div v-if="attr(f, 'phone')" class="fac-row">
              <IconLine name="phone" />
              <a :href="telHref(attr(f, 'phone'))" data-contact-action="phone" @click="trackContactView(f.id, 'phone')">{{ attr(f, 'phone') }}</a>
            </div>
            <div v-if="attr(f, 'hours')" class="fac-row"><IconLine name="clock" /> {{ attr(f, 'hours') }}</div>
            <footer v-if="sourceUrl(f) || f.updatedAt" class="fac-src">
              <SourceMark v-if="isOfficialSource(f)" tier="official" compact />
              Nguồn: <a v-if="sourceUrl(f)" :href="sourceUrl(f)" target="_blank" rel="nofollow noopener">{{ sourceName(f) || 'nguồn' }}</a>
              <span v-else>{{ sourceName(f) }}</span>
              <time v-if="f.updatedAt" :datetime="f.updatedAt"> · cập nhật {{ relativeUpdated(f.updatedAt) }}</time>
            </footer>
            <NuxtLink class="fac-report" :to="correctionIntakeLink(f.id, { source: 'danh-ba' })" :aria-label="`Báo thông tin chưa đúng của ${f.name}`">
              <IconLine name="alert-triangle" /> Báo thông tin chưa đúng
            </NuxtLink>
          </li>
        </ul>
        <EmptyState v-else-if="facilitiesError" icon-name="alert-triangle" title="Không thể tải danh bạ" message="Có lỗi khi tải dữ liệu. Vui lòng thử lại.">
          <template #actions>
            <button type="button" class="btn btn-outline btn-sm" @click="loadFacilities">Thử lại</button>
          </template>
        </EmptyState>
        <EmptyState v-else icon-name="list" title="Chưa có danh bạ" message="Chưa có dữ liệu danh bạ cho xã/phường này. Dữ liệu đang được bổ sung từ nguồn chính thống.">
          <template #actions>
            <NuxtLink :to="`/xa-phuong/${wardId}`" class="btn btn-primary btn-sm"><IconLine name="compass" aria-hidden="true" /> Xem chi tiết xã, phường</NuxtLink>
            <NuxtLink to="/ban-do" class="btn btn-outline btn-sm"><IconLine name="map" aria-hidden="true" /> Xem trên bản đồ</NuxtLink>
          </template>
        </EmptyState>
      </template>
    </section>

    <!-- Cross-links -->
    <CatalogCrossLinks />
  </section>
</template>

<script setup lang="ts">
import type { Entity, EntitySource } from '~/types'
import { OFFICE_KIND, AREA_META, CURRENT_AREA_META } from '~/composables/useConstants'
import { trackContactView } from '~/composables/useContactBeacon'
import { telHref } from '~/utils/safe'
import {
  PROVINCE_CANONICAL_AREA_SLUG,
  PROVINCE_CONFIG,
  PROVINCE_EMERGENCY_HOTLINES,
  getProvinceAreaRgb,
} from '~/utils/provinceConfig'

const VI_COLLATOR = new Intl.Collator('vi')

useReveal()
const { f: pc } = usePageContent('danh_ba')
const { show: showToast } = useToast()

const ADMIN_LEVELS = ['phuong', 'xa']  // danh bạ chỉ xã/phường, KHÔNG gộp cấp tỉnh
const route = useRoute()

const placesAsyncData = useAsyncData('dir-places', () => apiFetch<Entity[]>('/api/places'))
const { data: places, error: placesError } = placesAsyncData

const areaFromQuery = computed(() => {
  const a = route.query.area as string
  return a && isCurrentProvinceArea(a) ? PROVINCE_CANONICAL_AREA_SLUG : ''
})

const selectedArea = ref(areaFromQuery.value)
const wardSection = ref<HTMLElement | null>(null)

watch(selectedArea, () => {
  nextTick(() => wardSection.value?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
})

const wardGroups = computed(() => {
  const grouped: Record<string, Entity[]> = {}
  for (const p of (Array.isArray(places.value) ? places.value : [])) {
    const area = isCurrentProvinceArea(p.area) ? PROVINCE_CANONICAL_AREA_SLUG : p.area
    if (!p.level || !ADMIN_LEVELS.includes(p.level) || !area || !AREA_META[area]) continue
    if (!grouped[area]) grouped[area] = []
    grouped[area].push(p)
  }
  return Object.keys(CURRENT_AREA_META)
    .filter(area => grouped[area]?.length)
    .map(area => {
      const meta = AREA_META[area]
      return {
        area,
        label: meta?.name || area,
        wards: (grouped[area] || []).sort((a: Entity, b: Entity) => VI_COLLATOR.compare(a.name, b.name)),
      }
    })
})

const filteredGroups = computed(() => {
  if (!selectedArea.value) return wardGroups.value
  return wardGroups.value.filter(g => g.area === selectedArea.value)
})

const totalWards = computed(() => wardGroups.value.reduce((sum, g) => sum + g.wards.length, 0))

const wardId = ref('')
const facilities = ref<Entity[]>([])
const facilitiesError = ref(false)
const loading = ref(false)

const selectedWard = computed(() => {
  if (!wardId.value) return null
  for (const g of wardGroups.value) {
    const found = g.wards.find(w => w.id === wardId.value)
    if (found) return found
  }
  return null
})

const statusAnnouncement = computed(() => {
  if (!wardId.value) return 'Vui lòng chọn xã hoặc phường để xem danh bạ'
  if (loading.value) return 'Đang tải danh bạ cơ quan…'
  if (facilitiesError.value) return 'Lỗi khi tải danh bạ. Vui lòng thử lại.'
  if (!facilities.value.length) return `Chưa có danh bạ cơ quan cho ${selectedWard.value?.name || 'xã/phường đã chọn'}.`
  return `Đã tìm thấy ${facilities.value.length} cơ quan hành chính tại ${selectedWard.value?.name || 'xã/phường đã chọn'}.`
})

function attr(f: Entity, k: string): string {
  const value = (f.attributes || {})[k]
  return typeof value === 'string' ? value : value == null ? '' : String(value)
}
function kindMeta(f: Entity): { icon: string; label: string } {
  return OFFICE_KIND[attr(f, 'office_kind')] || OFFICE_KIND.khac || { icon: 'building', label: 'Cơ quan' }
}
function primarySource(f: Entity): EntitySource | undefined {
  return Array.isArray(f.source) ? f.source[0] : f.source
}
function sourceUrl(f: Entity): string {
  return primarySource(f)?.url || ''
}
function sourceName(f: Entity): string {
  return primarySource(f)?.name || ''
}

// Only flag as verified when the source URL is a genuine official gov domain — never fabricate trust (Track-H)
function isOfficialSource(f: Entity) {
  const url = sourceUrl(f)
  return /\.gov\.vn(\/|$|\?|#)/i.test(url)
}
// Relative "x ngày trước"; falls back to the raw stored value if unparseable
function relativeUpdated(raw: string) {
  if (!raw) return ''
  const t = Date.parse(raw)
  if (Number.isNaN(t)) return raw
  const days = Math.floor((Date.now() - t) / 86400000)
  if (days <= 0) return 'hôm nay'
  if (days === 1) return 'hôm qua'
  if (days < 30) return `${days} ngày trước`
  if (days < 365) return `${Math.floor(days / 30)} tháng trước`
  return `${Math.floor(days / 365)} năm trước`
}

interface EmergencyHotline {
  id: string
  name: string
  phone: string
  desc: string
  badge: string
  icon: string
  priority?: boolean
}

const HOTLINE_ICONS: Record<string, string> = {
  'rescue-waterway': 'shield',
  'rescue-medical': 'phone',
  'rescue-police': 'shield-check',
  'rescue-ferry': 'route',
  'rescue-tourism': 'compass',
}

const emergencyHotlines: EmergencyHotline[] = PROVINCE_EMERGENCY_HOTLINES.map(item => ({
  id: item.id,
  name: item.name,
  phone: item.phone,
  desc: item.service_scope,
  badge: item.badge,
  icon: HOTLINE_ICONS[item.id] || 'phone',
  priority: Boolean(item.priority),
}))

const priorityHotlines = computed(() => emergencyHotlines.filter(item => item.priority))
const secondaryHotlines = computed(() => emergencyHotlines.filter(item => !item.priority))

// ── Monocle Gazetteer Taxonomy & Curated Registry ──
import type { GazetteerEntry } from '~/utils/directoryCuratedData'

const { data: curatedData } = useFetch<{
  craftArtisans: GazetteerEntry[]
  orchardOwners: GazetteerEntry[]
  boatPiers: GazetteerEntry[]
  thumbMap?: Record<string, string>
}>('/data/directory-curated.json', {
  key: 'dir-curated',
  default: () => ({ craftArtisans: [], orchardOwners: [], boatPiers: [], thumbMap: {} }),
})

const craftArtisans = computed(() => curatedData.value?.craftArtisans || [])
const orchardOwners = computed(() => curatedData.value?.orchardOwners || [])
const boatPiers = computed(() => curatedData.value?.boatPiers || [])

function gazetteerThumb(id: string): string {
  const hit = curatedData.value?.thumbMap?.[id]
  if (hit) return hit
  if (id.includes('mangthit')) return '/img/entities/lo-gach-mang-thit.webp'
  if (id.startsWith('dining-')) return '/img/cat-am-thuc.webp'
  if (id.startsWith('orchard-')) return '/img/spread/cu-lao-an-binh-640.webp'
  if (id.startsWith('pier-')) return '/img/spread/song-nuoc-640.webp'
  return '/img/entities/van-thanh-mieu.webp'
}

type GazetteerTabKey = 'artisans' | 'orchards' | 'piers' | 'facilities'
const activeGazetteerTab = ref<GazetteerTabKey>(
  (route.query.tab as GazetteerTabKey) || (route.query.area ? 'facilities' : 'artisans')
)

const gazetteerTabs = computed(() => [
  { id: 'artisans' as const, label: 'Di sản & Nghệ nhân', icon: 'vase', count: craftArtisans.value.length },
  { id: 'orchards' as const, label: 'Nhà vườn & Cây ăn trái', icon: 'fruit', count: orchardOwners.value.length },
  { id: 'piers' as const, label: 'Bến phà & Bến tàu', icon: 'compass', count: boatPiers.value.length },
  { id: 'facilities' as const, label: 'Cơ quan 124 xã/phường', icon: 'landmark', count: totalWards.value },
])

function onGazetteerTabKeydown(event: KeyboardEvent, index: number) {
  const tabs = gazetteerTabs.value
  let nextIdx = -1
  if (event.key === 'ArrowRight') nextIdx = (index + 1) % tabs.length
  else if (event.key === 'ArrowLeft') nextIdx = (index - 1 + tabs.length) % tabs.length
  else if (event.key === 'Home') nextIdx = 0
  else if (event.key === 'End') nextIdx = tabs.length - 1
  if (nextIdx >= 0) {
    event.preventDefault()
    activeGazetteerTab.value = tabs[nextIdx]!.id
    nextTick(() => {
      const btns = (event.currentTarget as HTMLElement)?.parentElement?.querySelectorAll<HTMLButtonElement>('[role="tab"]')
      btns?.[nextIdx]?.focus()
    })
  }
}

let facilitiesAbort: AbortController | null = null

onBeforeUnmount(() => {
  facilitiesAbort?.abort()
})

await placesAsyncData

async function loadFacilities() {
  if (facilitiesAbort) facilitiesAbort.abort()
  const id = wardId.value
  facilities.value = []
  facilitiesError.value = false
  if (!id) { loading.value = false; return }
  loading.value = true
  const ctrl = new AbortController()
  facilitiesAbort = ctrl
  try {
    const res = await $fetch<{ facilities: Entity[] }>(`/api/facilities?place=${encodeURIComponent(id)}`, { signal: ctrl.signal })
    if (ctrl.signal.aborted) return
    facilities.value = res.facilities || []
  } catch (err: unknown) {
    if (ctrl.signal.aborted) return
    facilitiesError.value = true
    showToast('Không thể tải danh bạ cơ quan', 'error')
  }
  loading.value = false
}
watch(wardId, loadFacilities)

const defaultDirectoryTitle = `Danh bạ hành chính — ${PROVINCE_CONFIG.identity.brandName}`
const defaultDirectoryDesc = `Danh bạ ${PROVINCE_CONFIG.identity.wardCount} xã/phường, cơ quan hành chính tỉnh ${PROVINCE_CONFIG.identity.provinceName} hợp nhất (${PROVINCE_CONFIG.areas.items.length} vùng trước ${PROVINCE_CONFIG.identity.mergedDate}).`

// Đồ thị tri thức hợp nhất: '@type': 'CollectionPage', GovernmentService, ContactPoint, GovernmentOffice, FAQPage
const directorySchema = computed(() => omitGraphBreadcrumb(buildDirectorySchemaGraph({
  totalWards: totalWards.value,
  selectedArea: selectedArea.value,
  dirTitle: pc('seo_title') || defaultDirectoryTitle,
  dirDesc: pc('seo_description') || defaultDirectoryDesc,
  facilities: facilities.value.map((f: Entity) => ({
    id: f.id,
    name: f.name,
    address: attr(f, 'address'),
    phone: attr(f, 'phone'),
    hours: attr(f, 'hours'),
    kind: attr(f, 'kind'),
  })),
})))

useSeoMeta({
  ogType: 'website',
  title: () => pc('seo_title') || defaultDirectoryTitle,
  description: () => pc('seo_description') || defaultDirectoryDesc,
  ogTitle: () => pc('og_title') || `Danh bạ — ${PROVINCE_CONFIG.identity.brandName}`,
  ogDescription: () => pc('og_description') || 'Tra cứu thông tin hành chính địa phương.',
  ogUrl: () => canonicalUrl('/danh-ba'),
  twitterCard: 'summary_large_image',
})
useHead(() => ({
  link: [{ rel: 'canonical', href: canonicalUrl('/danh-ba') }],
  script: [
    { key: 'site-website-jsonld', type: 'application/ld+json', innerHTML: safeJsonLd(directorySchema.value) },
  ],
}))
</script>

<style scoped>
.dir-page { max-width: 960px; margin-inline: auto; }
.empty-hint { display: flex; flex-direction: column; align-items: center; gap: var(--space-2); padding: var(--space-8) var(--space-4); color: var(--muted); text-align: center; background: radial-gradient(120% 100% at 50% 0%, rgba(var(--color-brand-rgb), .06), transparent 70%); border: .5px solid var(--line); border-radius: var(--radius-sheet); }
.empty-hint-halo { display: inline-flex; align-items: center; justify-content: center; width: 96px; height: 96px; border-radius: 50%; background: radial-gradient(circle, rgba(var(--color-brand-rgb), .14), rgba(var(--color-brand-rgb), .04) 70%); margin-bottom: var(--space-1); }
.empty-hint-icon { font-size: 2.6rem; line-height: 1.2; }
.empty-hint-title { margin: 0; font-family: var(--font-editorial); font-size: var(--text-lg); font-weight: var(--weight-bold); line-height: 1.3; color: var(--ink); text-wrap: balance; overflow-wrap: break-word; }
.empty-hint p { margin: 0; font-size: var(--text-sm); max-width: 38ch; }
.ward-pick { display: flex; flex-direction: column; gap: var(--space-2); max-width: 420px; padding: var(--space-3) 0; border: 0; border-block: .5px solid var(--line); border-radius: 0; background: transparent; box-shadow: none; }
.ward-pick .control-label { font-weight: var(--weight-semibold); }
.ward-pick select { padding: var(--space-3); border: .5px solid var(--line); border-radius: var(--radius-surface); font-size: 1rem; min-height: 44px; background: var(--bg-alt); transition: border-color .3s var(--ease-out), box-shadow .35s var(--ease-out-expo); }
.ward-pick select:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 1px; border-color: var(--color-focus); box-shadow: 0 0 0 3px rgba(var(--color-action-rgb), .15), var(--shadow-xs); }
.ward-caveat { margin: var(--space-2) 0 0; max-width: 60ch; font-size: var(--text-xs); color: var(--muted); line-height: var(--leading-relaxed); }
.dir-report-link { font-size: var(--text-sm); color: var(--muted); margin: var(--space-6) 0 var(--space-5); }
.dir-report-link a { color: var(--color-action); font-weight: var(--weight-semibold); }
.dir-report-link a:hover { text-decoration: underline; }
.fac-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; border-block-start: 1px solid var(--line); }

.fac { position: relative; overflow: hidden; border: 0; border-block-end: 1px solid var(--line); border-radius: 0; padding: var(--space-4) 0 var(--space-4) var(--space-4); background: transparent; box-shadow: none; transition: background-color .25s var(--ease-out); }
.fac::before {
  content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 2px;
  background: linear-gradient(180deg, var(--color-material-river) 0%, var(--color-material-amber) 52%, var(--color-material-clay) 100%);
}
.dark .fac::before { background: linear-gradient(180deg, var(--night-river) 0%, var(--night-amber) 52%, var(--night-clay) 100%); }
.fac:hover { background: var(--overlay-subtle); }
.fac-head { display: flex; flex-direction: column; align-items: flex-start; gap: var(--space-1); margin-bottom: var(--space-2); }
.fac strong { font-family: var(--font-editorial); font-weight: 600; font-size: var(--text-base); line-height: 1.3; color: var(--ink); overflow-wrap: break-word; }
.fac-kind { align-self: flex-start; font-size: var(--text-xs); color: var(--color-brand); font-weight: var(--weight-semibold); text-transform: uppercase; letter-spacing: var(--tracking-wide); background: rgba(var(--color-brand-rgb), .12); border-radius: var(--radius-control); padding: 2px var(--space-2); line-height: 1.5; }
.fac-row { font-size: var(--text-sm); margin: 2px 0; color: var(--ink-secondary); display: flex; align-items: center; gap: var(--space-2); }
.fac-row a { transition: color .3s var(--ease-out); }
.fac-row a:hover { color: var(--color-action); }
.fac-row a:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }
.fac-row a[href^="tel:"] { display: inline-flex; align-items: center; min-height: 44px; color: var(--color-action); font-weight: var(--weight-semibold); border-radius: var(--radius-control); }
.fac-row a[href^="tel:"]:hover { color: var(--color-action-hover); text-decoration: underline; }
.fac-src { color: var(--muted); display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); margin: var(--space-3) 0 0; padding: var(--space-2) 0 0; font-size: var(--text-xs); background: transparent; border-top: .5px solid var(--line); }
.fac-src a { color: var(--ink-secondary); text-decoration: underline; transition: color .3s var(--ease-out); }
.fac-src a:hover { color: var(--color-action); }
.fac-verified { font-size: var(--text-2xs); display: inline-flex; align-items: center; justify-content: center; width: 16px; height: 16px; margin-right: 2px; border-radius: 50%; background: var(--color-source-verified-surface); color: var(--color-source-verified); font-weight: var(--weight-bold); vertical-align: middle; }
.ward-hub-link { margin: 0 0 var(--space-4); }
.ward-hub-link a { display: inline-flex; align-items: center; gap: var(--space-1); color: var(--color-action); font-weight: var(--weight-semibold); transition: opacity .3s var(--ease-out); min-height: 44px; }
.ward-hub-link a:active { opacity: .7; }
.ward-hub-link a:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }
.danhba-arrow { display: inline-flex; transition: transform .3s var(--ease-out-expo); }
.ward-hub-link a:hover .danhba-arrow { transform: translateX(3px); }
.fac-report { margin-top: var(--space-2); background: none; border: none; padding: var(--space-2) var(--space-3); margin-left: calc(-1 * var(--space-3)); color: var(--muted); font-size: var(--text-xs); cursor: pointer; text-decoration: underline; transition: color .3s var(--ease-out), background .3s var(--ease-out); min-height: 44px; border-radius: var(--radius-control); display: inline-flex; align-items: center; gap: var(--space-1); }
.fac-report:hover:not(:disabled) { color: var(--color-action); background: rgba(var(--color-action-rgb), .06); }
.fac-report:active:not(:disabled) { transform: scale(.97); }
.fac-report:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

.fac-loading { display: flex; align-items: center; justify-content: center; gap: var(--space-3); padding: var(--space-8) var(--space-4); background: transparent; border: 0; border-block: 1px solid var(--line); border-radius: 0; color: var(--muted); font-size: var(--text-sm); }

/* ── 24/7 Emergency Tourism Hotline — Authoritative Priority Layout ── */
.dir-emergency {
  margin-block-end: var(--space-8);
}
.dir-emergency-badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-1) var(--space-3);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--color-action);
  background: var(--color-action-surface);
  border-radius: var(--radius-control);
  margin-block-end: var(--space-2);
}
.dir-emergency-dek {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  line-height: 1.5;
  max-width: 48rem;
  margin-block-start: var(--space-1);
}
.dir-emergency-priority-layout {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  margin-block-start: var(--space-4);
}
.dir-emergency-leads {
  display: grid;
  grid-template-columns: 1fr;
  gap: 0;
  border-block-start: 1px solid var(--line);
}
@media (min-width: 640px) {
  .dir-emergency-leads {
    grid-template-columns: repeat(2, 1fr);
    gap: 0 var(--space-6);
  }
}
.dir-emergency-support {
  display: grid;
  grid-template-columns: 1fr;
  gap: 0;
  border-block-start: 1px solid var(--line);
}
@media (min-width: 640px) {
  .dir-emergency-support {
    grid-template-columns: repeat(3, 1fr);
    gap: 0 var(--space-5);
  }
}
.dir-emergency-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: var(--space-4) 0;
  background: transparent;
  border: 0;
  border-block-end: 1px solid var(--line);
  border-radius: 0;
  box-shadow: none;
  transition: transform 0.2s var(--ease-out);
}
.dir-emergency-card:hover {
  transform: translateY(-2px);
  box-shadow: none;
}
.dir-emergency-card--lead {
  padding-inline-start: var(--space-4);
  border: 0;
  border-inline-start: 2px solid var(--alluvial-gold);
  border-block-end: 1px solid var(--line);
  background: transparent;
  box-shadow: none;
}
.dir-emergency-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  margin-block-end: var(--space-2);
}
.dir-emergency-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2.25rem;
  height: 2.25rem;
  border-radius: var(--radius-control);
  background: var(--color-action-surface);
  color: var(--color-action);
  font-size: 1.1rem;
}
.dir-emergency-icon--priority {
  background: var(--alluvial-gold);
  color: var(--color-on-action, var(--white));
}
.dir-emergency-tag {
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  padding: 0.125rem var(--space-2);
  border-radius: var(--radius-control);
  background: var(--color-action-surface);
  color: var(--color-action);
}
.dir-emergency-tag--priority {
  background: rgba(var(--color-brand-rgb), 0.15);
  color: var(--ink);
  border: 1px solid var(--alluvial-gold);
}
.dir-emergency-card-name {
  font-size: var(--text-base);
  font-weight: var(--weight-bold);
  line-height: 1.3;
  color: var(--ink);
  font-family: var(--font-editorial);
  margin-block-end: var(--space-1);
  text-wrap: balance;
  overflow-wrap: break-word;
}
.dir-emergency-card-desc {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  line-height: 1.5;
  margin-block-end: var(--space-4);
  flex-grow: 1;
}
.dir-emergency-call {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-4);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  border-radius: var(--radius-control);
  background: var(--color-action-surface);
  color: var(--color-action);
  border: 1px solid var(--color-action-border);
  text-decoration: none;
  min-height: 44px;
  transition: background 0.15s ease, color 0.15s ease, transform 0.15s ease;
}
.dir-emergency-call:hover {
  background: var(--color-action);
  color: var(--color-on-action);
}
.dir-emergency-call--priority {
  background: var(--alluvial-gold);
  color: var(--on-tertiary);
  border-color: var(--alluvial-gold);
  min-height: 48px;
  box-shadow: var(--shadow-xs);
}
.dir-emergency-call--priority:hover {
  background: var(--harvest-600, var(--alluvial-gold));
  color: var(--on-tertiary);
}

/* ── Monocle Gazetteer Tabs & Editorial Panels ── */
.gazetteer-nav-block {
  margin-block-end: var(--space-6);
}
.gazetteer-kicker {
  font-family: var(--font-sans);
  font-size: var(--text-2xs);
  font-weight: var(--weight-bold);
  text-transform: uppercase;
  letter-spacing: var(--tracking-caps);
  color: var(--muted);
  margin: 0 0 var(--space-1);
}
.gazetteer-dek {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  max-width: 52rem;
  line-height: 1.55;
  margin-block-start: var(--space-1);
}
.gazetteer-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-block-start: var(--space-4);
  border-bottom: 1px solid var(--line);
  padding-bottom: var(--space-3);
}
@media (max-width: 640px) {
  .gazetteer-tabs {
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    padding-bottom: var(--space-2);
    scrollbar-width: none;
  }
  .gazetteer-tab {
    flex-shrink: 0;
  }
}
.gazetteer-tab {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  min-height: 44px;
  padding: var(--space-2) var(--space-4);
  font-family: var(--font-sans);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--ink-secondary);
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-control);
  cursor: pointer;
  transition: color 0.2s var(--ease-out), background-color 0.2s var(--ease-out), border-color 0.2s var(--ease-out), box-shadow 0.2s var(--ease-out);
}
.gazetteer-tab:hover {
  color: var(--ink);
  border-color: var(--border);
  background: var(--card);
}
.gazetteer-tab:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
.gazetteer-tab.active {
  color: var(--color-on-action, var(--white));
  background: var(--color-brand);
  border-color: var(--color-brand);
  box-shadow: var(--shadow-xs);
}
.gazetteer-tab-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.1rem 0.45rem;
  font-size: var(--text-2xs);
  border-radius: var(--radius-pill);
  background: rgba(var(--black-rgb), 0.08);
  color: inherit;
}
.gazetteer-tab.active .gazetteer-tab-badge {
  background: rgba(var(--white-rgb), 0.25);
  color: var(--color-on-action, var(--white));
}
.gazetteer-panel {
  margin-block-end: var(--space-8);
}
.gazetteer-panel-header {
  margin-block-end: var(--space-4);
}
.gazetteer-panel-title {
  font-family: var(--font-editorial);
  font-size: var(--text-xl);
  font-weight: 600;
  line-height: 1.28;
  color: var(--ink);
  margin: 0 0 var(--space-1);
  text-wrap: balance;
  overflow-wrap: break-word;
}
.gazetteer-panel-dek {
  font-size: var(--text-sm);
  color: var(--muted);
  margin: 0;
  line-height: 1.5;
}
.gazetteer-card-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 0 var(--space-6);
  counter-reset: gazetteer-entry;
  border-block-start: 1px solid var(--line);
}
@media (min-width: 640px) {
  .gazetteer-card-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .gazetteer-card-grid > .gazetteer-entry-card:first-child:nth-last-child(n + 3) {
    grid-column: span 2;
    padding-inline-start: var(--space-4);
    border-inline-start: 3px solid var(--color-brand);
  }
}
.gazetteer-entry-card {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: var(--space-5) 0;
  background: transparent;
  border: 0;
  border-block-end: 1px solid var(--line);
  border-radius: 0;
  box-shadow: none;
  counter-increment: gazetteer-entry;
  transition: background-color 0.2s var(--ease-out);
}
.gazetteer-entry-card:hover {
  background: var(--overlay-subtle);
}
.entry-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  margin-block-end: var(--space-2);
}
.entry-header::before {
  content: "MỤC " counter(gazetteer-entry, decimal-leading-zero);
  font-family: var(--font-editorial);
  font-style: italic;
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--color-brand);
  letter-spacing: 0.04em;
}
.entry-tag {
  display: inline-block;
  font-size: var(--text-xs);
  font-weight: var(--weight-bold);
  text-transform: uppercase;
  letter-spacing: var(--tracking-wide);
  color: var(--color-brand);
  background: rgba(var(--clay-rgb), 0.1);
  padding: 0.15rem 0.5rem;
  border-radius: var(--radius-control);
}
.entry-tag--orchard { color: var(--color-material-leaf, var(--color-brand)); background: rgba(var(--leaf-rgb), 0.1); }
.entry-tag--pier { color: var(--color-material-river); background: rgba(var(--river-rgb), 0.1); }
.entry-title-row { display: flex; align-items: center; gap: var(--space-3); margin: 0 0 var(--space-2); }
.entry-thumb { width: 52px; height: 52px; border-radius: var(--radius-control); object-fit: cover; border: 1px solid var(--line); flex-shrink: 0; background: var(--bg-warm); }
.entry-title { font-family: var(--font-editorial); font-size: var(--text-lg); font-weight: 600; color: var(--ink); margin: 0; line-height: 1.35; text-wrap: balance; overflow-wrap: break-word; }
.entry-lead { font-size: var(--text-sm); color: var(--ink); margin: 0 0 var(--space-1); }
.entry-locality { display: flex; align-items: center; gap: var(--space-1); font-size: var(--text-xs); font-weight: var(--weight-semibold); color: var(--muted); margin: 0 0 var(--space-1); }
.entry-address { font-size: var(--text-xs); color: var(--muted); margin: 0 0 var(--space-2); }
.entry-notes { font-size: var(--text-xs); color: var(--ink-secondary); line-height: 1.5; margin: 0 0 var(--space-4); flex-grow: 1; }
.entry-actions { display: flex; flex-direction: column; gap: var(--space-2); border-top: 1px solid var(--line); padding-top: var(--space-3); }
.gazetteer-call-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  min-height: 44px;
  padding: var(--space-2) var(--space-4);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--color-action);
  background: var(--color-action-surface);
  border: 1px solid var(--color-action-border);
  border-radius: var(--radius-control);
  text-decoration: none;
  transition: background-color 0.15s ease, color 0.15s ease;
}
.gazetteer-call-btn:hover {
  background: var(--color-action);
  color: var(--color-on-action);
}
.gazetteer-call-btn:focus-visible,
.gazetteer-report-link:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
  border-radius: var(--radius-control);
}
.gazetteer-report-link {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-xs);
  color: var(--muted);
  text-decoration: underline;
  min-height: 44px;
  transition: color 0.15s ease;
}
.gazetteer-report-link:hover {
  color: var(--color-action);
}

/* Reduced motion */
@media (prefers-reduced-motion: reduce) {
  .fac-report:active:not(:disabled) { transform: none; }
  .ward-hub-link a:hover .danhba-arrow { transform: none; }
  .dir-emergency-card:hover { transform: none; }
}
</style>
