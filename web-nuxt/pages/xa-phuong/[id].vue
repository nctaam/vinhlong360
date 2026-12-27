<template>
  <section v-if="wardFetchResolution?.kind === 'not_found'" class="page" data-color-system="tri-region-v1">
    <EmptyState :heading-level="1" title="Không tìm thấy xã, phường" message="Có thể đơn vị hành chính đã được sắp xếp lại hoặc đường dẫn chưa đúng.">
      <template #actions>
        <NuxtLink to="/danh-ba" class="btn btn-primary">Danh bạ hành chính</NuxtLink>
        <button type="button" class="btn btn-ghost" @click="goBack">Quay lại</button>
      </template>
    </EmptyState>
  </section>

  <section v-else-if="wardFetchResolution?.kind === 'hidden'" class="page" data-color-system="tri-region-v1">
    <EmptyState :heading-level="1" title="Nội dung chưa công khai" message="Đơn vị này hiện chưa hiển thị công khai.">
      <template #actions>
        <button type="button" class="btn btn-primary" @click="goBack">Quay lại</button>
        <NuxtLink to="/danh-ba" class="btn btn-ghost">Danh bạ hành chính</NuxtLink>
      </template>
    </EmptyState>
  </section>

  <section v-else-if="wardFetchResolution?.kind === 'error'" class="page ward-recovery-page" data-color-system="tri-region-v1">
    <h1 class="sr-only">Không thể tải trang xã, phường</h1>
    <PageState
      :state="{ kind: 'error', retry: { label: 'Thử lại' } }"
      title="Không thể tải trang"
      :retry="refreshWard"
    />
    <nav class="ward-recovery-links" aria-label="Điều hướng khôi phục">
      <button type="button" class="btn btn-ghost" @click="goBack">Quay lại kết quả trước</button>
      <NuxtLink to="/danh-ba" class="btn btn-outline">Danh bạ hành chính</NuxtLink>
    </nav>
  </section>

  <section v-else-if="data?.place" class="wp ce-ward" data-color-system="tri-region-v1">
    <!-- Breadcrumb -->
    <Breadcrumb :items="breadcrumbItems" :json-ld="true">
      <template #before>
        <button type="button" class="bc-back" aria-label="Quay lại" @click="goBack">
          <IconLine name="arrow-left" aria-hidden="true" />
        </button>
      </template>
    </Breadcrumb>

    <!-- Hero -->
    <header class="wp-hero ward-header" data-detail-region="identity">
      <div class="wp-hero-inner">
        <h1>
          <span>{{ data.place.name }}</span>
        </h1>
        <p class="wp-region">
          <VernacularGlyph :name="terroirGlyphName" size="20" class="wp-hero-glyph" aria-hidden="true" />
          <span class="wp-level">{{ data.place.level === 'phuong' ? 'Phường' : 'Xã' }} thuộc</span>
          <NuxtLink to="/danh-ba">Tỉnh Vĩnh Long</NuxtLink>
        </p>
      </div>
    </header>

    <!-- Main content -->
    <div class="wp-body">
      <aside class="wp-aside">
        <EntityTrustPanel
          data-detail-region="trust"
          :tier="wardTrustTier"
          :source-title="wardSourceTitle"
          :source-url="wardSourceUrl || undefined"
          :freshness-status="wardFreshnessStatus"
          :updated-label="wardUpdatedLabel"
          :note="wardTrustNote"
          :report-to="wardReportUrl"
          :conflicts="wardTrustConflicts"
        />

        <ActionDock class="ward-action-dock" data-detail-region="action" data-detail-action-safe-area>
          <template #primary>
            <a
              v-if="wardPrimaryAction.id === 'call'"
              class="ward-primary-action"
              data-color-role="action-primary"
              data-contact-action="phone"
              data-contact-surface="ward-detail"
              :data-contact-entity-id="data.place.id"
              data-contact-outcome="navigation"
              :href="wardPrimaryAction.href"
              @click="trackContactView(data.place.id, 'phone')"
            >{{ wardPrimaryAction.label }}</a>
            <NuxtLink
              v-else
              class="ward-primary-action"
              data-color-role="action-primary"
              :to="wardPrimaryAction.href"
              no-prefetch
            >{{ wardPrimaryAction.label }}</NuxtLink>
          </template>
        </ActionDock>

        <section class="wp-card wp-facts-card" data-detail-region="facts" aria-labelledby="ward-facts-title">
          <h2 id="ward-facts-title">Thông tin nhanh</h2>
          <dl class="wp-facts">
            <div>
              <dt>Đơn vị</dt>
              <dd>Đơn vị hành chính cấp {{ data.place.level === 'phuong' ? 'phường' : 'xã' }} thuộc tỉnh Vĩnh Long</dd>
            </div>
            <div v-if="attrs.former_district">
              <dt>Địa bàn cũ</dt>
              <dd>{{ attrs.former_district }}</dd>
            </div>
            <div v-if="Array.isArray(attrs.merged_from) && attrs.merged_from.length">
              <dt>Hợp nhất từ</dt>
              <dd>{{ attrs.merged_from.join(', ') }}</dd>
            </div>
            <div v-if="Array.isArray(attrs.terroir_anchors) && attrs.terroir_anchors.length">
              <dt>Đặc trưng</dt>
              <dd>{{ attrs.terroir_anchors.join(' · ') }}</dd>
            </div>
            <div v-if="attrs.area_km2">
              <dt>Diện tích</dt>
              <dd>{{ attrs.area_km2 }} km²</dd>
            </div>
            <div v-if="attrs.population">
              <dt>Dân số</dt>
              <dd>{{ formatPop(attrs.population) }}</dd>
            </div>
            <div>
              <dt>Địa điểm</dt>
              <dd>{{ totalContent }}</dd>
            </div>
          </dl>

          <div v-if="attrs.police_phone || attrs.health_phone" class="wp-contact">
            <div v-if="attrs.police_phone" class="wp-contact-item wp-contact-main">
              <span class="wp-contact-label"><IconLine name="user" aria-hidden="true" /> Công an {{ data.place.name }}</span>
              <a
                :href="telHref(attrs.police_phone)"
                class="wp-phone"
                data-contact-action="phone"
                data-contact-surface="ward-detail"
                :data-contact-entity-id="data.place.id"
                data-contact-outcome="navigation"
                :aria-label="`Gọi công an ${data.place.name}`"
                @click="trackContactView(data.place.id, 'phone')"
              >{{ attrs.police_phone }}</a>
            </div>
            <div v-if="attrs.health_phone" class="wp-contact-item">
              <span class="wp-contact-label"><IconLine name="phone" aria-hidden="true" /> Trạm Y tế {{ data.place.name }}</span>
              <a
                :href="telHref(attrs.health_phone)"
                class="wp-phone"
                data-contact-action="phone"
                data-contact-surface="ward-detail"
                :data-contact-entity-id="data.place.id"
                data-contact-outcome="navigation"
                :aria-label="`Gọi Trạm Y tế ${data.place.name}`"
                @click="trackContactView(data.place.id, 'phone')"
              >{{ attrs.health_phone }}</a>
            </div>
          </div>

          <h3 v-if="data.facilities?.length"><IconLine name="landmark" aria-hidden="true" /> Danh bạ hành chính</h3>
          <ul v-if="data.facilities?.length" class="wp-fac-list">
            <li v-for="f in data.facilities" :key="f.id" class="wp-fac">
              <span class="wp-fac-kind"><IconLine class="wp-fac-icon" :name="kindMeta(f).icon" aria-hidden="true" /> {{ kindMeta(f).label }}</span>
              <strong>{{ f.name }}</strong>
              <div v-if="attr(f,'address')" class="wp-fac-row"><IconLine name="pin" aria-hidden="true" /> {{ attr(f,'address') }}</div>
              <div v-if="attr(f,'phone')" class="wp-fac-row">
                <IconLine name="phone" aria-hidden="true" />
                <a
                  :href="telHref(attr(f,'phone'))"
                  data-contact-action="phone"
                  data-contact-surface="ward-directory"
                  :data-contact-entity-id="f.id"
                  data-contact-outcome="navigation"
                  :aria-label="`Gọi ${f.name}`"
                  @click="trackContactView(f.id, 'phone')"
                >{{ attr(f,'phone') }}</a>
              </div>
            </li>
          </ul>
        </section>
      </aside>

      <div class="wp-main" data-detail-region="narrative">
        <div v-if="wardSummaryText || wardDescriptionSections.length || wardAdminHistoryText" class="wp-summary-wrap">
          <p v-if="wardSummaryText" class="wp-summary">
            {{ wardSummaryText }}
          </p>
          <div v-if="wardDescriptionSections.length" class="wp-desc-sections">
            <template v-for="(section, si) in wardDescriptionSections" :key="si">
              <h2 v-if="section.level === 2" class="wp-desc-h2">{{ section.heading }}</h2>
              <h3 v-else-if="section.level === 3" class="wp-desc-h3">{{ section.heading }}</h3>
              <p v-for="(para, pi) in section.paragraphs" :key="`${si}-${pi}`" class="wp-admin-history">{{ para }}</p>
              <figure
                v-for="fig in wardInlineFiguresForSection(si)"
                :key="fig.disclosureId"
                class="desc-inline-figure"
                data-inline-editorial-figure
                :aria-describedby="fig.disclosureId"
              >
                <button
                  type="button"
                  class="desc-inline-figure__trigger"
                  :aria-label="`Xem ảnh lớn: ${fig.caption}`"
                  @click="openWardLightbox(fig.galleryIndex)"
                >
                  <img
                    :src="fig.descriptor.url!"
                    :alt="fig.descriptor.alt"
                    :width="fig.descriptor.width || 1200"
                    :height="fig.descriptor.height || 800"
                    loading="lazy"
                    decoding="async"
                    class="desc-inline-figure__img"
                  />
                </button>
                <figcaption class="desc-inline-figure__caption">
                  <span class="desc-inline-figure__text">{{ fig.caption }}</span>
                  <ImageDisclosure
                    :id="fig.disclosureId"
                    :descriptor="fig.descriptor"
                    presentation="short"
                    class="desc-inline-figure__disclosure"
                  />
                </figcaption>
              </figure>
            </template>
          </div>
          <p v-if="wardAdminHistoryText" class="wp-admin-history">
            {{ wardAdminHistoryText }}
          </p>
        </div>

        <WardTerroirDigest :place="data.place" />

        <ClientOnly>
          <section v-if="data.place.coordinates" class="wp-map-sec">
            <EmptyState v-if="mapLoadError" tone="error" message="Không tải được bản đồ. Kiểm tra kết nối và thử lại." />
            <div v-show="!mapLoadError" ref="mapEl" class="wp-map-container" :class="{ 'wp-map-loading': !mapReady }" role="region" aria-roledescription="bản đồ tương tác" :aria-label="`Bản đồ ${data.place.name}. Dùng phím mũi tên, chuột hoặc cảm ứng để di chuyển.`"></div>
          </section>
        </ClientOnly>

        <div data-detail-region="related">
          <section v-if="data.tourism?.length" class="wp-sec">
            <h2>Địa điểm tham quan <span class="cnt">({{ data.tourism.length }})</span></h2>
            <div class="wp-grid">
              <EntityCard v-for="e in data.tourism" :key="e.id" :entity="e" color-recipe="tri-region-v1" />
            </div>
          </section>

          <section v-if="data.lodging?.length" class="wp-sec">
            <div class="wp-divider" aria-hidden="true"></div>
            <h2>Lưu trú <span class="cnt">({{ data.lodging.length }})</span></h2>
            <div class="wp-grid">
              <EntityCard v-for="e in data.lodging" :key="e.id" :entity="e" color-recipe="tri-region-v1" />
            </div>
          </section>

          <section v-if="data.products?.length" class="wp-sec">
            <div class="wp-divider" aria-hidden="true"></div>
            <h2>Đặc sản và sản phẩm <span class="cnt">({{ data.products.length }})</span></h2>
            <div class="wp-grid">
              <EntityCard v-for="e in data.products" :key="e.id" :entity="e" color-recipe="tri-region-v1" />
            </div>
          </section>

          <div v-if="!totalContent" class="wp-empty-card" data-ward-unvisited-state>
            <IconLine class="wp-empty-icon" name="compass" aria-hidden="true" />
            <p class="wp-empty-title">Thông tin địa bàn đang được cập nhật</p>
            <p class="wp-empty-msg">Chưa có điểm tham quan hay đặc sản nào được đăng tải tại {{ data.place.name }}. Ban biên tập đang tiếp tục bổ sung dữ liệu địa phương.</p>
            <div class="wp-empty-actions">
              <NuxtLink to="/danh-ba" class="btn btn-outline btn-sm"><IconLine name="landmark" aria-hidden="true" /> Danh bạ hành chính</NuxtLink>
              <NuxtLink to="/ban-do" class="btn btn-primary btn-sm"><IconLine name="map" aria-hidden="true" /> Xem vị trí trên bản đồ</NuxtLink>
            </div>
          </div>
        </div>
      </div>
    </div>

    <LazyImageLightbox
      v-if="wardImageDescriptors.length"
      v-model="wardLightboxOpen"
      :images="wardImageDescriptors"
      :start-index="wardLightboxIndex"
    />
  </section>

  <section v-else class="page">
    <PageState :state="{ kind: 'loading' }" />
  </section>
