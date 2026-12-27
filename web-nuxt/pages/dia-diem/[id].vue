<template>
  <section v-if="entity" class="page entity-detail entity-detail-page" data-color-system="tri-region-v1" data-page-recipe="detail" :data-material-accent="detailMaterialAccent">
    <div class="scroll-progress" :style="isCssDriven ? undefined : { transform: `scaleX(${progress})` }" aria-hidden="true" />
    <PageState
      v-if="!detailOnline"
      class="detail-offline-state"
      :state="{ kind: 'offline', cached: entity }"
    >
      <p>Thông tin địa điểm đã tải vẫn có thể đọc và dùng để xem tiếp lịch trình.</p>
    </PageState>
    <!-- Breadcrumb -->
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <button type="button" class="bc-back" aria-label="Quay lại" @click="goBack">
        <IconLine name="arrow-left" aria-hidden="true" />
      </button>
      <ol>
        <li><NuxtLink to="/">Trang chủ</NuxtLink></li>
        <li><NuxtLink :to="typeBreadcrumbUrl">{{ typeMeta.label }}</NuxtLink></li>
        <!-- Đơn vị hành chính cấp xã/phường -->
        <li v-if="adminUnitBreadcrumb">
          <NuxtLink v-if="adminUnitBreadcrumb.to" :to="adminUnitBreadcrumb.to">{{ adminUnitBreadcrumb.label }}</NuxtLink>
          <template v-else>{{ adminUnitBreadcrumb.label }}</template>
        </li>
        <li aria-current="page">{{ entity.name }}</li>
      </ol>
    </nav>

    <!-- Cover + Hero Image. The descriptor remains authoritative through gallery navigation. -->
    <div class="detail-hero-region" data-detail-region="identity">
      <div
        data-entity-hero
        :class="['detail-cover', `cat-${typeMeta.cat}`, { 'has-cover-img': hasEntityImages }]"
        :style="!hasEntityImages ? { backgroundImage: heroPlaceholderBg } : undefined"
        :aria-describedby="heroDisclosureId"
      >
        <NuxtImg v-if="hasEntityImages && heroDescriptor.url && isRemoteUrl(heroDescriptor.url)" :key="heroImageIdentity" ref="heroImage" :src="heroDescriptor.url" :alt="heroDescriptor.alt" :class="['dc-bg', { loaded: heroLoaded }]" :style="heroLoaded ? undefined : { opacity: 0, transition: 'none' }" loading="eager" fetchpriority="high" width="1200" height="600" sizes="sm:100vw md:100vw lg:960px xl:1200px" role="button" tabindex="0" :aria-describedby="heroDisclosureId" :aria-label="`Phóng to ảnh ${entity.name}`" @load="revealHeroImage" @click="openCoverLightbox(0)" @keydown.enter="openCoverLightbox(0)" @keydown.space.prevent="openCoverLightbox(0)" />
        <img v-else-if="hasEntityImages && heroDescriptor.url" :key="heroImageIdentity" ref="heroImage" :src="heroDescriptor.url" :alt="heroDescriptor.alt" :class="['dc-bg', { loaded: heroLoaded }]" :style="heroLoaded ? undefined : { opacity: 0, transition: 'none' }" loading="eager" fetchpriority="high" decoding="async" width="1200" height="600" sizes="(max-width: 768px) 100vw, 1200px" role="button" tabindex="0" :aria-describedby="heroDisclosureId" :aria-label="`Phóng to ảnh ${entity.name}`" @load="revealHeroImage" @click="openCoverLightbox(0)" @keydown.enter="openCoverLightbox(0)" @keydown.space.prevent="openCoverLightbox(0)" />
        <EntityHeroPlaceholder v-else :id="entity.id" :cat="typeMeta.cat" :label="typeMeta.label" :descriptor="heroDescriptor" :material-accent="detailMaterialAccent" class="dc-placeholder" />
        <div v-if="coverImage" class="dc-overlay"></div>
        <div v-if="coverImage" class="dc-vignette" aria-hidden="true"></div>
        <span v-if="!hasEntityImages" class="dc-motif" aria-hidden="true" v-html="heroMotifSvg"></span>
        <div class="dc-inner">
          <h1>{{ entity.name }}</h1>
          <p v-if="entity.place_name" class="dc-place"><NuxtLink v-if="entity.placeId" :to="`/xa-phuong/${entity.placeId}`" class="dc-place-link">{{ entity.place_name }}</NuxtLink><template v-else>{{ entity.place_name }}</template></p>
        </div>
        <DetailCoverLightbox
          ref="coverLightboxRef"
          :entity-name="entity.name"
          :entity-id="entity.id"
          :entity-image-descriptors="entityImageDescriptors"
          :has-entity-images="hasEntityImages"
        />
      </div>

      <!-- Compact metadata & actions strip below Hero cover -->
      <div class="detail-identity-bar">
        <div class="detail-identity-meta">
          <span class="dc-type-row">
            <span class="dc-type-chip"><IconLine :name="typeMeta.icon" class="dc-emoji" aria-hidden="true" />{{ typeMeta.label }}</span>
            <template v-if="ocopBadge">
              <span class="dc-meta-sep" aria-hidden="true">·</span>
              <span class="dc-ocop-chip"><IconLine name="star" aria-hidden="true" /> {{ ocopBadge }}</span>
            </template>
            <template v-if="entity.attributes?.heritage_level">
              <span class="dc-meta-sep" aria-hidden="true">·</span>
              <span class="dc-heritage-chip"><IconLine name="shield-check" aria-hidden="true" /> {{ entity.attributes.heritage_level }}</span>
            </template>
          </span>
          <p class="detail-photo-caption" data-photo-credit>
            <IconLine name="camera" class="dc-credit-icon" aria-hidden="true" />
            <span>
              <ImageDisclosure :id="heroDisclosureId" :descriptor="heroDisplayDescriptor" presentation="short" class="dc-disclosure-inline" />
              <template v-if="heroPhotoCaption"> · {{ heroPhotoCaption }}</template>
              <template v-if="entity.attributes?.image_author"> · Ảnh: {{ entity.attributes.image_author }}</template>
              <template v-if="entity.attributes?.image_source"> · Nguồn: {{ entity.attributes.image_source }}</template>
            </span>
          </p>
        </div>
        <DetailActionSuite :entity-id="entity.id" :entity-type="entity.type" />
      </div>
    </div>

    <!-- Photo Gallery (asymmetric grid for 2+ images) -->
    <div
      v-if="hasEntityGallery"
      class="detail-gallery"
      data-image-surface="mixed-gallery"
      data-source-class="user-uploaded"
      data-entity-image-policy="no-image-invariant"
    >
      <LazyPhotoGallery
        :images="entityImageDescriptors"
        :alt="entity.name"
        @open-lightbox="openCoverLightbox"
      />
    </div>

    <PageState
      v-if="galleryPartial"
      class="detail-partial-state"
      :state="{ kind: 'partial', data: entity, failedPanels: ['media'] }"
      :retry="refreshGallery"
    >
      <p>Thông tin địa điểm vẫn dùng được trong khi hình ảnh được tải lại.</p>
    </PageState>

    <!-- Body -->
    <div class="detail-body">
      <!-- Sidebar -->
      <aside class="detail-aside" aria-label="Thông tin bổ sung">
        <ActionDock class="detail-action-dock" data-detail-region="action" data-detail-action-safe-area>
          <template #primary>
            <a
              v-if="detailPrimaryAction.id === 'call'"
              class="detail-primary-action"
              data-color-role="action-primary"
              data-contact-action="phone"
              :href="detailPrimaryAction.href"
              @click="trackContact('phone')"
            >{{ detailPrimaryAction.label }}</a>
            <NuxtLink
              v-else
              class="detail-primary-action"
              data-color-role="action-primary"
              :data-contact-action="detailPrimaryAction.id === 'directions' ? 'map' : undefined"
              :to="detailPrimaryAction.href"
              no-prefetch
              @click="detailPrimaryAction.id === 'directions' && trackContact('map')"
            >{{ detailPrimaryAction.label }}</NuxtLink>
          </template>
          <ClientOnly>
            <SaveButton :entity="entity" :show-label="true" />
            <ShareButton :title="entity.name" :text="entity.summary" :descriptor="heroDescriptor" />
            <NuxtLink v-if="detailPrimaryAction.id !== 'plan'" :to="planAddUrl" class="btn btn-outline btn-sm detail-plan-link">
              <IconLine name="route" aria-hidden="true" /> Thêm vào lịch trình
            </NuxtLink>
          </ClientOnly>
        </ActionDock>

        <!-- Rating -->
        <div
          v-if="entity.attributes?.rating"
          class="rating-display"
          role="region"
          :aria-label="`Đánh giá trung bình ${entity.attributes.rating} trên 5 sao${entity.attributes?.review_count ? ` từ ${entity.attributes.review_count} đánh giá` : ''}`"
        >
          <div class="rd-stars" aria-hidden="true">
            <IconLine v-for="s in 5" :key="s" :class="['rd-star', { filled: s <= Math.round(Number(entity.attributes.rating)) }]" name="star" aria-hidden="true" />
          </div>
          <span class="rd-score">{{ entity.attributes.rating }}</span>
          <span v-if="entity.attributes?.review_count" class="rd-count">({{ entity.attributes.review_count }} đánh giá)</span>
        </div>

        <div data-detail-region="facts">
          <h2 class="facts-heading">{{ ss('labels.detail.info_heading', 'Thông tin') }}</h2>
          <div class="facts-card">
            <section class="fact-group">
              <h3 class="fg-label">Tổng quan</h3>
              <div v-if="hasSourceMark || hasFreshnessLine" class="fact-evidence">
                <SourceMark v-if="hasSourceMark" :tier="trustTier" :source-title="trustSourceTitle" :source-url="trustSourceUrl || undefined" :verified-at="trustVerifiedAt" compact />
                <FreshnessLine v-if="hasFreshnessLine" :status="trustFreshnessStatus" :updated-label="trustUpdatedLabel" />
              </div>
              <dl>
                <div class="fact">
                  <dt class="k"><IconLine :name="typeMeta.icon" class="fact-ic" /><span>{{ ss('labels.detail.fact_type', 'Loại') }}</span></dt>
                  <dd class="v">{{ typeMeta.label }}</dd>
                </div>
                <div v-if="entity.place_name" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="pin" aria-hidden="true" /><span>{{ ss('labels.detail.fact_place', 'Địa điểm') }}</span></dt>
                  <dd class="v">
                    <NuxtLink v-if="entity.placeId" :to="`/xa-phuong/${entity.placeId}`" class="fact-link">{{ entity.place_name }}</NuxtLink>
                    <template v-else>{{ entity.place_name }}</template>
                  </dd>
                </div>
                <div v-if="entity.place_area" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="map" aria-hidden="true" /><span>{{ ss('labels.detail.fact_area', 'Khu vực') }}</span></dt>
                  <dd class="v"><NuxtLink :to="`/khu-vuc/${entity.place_area}`" class="fact-link">{{ areaName }}</NuxtLink></dd>
                </div>
                <div v-if="ocopBadge" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="star" aria-hidden="true" /><span>OCOP</span></dt>
                  <dd class="v">{{ ocopBadge }} · {{ ss('labels.detail.ocop_program', 'Mỗi xã một sản phẩm') }}</dd>
                </div>
                <div v-if="entity.season" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="sun" aria-hidden="true" /><span>{{ ss('labels.detail.fact_season', 'Mùa') }}</span></dt>
                  <dd class="v">{{ seasonLabel }}</dd>
                </div>
              </dl>
            </section>

            <section v-if="hasVisitFacts" class="fact-group">
              <h3 class="fg-label">Di chuyển</h3>
              <dl>
                <div v-if="entity.attributes?.suggested_duration" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="clock" aria-hidden="true" /><span>Thời gian tham quan</span></dt>
                  <dd class="v">{{ entity.attributes.suggested_duration }}</dd>
                </div>
                <div v-if="entity.attributes?.transport" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="car" aria-hidden="true" /><span>{{ ss('labels.detail.fact_transport', 'Di chuyển') }}</span></dt>
                  <dd class="v">{{ entity.attributes.transport }}</dd>
                </div>
                <div v-if="entity.attributes?.vehicle_access" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="compass" aria-hidden="true" /><span>Đường vào</span></dt>
                  <dd class="v">{{ entity.attributes.vehicle_access }}</dd>
                </div>
                <div v-if="entity.attributes?.parking" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="pin" aria-hidden="true" /><span>Bãi đỗ xe</span></dt>
                  <dd class="v">{{ entity.attributes.parking }}</dd>
                </div>
              </dl>
            </section>

            <section v-if="hasContactFacts" class="fact-group">
              <h3 class="fg-label">Liên hệ</h3>
              <dl>
                <div v-if="entity.attributes?.phone" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="phone" aria-hidden="true" /><span>{{ ss('labels.detail.fact_phone', 'Liên hệ') }}</span></dt>
                  <dd class="v"><a :href="telHref(entity.attributes.phone)" class="fact-link" data-contact-action="phone" @click="trackContact('phone')">{{ entity.attributes.phone }}</a><button type="button" class="fact-copy" @click="copyText(entity.attributes.phone!, 'số điện thoại')" aria-label="Sao chép số điện thoại" title="Sao chép"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button></dd>
                </div>
                <div v-if="entity.attributes?.address" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="home" aria-hidden="true" /><span>{{ ss('labels.detail.fact_address', 'Địa chỉ') }}</span></dt>
                  <dd class="v">{{ entity.attributes.address }}<button type="button" class="fact-copy" @click="copyText(entity.attributes.address!, 'địa chỉ')" aria-label="Sao chép địa chỉ" title="Sao chép"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button></dd>
                </div>
                <div v-if="entity.attributes?.coords_approximate && hasCoords" class="fact fact-approx">
                  <dt class="k"><IconLine class="fact-ic" name="pin" aria-hidden="true" /><span>{{ ss('labels.detail.fact_location', 'Vị trí') }}</span></dt>
                  <dd class="v">{{ ss('labels.detail.coords_approximate', 'Tọa độ ước lượng theo trung tâm xã, phường') }}</dd>
                </div>
                <div v-if="entity.attributes?.website" class="fact">
                  <dt class="k"><IconLine class="fact-ic" name="globe" aria-hidden="true" /><span>{{ ss('labels.detail.fact_website', 'Website') }}</span></dt>
                  <dd class="v"><a :href="safeUrl(entity.attributes.website)" target="_blank" rel="noopener nofollow" class="fact-link website-link" data-contact-action="website" @click="trackContact('website')">{{ entity.attributes?.website?.replace(/^https?:\/\//, '') }}</a></dd>
                </div>
              </dl>
            </section>

            <section v-if="featureFactRows.length" class="fact-group">
              <h3 class="fg-label">Đặc điểm</h3>
              <dl>
                <div v-for="row in featureFactRows" :key="row.label" class="fact">
                  <dt class="k"><IconLine class="fact-ic" :name="row.icon" aria-hidden="true" /><span>{{ row.label }}</span></dt>
                  <dd class="v">{{ row.value }}</dd>
                </div>
              </dl>
            </section>
          </div>
        </div>

        <NuxtErrorBoundary>
          <ClientOnly>
            <LazyAIBestTime v-if="ff('ai_best_time') && !entity.season?.months && !atAGlanceBestTime" :entity-id="id" :entity-name="entity.name" />
          </ClientOnly>
        </NuxtErrorBoundary>

        <div class="detail-trust-region" data-detail-region="trust" data-entity-trust-panel>
          <p class="entity-byline sr-only"><IconLine name="user" /> {{ bylineText }} · <strong>Ban biên tập Vĩnh Long 360</strong> · <NuxtLink to="/gioi-thieu#ban-bien-tap" tabindex="-1">phương pháp biên tập</NuxtLink></p>
          <p v-if="trustSourceTitle" class="sr-only">{{ trustSourceTitle }}</p>

          <button
            v-if="trustVisible"
            type="button"
            tabindex="-1"
            class="trust-open sr-only"
            data-action="open-source-trust"
            aria-haspopup="dialog"
            :aria-expanded="trustDrawerOpen"
            @click="trustDrawerOpen = true"
          >
            Xem nguồn và cách đánh giá
          </button>

          <NuxtLink
            :to="reportUrl"
            :class="['quality-report', { 'sr-only': trustVisible }]"
            :tabindex="trustVisible ? -1 : undefined"
            data-report-action
          >
            Góp ý chỉnh sửa
          </NuxtLink>

          <LazySourceTrustDrawer
            v-if="trustDrawerOpen"
            :open="trustDrawerOpen"
            :source-tier="trustTier"
            :source-title="trustSourceTitle"
            :source-url="trustSourceUrl"
            :verified-at="trustVerifiedAt"
            :updated-at="trustUpdatedAt"
            :freshness-status="trustFreshnessStatus"
            :community-context="trustCommunityContext"
            :conflicts="trustConflicts"
            @close="trustDrawerOpen = false"
            @report="reportTrustIssue"
          />
        </div>
      </aside>

      <article class="detail-main" data-detail-region="narrative" aria-label="Thông tin chi tiết">
        <!-- Dải thông tin nhanh (chỉ hiện trường có dữ liệu thực) -->
        <div v-if="hasAtAGlanceFacts" class="detail-at-a-glance" role="region" aria-label="Thông tin nhanh">
          <div v-if="atAGlanceHours" class="dc-field-fact">
            <IconLine name="clock" aria-hidden="true" />
            <span><strong>Giờ mở cửa:</strong> {{ atAGlanceHours }}</span>
          </div>
          <div v-if="atAGlanceFee" class="dc-field-fact">
            <IconLine name="ticket" aria-hidden="true" />
            <span><strong>Vé tham quan:</strong> {{ atAGlanceFee }}</span>
          </div>
          <div v-if="atAGlanceBestTime && !entity.season?.months" class="dc-field-fact">
            <IconLine name="sun" aria-hidden="true" />
            <span><strong>Thời điểm đẹp:</strong> {{ atAGlanceBestTime }}</span>
          </div>
        </div>

        <p class="lead">
          {{ entitySummaryText }}
        </p>

        <!-- Mô tả chi tiết -->
        <div v-if="descriptionSections.length" class="entity-description" :class="{ 'rich-desc': hasRichDescription }">
          <div id="desc-content" class="desc-content" :class="{ expanded: descExpanded || !isDescCollapsible }">
            <template v-for="(section, si) in descriptionSections" :key="si">
              <h2 v-if="section.level === 2" class="desc-heading">{{ section.heading }}</h2>
              <h3 v-else-if="section.level === 3" class="desc-subheading">{{ section.heading }}</h3>
              <p v-for="(para, pi) in section.paragraphs" :key="`${si}-${pi}`">{{ para }}</p>
              <figure
                v-for="fig in inlineFiguresForSection(si)"
                :key="fig.disclosureId"
                class="desc-inline-figure"
                data-inline-editorial-figure
                :aria-describedby="fig.disclosureId"
              >
                <button
                  type="button"
                  class="desc-inline-figure__trigger"
                  :aria-label="`Xem ảnh lớn: ${fig.caption}`"
                  @click="openCoverLightbox(fig.galleryIndex)"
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
          <button type="button" v-if="isDescCollapsible" class="desc-toggle" :aria-expanded="descExpanded" aria-controls="desc-content" @click="descExpanded = !descExpanded">
            <span class="desc-toggle-icon" :class="{ rotated: descExpanded }">
              <IconLine name="chevron-down" aria-hidden="true" />
            </span>
            {{ descExpanded ? ss('labels.detail.desc_collapse', 'Thu gọn') : ss('labels.detail.desc_expand', 'Đọc thêm') }}
          </button>
        </div>

        <!-- Extra content sections from attributes -->
        <div v-if="extraContentSections.length" class="extra-content">
          <div v-for="sec in extraContentSections" :key="sec.title" class="extra-section">
            <h2 class="section-subtitle"><IconLine :name="sec.icon" aria-hidden="true" /> {{ sec.title }}</h2>
            <p>{{ sec.text }}</p>
          </div>
        </div>

        <!-- Key historical and archival facts -->
        <section v-if="entityKeyFacts.length" class="detail-key-facts reveal" aria-labelledby="key-facts-heading">
          <h2 id="key-facts-heading" class="section-subtitle">
            <IconLine name="landmark" aria-hidden="true" /> Tư liệu và dấu mốc lịch sử
          </h2>
          <ul class="key-facts-list">
            <li v-for="(fact, fi) in entityKeyFacts" :key="fi" class="key-fact-item">
              <span class="key-fact-marker" aria-hidden="true">
                <IconLine name="shield-check" />
              </span>
              <span class="key-fact-text">{{ fact }}</span>
            </li>
          </ul>
        </section>

        <section v-if="sourceCitations.length" class="detail-key-facts detail-source-citations reveal" aria-labelledby="source-citations-heading">
          <h2 id="source-citations-heading" class="section-subtitle">
            <IconLine name="file-text" aria-hidden="true" /> Nguồn dẫn và tư liệu
          </h2>
          <ul class="key-facts-list">
            <li v-for="(cit, ci) in sourceCitations" :key="ci" class="key-fact-item">
              <span class="key-fact-marker" aria-hidden="true"><IconLine name="shield-check" /></span>
              <a v-if="cit.url" :href="cit.url" target="_blank" rel="noopener noreferrer" class="fact-link key-fact-text">{{ cit.title }}</a>
              <span v-else class="key-fact-text">{{ cit.title }}</span>
            </li>
          </ul>
        </section>

        <!-- Know Before You Go -->
        <KnowBeforeYouGo
          v-if="entity.attributes"
          :attributes="entity.attributes"
          :entity-type="entity.type"
          :source-tier="trustTier"
          :freshness-status="trustFreshnessStatus"
          :updated-label="trustUpdatedLabel"
        />

        <!-- Food specialties (dish/product only) -->
        <DetailFoodSpecialties :entity="entity" />

        <!-- Month strip -->
        <div v-if="entity.season?.months" class="season-block reveal">
          <h2 class="section-subtitle">{{ ss('labels.detail.season_heading', 'Mùa vụ') }}</h2>
          <div class="month-strip" role="group" aria-label="Lịch mùa vụ theo tháng">
            <span
              v-for="m in 12"
              :key="m"
              :class="['ms-cell', { on: entity.season?.months?.includes(m), peak: entity.season?.peak?.includes(m) }]"
              :aria-label="`Tháng ${m}${entity.season?.peak?.includes(m) ? ': rộ nhất' : entity.season?.months?.includes(m) ? ': có mùa' : ''}`"
            >T{{ m }}</span>
          </div>
          <div class="ms-legend">
            <span class="ms-cell on ms-legend-swatch"></span> {{ ss('labels.detail.season_legend_in', 'Có mùa') }}
            <span class="ms-cell on peak ms-legend-swatch"></span> {{ ss('labels.detail.season_legend_peak', 'Rộ nhất') }}
          </div>
          <p v-if="entitySeasonNote" class="season-note">{{ entitySeasonNote }}</p>
          <p v-if="entityPeakEvent" class="season-note peak-event"><IconLine name="calendar" aria-hidden="true" /> {{ entityPeakEvent }}</p>
        </div>

        <!-- Nearby entities (fallback when smart pairing has no stops) -->
        <NuxtErrorBoundary>
          <NearbyEntities v-if="entity.place_area && ff('nearby') && !smartPairingStops.length" :entity-id="id" :entity-type="entity.type" :area="entity.place_area" />
        </NuxtErrorBoundary>

        <!-- Community Reviews -->
        <NuxtErrorBoundary>
          <ClientOnly>
            <LazyEntityReviews v-if="ff('reviews')" :entity-id="id" :entity-name="entity.name" />
            <template #fallback><div class="detail-skeleton"><div class="sk-title"></div><div class="sk-line w80"></div><div class="sk-line w60"></div></div></template>
          </ClientOnly>
        </NuxtErrorBoundary>

        <!-- Community Feed -->
        <NuxtErrorBoundary>
          <ClientOnly>
            <LazyEntityFeed :entity-id="id" :entity-name="entity.name" />
            <template #fallback><div class="detail-skeleton"><div class="sk-title"></div><div class="sk-line w90"></div><div class="sk-line w70"></div></div></template>
          </ClientOnly>
        </NuxtErrorBoundary>

        <!-- AI Travel Tips -->
        <NuxtErrorBoundary>
          <ClientOnly>
            <LazyAITravelTips v-if="entity && ff('ai_tips')" :entity-id="id" :entity-name="entity.name" />
            <template #fallback><div class="detail-skeleton"><div class="sk-title"></div><div class="sk-line w80"></div></div></template>
          </ClientOnly>
        </NuxtErrorBoundary>

        <!-- Điểm dừng thuận đường: gợi ý điểm dừng liền kề thuận đường -->
        <section v-if="smartPairingStops.length" class="smart-pairing-block" aria-labelledby="smart-pairing-heading">
          <div class="smart-pairing-head">
            <div>
              <h2 id="smart-pairing-heading">Điểm dừng gần đây</h2>
              <p class="smart-pairing-sub">Gợi ý điểm liền kề để ghép cùng chuyến đi.</p>
            </div>
            <NuxtLink :to="planAddUrl" class="smart-pairing-cta">
              <IconLine name="route" aria-hidden="true" /> Ghép lịch trình
            </NuxtLink>
          </div>
          <div class="smart-pairing-grid">
            <NuxtLink v-for="stop in smartPairingStops" :key="stop.id" :to="entityPath(stop.id)" class="smart-pair-card">
              <span class="smart-pair-thumb">
                <NuxtImg v-if="stop.thumbUrl && isRemoteUrl(stop.thumbUrl)" :src="stop.thumbUrl" :alt="stop.name" width="64" height="64" sizes="64px" loading="lazy" decoding="async" />
                <img v-else-if="stop.thumbUrl" :src="stop.thumbUrl" :alt="stop.name" width="64" height="64" sizes="64px" loading="lazy" decoding="async" />
                <span v-else class="smart-pair-placeholder" aria-hidden="true" :style="{ backgroundImage: generateCategoryPlaceholder(stop.id, stop.cat) }">
                  <span class="smart-pair-glyph" v-html="generateCategoryIcon(stop.cat)"></span>
                </span>
              </span>
              <span class="smart-pair-body">
                <span class="smart-pair-meta">
                  <span class="smart-pair-type">{{ stop.typeLabel }}</span>
                  <span v-if="stop.distanceKm !== null" class="smart-pair-dist">{{ stop.distanceKm }} km</span>
                </span>
                <strong class="smart-pair-title">{{ stop.name }}</strong>
                <span v-if="stop.placeName" class="smart-pair-place">{{ stop.placeName }}</span>
              </span>
            </NuxtLink>
          </div>
        </section>

        <!-- AI Recommendations (shown only when pairing/relationships are sparse) -->
        <NuxtErrorBoundary>
          <ClientOnly>
            <LazySmartRecommendations v-if="!smartPairingStops.length && !(entity.relationships?.length)" context="entity" :entity-id="id" :title="ss('labels.detail.recommendations_title', 'Gợi ý liên quan')" :limit="4" />
            <template #fallback><div class="detail-skeleton"><div class="sk-grid"><div class="sk-card"></div><div class="sk-card"></div><div class="sk-card"></div><div class="sk-card"></div></div></div></template>
          </ClientOnly>
        </NuxtErrorBoundary>

        <!-- Relationships belong after the full narrative and recommendation flow. -->
        <DetailRelationships
          data-detail-region="related"
          :entity-id="id"
          :initial-relationships="entity?.relationships"
          :initial-total="entity?.relationship_total"
        />
      </article>

    </div>

    <!-- Mobile Sticky CTA Bar — thumb-zone reachability on mobile -->
    <nav class="sticky-cta-bar" aria-label="Thao tác nhanh địa điểm">
      <a
        v-if="entity.attributes?.phone"
        :href="telHref(entity.attributes.phone)"
        class="scta-phone"
        data-color-role="action-primary"
        data-contact-action="phone"
        :aria-label="`Gọi ${entity.name}`"
        @click="trackContact('phone')"
      >
        <IconLine name="phone" aria-hidden="true" /> Gọi điện
      </a>
      <a
        v-if="zaloLink"
        :href="zaloLink"
        target="_blank"
        rel="noopener noreferrer nofollow"
        class="scta-zalo"
        data-contact-action="zalo"
        :aria-label="`Nhắn Zalo ${entity.name}`"
        @click="trackContact('zalo')"
      >
        <IconLine name="message" aria-hidden="true" /> Zalo
      </a>
      <NuxtLink
        v-if="hasCoords"
        :to="mapUrl"
        class="scta-map"
        data-contact-action="map"
        :aria-label="`Chỉ đường tới ${entity.name}`"
        @click="trackContact('map')"
      >
        <IconLine name="map" aria-hidden="true" /> Chỉ đường
      </NuxtLink>
      <NuxtLink
        v-if="!entity.attributes?.phone && !zaloLink && !hasCoords"
        :to="planAddUrl"
        class="scta-plan"
        data-color-role="action-primary"
        :aria-label="`Thêm ${entity.name} vào lịch trình`"
      >
        <IconLine name="clipboard-list" aria-hidden="true" /> Thêm lịch trình
      </NuxtLink>
    </nav>

  </section>
  <section v-else-if="detailFetchResolution?.kind === 'not_found'" class="page">
    <EmptyState :heading-level="1" title="Không tìm thấy địa điểm này" message="Nội dung có thể đã được di chuyển hoặc đường dẫn chưa đúng. Vui lòng tìm kiếm lại hoặc khám phá các điểm đến khác.">
      <template #actions>
        <NuxtLink to="/du-lich" class="btn btn-primary">Khám phá điểm đến</NuxtLink>
        <button type="button" class="btn btn-ghost" @click="goBack">Quay lại</button>
      </template>
    </EmptyState>
  </section>
  <section v-else-if="detailFetchResolution?.kind === 'hidden'" class="page">
    <EmptyState :heading-level="1" title="Nội dung chưa công khai" message="Nội dung này hiện chưa hiển thị công khai. Bạn có thể quay lại kết quả trước đó hoặc khám phá nội dung khác.">
      <template #actions>
        <button type="button" class="btn btn-primary" @click="goBack">Quay lại</button>
        <NuxtLink to="/du-lich" class="btn btn-ghost">Khám phá điểm đến</NuxtLink>
      </template>
    </EmptyState>
  </section>
  <section v-else class="page detail-recovery-page">
    <PageState
      :state="entityStatus === 'idle' || entityStatus === 'pending'
        ? { kind: 'loading' }
        : { kind: 'error', retry: { label: 'Thử lại' } }"
      title="Không thể tải dữ liệu"
      :retry="entityStatus === 'idle' || entityStatus === 'pending' ? undefined : refreshEntity"
    />
    <nav class="detail-recovery-links" aria-label="Điều hướng khôi phục">
      <button type="button" class="btn btn-ghost" @click="goBack">Quay lại kết quả trước</button>
      <NuxtLink to="/du-lich" class="btn btn-outline">Khám phá điểm đến</NuxtLink>
    </nav>
  </section>
</template>

<script setup lang="ts">
import { ocopBadgeLabel } from '~/utils/ocop'
import type { Entity } from '~/types'
import type { ImageDescriptor } from '~/types/image'
import { TYPE_META, AREA_META } from '~/composables/useConstants'
import { seasonText } from '~/composables/useSeason'
import { generateCategoryPlaceholder, generateCategoryIcon } from '~/composables/useCategoryPlaceholder'
import { trackContactView, type ContactAction } from '~/composables/useContactBeacon'
import { adminUnitCrumb, withAdminUnitBreadcrumb } from '~/utils/adminUnit'
import { aiDisclosure } from '~/utils/aiDisclosure'
import { currentGalleryDescriptors, type GalleryDescriptorCarrier } from '~/utils/entityGallery'
import { describeEntityImages, parseGalleryDescriptor } from '~/utils/imageDescriptors'
import { mapInlineEditorialFigures } from '~/utils/inlineEditorialFigures'
import { sanitizeDisplayProse } from '~/composables/useEntityStory'
import { stripBulkyEntityFields, trimSeasonEntity } from '~/utils/ssrPayloadTrim'
import { resolveDetailAction, resolveDetailFetchError, parseDescriptionSections, type DetailFetchResolution, type DescSection } from '~/utils/detailExperience'
import { resolveFreshnessStatus, resolveRegionalAccent, resolveSourceTier } from '~/utils/regionalColor'
import ActionDock from '~/components/public/ActionDock.vue'
import PageState from '~/components/public/PageState.vue'
import { useDetailHeroTransition } from '~/composables/useDetailHeroTransition'

interface LaunchEntityCarrier extends Entity {
  readonly __launchGeneration: number
  readonly __launchRequestId: string
}

interface GalleryResponse {
  readonly images: unknown[]
}

interface DetailGalleryCarrier extends GalleryDescriptorCarrier {
  readonly failed: boolean
}

useReveal()
const { progress, isCssDriven } = useScrollProgress({ cssDriven: true })
const { enabled: ff } = useFeature()
const { get: ss } = useSiteSettings()

const route = useRoute()
const router = useRouter()
const id = computed(() => normalizeRouteParam(route.params.id))
const encodedId = computed(() => encodePathId(id.value))
const detailOnline = ref(true)
const launchSafety = useLaunchSafety()
const entityLaunchGeneration = createLaunchGenerationGuard(() => launchSafety.resetForNavigation())
entityLaunchGeneration.initialize()

// Client-side route reuse must not carry a previous entity's launch evidence
// into the next request before its own carrier has been checked. Watch the raw
// target as well as the id so query, slash, and encoding aliases cannot reuse
// a positive decision (including an A -> B -> A route sequence).
watch(() => route.fullPath, (next, previous) => {
  if (previous !== undefined && next !== previous) entityLaunchGeneration.begin()
}, { flush: 'sync' })

onUnmounted(() => {
  window.removeEventListener('online', updateDetailConnectivity)
  window.removeEventListener('offline', updateDetailConnectivity)
})

const { user, isLoggedIn } = useAuth()
const journeyThread = useJourneyThread({
  ownerScope: () => isLoggedIn.value ? String(user.value?.id || 'authenticated') : 'guest',
})
const journeyOwner = computed(() => isLoggedIn.value ? String(user.value?.id || 'authenticated') : 'guest')
const { show: _showToast } = useToast()

async function copyText(text: string, label: string) {
  try {
    await navigator.clipboard.writeText(text)
    _showToast(`Đã sao chép ${label}`, 'success')
  } catch {
    _showToast('Không thể sao chép', 'error')
  }
}


const { track: trackRecent } = useRecentlyViewed()
const { trackEntityView } = useUserEvents()

function trackCurrentEntity() {
  if (!entity.value) return
  trackRecent(entity.value)
  trackEntityView(entity.value, 'entity')
}

function advanceDetailJourney() {
  const restored = journeyThread.restore()
  journeyThread.pushIntent('explore', { currentPath: route.fullPath, returnPath: restored?.returnPath || '/du-lich' })
}

function updateDetailConnectivity() {
  if (!import.meta.client) return
  detailOnline.value = navigator.onLine
}

watch(journeyOwner, advanceDetailJourney)

onMounted(async () => {
  updateDetailConnectivity()
  window.addEventListener('online', updateDetailConnectivity)
  window.addEventListener('offline', updateDetailConnectivity)
  advanceDetailJourney()
  await revealHeroImageAfterUpdate()
  trackCurrentEntity()
})

const goBack = () => goBackOr(journeyThread.returnPath.value || '/du-lich')

type JsonLdPayload = Record<string, unknown> | Record<string, unknown>[]

const DETAIL_STRIP_KEYS = ['raw_source', 'provenance', 'reviews', 'faq', 'faqs', 'gallery', 'tags', 'related', 'nearby'] as const

function trimDetailEntity(raw: Entity): Entity {
  const out = { ...(raw as unknown as Record<string, unknown>) }
  for (const key of DETAIL_STRIP_KEYS) delete out[key]
  if (Array.isArray(out.image_descriptors) && out.image_descriptors.length > 0) Reflect.deleteProperty(out, 'images')
  return out as unknown as Entity
}

const [
  { data: entity, error: fetchError, status: entityStatus, refresh: refreshEntityData },
  { data: galleryCarrier, refresh: refreshGalleryData },
  { data: backendJsonLd },
] = await Promise.all([
  useAsyncData(
    computed(() => `entity-${id.value}`),
    async () => {
      const generation = entityLaunchGeneration.current()
      const requestId = id.value
      const carrier = trimDetailEntity(await apiFetch<Entity>(`/api/entities/${encodedId.value}`))
      return { ...carrier, __launchGeneration: generation, __launchRequestId: requestId } satisfies LaunchEntityCarrier
    },
    { watch: [id, () => route.fullPath], deep: false }
  ),
  useAsyncData(
    computed(() => `entity-gallery-${id.value}`),
    async (): Promise<DetailGalleryCarrier> => {
      const requestId = id.value
      try {
        const response = await apiFetch<GalleryResponse>(`/api/entities/${encodedId.value}/gallery`)
        if (!response || !Array.isArray(response.images)) return { requestId, descriptors: [], failed: true }
        const descriptors = response.images.flatMap((raw) => {
          const descriptor = parseGalleryDescriptor(raw)
          return descriptor && descriptor.source_class !== 'user-uploaded' ? [descriptor] : []
        })
        return { requestId, descriptors, failed: false }
      } catch { return { requestId, descriptors: [], failed: true } }
    },
    { watch: [id], deep: false },
  ),
  useAsyncData(
    computed(() => `entity-jsonld-${id.value}`),
    () => apiFetch<JsonLdPayload>(`/seo/jsonld/${encodedId.value}`).catch(() => null),
    { watch: [id], deep: false }
  ),
])

const galleryDescriptors = computed(() => currentGalleryDescriptors(galleryCarrier.value, id.value))
const galleryPartial = computed(() => galleryCarrier.value?.requestId === id.value && galleryCarrier.value.failed)

const { data: nearbyPairingRes } = await useAsyncData(
  computed(() => `smart-pair-${id.value}`),
  async () => {
    const area = entity.value?.place_area
    if (!area) return []
    const res = await apiFetch<{ entities?: Entity[] }>(`/api/entities?area=${encodeURIComponent(area)}&limit=24`).catch(() => null)
    return (res?.entities || [])
      .map(item => trimSeasonEntity(stripBulkyEntityFields(item)))
      .map(item => ({ id: item.id, name: item.name, type: item.type, place_name: item.place_name || '', coordinates: item.coordinates || null, thumbUrl: describeEntityImages(item)[0]?.url || null }))
  },
  { watch: [id], deep: false },
)

async function refreshGallery() {
  await refreshGalleryData()
}

async function refreshEntity() {
  entityLaunchGeneration.begin()
  await refreshEntityData()
}

async function refineCurrentEntityLaunchDecision() {
  if (entityStatus.value === 'idle' || entityStatus.value === 'pending') return
  if (entity.value && !entityLaunchGeneration.isCurrent(entity.value.__launchGeneration)) {
    launchSafety.resetForNavigation()
    return
  }
  if (entity.value && entity.value.__launchRequestId !== id.value) {
    launchSafety.resetForNavigation()
    return
  }
  if (entity.value && entity.value.id !== id.value) {
    await launchSafety.refineEntityPolicy({ carrier: null, expectedKind: 'entity', canonicalPath: '' })
    return
  }
  await launchSafety.refineEntityPolicy({
    carrier: entityStatus.value === 'error' || fetchError.value ? null : entity.value,
    expectedKind: 'entity',
    canonicalPath: entity.value ? entityPath(entity.value.id) : '',
  })
}

await refineCurrentEntityLaunchDecision()
watch(
  [entity, entityStatus, fetchError],
  () => { void refineCurrentEntityLaunchDecision() },
  { flush: 'post' },
)

// SSR: throw 404 (or 301 redirect when an archived duplicate points to a canonical entity).
// Client-side: show error state in-page (fetchError ref drives the template).
const archivedCanonicalRedirectId = computed(() => {
  const err = fetchError.value as { data?: { canonical_id?: unknown } } | null
  const raw = err?.data?.canonical_id
  return typeof raw === 'string' && raw.trim() && raw.trim() !== id.value ? raw.trim() : ''
})

if (archivedCanonicalRedirectId.value) {
  await navigateTo(entityPath(archivedCanonicalRedirectId.value), { redirectCode: 301, replace: true })
}

const detailFetchResolution = computed<DetailFetchResolution | null>(() => (
  fetchError.value ? resolveDetailFetchError(fetchError.value) : null
))

if (import.meta.server && detailFetchResolution.value?.kind === 'not_found') {
  throw createError({ statusCode: 404, statusMessage: 'Không tìm thấy nội dung' })
}

watch(() => entity.value?.id, () => trackCurrentEntity())

const typeMeta = computed(() => {
  if (!entity.value) return { icon: 'pin', label: '', cat: 'place' }
  return TYPE_META[entity.value.type] || { icon: 'pin', label: entity.value.type || 'Địa điểm', cat: 'place' }
})

const detailMaterialAccent = computed(() => resolveRegionalAccent(entity.value?.type))

const areaName = computed(() => {
  const area = entity.value ? getEntityArea(entity.value) : ''
  const localized = AREA_META[area]?.name || ''
  return localized || area || ''
})

const PRESS_IMAGE_TYPES = new Set(['documentary', 'journalistic', 'official', 'press'])

function withPressAttribution(descriptor: ImageDescriptor): ImageDescriptor {
  const attrs = entity.value?.attributes
  if (descriptor.disclosure_key === 'entity-ai' && attrs?.image_author && attrs?.image_source && PRESS_IMAGE_TYPES.has(String(attrs.image_type || '').toLowerCase())) {
    return { ...descriptor, short_label: 'Ảnh tư liệu', full_disclosure: `Ảnh tư liệu: ${attrs.image_author} (${attrs.image_source}).` }
  }
  return descriptor
}

const entityImageDescriptors = computed<ImageDescriptor[]>(() => {
  const base = galleryDescriptors.value?.length
    ? [...galleryDescriptors.value]
    : describeEntityImages(entity.value || {})
  const list = base.length ? base : [createPlaceholderDescriptor()]
  return list.map((descriptor, index) => (index === 0 ? withPressAttribution(descriptor) : descriptor))
})

function createPlaceholderDescriptor(): Readonly<ImageDescriptor> {
  const name = entity.value?.name || 'Địa điểm'
  return Object.freeze({
    url: null,
    alt: `${name}: chưa có ảnh riêng`,
    source_class: 'placeholder',
    source_kind: 'generated-placeholder',
    disclosure_key: 'entity-placeholder',
    short_label: aiDisclosure.placeholder.short_label,
    full_disclosure: aiDisclosure.placeholder.full_disclosure,
    credit: null,
    source_url: null,
    width: null,
    height: null,
  })
}

const heroDescriptor = computed(() => entityImageDescriptors.value[0] || createPlaceholderDescriptor())
const heroDisplayDescriptor = computed<ImageDescriptor>(() => heroDescriptor.value)
const heroImageIdentity = computed(() => `${id.value}:${heroDescriptor.value.url || 'placeholder'}`)
const hasEntityImages = computed(() => (
  entityImageDescriptors.value.some(descriptor => descriptor.url !== null)
))
const hasEntityGallery = computed(() => (
  hasEntityImages.value && entityImageDescriptors.value.length !== 1
))

const coverImage = computed(() => heroDescriptor.value.url || '')

const {
  heroLoaded,
  heroImage,
  revealHeroImage,
  revealHeroImageAfterUpdate,
} = useDetailHeroTransition({
  router,
  route,
  heroImageIdentity,
})

function sanitizeDisclosureIdToken(value: unknown): string {
  const raw = String(value ?? '').trim()
  if (!raw) return 'entity'
  return encodeURIComponent(raw).replace(/%/g, '_').replace(/[^A-Za-z0-9_-]+/g, '-') || 'entity'
}

const disclosureEntityId = computed(() => sanitizeDisclosureIdToken(entity.value?.id || id.value))
const heroDisclosureId = computed(() => `entity-image-disclosure-${disclosureEntityId.value}-hero`)
// No-photo "phù sa" hero: per-entity hash-seeded gradient (same system as EntityCard),
// promoted to full-bleed hero scale. Replaces the flat shared /img/cat/*.jpg fallback.
const heroPlaceholderBg = computed(() =>
  entity.value ? generateCategoryPlaceholder(entity.value.id, typeMeta.value.cat) : '')
// Oversized off-centre category motif glyph (same watermark system as EntityHeroPlaceholder)
// so the no-photo hero reads as an intentional editorial cover, not a bare gradient.
const heroMotifSvg = computed(() => generateCategoryIcon(typeMeta.value.cat))

const smartPairingStops = computed(() => {
  if (!entity.value) return []
  const nearbyList = nearbyPairingRes.value || []
  const nearbyMap = new Map(nearbyList.map(item => [item.id, item]))
  const baseCoords = normalizeCoords(entity.value.coordinates)
  const seen = new Set<string>([entity.value.id])
  const out: Array<{ id: string; name: string; typeLabel: string; cat: string; placeName: string; thumbUrl: string | null; distanceKm: number | null }> = []
  const distTo = (coords: unknown, rawKm?: number) => {
    if (typeof rawKm === 'number' && Number.isFinite(rawKm)) return Math.round(rawKm * 10) / 10
    const pt = baseCoords && coords ? normalizeCoords(coords as Parameters<typeof normalizeCoords>[0]) : null
    if (!baseCoords || !pt) return null
    const toRad = (deg: number) => (deg * Math.PI) / 180
    const s = Math.sin(toRad(pt[0] - baseCoords[0]) / 2) ** 2 + Math.cos(toRad(baseCoords[0])) * Math.cos(toRad(pt[0])) * Math.sin(toRad(pt[1] - baseCoords[1]) / 2) ** 2
    return Math.round(2 * 6371 * Math.asin(Math.sqrt(s)) * 10) / 10
  }
  const pushStop = (item: { id: string; name: string; type?: string; placeName?: string; thumbUrl?: string | null; distanceKm?: number | null }) => {
    if (!item.id || !item.name || seen.has(item.id) || out.length >= 4) return
    seen.add(item.id)
    const meta = (item.type && TYPE_META[item.type]) || { icon: 'pin', label: 'Địa điểm', cat: 'place' }
    out.push({ id: item.id, name: item.name, typeLabel: meta.label, cat: meta.cat || 'place', placeName: item.placeName || '', thumbUrl: item.thumbUrl || null, distanceKm: item.distanceKm ?? null })
  }
  for (const rel of entity.value.relationships || []) {
    if (out.length >= 4) break
    const otherId = rel.other_id ?? (rel.source_id === entity.value.id ? rel.target_id : rel.source_id)
    if (!otherId || seen.has(otherId) || (rel.rel_type === 'near' && (typeof rel.distance_km !== 'number' || rel.distance_km > 50))) continue
    const enriched = nearbyMap.get(otherId)
    pushStop({ id: otherId, name: rel.other_name || enriched?.name || '', type: rel.other_type || enriched?.type, placeName: enriched?.place_name || '', thumbUrl: enriched?.thumbUrl || null, distanceKm: distTo(enriched?.coordinates, rel.distance_km) })
  }
  for (const cand of [...nearbyList].filter(item => !seen.has(item.id)).sort((a, b) => Number(b.type !== entity.value?.type) - Number(a.type !== entity.value?.type))) {
    if (out.length >= 4) break
    pushStop({ id: cand.id, name: cand.name, type: cand.type, placeName: cand.place_name, thumbUrl: cand.thumbUrl, distanceKm: distTo(cand.coordinates) })
  }
  return out
})
const atAGlanceHours = computed(() => entity.value?.attributes?.hours || '')
const atAGlanceFee = computed(() => entity.value?.attributes?.admission || entity.value?.attributes?.fee || '')
const atAGlanceBestTime = computed(() => entity.value?.attributes?.best_time || seasonLabel.value || '')
const hasAtAGlanceFacts = computed(() => Boolean(
  atAGlanceHours.value || atAGlanceFee.value || (atAGlanceBestTime.value && !entity.value?.season?.months),
))
const coverLightboxRef = ref<{ open: (idx?: number) => void } | null>(null)
function openCoverLightbox(idx = 0) {
  coverLightboxRef.value?.open(idx)
}

const TYPE_BREADCRUMB: Record<string, string> = {
  product: '/san-pham', drink: '/san-pham',
  experience: '/du-lich', attraction: '/du-lich', nature: '/du-lich', history: '/du-lich',
  dish: '/du-lich', restaurant: '/am-thuc', cafe: '/am-thuc',
  craft_village: '/du-lich', accommodation: '/luu-tru',
  event: '/le-hoi', organization: '/danh-ba', facility: '/danh-ba',
  person: '/du-lich', place: '/danh-ba',
}
const typeBreadcrumbUrl = computed(() => {
  const type = entity.value?.type
  return type ? (TYPE_BREADCRUMB[type] || '/du-lich') : '/du-lich'
})

// §1.6: breadcrumb đi qua xã/phường (đơn vị hành chính thật) chứ không qua `area`.
// Thiếu placeId, hoặc placeId trỏ tới id không tồn tại (backend không gắn được
// place_name) → null = bỏ hẳn mắt xích, không bịa địa bàn.
const adminUnitBreadcrumb = computed(() => adminUnitCrumb(entity.value))

const seasonLabel = computed(() => seasonText(entity.value?.season))

const entitySummaryText = computed(() => sanitizeDisplayProse(entity.value?.summary || ''))
const entityKeyFacts = computed(() => (entity.value?.attributes?.key_facts || []).map((f: unknown) => sanitizeDisplayProse(String(f || ''))).filter(Boolean))
const entitySeasonNote = computed(() => sanitizeDisplayProse(String(entity.value?.attributes?.season_note || '')))
const entityPeakEvent = computed(() => sanitizeDisplayProse(String(entity.value?.attributes?.peak_event || '')))

const descriptionSections = computed<DescSection[]>(() =>
  parseDescriptionSections(entity.value?.description, entity.value?.summary))
const hasRichDescription = computed(() => descriptionSections.value.some(s => s.level > 0))
const totalDescParagraphs = computed(() => descriptionSections.value.reduce((n, s) => n + s.paragraphs.length + (s.heading ? 1 : 0), 0))
const isDescCollapsible = computed(() => totalDescParagraphs.value > 5 && !hasRichDescription.value)

const inlineFiguresMap = computed(() => mapInlineEditorialFigures(
  entityImageDescriptors.value,
  descriptionSections.value.length,
  disclosureEntityId.value,
  { skipCover: true },
))
function inlineFiguresForSection(sectionIdx: number) {
  return inlineFiguresMap.value.get(sectionIdx) || []
}

const descExpanded = ref(false)

const heroPhotoCaption = computed(() => {
  const cap = sanitizeDisplayProse(String(entity.value?.attributes?.image_caption || '').trim())
  if (!cap || cap === entity.value?.name || cap === entity.value?.summary) return ''
  return cap
})

const sourceCitations = computed(() =>
  parseSourceCitations(entity.value?.attributes?.source_citations, safeUrl))

const extraContentSections = computed(() =>
  buildDetailExtraSections(entity.value?.attributes))

// GĐ13.2: link Zalo từ attributes.zalo (số hoặc URL). KHÔNG đặt hàng — chỉ liên hệ.
const zaloLink = computed(() => {
  const z = entity.value?.attributes?.zalo
  if (!z) return ''
  return String(z).startsWith('http') ? safeUrl(z) : `https://zalo.me/${String(z).replace(/\D/g, '')}`
})
const hasCoords = computed(() => !!normalizeCoords(entity.value?.coordinates))
// Link bản đồ FOCUS đúng điểm này (truyền id + toạ độ) — không ra bản đồ chung
const mapUrl = computed(() => {
  const c = normalizeCoords(entity.value?.coordinates)
  const base = `/ban-do?id=${encodeURIComponent(id.value)}`
  return c ? `${base}&lat=${c[0]}&lng=${c[1]}` : base
})
const planAddUrl = computed(() => `/tao-lich-trinh?add=${encodeURIComponent(id.value)}`)
const detailPrimaryAction = computed(() => resolveDetailAction({
  coords: normalizeCoords(entity.value?.coordinates),
  phone: entity.value?.attributes?.phone,
}, { family: 'entity', id: id.value }))

// Đo lượt bấm CTA liên hệ (contact-funnel). Fire-and-forget, KHÔNG await:
// `tel:` rời trang ngay nên beacon dùng keepalive; endpoint chết thì nút vẫn chạy.
function trackContact(action: ContactAction) {
  trackContactView(id.value, action)
}
const hasVisitFacts = computed(() => { const a = entity.value?.attributes; return !!(a?.suggested_duration || a?.transport || a?.vehicle_access || a?.parking) })
const hasContactFacts = computed(() => { const a = entity.value?.attributes; return !!(a?.phone || a?.address || (a?.coords_approximate && hasCoords.value) || a?.website) })
const featureFactRows = computed(() => {
  const a = entity.value?.attributes
  if (!a) return []
  const rows: { icon: string; label: string; value: string }[] = []
  const arch = a.architectural_style || a.architecture_style
  if (arch) rows.push({ icon: 'landmark', label: 'Kiến trúc', value: String(arch) })
  const built = a.built || a.founding_year || a.founded
  if (built) rows.push({ icon: 'calendar', label: 'Khởi dựng', value: String(built) })
  if (a.religion) rows.push({ icon: 'landmark', label: 'Tín ngưỡng', value: String(a.religion) })
  if (a.deity_worshipped) rows.push({ icon: 'shield-check', label: 'Thờ phụng', value: String(a.deity_worshipped) })
  if (a.accommodation_type) rows.push({ icon: 'home', label: 'Loại hình', value: String(a.accommodation_type) })
  if (a.star_rating) rows.push({ icon: 'star', label: 'Tiêu chuẩn', value: `${a.star_rating} sao` })
  if (a.check_in || a.check_out) rows.push({ icon: 'clock', label: 'Nhận / Trả phòng', value: [a.check_in && `Nhận: ${a.check_in}`, a.check_out && `Trả: ${a.check_out}`].filter(Boolean).join(' · ') })
  if (a.lunar_date) rows.push({ icon: 'calendar', label: 'Âm lịch', value: String(a.lunar_date) })
  if (a.date_start) rows.push({ icon: 'calendar', label: 'Thời gian', value: a.date_end && a.date_end !== a.date_start ? `${a.date_start} – ${a.date_end}` : String(a.date_start) })
  if (a.organizer) rows.push({ icon: 'users', label: 'Ban tổ chức', value: String(a.organizer) })
  if (a.role) {
    const roleVal = String(a.role).trim()
    if (roleVal && !/^[a-z0-9_]+$/i.test(roleVal)) {
      rows.push({ icon: 'user', label: 'Vai trò', value: roleVal })
    }
  }
  if (a.birth_year || a.death_year) rows.push({ icon: 'calendar', label: 'Niên biểu', value: `${a.birth_year || '?'} – ${a.death_year || 'nay'}` })
  if (a.amenities) rows.push({ icon: 'check', label: ss('labels.detail.fact_amenities', 'Tiện ích'), value: Array.isArray(a.amenities) ? a.amenities.join(', ') : String(a.amenities) })
  const priceText = a.price_range || a.price
  if (priceText) rows.push({ icon: 'tag', label: 'Mức giá', value: String(priceText) })
  return rows
})

// The trust CTA files a correction against this entry. It used to drop the
// reader into a community search, which records nothing and promises less.
const reportUrl = computed(() => correctionIntakeLink(id.value, { source: 'dia-diem' }))

const sourceFreshness = computed(() => entity.value?.source_freshness)
const trustTier = computed(() => resolveSourceTier(sourceFreshness.value?.source_tier || entity.value?.quality?.source_tier))
const trustSourceUrl = computed(() => sourceFreshness.value?.source_url || entity.value?.quality?.source_url || '')
const trustSourceTitle = computed(() => sourceFreshness.value?.source_title || entity.value?.quality?.source_title || (trustSourceUrl.value ? 'Nguồn tham khảo' : 'Chưa có nguồn công khai'))
// Bản main gộp `verified_at` vào `trustUpdatedAt`; bản NP-1 tách ra. Lấy bản TÁCH:
// §1.7 phân biệt rõ "cập nhật lúc nào" với "đã kiểm chứng thực địa" — gộp hai thứ đó
// làm một là để ngày sửa nội dung trông như bằng chứng kiểm chứng.
const trustUpdatedAt = computed(() => sourceFreshness.value?.updated_at || entity.value?.updatedAt || '')
const trustVerifiedAt = computed(() => sourceFreshness.value?.verified_at || entity.value?.quality?.verified_at || '')
const trustUpdatedLabel = computed(() => trustUpdatedAt.value ? formatDateVN(trustUpdatedAt.value) : '')
const trustFreshnessStatus = computed(() => resolveFreshnessStatus(sourceFreshness.value?.freshness_status))
const hasValidVerifiedDate = computed(() => {
  const raw = trustVerifiedAt.value.trim()
  return /^\d{4}-\d{2}-\d{2}(?:T|$)/.test(raw) && Number.isFinite(Date.parse(raw))
})
const hasSourceMark = computed(() =>
  trustTier.value !== 'unknown'
  && (trustTier.value !== 'verified' || (hasValidVerifiedDate.value && Boolean(trustSourceTitle.value.trim()) && safeUrl(trustSourceUrl.value) !== '#')),
)
const hasFreshnessLine = computed(() =>
  trustFreshnessStatus.value !== 'unknown' || Boolean(trustUpdatedAt.value),
)
const trustConflicts = computed(() => {
  const raw = entity.value?.attributes?.source_conflicts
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
      ...(typeof conflict.source_title === 'string' && conflict.source_title.trim() ? { sourceTitle: conflict.source_title.trim() } : {}),
      ...(typeof conflict.updated_at === 'string' && conflict.updated_at.trim() ? { updatedLabel: formatDateVN(conflict.updated_at) } : {}),
    }]
  })
})
const trustCommunityContext = computed(() => trustTier.value === 'community'
  ? 'Nguồn cộng đồng đã qua bước kiểm duyệt nội dung; không phải thông tin chính thức.'
  : false)
