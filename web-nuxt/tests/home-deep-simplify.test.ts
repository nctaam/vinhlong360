import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { PROVINCE_CONFIG } from '../utils/provinceConfig'

describe('Deep & Simple Homepage UI Refinements', () => {
  const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')
  const nocturneCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

  it('Task 1: Hero subtitle uses authentic poetic heritage phrasing without filler words', () => {
    expect(indexVue).toContain('Di sản cù lao, làng gốm trăm năm và sản vật cây trái giữa đôi bờ Cổ Chiên.')
    expect(indexVue).not.toContain('Tìm điểm đến, món ngon, lễ hội và lịch trình phù hợp cho chuyến về xứ cù lao Vĩnh Long hôm nay.')
    // Verify absence of banned voice words (R50.2)
    expect(indexVue).not.toMatch(/miền Tây|sông nước hữu tình|thiên đường|hidden gem|must-see|không thể bỏ lỡ|đắm chìm|hòa mình vào|điểm đến lý tưởng/)
  })

  it('Task 1: Hero quick index enforces touch targets and plain editorial lead without cognitive pill clutter', () => {
    expect(nocturneCss).toContain('.hero-quick-link')
    expect(nocturneCss).toContain('.hero-lead')
    expect(nocturneCss).not.toContain('.hero-cognitive-banner')
  })

  it('Task 2: Culinary trail config displays verified dish slugs', () => {
    const dishIds = PROVINCE_CONFIG.home.culinaryTrail.dishes.map(d => d.id)
    expect(dishIds).toContain('bun-nuoc-leo-tra-vinh')
    expect(dishIds).toContain('ca-tai-tuong-chien-xu')
    expect(dishIds).toContain('banh-canh-bot-xat-ben-tre')
    expect(dishIds).toContain('ca-loc-nuong-trui')
  })

  it('Task 3: Riverside stays config displays verified stay slugs', () => {
    const stayIds = PROVINCE_CONFIG.home.riversideStays.stays.map(s => s.id)
    expect(stayIds).toContain('homestay-ut-trinh')
    expect(stayIds).toContain('mekong-riverside-homestay')
    expect(stayIds).toContain('nha-dua-cocohome')
  })

  it('Task 5: Curated showcase satellites display architectural index numbering and verified Văn Thánh Miếu slug', () => {
    const showcaseVue = readFileSync(resolve(__dirname, '../components/home/HomeCuratedShowcase.vue'), 'utf8')
    expect(showcaseVue).toContain('home-curated-satellite__num')
    expect(showcaseVue).toContain('PROVINCE_CONFIG.home.curatedShowcase')
    const satPaths = PROVINCE_CONFIG.home.curatedShowcase.satellites.map(s => s.to)
    expect(satPaths).toContain('/dia-diem/van-thanh-mieu')
    expect(satPaths).not.toContain('/dia-diem/van-thanh-mieu-vinh-long')
    expect(showcaseVue).not.toContain('home-curated-satellite__coords')
    expect(showcaseVue).toMatch(/\.home-curated-satellite__num\s*\{[^}]*font-variant-numeric:\s*tabular-nums/)
  })

  it('Task 6: AEO plaque entry titles and continuation quantitative labels enforce tabular numerics', () => {
    const aeoVue = readFileSync(resolve(__dirname, '../components/CatalogAeoPlaque.vue'), 'utf8')
    const contVue = readFileSync(resolve(__dirname, '../components/home/HomeContinuation.vue'), 'utf8')
    expect(aeoVue).toContain('catalog-aeo-plaque__entry-title')
    expect(contVue).toContain('home-continuation__link-title')
    expect(nocturneCss).toMatch(/\.catalog-aeo-plaque__entry-title/)
    expect(nocturneCss).toMatch(/\.home-continuation__link-title/)
  })

  it('Task 7: Curated satellite index renders open typographic rows without photographic scrim overlays', () => {
    const showcaseVue = readFileSync(resolve(__dirname, '../components/home/HomeCuratedShowcase.vue'), 'utf8')
    expect(showcaseVue).toContain('home-curated-satellite__title')
    expect(showcaseVue).not.toContain('home-curated-satellite__scrim')
  })

  it('Task 8: Hero Feature Dossier coordinates consistently render compass icon', () => {
    const dossierVue = readFileSync(resolve(__dirname, '../components/home/HomeFeatureDossier.vue'), 'utf8')
    expect(dossierVue).toMatch(/home-feature-dossier__coords[\s\S]*?<IconLine\s+name="compass"/)
  })

  it('Task 9: Hotline numbers and itinerary durations enforce tabular numerics while legacy product lead rules stay pruned', () => {
    expect(nocturneCss).toMatch(/\.home-hotline-btn__num/)
    expect(nocturneCss).toMatch(/\.home-continuation__link-sub/)
    // Verify orphaned product lead name is pruned from heading balance group
    expect(nocturneCss).not.toMatch(/:is\([^)]*\.home-product-lead__name[^)]*\)/)
  })

  it('Task 11: Curated lead heritage card employs calmed lower-third optical scrim without pill badges', () => {
    const showcaseVue = readFileSync(resolve(__dirname, '../components/home/HomeCuratedShowcase.vue'), 'utf8')
    expect(showcaseVue).toMatch(/home-curated-lead__scrim[\s\S]*?transparent 45%/)
    expect(showcaseVue).not.toContain('home-curated-lead__badge')
  })

  it('Task 12: Hero Feature Dossier action link consistently renders arrow-right icon', () => {
    const dossierVue = readFileSync(resolve(__dirname, '../components/home/HomeFeatureDossier.vue'), 'utf8')
    expect(dossierVue).toMatch(/home-feature-dossier__action[\s\S]*?Khám phá[\s\S]*?<IconLine\s+name="arrow-right"/)
  })

  it('Task 13: Orphaned product lead layout rules pruned from home-nocturne.css while preserving required tactile scale', () => {
    // Media active scale rule is required by home-layout-asymmetry.test.ts
    expect(nocturneCss).toMatch(/\.home-product-lead__media:active\s*\{[\s\S]*?transform:\s*scale\(0\.99\)/)
    // Orphaned matte and grid body rules should be pruned to maintain strict CSS headroom
    expect(nocturneCss).not.toMatch(/\[data-home-pilot="nocturne-b1"\]\s+\.home-product-lead__matte\s*\{/)
  })

  it('Task 14: Emergency hotline companion banner removed from homepage template to preserve visual calm', () => {
    const freshIndexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')
    expect(freshIndexVue).not.toContain('<HomeTravelCompanion')
    expect(freshIndexVue).not.toContain('import HomeTravelCompanion')
  })

  it('Task 15: Hero Feature Dossier action buttons enforce unified border-radius control token', () => {
    const freshNocturneCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
    expect(freshNocturneCss).toMatch(/\.home-feature-dossier__action\s*\{[^}]*border-radius:\s*var\(--radius-control\);/)
  })

  it('Task 16: Catalog AEO Plaque CTA button enforces unified border-radius control token', () => {
    const aeoVue = readFileSync(resolve(__dirname, '../components/CatalogAeoPlaque.vue'), 'utf8')
    expect(aeoVue).toMatch(/\.catalog-aeo-plaque__cta\s*\{[^}]*border-radius:\s*var\(--radius-control\);/)
  })

  it('Task 17: Folio V Continuation waypoints structured as tactile cards with unified control radius and featured accent', () => {
    const freshNocturneCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
    expect(freshNocturneCss).toMatch(/\.home-continuation__links\s+a\s*\{[^}]*border-radius:\s*var\(--radius-control\);/)
    expect(freshNocturneCss).toMatch(/\.home-continuation__links\s+a\s*\{[^}]*background:\s*var\(--color-canvas\);/)
    expect(freshNocturneCss).toMatch(/\.home-continuation__link--featured\s*\{[^}]*border-left:\s*3px\s+solid\s+var\(--alluvial-gold/)
  })

  it('Task 18: Tabular numerics applied to itinerary stop numbers and schedule timings', () => {
    const freshNocturneCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
    expect(freshNocturneCss).toMatch(/\.home-planner-stop__number[\s\S]*?tabular-nums/)
    expect(freshNocturneCss).toMatch(/\.home-planner-stop__time[\s\S]*?tabular-nums/)
  })

  it('Task 19: Curated showcase action buttons consistently animate directional arrows on hover', () => {
    const showcaseVue = readFileSync(resolve(__dirname, '../components/home/HomeCuratedShowcase.vue'), 'utf8')

    // Folio I Lead button and Satellite link arrows
    expect(showcaseVue).toMatch(/\.home-curated-lead__actions\s+\.btn:hover\s+\.line-icon:last-child\s*\{[^}]*transform:\s*translateX\(3px\)/)
    expect(showcaseVue).toMatch(/\.home-curated-satellite__link:hover\s+\.line-icon\s*\{[^}]*transform:\s*translateX\(3px\)/)
  })

  it('Task 20: Catalog AEO Plaque CTA button enforces tactile active press scale', () => {
    const aeoVue = readFileSync(resolve(__dirname, '../components/CatalogAeoPlaque.vue'), 'utf8')
    expect(aeoVue).toMatch(/\.catalog-aeo-plaque__cta:active\s*\{[^}]*transform:\s*scale\(0\.98\);/)
  })

  it('Task 21: Hero feature dossier action button animates directional arrow on hover', () => {
    const nocturneCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
    expect(nocturneCss).toMatch(/\[data-home-pilot="nocturne-b1"\]\s+\.home-feature-dossier__action:hover\s+\.home-feature-dossier__action-arrow\s*\{[^}]*transform:\s*translateX\(3px\);/)
  })

  it('Task 23: Section header counts enforce tabular-nums and showcase supports card-level hover directional arrow animation', () => {
    const nocturneCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
    const showcaseVue = readFileSync(resolve(__dirname, '../components/home/HomeCuratedShowcase.vue'), 'utf8')

    // Tabular numbers for section header links
    expect(nocturneCss).toMatch(/tabular-nums[\s\S]*?\.see-all|\.see-all[\s\S]*?tabular-nums/)

    // Card-level hover directional arrows
    expect(showcaseVue).toMatch(/\.home-curated-lead:hover\s+\.home-curated-lead__actions\s+\.btn\s+\.line-icon:last-child/)
  })

  it('Task 24: Hero section decluttered with elegant subtitle, refined cognitive chips, no hint, and iconic dossier image fallback', () => {
    const freshIndexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')
    const freshNocturneCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

    // 1. Redundant search hint removed
    expect(freshIndexVue).not.toContain('hero-search-island__hint')
    expect(freshIndexVue).not.toContain('Tìm cù lao, lò gạch cổ')
    expect(freshNocturneCss).not.toContain('.hero-search-island__hint')

    // 2. Hero subtitle uses clean typographic lead without dark plate box
    expect(freshIndexVue).toMatch(/heroSubtitle\s*=\s*computed/)
    expect(freshIndexVue).toContain('<p class="hero-lead">{{ heroSubtitle }}</p>')
    expect(freshNocturneCss).toContain('.hero-lead {')

    // 3. Iconic entity image fallback enabled in heroFeatureDescriptor
    expect(freshIndexVue).toMatch(/describeEntityImages\(\{\s*id:\s*iconicId/)

    // 4. Dossier summary has line-clamp for breathing room
    expect(freshNocturneCss).toMatch(/\.home-feature-dossier\s+\.framed-dossier__summary\s+p\s*\{[^}]*-webkit-line-clamp:\s*2/)
  })

  it('Task 25: Folio I decluttered: removed redundant tips on lead heritage card', () => {
    const showcaseVue = readFileSync(resolve(__dirname, '../components/home/HomeCuratedShowcase.vue'), 'utf8')

    // 1. Folio I: redundant .home-curated-lead__tips removed
    expect(showcaseVue).not.toContain('home-curated-lead__tips')
    expect(showcaseVue).not.toContain('home-curated-lead__tip')
  })

  it('Task 26: Folio IV and Closing decluttered: redundant AEO plaque and continuation footer removed from homepage', () => {
    const indexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')
    const contVue = readFileSync(resolve(__dirname, '../components/home/HomeContinuation.vue'), 'utf8')

    // 3. Folio IV & Closing: duplicate AEO plaque and continuation block removed from homepage
    expect(indexVue).not.toContain('<CatalogAeoPlaque')
    expect(indexVue).not.toContain('<HomeContinuation')
    expect(indexVue).not.toContain('home-river-divider')

    // 4. Closing component itself remains streamlined
    expect(contVue).toContain('16 lịch trình thong dong')
    expect(contVue).not.toContain('Xem 16 lịch trình thong dong')
  })

  it('Task 27: Folio I and Hero decluttered: modernized satellite link, removed orphaned/redundant data fields, streamlined terroir chips label', () => {
    const showcaseVue = readFileSync(resolve(__dirname, '../components/home/HomeCuratedShowcase.vue'), 'utf8')
    const freshIndexVue = readFileSync(resolve(__dirname, '../pages/index.vue'), 'utf8')

    // 1. Folio I: satellite link modern (no underline) and dead data fields pruned
    expect(showcaseVue).not.toMatch(/\.home-curated-satellite__link\s*\{[^}]*text-decoration:\s*underline/)
    expect(showcaseVue).not.toContain('readonly bestTime: string')
    expect(showcaseVue).not.toContain('bestTime:')
    expect(showcaseVue).not.toContain('highlight:')

    // 4. Hero Gateway: streamlined chapter quick index without colloquial "Rẽ lối lẹ" filler
    expect(freshIndexVue).toContain('hero-quick-index')
    expect(freshIndexVue).not.toContain('Rẽ lối lẹ')
  })

  it('Task 28: Culinary & stays config see-all labels streamlined', () => {
    expect(PROVINCE_CONFIG.home.culinaryTrail.seeAllLabel).toBe('Khám phá ẩm thực Vĩnh Long')
    expect(PROVINCE_CONFIG.home.culinaryTrail.seeAllLabel).not.toContain('120 món ngon di sản')
    expect(PROVINCE_CONFIG.home.riversideStays.seeAllLabel).toBe('164 nơi lưu trú')
    expect(PROVINCE_CONFIG.home.riversideStays.seeAllLabel).not.toContain('Xem toàn bộ 164 nơi lưu trú')
  })

  it('Task 29: All field coordinates across homepage are removed or suppressed to prevent visual clutter', () => {
    const nocturneFresh = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')
    expect(nocturneFresh).toMatch(/\[data-home-pilot="nocturne-b1"\]\s*\.home-feature-dossier__coords[\s\S]*?display:\s*none\s*!important/)

    const showcaseVue = readFileSync(resolve(__dirname, '../components/home/HomeCuratedShowcase.vue'), 'utf8')
    expect(showcaseVue).not.toContain('coordinates:')
  })
})