</template>

<script setup lang="ts">
import type { Entity } from '~/types'
import type { DetailFetchResolution } from '~/utils/detailExperience'
import { OFFICE_KIND } from '~/composables/useConstants'
import { trackContactView } from '~/composables/useContactBeacon'
import { sanitizeDisplayProse } from '~/composables/useEntityStory'
import { isCurrentLaunchResult } from '~/composables/useLaunchSafety'
import { parseDescriptionSections, resolveDetailAction, resolveDetailFetchError } from '~/utils/detailExperience'
import { describeEntityImages } from '~/utils/imageDescriptors'
import { mapInlineEditorialFigures } from '~/utils/inlineEditorialFigures'
import { resolveFreshnessStatus, resolveSourceTier } from '~/utils/regionalColor'
import { stripBulkyEntityFields } from '~/utils/ssrPayloadTrim'
import ActionDock from '~/components/public/ActionDock.vue'
import PageState from '~/components/public/PageState.vue'
import VernacularGlyph from '~/components/VernacularGlyph.vue'
import { useWardDetailMap } from '~/composables/useWardDetailMap'

interface WardOverviewCounts {
  tourism?: number
  lodging?: number
  products?: number
  facilities?: number
  [key: string]: number | undefined
}

interface WardOverviewResponse {
  place: Entity
  tourism?: Entity[]
  lodging?: Entity[]
  products?: Entity[]
  facilities?: Entity[]
  counts?: WardOverviewCounts
}