const trustVisible = computed(() => ff('trust_drawer_v1') && !!trustSourceUrl.value)
const trustDrawerOpen = ref(false)
async function reportTrustIssue() { trustDrawerOpen.value = false; await navigateTo(reportUrl.value) }
const bylineText = computed(() => sourceFreshness.value?.verified_at
  ? `Biên tập và kiểm tra trực tiếp · ${formatDateVN(sourceFreshness.value.verified_at)}`
  : 'Tổng hợp từ nguồn công khai, chưa kiểm chứng thực địa')
const ocopBadge = computed(() => ocopBadgeLabel(entity.value))
const seoDesc = computed(() => {
  const e = entity.value
  if (!e) return ''
  const raw = e.description ? e.description.split(/\n\s*\n/)[0]?.trim() || e.summary || '' : e.summary || ''
  return raw.length <= 160 ? raw : raw.slice(0, 157).replace(/\s+\S*$/, '') + '…'
})
const heroImageMeta = computed(() => buildImageMeta(heroDescriptor.value))
const canonicalTargetId = computed(() => {
  const e = entity.value
  if (!e) return ''
  const raw = e.attributes?.canonical_id || e.attributes?.duplicate_of
  return typeof raw === 'string' && raw.trim() && raw.trim() !== e.id ? raw.trim() : e.id
})