interface WardOverviewResult {
  readonly generation: number
  readonly requestId: string
  readonly overview: WardOverviewResponse | null
  readonly failed: boolean
  readonly error: unknown | null
  readonly redirectTo?: string | null
}

interface WardPolicyCarrierResult {
  readonly generation: number
  readonly requestId: string
  readonly carrier: Record<string, unknown> | null
  readonly error: unknown | null
}

const route = useRoute()
const router = useRouter()
const id = computed(() => normalizeRouteParam(route.params.id))
const encodedId = computed(() => encodePathId(id.value))
const launchSafety = useLaunchSafety()
const wardLaunchGeneration = createLaunchGenerationGuard(() => launchSafety.resetForNavigation())
wardLaunchGeneration.initialize()

// A reused client page must not retain the previous ward's decision while the
// next overview and policy carrier are loading. The raw target also catches
// query, slash, and encoding aliases that keep the same normalized id.
watch(() => route.fullPath, (next, previous) => {
  if (previous !== undefined && next !== previous) wardLaunchGeneration.begin()
}, { flush: 'sync' })

const goBack = () => goBackOr('/danh-ba')


function wardAliasCandidates(rawId: string): string[] {
  if (!rawId) return []
  if (rawId.startsWith('phuong-') && rawId.length > 7) return [`p-${rawId.slice(7)}`]
  if (rawId.startsWith('x-') && rawId.length > 2) return [`xa-${rawId.slice(2)}`]
  if (!rawId.startsWith('p-') && !rawId.startsWith('xa-') && rawId !== 'vinh-long') {
    return [`p-${rawId}`, `xa-${rawId}`]
  }
  return []
}

function sanitizeWardError(err: unknown): Record<string, unknown> | null {
  if (!err) return null
  const rec = (typeof err === 'object' && err !== null) ? (err as Record<string, unknown>) : {}
  const status = Number(rec.statusCode || rec.status || (rec.response as any)?.status || 500)
  const rawDetail = typeof (rec.data as any)?.detail === 'string'
    ? (rec.data as any).detail
    : (typeof (rec.response as any)?._data?.detail === 'string' ? (rec.response as any)._data.detail : '')
  const detail = (rawDetail === 'hidden' || rawDetail === 'private')
    ? rawDetail
    : (status === 404 ? 'not_found' : rawDetail)
  return {
    statusCode: status,
    data: { detail },
    message: String(rec.message || err),
  }
}

function trimWardOverview(raw: WardOverviewResponse): WardOverviewResponse {
  return {
    ...raw,
    tourism: Array.isArray(raw.tourism) ? raw.tourism.map(stripBulkyEntityFields) : raw.tourism,
    lodging: Array.isArray(raw.lodging) ? raw.lodging.map(stripBulkyEntityFields) : raw.lodging,
    products: Array.isArray(raw.products) ? raw.products.map(stripBulkyEntityFields) : raw.products,
    facilities: Array.isArray(raw.facilities) ? raw.facilities.map(stripBulkyEntityFields) : raw.facilities,
  }
}

// The overview is presentation data only. The backend's exact `/entities/{id}`
// response is the sole ward policy carrier, and is skipped while the base gate
// is closed so a closed request never makes this extra backend call.
const [
  {
    data: wardOverviewResult,
    error: wardOverviewError,
    status: wardOverviewStatus,
    refresh: refreshWardOverview,
  },
  {
    data: wardPolicyCarrier,
    error: wardPolicyError,
    status: wardPolicyStatus,
    refresh: refreshWardPolicy,
  },
] = await Promise.all([
  useAsyncData(computed(() => `ward-${id.value}`), async () => {
    const nuxtApp = useNuxtApp()
    const generation = wardLaunchGeneration.current()
    const requestId = id.value
    try {
      const overview = trimWardOverview(await apiFetch<WardOverviewResponse>(`/api/places/${encodedId.value}/overview`))
      return { generation, requestId, overview, failed: false, error: null, redirectTo: null } satisfies WardOverviewResult
    } catch (error) {
      const sanitized = sanitizeWardError(error)
      if (sanitized?.statusCode === 404 && (sanitized.data as any)?.detail === 'not_found') {
        for (const candidate of wardAliasCandidates(requestId)) {
          try {
            const alt = await nuxtApp.runWithContext(() => apiFetch<WardOverviewResponse>(`/api/places/${encodePathId(candidate)}/overview`))
            if (alt?.place?.id) {
              return {
                generation,
                requestId,
                overview: null,
                failed: false,
                error: null,
                redirectTo: `/xa-phuong/${encodePathId(alt.place.id)}`,
              } satisfies WardOverviewResult
            }
          } catch {
            // Try next alias candidate
          }
        }
      }
      return { generation, requestId, overview: null, failed: true, error: sanitized, redirectTo: null } satisfies WardOverviewResult
    }
  }, { watch: [id, () => route.fullPath], deep: false }),
  useAsyncData(
    computed(() => `ward-launch-policy-${id.value}`),
    async () => {
      const generation = wardLaunchGeneration.current()
      const requestId = id.value
      if (!launchSafety.canRefineEntityPolicy.value) {
        return { generation, requestId, carrier: null, error: null } satisfies WardPolicyCarrierResult
      }
      try {
        const carrier = await apiFetch<Record<string, unknown>>(`/api/entities/${encodedId.value}`)
        return { generation, requestId, carrier, error: null } satisfies WardPolicyCarrierResult
      } catch (error) {
        return { generation, requestId, carrier: null, error: sanitizeWardError(error) } satisfies WardPolicyCarrierResult
      }
    },
    { watch: [id, () => route.fullPath], deep: false },
  ),
])

if (wardOverviewResult.value?.redirectTo) {
  await navigateTo(wardOverviewResult.value.redirectTo, { redirectCode: 301, replace: true })
}

const acceptedWardOverview = shallowRef<WardOverviewResult | null>(null)
const currentWardOverview = computed(() => {
  const result = acceptedWardOverview.value
  return isCurrentLaunchResult(wardLaunchGeneration, result, id.value) ? result : null
})
const data = computed(() => currentWardOverview.value?.overview ?? null)
const fetchFailed = computed(() => currentWardOverview.value?.failed === true)

function acceptCurrentWardOverview(result: WardOverviewResult | null | undefined) {
  if (!isCurrentLaunchResult(wardLaunchGeneration, result, id.value)) return
  acceptedWardOverview.value = result
  if (import.meta.client && result?.redirectTo) {
    void navigateTo(result.redirectTo, { replace: true })
  }
}

acceptCurrentWardOverview(wardOverviewResult.value)
watch(wardOverviewResult, acceptCurrentWardOverview, { flush: 'sync' })

async function refreshWard() {
  wardLaunchGeneration.begin()
  await Promise.all([refreshWardOverview(), refreshWardPolicy()])
}

const currentWardPolicy = computed(() => {
  const result = wardPolicyCarrier.value
  return isCurrentLaunchResult(wardLaunchGeneration, result, id.value) ? result : null
})

const wardOverviewResolution = computed<DetailFetchResolution | null>(() => (
  currentWardOverview.value?.error ? resolveDetailFetchError(currentWardOverview.value.error) : null
))
const wardPolicyResolution = computed<DetailFetchResolution | null>(() => {
  const error = currentWardPolicy.value?.error || wardPolicyError.value
  return error ? resolveDetailFetchError(error) : null
})
const wardFetchResolution = computed<DetailFetchResolution | null>(() => {
  if (data.value?.place || currentWardOverview.value?.redirectTo) return null
  const resolutions = [wardOverviewResolution.value, wardPolicyResolution.value].filter(
    (resolution): resolution is DetailFetchResolution => Boolean(resolution),
  )
  const hidden = resolutions.find(resolution => resolution.kind === 'hidden')
  if (hidden) return hidden
  const notFound = resolutions.find(resolution => resolution.kind === 'not_found')
  if (notFound) return notFound
  if (resolutions.length) return { kind: 'error', retryable: true }
  if (
    wardOverviewStatus.value === 'success'
    && wardPolicyStatus.value === 'success'
    && !data.value?.place
  ) return { kind: 'error', retryable: true }
  return null
})

async function refineCurrentWardLaunchDecision() {
  if (
    wardOverviewStatus.value === 'idle'
    || wardOverviewStatus.value === 'pending'
    || wardPolicyStatus.value === 'idle'
    || wardPolicyStatus.value === 'pending'
  ) return

  if (
    (acceptedWardOverview.value
      && !wardLaunchGeneration.isCurrent(acceptedWardOverview.value.generation))
    || (wardPolicyCarrier.value && !wardLaunchGeneration.isCurrent(wardPolicyCarrier.value.generation))
  ) {
    launchSafety.resetForNavigation()
    return
  }

  await launchSafety.refineEntityPolicy({
    carrier: data.value?.place
      && wardLaunchGeneration.isCurrent(currentWardOverview.value?.generation)
      && currentWardOverview.value?.requestId === id.value
      && data.value.place.id === id.value
      && wardOverviewStatus.value === 'success'
      && !wardOverviewError.value
      && !fetchFailed.value
      && wardLaunchGeneration.isCurrent(wardPolicyCarrier.value?.generation)
      && wardPolicyCarrier.value?.requestId === id.value
      && wardPolicyCarrier.value.carrier?.id === id.value
      && !wardPolicyCarrier.value.error
      && wardPolicyStatus.value === 'success'
      && !wardPolicyError.value
      ? wardPolicyCarrier.value.carrier
      : null,
    expectedKind: 'ward',
    canonicalPath: data.value?.place ? `/xa-phuong/${encodePathId(data.value.place.id)}` : '',
  })
}

await refineCurrentWardLaunchDecision()
watch(
  [
    acceptedWardOverview,
    fetchFailed,
    wardPolicyCarrier,
    wardOverviewStatus,
    wardPolicyStatus,
    wardOverviewError,
    wardPolicyError,
  ],
  () => { void refineCurrentWardLaunchDecision() },
  { flush: 'post' },
)
if (import.meta.server && wardFetchResolution.value?.kind === 'not_found') {
  throw createError({ statusCode: 404, statusMessage: 'Không tìm thấy xã, phường' })
}

const attrs = computed(() => data.value?.place?.attributes || {})

function stripInlineMarkdown(s: string): string {
  return sanitizeDisplayProse((s || '')
    .replace(/\r\n?/g, '\n')
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/(\*\*|__)(.+?)\1/g, '$2')
    .replace(/(^|[^\w])\*([^*\n]+)\*(?!\w)/g, '$1$2')
    .replace(/(^|[^\w])_([^_\n]+)_(?!\w)/g, '$1$2')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/^\s*[-*+]\s+/gm, '')
    .replace(/^\s*#{1,6}\s+/gm, '')
    .trim())
}

const wardSummaryText = computed(() => stripInlineMarkdown(String(data.value?.place?.summary || '')))