useSeoMeta({
  ogType: 'article',
  title: () => entity.value ? `${entity.value.name} (${typeMeta.value.label}) | Vĩnh Long 360` : 'Địa điểm | Vĩnh Long 360',
  description: () => seoDesc.value,
  ogTitle: () => entity.value ? `${entity.value.name} | Vĩnh Long 360` : 'Địa điểm | Vĩnh Long 360',
  ogDescription: () => seoDesc.value,
  ogUrl: () => entity.value ? entityDetailUrl(entity.value.id) : canonicalUrl('/dia-diem'),
  articleModifiedTime: () => trustUpdatedAt.value || undefined,
  twitterCard: 'summary_large_image',
  ogImage: () => heroImageMeta.value.ogImage,
  ogImageAlt: () => heroImageMeta.value.ogImageAlt,
  twitterImage: () => heroImageMeta.value.twitterImage,
  twitterImageAlt: () => heroImageMeta.value.twitterImageAlt,
})

const entityGeoMeta = computed(() => buildGeoMetaTags(
  normalizeCoords(entity.value?.coordinates),
  entity.value?.place_name || areaName.value || undefined,
))

// JSON-LD + canonical
const fallbackJsonLdScripts = computed(() => {
  if (import.meta.client && !import.meta.test) return []
  const e = entity.value
  if (!e) return []
  const graph = buildEntityDetailSchemaGraph({ entity: e, typeLabel: typeMeta.value.label, areaName: areaName.value, adminUnitBreadcrumb: adminUnitBreadcrumb.value, heroDescriptor: heroDescriptor.value, typeBreadcrumbUrl: typeBreadcrumbUrl.value })
  const cleaned = graph ? omitGraphFaq(graph) : null
  return cleaned ? [{ key: 'site-website-jsonld', type: 'application/ld+json' as const, innerHTML: safeJsonLd(cleaned) }] : []
})