const wardDescriptionSections = computed(() => {
  const desc = data.value?.place?.description
  const summary = data.value?.place?.summary
  const adminHistory = attrs.value.administrative_history
  if (!desc || typeof desc !== 'string' || desc === summary || desc === adminHistory) return []
  const normalized = desc.replace(/\r\n?/g, '\n').replace(/\n(#{2,3}\s+)/g, '\n\n$1')
  return parseDescriptionSections(normalized, typeof summary === 'string' ? summary : null).map(sec => ({
    level: sec.level,
    heading: stripInlineMarkdown(sec.heading),
    paragraphs: sec.paragraphs.map(p => stripInlineMarkdown(p)).filter(Boolean),
  })).filter(sec => sec.heading || sec.paragraphs.length)
})

const wardImageDescriptors = computed(() => describeEntityImages(data.value?.place || {})
  .filter(d => Boolean(d.url) && d.source_class !== 'placeholder' && d.source_class !== 'user-uploaded'))
const wardDisclosureToken = computed(() => String(data.value?.place?.id || id.value || 'ward').replace(/[^A-Za-z0-9_-]+/g, '-'))
const wardInlineFiguresMap = computed(() => mapInlineEditorialFigures(
  wardImageDescriptors.value,
  wardDescriptionSections.value.length,
  wardDisclosureToken.value,
  { skipCover: false },
))
function wardInlineFiguresForSection(sectionIdx: number) {
  return wardInlineFiguresMap.value.get(sectionIdx) || []
}
const wardLightboxOpen = ref(false)
const wardLightboxIndex = ref(0)
function openWardLightbox(idx = 0) {
  wardLightboxIndex.value = idx
  wardLightboxOpen.value = true
}

const wardAdminHistoryText = computed(() => {
  const raw = attrs.value.administrative_history
  const summary = data.value?.place?.summary
  if (!raw || typeof raw !== 'string' || raw === summary) return ''
  return stripInlineMarkdown(raw)
})
const totalContent = computed(() => {
  const c = data.value?.counts || {}
  return (c.tourism || 0) + (c.lodging || 0) + (c.products || 0)
})

const wardPrimaryAction = computed(() => resolveDetailAction({
  coords: normalizeCoords(data.value?.place?.coordinates),
  phone: attrs.value.phone,
}, { family: 'ward', id: id.value }))

const wardSourceFreshness = computed(() => data.value?.place?.source_freshness)
const wardTrustTier = computed(() => resolveSourceTier(
  wardSourceFreshness.value?.source_tier || data.value?.place?.quality?.source_tier,
))
const wardSourceUrl = computed(() => (
  wardSourceFreshness.value?.source_url || data.value?.place?.quality?.source_url || ''
))
const wardSourceTitle = computed(() => (
  wardSourceFreshness.value?.source_title
  || data.value?.place?.quality?.source_title
  || (wardSourceUrl.value ? 'Nguồn tham khảo' : 'Chưa có nguồn công khai')
))
const wardUpdatedAt = computed(() => (
  wardSourceFreshness.value?.updated_at || data.value?.place?.updatedAt || ''
))
const wardUpdatedLabel = computed(() => wardUpdatedAt.value ? formatDateVN(wardUpdatedAt.value) : '')
const wardFreshnessStatus = computed(() => resolveFreshnessStatus(wardSourceFreshness.value?.freshness_status))
const wardTrustNote = computed(() => {
  if (wardFreshnessStatus.value === 'fresh') return 'Thông tin này có tín hiệu cập nhật gần đây.'
  if (wardFreshnessStatus.value === 'aging') return 'Thông tin vẫn dùng được nhưng nên kiểm tra lại trước khi liên hệ.'
  if (wardFreshnessStatus.value === 'stale') return 'Thông tin có thể đã cũ; hãy báo sai nếu bạn thấy khác thực tế.'
  if (wardFreshnessStatus.value === 'conflict') return 'Các nguồn đang ghi khác nhau; xem từng giá trị và thời điểm trước khi quyết định.'
  return 'Hệ thống chưa có đủ tín hiệu nguồn/ngày cập nhật cho mục này.'
})
const wardReportUrl = computed(() => correctionIntakeLink(id.value, { source: 'xa-phuong' }))
const wardTrustConflicts = computed(() => {
  const raw = attrs.value.source_conflicts
  if (!Array.isArray(raw)) return []
  return raw.flatMap((item): Array<{ label: string; value: string; sourceTitle?: string; updatedLabel?: string }> => {
    if (!item || typeof item !== 'object' || Array.isArray(item)) return []
    const conflict = item as Record<string, unknown>
    const label = typeof conflict.label === 'string' ? conflict.label.trim() : ''
    const value = typeof conflict.value === 'string' ? conflict.value.trim() : ''
    if (!label || !value) return []
    return [{
      label,
      value,
      ...(typeof conflict.source_title === 'string' && conflict.source_title.trim()
        ? { sourceTitle: conflict.source_title.trim() }
        : {}),
      ...(typeof conflict.updated_at === 'string' && conflict.updated_at.trim()
        ? { updatedLabel: formatDateVN(conflict.updated_at) }
        : {}),
    }]
  })
})

const terroirGlyphName = computed(() => {
  const name = (data.value?.place?.name || '').toLowerCase()
  const area = data.value?.place?.area || ''

  if (name.includes('mang thít') || name.includes('mỹ an') || name.includes('nhơn phú') || name.includes('mỹ phước')) {
    return 'mangthit-kiln'
  }
  if (name.includes('an bình') || name.includes('bình hòa') || name.includes('hòa ninh') || name.includes('đồng phú') || name.includes('cù lao')) {
    return 'coconut-palm'
  }
  if (name.includes('trà ôn') || name.includes('chợ nổi') || name.includes('lục sĩ')) {
    return 'three-plank-sampan'
  }
  if (name.includes('tam bình') || name.includes('bình minh')) {
    return 'durian-orchard'
  }
  if (area === 'ben-tre') {
    return 'water-coconut'
  }
  if (area === 'tra-vinh') {
    return 'temple-roof'
  }
  return 'silt-current'
})

function formatPop(n: number | string) {
  const value = typeof n === 'number' ? n : Number(n)
  if (!Number.isFinite(value)) return String(n)
  return value >= 1000 ? (value / 1000).toFixed(1).replace(/\.0$/, '') + ' nghìn' : String(value)
}

function attr(f: Entity, k: string) { return (f.attributes || {})[k] }
function kindMeta(f: Entity) {
  const key = String(attr(f, 'office_kind') || '')
  return OFFICE_KIND[key] || OFFICE_KIND.khac || { icon: 'building', label: 'Cơ quan' }
}

const allWardEntities = computed<Entity[]>(() => {
  const d = data.value
  if (!d) return []
  return [...(d.tourism || []), ...(d.lodging || []), ...(d.products || [])]
})

const representativeImageDescriptor = computed(() => {
  if (data.value?.place) {
    const placeDesc = describeEntityImages(data.value.place).find(image => image.url !== null)
    if (placeDesc) return placeDesc
  }
  for (const entity of allWardEntities.value) {
    const descriptor = describeEntityImages(entity).find(image => image.url !== null)
    if (descriptor) return descriptor
  }
  return null
})
const representativeImageMeta = computed(() => buildImageMeta(representativeImageDescriptor.value))

const placeName = computed(() => data.value?.place?.name || 'Xã, phường')
useSeoMeta({
  title: () => data.value?.place?.name ? `${data.value.place.name}, tỉnh Vĩnh Long | Vĩnh Long 360` : 'Xã, phường | Vĩnh Long 360',
  description: () => wardSummaryText.value || `Tổng hợp địa điểm du lịch, cơ sở lưu trú, sản phẩm đặc sản và danh bạ hành chính của ${placeName.value}, tỉnh Vĩnh Long.`,
  ogTitle: () => `${placeName.value} | Vĩnh Long 360`,
  ogDescription: () => wardSummaryText.value || `Du lịch, đặc sản và danh bạ ${placeName.value}.`,
  ogImage: () => representativeImageMeta.value.ogImage,
  ogImageAlt: () => representativeImageMeta.value.ogImageAlt,
  twitterImage: () => representativeImageMeta.value.twitterImage,
  twitterImageAlt: () => representativeImageMeta.value.twitterImageAlt,
  ogUrl: () => canonicalUrl(`/xa-phuong/${encodedId.value}`),
  twitterCard: 'summary_large_image',
})

// Map
const { mapEl, mapReady, mapLoadError } = useWardDetailMap({
  place: computed(() => data.value?.place),
  entities: allWardEntities,
})

const breadcrumbItems = computed(() => [
  { label: 'Trang chủ', to: '/' },
  { label: 'Danh bạ xã, phường', to: '/danh-ba' },
  { label: data.value?.place?.name || 'Xã, phường' },
])

const placeJsonLd = computed(() => {
  const p = data.value?.place
  if (!p) return []
  const placeUrl = canonicalUrl(`/xa-phuong/${encodedId.value}`)
  const schema: Record<string, any> = {
    '@type': 'AdministrativeArea',
    '@id': `${placeUrl}#adminarea`,
    name: p.name,
    description: p.summary || `${p.name} là đơn vị hành chính cấp ${p.level === 'phuong' ? 'phường' : 'xã'} thuộc tỉnh Vĩnh Long.`,
    url: placeUrl,
    address: { '@type': 'PostalAddress', addressRegion: 'Vĩnh Long', addressCountry: 'VN' },
    containedInPlace: {
      '@type': 'AdministrativeArea',
      name: 'Tỉnh Vĩnh Long',
    },
  }
  const representativeImage = descriptorToImageObject(representativeImageDescriptor.value)
  if (representativeImage) schema.image = representativeImage
  const c = normalizeCoords(p.coordinates)
  if (c) {
    schema.geo = { '@type': 'GeoCoordinates', latitude: c[0], longitude: c[1] }
    schema.hasMap = `https://www.google.com/maps/search/?api=1&query=${c[0]},${c[1]}`
  }

  const webpageNode = {
    '@type': 'WebPage',
    '@id': `${placeUrl}#webpage`,
    url: placeUrl,
    name: `${p.name}, tỉnh Vĩnh Long | Vĩnh Long 360`,
    description: p.summary || `Khám phá địa điểm du lịch, ẩm thực, đặc sản và danh bạ hành chính tại ${p.name}.`,
    inLanguage: 'vi-VN',
    isPartOf: { '@id': `${SITE_URL}/#website` },
    breadcrumb: { '@id': `${placeUrl}#breadcrumb` },
    mainEntity: { '@id': `${placeUrl}#adminarea` },
    speakable: buildSpeakableSpecification(['.place-hero-summary', '.lead', 'h1', '.admin-unit-stats', '.wp-summary']),
    publisher: { '@id': `${SITE_URL}/#organization` },
  }

  const breadcrumbNode = {
    '@type': 'BreadcrumbList',
    '@id': `${placeUrl}#breadcrumb`,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: `${SITE_URL}/` },
      { '@type': 'ListItem', position: 2, name: 'Danh bạ xã, phường', item: `${SITE_URL}/danh-ba` },
      { '@type': 'ListItem', position: 3, name: p.name, item: placeUrl },
    ],
  }

  const allEnts = allWardEntities.value
  const itemListNode = allEnts.length ? {
    '@type': 'ItemList',
    '@id': `${placeUrl}#items`,
    name: `Địa điểm tại ${p.name}`,
    numberOfItems: allEnts.length,
    itemListElement: allEnts.slice(0, 30).map((e: any, i: number) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: e.name,
      url: `${SITE_URL}${entityPath(e.id)}`,
    })),
  } : null

  const faqItems: FaqItem[] = [
    {
      q: `${p.name} thuộc huyện, thị xã hay thành phố nào của tỉnh Vĩnh Long?`,
      a: `${p.name} là đơn vị hành chính cấp ${p.level === 'phuong' ? 'phường' : 'xã'} trực thuộc tỉnh Vĩnh Long thống nhất (124 xã, phường sau sáp nhập).`,
    },
    {
      q: `Có những địa điểm du lịch, ẩm thực hoặc đặc sản nào tại ${p.name}?`,
      a: allEnts.length > 0
        ? `Hiện tại trên hệ thống Vĩnh Long 360 đã ghi nhận ${allEnts.length} địa điểm, cơ sở lưu trú, ẩm thực và sản phẩm đặc sản tại ${p.name}.`
        : `Các điểm đến, dịch vụ du lịch và đặc sản tại ${p.name} đang tiếp tục được cập nhật đầy đủ trên hệ thống Vĩnh Long 360.`,
    },
    {
      q: `Làm sao để tra cứu danh bạ hành chính và hỗ trợ khẩn cấp tại ${p.name}?`,
      a: `Trang thông tin ${p.name} trên Vĩnh Long 360 tổng hợp thông tin hành chính sau hợp nhất, bản đồ tương tác và dẫn tới Danh bạ khẩn cấp 24/7 của tỉnh Vĩnh Long.`,
    },
  ]
  const faqNode = buildFaqPageSchema(faqItems, `${placeUrl}#faq`)

  const graph = omitGraphFaq(omitGraphBreadcrumb(buildUnifiedSchemaGraph([
    buildWebSiteSchema(),
    buildOrganizationSchema(),
    webpageNode,
    breadcrumbNode,
    schema,
    itemListNode,
    faqNode,
  ])))

  return [{ key: 'site-website-jsonld', type: 'application/ld+json' as const, innerHTML: safeJsonLd(graph) }]
})

const wardGeoMeta = computed(() => buildGeoMetaTags(
  normalizeCoords(data.value?.place?.coordinates),
  data.value?.place?.name || undefined,
))

useHead({
  meta: () => wardGeoMeta.value,
  link: [{ rel: 'canonical', href: () => canonicalUrl(`/xa-phuong/${encodedId.value}`) }],
  script: placeJsonLd,
})
</script>

<!-- detail.css nạp theo route (bỏ khỏi global entry.css; phần dùng-chung ở detail-shared.css) -->
<style src="~/assets/css/detail.css"></style>

<style scoped>
.wp { max-width: var(--maxw); margin: 0 auto; padding: var(--space-8) var(--container-pad) var(--space-16); }
.ward-recovery-page { display: grid; gap: var(--space-4); justify-items: start; }
.ward-recovery-page :deep(.page-state) { width: 100%; max-width: 42rem; }
.ward-recovery-links { display: flex; flex-wrap: wrap; gap: var(--space-3); }

/* Hero (DESIGN.md v8.0 open editorial header directly on canvas + 1px bottom hairline) */
.wp-hero {
  background: transparent;
  border: 0;
  border-bottom: 1px solid var(--color-border);
  border-radius: 0;
  padding: var(--space-4) 0 var(--space-5);
  margin-top: var(--space-2);
  color: var(--color-text);
  box-shadow: none;
}
.wp-hero-inner { position: relative; }
.wp-hero-glyph {
  color: var(--color-action);
  flex-shrink: 0;
}
.wp-level {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}
.wp-hero h1 {
  margin: 0 0 var(--space-1);
  font-family: var(--font-editorial);
  font-size: clamp(1.75rem, 3vw, 2.35rem);
  font-weight: 500;
  letter-spacing: -0.025em;
  line-height: 1.2;
  color: var(--color-text);
  text-wrap: balance;
  overflow-wrap: break-word;
}
.wp-region {
  margin: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-1h);
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}
.wp-region a {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  min-height: 44px;
  color: var(--color-action);
  text-decoration: underline;
  text-underline-offset: 3px;
  border-radius: var(--radius-control);
}
.wp-region a:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }

/* Summary */
.wp-summary-wrap {
  position: relative;
  margin: 0 0 var(--space-4);
}
.wp-summary { max-width: var(--measure-read); font-size: var(--text-base); line-height: var(--leading-relaxed); color: var(--color-text); margin: 0; }
.wp-desc-sections { margin-top: var(--space-4); }
.wp-desc-h2 { font-family: var(--font-sans); font-size: var(--text-lg); font-weight: var(--weight-semibold); color: var(--color-text); margin: var(--space-4) 0 var(--space-2); }
.wp-desc-h3 { font-family: var(--font-sans); font-size: var(--text-base); font-weight: var(--weight-semibold); color: var(--color-text); margin: var(--space-3) 0 var(--space-1); }
.wp-admin-history { max-width: var(--measure-read); font-size: var(--text-sm); line-height: var(--leading-relaxed); color: var(--color-text-muted); margin: var(--space-2) 0 0; }

/* Map */
.wp-map-sec { margin: var(--space-5) 0 var(--space-4); }
.wp-map-container { position: relative; width: 100%; height: 380px; border-radius: var(--radius-surface); overflow: hidden; border: 1px solid var(--color-border); box-shadow: none; }
.wp-map-loading { background: var(--sk-base); }
:deep(.wp-marker) {
  width: 44px; height: 44px; cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  background: transparent; border: 0; box-shadow: none;
}
:deep(.wp-marker::after) {
  content: ""; width: 1rem; height: 1rem;
  background: var(--color-brand); border: 2px solid var(--color-on-action);
  border-radius: 50% 50% 50% 0; transform: rotate(-45deg);
  transition: transform .2s var(--ease-ui);
}
:deep(.wp-marker:hover::after) { transform: rotate(-45deg) scale(1.2); }
:deep(.maplibregl-popup-content) {
  background: var(--color-surface); color: var(--color-text);
  border: 1px solid var(--color-border); border-radius: var(--radius-surface);
  box-shadow: none;
}
:deep(.maplibregl-popup-content strong) { color: var(--color-text); }
:deep(.maplibregl-popup-content small) { color: var(--color-text-muted); }
:deep(.maplibregl-popup-content a) { display: inline-flex; align-items: center; min-height: 44px; color: var(--color-action); }
:deep(.maplibregl-popup-tip) { border-top-color: var(--color-surface); }
:deep(.maplibregl-marker) { min-width: 44px; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; }
:deep(.maplibregl-ctrl-attrib a) { display: inline-flex; align-items: center; min-height: 44px; padding-inline: var(--space-1); }

/* Body layout */
.wp-body {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(17rem, 1fr);
  grid-template-areas: 'main aside';
  gap: var(--space-6);
  margin-top: var(--space-6);
  align-items: start;
}
.wp-main { grid-area: main; min-width: 0; }
.wp-main :deep(.ward-terroir-digest__contact-row) { flex-direction: column; align-items: flex-start; gap: var(--space-1h, 6px); }
.wp-main :deep(.ward-terroir-digest__contact-meta) { width: 100%; }
.wp-main :deep(.ward-terroir-digest__call-btn) { align-self: flex-start; }

/* Sections */
.wp-sec { margin-bottom: var(--space-6); }
.wp-divider { height: 0; border-top: 1px solid var(--color-border); margin: var(--space-8) 0 var(--space-6); }
.wp-sec h2 { font-family: var(--font-sans); font-size: var(--text-lg); font-weight: var(--weight-semibold); letter-spacing: var(--tracking-tight); color: var(--color-text); margin: 0 0 var(--space-4); display: flex; align-items: center; gap: var(--space-2); }
.cnt { color: var(--color-text-muted); font-weight: var(--weight-medium); font-size: var(--text-sm); font-variant-numeric: tabular-nums; }
.ce-ward .wp-sec h2::before {
  content: ""; flex: 0 0 auto; width: 3px; height: 1.05em; border-radius: 0;
  background: var(--color-action);
}
.ce-ward .wp-summary { font-family: var(--font-sans); font-size: clamp(1rem, .96rem + .25vw, 1.125rem); }
.wp-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 17.5rem), 1fr)); gap: var(--space-5); }