function normalizeJsonLdPayload(payload: JsonLdPayload | null | undefined) {
  return payload ? (Array.isArray(payload) ? payload : [payload]).filter(item => Boolean(item) && item?.['@type'] !== 'FAQPage') : []
}

function flattenBackendGraphNodes(items: Record<string, unknown>[]): Record<string, unknown>[] {
  const nodes: Record<string, unknown>[] = []
  for (const raw of items) {
    const cleaned = omitGraphFaq(withAdminUnitBreadcrumb(raw, adminUnitBreadcrumb.value)) as Record<string, unknown>
    if (Array.isArray(cleaned['@graph'])) {
      for (const child of cleaned['@graph'] as Record<string, unknown>[]) {
        if (child && child['@type'] !== 'FAQPage') nodes.push(child)
      }
      continue
    }
    const { '@context': _ctx, ...rest } = cleaned
    if (rest['@type'] !== 'FAQPage') nodes.push(rest)
  }
  return nodes
}

const backendJsonLdScripts = computed(() => {
  if (import.meta.client && !import.meta.test) return []
  const pageUrl = entity.value ? entityDetailUrl(entity.value.id) : canonicalUrl('/dia-diem')
  const nodes = normalizeDetailGraphNodes(flattenBackendGraphNodes(normalizeJsonLdPayload(backendJsonLd.value)), pageUrl)
  if (!nodes.length) return []
  const graphNodes: Record<string, unknown>[] = []
  if (!nodes.some(n => n['@type'] === 'WebSite')) graphNodes.push(buildWebSiteSchema())
  if (!nodes.some(n => n['@type'] === 'Organization')) graphNodes.push(buildOrganizationSchema())
  if (!nodes.some(n => n['@type'] === 'WebPage')) {
    graphNodes.push({ '@type': 'WebPage', '@id': `${pageUrl}#webpage`, url: pageUrl, name: entity.value?.name || 'Địa điểm', description: seoDesc.value, inLanguage: 'vi-VN', isPartOf: { '@id': `${SITE_URL}/#website` }, mainEntity: { '@id': `${pageUrl}#entity` }, publisher: { '@id': `${SITE_URL}/#organization` }, speakable: buildSpeakableSpecification(['.detail-cover h1', '.detail-main .lead', '.desc-content p']) })
  }
  graphNodes.push(...nodes)
  return [{ key: 'site-website-jsonld', type: 'application/ld+json' as const, innerHTML: safeJsonLd({ '@context': 'https://schema.org', '@graph': graphNodes }) }]
})

const jsonLdScripts = computed<Array<{ key?: string; type: 'application/ld+json'; innerHTML: string }>>(() =>
  backendJsonLdScripts.value.length ? backendJsonLdScripts.value : fallbackJsonLdScripts.value)

const detailHeadLinks = computed(() => {
  const links: Array<{ rel: 'canonical'; href: string } | { rel: 'preload'; as: 'image'; href: string; fetchpriority: 'high' }> = [{ rel: 'canonical', href: canonicalTargetId.value ? entityDetailUrl(canonicalTargetId.value) : canonicalUrl('/dia-diem') }]
  if (hasEntityImages.value && heroDescriptor.value.url) links.push({ rel: 'preload', as: 'image', href: heroDescriptor.value.url, fetchpriority: 'high' })
  return links
})

useHead({ meta: () => entityGeoMeta.value, link: detailHeadLinks, script: jsonLdScripts })
</script>

<!-- detail.css nạp theo route (bỏ khỏi global entry.css; phần dùng-chung ở detail-shared.css) -->
<style src="~/assets/css/detail.css"></style>