/* Designed empty-state ledger */
.wp-empty-card {
  text-align: center;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-surface);
  padding: var(--space-8) var(--space-4);
  margin-top: var(--space-2);
  box-shadow: none;
}
.wp-empty-icon {
  display: inline-flex; align-items: center; justify-content: center;
  width: 56px; height: 56px; font-size: 1.75rem; border-radius: var(--radius-pill, 999px);
  background: var(--color-action-surface);
  color: var(--color-action);
  margin-bottom: var(--space-3);
}
.wp-empty-title { font-size: var(--text-lg); font-weight: var(--weight-bold); color: var(--color-text); margin: 0 0 var(--space-2); }
.wp-empty-msg { color: var(--color-text-muted); font-size: var(--text-sm); line-height: var(--leading-relaxed); max-width: 52ch; margin: 0 auto var(--space-4); }
.wp-empty-actions { display: inline-flex; flex-wrap: wrap; justify-content: center; gap: var(--space-3); }

/* Sidebar specification ledger — Wave 9 Open Architectural Ledger */
.wp-aside { grid-area: aside; display: flex; flex-direction: column; gap: var(--space-4); padding-inline-end: var(--space-5); border-inline-end: 1px solid var(--color-border); position: sticky; top: 84px; align-self: start; }
.ward-action-dock { order: 1; margin: 0; }
.wp-facts-card { order: 2; }
.wp-aside :deep(.entity-trust-panel) { order: 3; margin: 0; }
.ward-action-dock :deep(.action-dock__primary) { flex: 1 1 100%; }
.ward-primary-action { display: inline-flex; align-items: center; justify-content: center; width: 100%; min-height: 44px; padding: var(--space-3) var(--space-4); color: var(--color-on-action); font-weight: var(--weight-bold); text-align: center; background: var(--color-action); border-radius: var(--radius-control); }
.ward-primary-action:hover { background: var(--color-action-hover); }
.ward-primary-action:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 3px; }
.wp-card { position: relative; background: transparent; border: 0; border-block-start: 1px solid var(--color-border); border-radius: 0; padding: var(--space-4) 0 0; box-shadow: none; }
.wp-card h2, .wp-card h3 { font-family: var(--font-sans); font-size: var(--text-base); font-weight: var(--weight-semibold); color: var(--color-text); margin: 0 0 var(--space-3); }
.wp-facts { display: grid; gap: var(--space-2); margin: 0; }
.wp-facts > div { display: grid; grid-template-columns: minmax(5rem, .8fr) minmax(0, 1.2fr); gap: var(--space-3); padding-block: var(--space-2); border-bottom: 1px solid var(--color-border); }
.wp-facts > div:last-child { border-bottom: 0; }
.wp-facts dt { color: var(--color-text-muted); font-size: var(--text-sm); }
.wp-facts dd { margin: 0; color: var(--color-text); font-weight: var(--weight-semibold); overflow-wrap: anywhere; font-variant-numeric: tabular-nums; }
.wp-facts + .wp-contact,
.wp-facts + h3,
.wp-contact + h3 { margin-top: var(--space-4); padding-top: var(--space-4); border-top: 1px solid var(--color-border); }

/* Contact list */
.wp-contact { display: flex; flex-direction: column; gap: var(--space-3); }
.wp-contact-item { display: flex; flex-direction: column; gap: 2px; padding: var(--space-2) 0; border-bottom: 1px solid var(--color-border); }
.wp-contact-item:last-child { border-bottom: none; padding-bottom: 0; }
.wp-contact-main { background: transparent; border-radius: 0; padding: var(--space-1) 0 var(--space-1) var(--space-3); border: 0; border-inline-start: 2px solid var(--color-action); margin-bottom: 2px; }
.wp-contact-label { font-size: var(--text-xs); color: var(--color-text-muted); }
.wp-phone { font-size: var(--text-base); font-weight: var(--weight-bold); color: var(--color-action); min-height: 44px; padding: var(--space-2) var(--space-3); margin-inline-start: calc(var(--space-3) * -1); display: inline-flex; align-items: center; border-radius: var(--radius-control); }
.wp-phone:hover { text-decoration: underline; }
.wp-phone:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 3px; }

/* Facilities — Wave 12 Open Hairline Administrative Ledger */
.wp-fac-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; border-block-start: 1px solid var(--color-border); }
.wp-fac { padding: var(--space-2h, 10px) 0; border-bottom: 1px solid var(--color-border); border-radius: 0; margin: 0; background: transparent; }
.wp-fac strong { display: block; font-family: var(--font-sans); font-weight: var(--weight-semibold); color: var(--color-text); }
.wp-fac-kind { font-size: var(--text-xs); color: var(--color-action); display: inline-flex; align-items: center; gap: var(--space-1); margin-bottom: 2px; }
.wp-fac-icon { font-size: 1.1rem; line-height: 1; flex-shrink: 0; }
.wp-fac-row { font-size: var(--text-sm); color: var(--color-text-muted); margin-top: 2px; }
.wp-fac-row a { display: inline-flex; align-items: center; min-height: 44px; color: var(--color-action); font-weight: var(--weight-medium); }
.wp-fac-row a:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; border-radius: var(--radius-control); }

/* Responsive */
@media (max-width: 840px) {
  .wp-body { grid-template-columns: 1fr; grid-template-areas: 'aside' 'main'; gap: var(--space-5); }
  .wp-aside { position: static; margin-top: 0; padding-inline-end: 0; border-inline-end: 0; }
  .ward-action-dock[data-detail-action-safe-area] { padding-bottom: max(var(--space-3), env(safe-area-inset-bottom, 0px)); }
}
@media (max-width: 480px) {
  .wp-hero { padding: var(--space-3) 0 var(--space-4); }
  .wp-map-container { height: 260px; border-radius: var(--radius-control); }
  .wp-empty-card { padding: var(--space-6) var(--space-4); }
}

/* Reduced motion */
@media (prefers-reduced-motion: reduce) {
  :deep(.wp-marker:hover::after) { transform: rotate(-45deg); }
}
</style>
