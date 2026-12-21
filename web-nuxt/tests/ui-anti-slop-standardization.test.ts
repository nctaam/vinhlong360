// @vitest-environment node
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { relative, resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { guideSections, guideTroubleshooting } from '../utils/guideContent'
import { boatPiers, craftArtisans, orchardOwners } from '../utils/directoryCuratedData'

const root = resolve(process.cwd())
const readWeb = (rel: string) => readFileSync(resolve(root, rel), 'utf8')
const readRepo = (rel: string) => readFileSync(resolve(root, '..', rel), 'utf8')

describe('Stage 4 — Anti-AI-Slop, UI Deduplication & Standard Vietnamese Copy', () => {
  it('removes leaked internal/dev jargon from public About, Contact, Map, Search, and User Guide copy', () => {
    const about = readWeb('pages/gioi-thieu.vue')
    expect(about).not.toContain('CLAUDE.md')
    expect(about).not.toContain('Unavailable Policy')
    expect(about).not.toContain('graceful collapse')
    expect(about).not.toContain('3-Tier Fact-Checking')
    expect(about).toContain('Khám phá địa điểm')
    expect(about).not.toContain('Xem hành trình mẫu')

    const contact = readWeb('pages/lien-he.vue')
    expect(contact).not.toContain('Ombudsman')
    expect(contact).not.toContain('toạ độ thực địa')
    expect(contact.match(/to="\/yeu-cau\/tra-cuu"/g) ?? []).toHaveLength(1)

    const mapPage = readWeb('pages/ban-do.vue')
    expect(mapPage).not.toContain('tile không tải')
    expect(mapPage).not.toContain('Độ tương phản thực địa')

    const guide = readWeb('utils/guideContent.ts')
    for (const banned of [
      'OnboardingSheet',
      'Open Graph metadata',
      'native share',
      'real-time',
      'tụi mình',
      'Hỏi đáp thực địa',
      'JSON-LD',
      'Schema.org',
      'fire-and-forget',
      'diminishing returns',
      'OSRM',
      'tile bản đồ',
      'lightbox',
      'localStorage',
      'Incognito',
      'trên header',
      'ở footer',
      'dropdown',
      'popup',
      'modal đăng nhập',
      'sidebar phải',
      'chip lọc',
      'người bản địa',
    ]) {
      expect(guide, `guideContent.ts should not contain "${banned}"`).not.toContain(banned)
    }
  })

  it('removes AI purple prose and non-standard Vietnamese jargon across public pages and config', () => {
    const search = readWeb('pages/tim-kiem.vue')
    expect(search).not.toContain('Tìm kiếm đa thực thể')
    expect(search).not.toContain('phù sa mang về')
    expect(search).not.toContain('phù sa vẫn còn nhiều thứ để kể')
    expect(search).not.toContain('search-ticker-line')
    expect(search).not.toContain('zero-result-curated-wrap')
    expect(search).not.toContain('TICKER_PHRASES')
    expect(search).not.toContain('tickerTimer')
    expect(search).toContain('.search-hero h1 { max-width: 18ch; line-height: var(--leading-snug); margin-bottom: var(--space-5);')

    const amThuc = readWeb('pages/am-thuc.vue')
    const amThucTemplate = amThuc.split('</template>')[0] ?? amThuc
    expect(amThuc).not.toContain('ẨM THỰC BẢN ĐỊA')
    expect(amThuc).not.toContain('Món ăn bản địa')
    expect(amThuc).not.toContain('món ăn bản địa')
    expect(amThucTemplate.match(/culinaryTrail\.subtitle/g) ?? []).toHaveLength(1)

    const sanPham = readWeb('pages/san-pham.vue')
    expect(sanPham).not.toContain('chưa kịp nguội hơi đất')
    expect(sanPham).not.toContain('nông dân bản địa')

    const wardDigest = readWeb('components/ward/WardTerroirDigest.vue')
    expect(wardDigest).not.toContain('Sản vật trời ban')

    const onboarding = readWeb('utils/onboardingContent.ts')
    expect(onboarding).not.toContain('Hỏi đáp AI bản địa')
    expect(onboarding).not.toContain('người bản địa')

    const foodSpec = readWeb('components/DetailFoodSpecialties.vue')
    expect(foodSpec).not.toContain('Nguyên liệu bản địa')

    const saved = readWeb('pages/da-luu.vue')
    expect(saved).not.toContain('Tam giác Phù sa')
    expect(saved).toContain('Bạn chưa lưu địa điểm nào')

    const directory = readWeb('pages/danh-ba.vue')
    expect(directory).not.toContain('Hạ tầng An toàn Thực địa')
    expect(directory).not.toContain('Niên giám Thực địa')
    expect(directory).not.toContain('Khám phá hồ sơ thực địa')

    const planner = readWeb('pages/tao-lich-trinh.vue')
    expect(planner).not.toContain('Thẻ thực địa')
    expect(planner).toContain('Thẻ lịch trình')

    const itinerary = readWeb('pages/lich-trinh/index.vue')
    expect(itinerary).not.toContain('nhịp ngày')
    expect(itinerary).toContain('Chọn theo thời lượng')

    const sharedPlan = readWeb('pages/lich-trinh-chia-se/[id].vue')
    expect(sharedPlan).not.toContain('Sổ Hành Trình Du Ký')
    expect(sharedPlan).not.toContain('Bản Chia Sẻ Thực Địa')

    const areaPage = readWeb('pages/khu-vuc/[area].vue')
    expect(areaPage).not.toContain('Góc nhìn bản địa')
    expect(areaPage).not.toContain('areaAeoDigest')
    expect(areaPage).not.toContain('buildFaqPageSchema')

    const interestPage = readWeb('pages/kham-pha/[interest].vue')
    expect(interestPage).not.toContain('aeoContent')
    expect(interestPage).not.toContain('Góc nhìn bản địa')
    expect(interestPage).not.toContain('Trầm tích văn hóa Long Hồ Dinh')
    expect(interestPage).not.toContain('Đất Địa Linh Nhân Kiệt')
    expect(interestPage).not.toContain('Quà Quê Phù Sa')

    const account = readWeb('pages/tai-khoan.vue')
    expect(account).not.toContain('lớp ổn định')
    expect(account).not.toContain('trung tâm lữ khách')

    const constants = readWeb('composables/useConstants.ts')
    expect(constants).not.toContain('Món ngon bản địa')
    expect(constants).not.toContain('đời sống bản địa')

    const plannerComposable = readWeb('composables/useSmartItineraryPlanner.ts')
    expect(plannerComposable).not.toContain('ẩm thực bản địa')

    const seoHelpers = readWeb('composables/useSeoHelpers.ts')
    for (const banned of [
      'kênh rạch bản địa',
      'đối soát thực địa',
      'người dùng bản địa',
      'ảnh thực địa',
      'văn hóa bản địa',
      'lễ hội bản địa',
      'ẩm thực bản địa',
      'quà quê bản địa',
      'sản vật đang mùa',
      'Danh mục sản vật',
      'Sổ vàng vinh danh đặc sản quốc gia',
      'đất phù sa',
    ]) {
      expect(seoHelpers, `useSeoHelpers.ts should not contain "${banned}"`).not.toContain(banned)
    }

    const communityFeed = readWeb('components/home/HomeCommunityFeed.vue')
    expect(communityFeed).toContain('to="/cong-dong?compose=1"')

    const home = readWeb('pages/index.vue')
    expect(home).not.toContain('Bản đồ thực địa')

    const showcase = readWeb('components/home/HomeCuratedShowcase.vue')
    expect(showcase).not.toContain('Xem hồ sơ')
    expect(showcase).toContain('Xem chi tiết')

    const regionalStrip = readWeb('components/home/HomeRegionalDirectoryStrip.vue')
    expect(regionalStrip).not.toContain('tiểu vùng')

    const provinceCfg = readRepo('config/province.config.json')
    expect(provinceCfg).not.toContain('Lưu vực Thủy thổ')
    expect(provinceCfg).not.toContain('Tam giác Phù sa')
  })

  it('prevents empty visit-facts section on entity detail and removes duplicated fields in KnowBeforeYouGo', () => {
    const detail = readWeb('pages/dia-diem/[id].vue')
    const hasVisitMatch = detail.match(/const hasVisitFacts = computed\(\(\) => \{[^}]+\}\)/)
    expect(hasVisitMatch).not.toBeNull()
    expect(hasVisitMatch![0]).not.toContain('a?.hours')
    expect(hasVisitMatch![0]).not.toContain('a?.fee')
    expect(hasVisitMatch![0]).not.toContain('a?.admission')
    expect(hasVisitMatch![0]).toContain('a?.suggested_duration')
    expect(hasVisitMatch![0]).toContain('a?.transport')
    expect(hasVisitMatch![0]).toContain('a?.vehicle_access')
    expect(hasVisitMatch![0]).toContain('a?.parking')
    expect(detail).toContain('const priceText = a.price_range || a.price')
    expect(detail).not.toContain('HeroImageRef')

    const kbyg = readWeb('components/KnowBeforeYouGo.vue')
    expect(kbyg).not.toContain('a.heritage_level')
    expect(kbyg).not.toContain('a.parking')
    expect(kbyg).toContain('FOOD_CRAFT_ENTITY_TYPES')
  })

  it('removes redundant eyebrows on ward page, dead CSS/tabindex leftovers, and dead AEO entry arrays left over from stage 2', () => {
    const ward = readWeb('pages/xa-phuong/[id].vue')
    expect(ward).not.toContain('class="wp-eyebrow"')
    expect(ward).not.toContain('.wp-eyebrow')
    expect(ward).not.toContain('sản vật bản xứ')

    const placesIndex = readWeb('pages/dia-diem/index.vue')
    expect(placesIndex).not.toContain('almanac-gloss')
    expect(placesIndex).not.toContain('class="stat-item almanac-stat" tabindex="0"')

    const deadArrayPages = [
      ['pages/am-thuc.vue', 'culinaryAeoEntries'],
      ['pages/gioi-thieu.vue', 'aboutAeoEntries'],
      ['pages/huong-dan-thanh-vien.vue', 'memberAeoEntries'],
      ['pages/kham-pha/[interest].vue', 'aeoContent'],
      ['pages/lien-he.vue', 'contactAeoEntries'],
      ['pages/luu-tru.vue', 'catalogAeoEntries'],
      ['pages/ocop.vue', 'ocopAeoEntries'],
      ['pages/san-pham.vue', 'catalogAeoEntries'],
      ['pages/theo-mua.vue', 'catalogAeoEntries'],
    ] as const

    for (const [rel, symbol] of deadArrayPages) {
      expect(readWeb(rel), `${rel} should not keep unused ${symbol}`).not.toContain(symbol)
    }
  })

  it('keeps runtime public/data JSON mirrors synchronized with TypeScript content sources', () => {
    const guideJson = JSON.parse(readWeb('public/data/guide-content.json'))
    expect(guideJson.sections).toEqual(guideSections)
    expect(guideJson.troubleshooting).toEqual(guideTroubleshooting)
    const guideRaw = readWeb('public/data/guide-content.json')
    expect(guideRaw).not.toContain('OnboardingSheet')
    expect(guideRaw).not.toContain('JSON-LD')
    expect(guideRaw).not.toContain('fire-and-forget')

    const dirJson = JSON.parse(readWeb('public/data/directory-curated.json'))
    expect(dirJson.craftArtisans).toEqual(craftArtisans)
    expect(dirJson.orchardOwners).toEqual(orchardOwners)
    expect(dirJson.boatPiers).toEqual(boatPiers)
    const dirRaw = readWeb('public/data/directory-curated.json')
    const dirTs = readWeb('utils/directoryCuratedData.ts')
    expect(dirRaw).not.toMatch(/cổ tự/i)
    expect(dirRaw).not.toMatch(/địa hạt/i)
    expect(dirTs).not.toMatch(/cổ tự/i)
    expect(dirTs).not.toMatch(/địa hạt/i)

    const legalJson = JSON.parse(readWeb('public/data/legal-content.json'))
    expect(legalJson.about.sections[0].body).toContain('theo góc nhìn địa phương')
    expect(legalJson.about.sections[0].body).not.toContain('người bản địa')
    expect(legalJson.about.sections[0].body).not.toContain('sản vật địa phương')
  })

  it('Stage 5: removes dead homepage atmosphere state, WCAG heading aria-hidden bug, English theme codenames, planner OSRM/Haversine jargon, and fixes province.config factual locations', () => {
    const indexVue = readWeb('pages/index.vue')
    expect(indexVue).not.toContain('AtmosphereMode')
    expect(indexVue).not.toContain('data-atmosphere')
    expect(indexVue).not.toContain('editorial-italic-accent')
    expect(indexVue).toContain('<h2 id="home-destinations-title">Điểm đến và di tích</h2>')

    const settingsVue = readWeb('pages/cai-dat.vue')
    expect(settingsVue).not.toContain('Parchment sáng')
    expect(settingsVue).not.toContain('Nocturne mặc định')
    expect(settingsVue).toContain('Nền sáng mặc định')
    expect(settingsVue).toContain('Nền tối')
    expect(settingsVue).toContain(':aria-pressed="colorMode === \'parchment\'"')
    expect(settingsVue).toContain(':aria-pressed="colorMode === \'nocturne\'"')

    const tradeoffs = readWeb('utils/plannerTradeoffs.ts')
    expect(tradeoffs).not.toContain('ma trận thời gian OSRM')
    expect(tradeoffs).not.toContain('Haversine')

    const opt = readWeb('composables/useItineraryOptimization.ts')
    expect(opt).not.toContain('theo dữ liệu OSRM')

    const cfg = JSON.parse(readRepo('config/province.config.json'))
    expect(cfg.home.curatedShowcase.lead.location).toBe('Phường Nguyệt Hóa · Trà Vinh (cũ)')
    const vamRay = cfg.home.curatedShowcase.satellites.find((s: { id: string }) => s.id === 'chua-vam-ray')
    expect(vamRay.area).toBe('Xã Hàm Giang · Trà Vinh (cũ)')
    const cocohome = cfg.home.riversideStays.stays.find((s: { id: string }) => s.id === 'nha-dua-cocohome')
    expect(cocohome.area).toBe('Xã An Bình · Cù lao An Bình')
    const mekong = cfg.home.riversideStays.stays.find((s: { id: string }) => s.id === 'mekong-riverside-homestay')
    expect(mekong.area).toBe('Xã An Bình · Cù lao An Bình')
    expect(cfg.home.riversideStays.seeAllLabel).toBe('Xem tất cả nơi lưu trú')
    for (const key of ['vinh-long', 'ben-tre', 'tra-vinh']) {
      expect(cfg.seo.areaAeoDigest[key].kicker).not.toContain('Góc nhìn bản địa')
      expect(cfg.seo.areaAeoDigest[key].title).not.toContain('Địa Hạt')
      expect(cfg.seo.areaAeoDigest[key].title).not.toContain('thổ nhưỡng')
    }
    expect(JSON.stringify(cfg.seo.faqs)).not.toContain('liên huyện')
    expect(JSON.stringify(cfg.ai.transportNotes)).not.toContain('phà Mỹ Thuận')
    expect(JSON.stringify(cfg.ai.transportNotes)).not.toContain('TP Vĩnh Long')
    expect(JSON.stringify(cfg.ai.transportNotes)).toContain('Phường Long Châu, Vĩnh Long')

    const communityFeed = readWeb('components/home/HomeCommunityFeed.vue')
    expect(communityFeed).toContain('featuredPost')
    expect(communityFeed).toContain('featuredQuote')
    expect(communityFeed).toContain('-webkit-line-clamp: 3;')
    expect(communityFeed).not.toContain('Nhật ký lữ khách phương Nam')

    const themeControl = readWeb('components/shell/ThemeModeControl.vue')
    expect(themeControl).toContain("Chuyển sang giao diện sáng")
    expect(themeControl).toContain("Chuyển sang giao diện tối")
    expect(themeControl).not.toContain("label: 'Nocturne'")

    const leaderboard = readWeb('pages/bang-xep-hang.vue')
    expect(leaderboard).not.toContain('Đại sứ bản địa')
    expect(leaderboard).not.toContain('> Thực địa<')

    const dirRaw = readWeb('public/data/directory-curated.json')
    for (const defunct of ['Xã Tân Ngãi', 'Xã Thanh Đức', 'Phường 1, TP. Vĩnh Long', '"locality": "Xã Mỹ Hòa, TX Bình Minh', 'Số 10 Nam Kỳ Khởi Nghĩa']) {
      expect(dirRaw, `directory-curated.json should not contain defunct "${defunct}"`).not.toContain(defunct)
    }

    const routesRaw = readWeb('utils/routesContent.ts')
    expect(routesRaw).not.toContain('TP Vĩnh Long')
    expect(routesRaw).toContain('Xuất phát từ Phường Long Châu, Vĩnh Long')
  })

  it('Stage 6: fixes WardTerroirDigest post-merger legacyArea routing, SearchDrawer factual accuracy, error.vue anti-slop copy, sr-only keyboard trap, and balanced heading wrap', () => {
    const wardDigest = readWeb('components/ward/WardTerroirDigest.vue')
    expect(wardDigest).toContain('legacyArea?: string')
    expect(wardDigest).toContain('slugifyLocality')
    expect(wardDigest).toContain("if (area === 'ben-tre')")
    expect(wardDigest).toContain("if (area === 'tra-vinh')")
    expect(wardDigest).not.toContain('ward-terroir-digest__badge')
    expect(wardDigest).not.toContain('đất phù sa')
    expect(wardDigest).not.toContain('hoa nhãn phù sa')

    const searchDrawer = readWeb('components/SearchDrawer.vue')
    expect(searchDrawer).not.toContain('Đề cử UNESCO')
    expect(searchDrawer).not.toContain('10.254° N, 105.972° E')
    expect(searchDrawer).toContain('10.223° N, 106.068° E')
    expect(searchDrawer).not.toContain('Cù lao An Bình — Vườn chôm chôm & Bưởi Năm Roi')
    expect(searchDrawer).not.toContain('đất phù sa')

    const errorPage = readWeb('error.vue')
    expect(errorPage).not.toContain('Xin Quý Khách Thong Thả')
    expect(errorPage).not.toContain('Bản Đồ Thủy Thổ')
    expect(errorPage).not.toContain('Hương vị miệt vườn phù sa')
    expect(errorPage).toContain('Bản đồ địa điểm')
    expect(errorPage).toContain('Danh bạ khẩn cấp')

    const communityFeed = readWeb('components/home/HomeCommunityFeed.vue')
    expect(communityFeed).not.toContain('home-community-dispatches sr-only" role="region" aria-label="Bài viết cộng đồng mới" tabindex="0"')

    const seoHelpers = readWeb('composables/useSeoHelpers.ts')
    expect(seoHelpers).not.toContain('sông nước phù sa')
    expect(seoHelpers).not.toContain('mùa phù sa')

    const baseCss = readWeb('assets/css/base.css')
    expect(baseCss).toMatch(/h1\s*\{[^}]*text-wrap:\s*balance;/)
    expect(baseCss).toMatch(/h2\s*\{[^}]*text-wrap:\s*balance;/)
    expect(baseCss).toMatch(/h3\s*\{[^}]*text-wrap:\s*balance;/)
  })

  it('Stage 7: removes abolished district units & AI-slop clichés from terroir API/directory/ward cards and hardens backdrop a11y', () => {
    const seasonalHarvest = readWeb('server/utils/terroir/seasonalHarvest.ts')
    expect(seasonalHarvest).not.toContain('thị xã Bình Minh')
    expect(seasonalHarvest).not.toContain('huyện Tam Bình')
    expect(seasonalHarvest).not.toContain('huyện Bình Tân')
    expect(seasonalHarvest).not.toContain('huyện Long Hồ')
    expect(seasonalHarvest).not.toMatch(/phù sa/i)

    const waterRoutes = readWeb('server/utils/terroir/waterEcoRoutes.ts')
    expect(waterRoutes).not.toContain('Vùng đệm Cồn Phụng (Chợ Lách)')
    expect(waterRoutes).toContain('Cồn Phụng (Phường Phú Túc)')
    expect(waterRoutes).not.toContain('Cù Lao Dài (Xã Thanh Bình)')
    expect(waterRoutes).toContain('Cù Lao Dài (Xã Quới Thiện)')
    expect(waterRoutes).not.toMatch(/phù sa/i)

    const directoryData = readWeb('utils/directoryCuratedData.ts')
    expect(directoryData).not.toMatch(/phù sa/i)

    const wardDigest = readWeb('components/ward/WardTerroirDigest.vue')
    expect(wardDigest).not.toContain('Chiếu lác Tân Duyệt Vũng Liêm')
    expect(wardDigest).toContain('Làng dệt chiếu Cù lao Dài')
    expect(wardDigest).not.toContain('Dưa hấu Ba Bầu')

    const waterBadge = readWeb('components/MekongWaterBadge.vue')
    expect(waterBadge).not.toContain('bãi bồi phù sa')

    const passModal = readWeb('components/planner/PlannerMobilePassModal.vue')
    expect(passModal).toContain('class="planner-pass-modal__backdrop" aria-hidden="true"')
  })

  it('Stage 8: fixes Mang Thít GPS & seasonal events in province.config, da-luu factual typos, HomeCuratedShowcase map query, and prunes last dead AEO arrays', () => {
    const cfg = JSON.parse(readRepo('config/province.config.json'))
    expect(cfg.offlineFieldNotes.coordsText).toBe('10.223° N, 106.068° E')
    expect(cfg.tide.ebbFlowDesc).not.toMatch(/phù sa/i)
    expect(JSON.stringify(cfg.home.riversideStays)).not.toMatch(/phù sa/i)
    expect(JSON.stringify(cfg.seo.faqs)).not.toMatch(/phù sa/i)
    expect(cfg.seo.areaEditorial['ben-tre'].title).not.toContain('ngàn năm')
    expect(cfg.seo.areaAeoDigest['vinh-long'].entries[0].text).not.toMatch(/Vương quốc|trứ danh/i)
    // Chôl Chnăm Thmây is fixed April 13–16 (month 4), Đua ghe Ngo is during Ok Om Bok (month 11)
    expect(JSON.stringify(cfg.ai.seasonalEvents['4'])).toContain('Chôl Chnăm Thmây')
    expect(JSON.stringify(cfg.ai.seasonalEvents['3'])).not.toContain('Chôl Chnăm Thmây')
    expect(JSON.stringify(cfg.ai.seasonalEvents['11'])).toContain('đua ghe Ngo')
    expect(JSON.stringify(cfg.ai.seasonalEvents['8'])).not.toContain('đua ghe Ngo')

    const saved = readWeb('pages/da-luu.vue')
    expect(saved).not.toMatch(/Thầy Kay/i)
    expect(saved).not.toContain('phà Cổ Chiên')
    expect(saved).not.toContain('Vương quốc gốm đỏ')
    expect(saved).toContain('kênh Thầy Cai')
    expect(saved).toContain('phà An Bình')

    expect(existsSync(resolve(root, 'components/home/HomeContinuation.vue'))).toBe(false)

    const showcase = readWeb('components/home/HomeCuratedShowcase.vue')
    expect(showcase).not.toContain('/ban-do?focus=')
    expect(showcase).toContain('/ban-do?selected=')

    expect(readWeb('pages/du-lich.vue')).not.toContain('catalogAeoEntries')
    expect(readWeb('pages/le-hoi.vue')).not.toContain('festivalAeoEntries')
    expect(readWeb('pages/gioi-thieu.vue')).not.toContain('thông tin bản địa')
    expect(readWeb('pages/theo-mua.vue')).not.toContain('phù sa bồi đắp vườn trái cây')

    const dirTs = readWeb('utils/directoryCuratedData.ts')
    const dirJson = readWeb('public/data/directory-curated.json')
    expect(dirTs).not.toContain('Vương quốc Lò gạch')
    expect(dirJson).not.toContain('Vương quốc Lò gạch')
    expect(readWeb('utils/routesContent.ts')).not.toContain('vương quốc gạch gốm')

    // Real-Chrome WCAG 2.2 hardening: forced-colors primary/tab contrast & 200%-zoom zero-overflow
    const baseCss = readWeb('assets/css/base.css')
    expect(baseCss).toContain('.chat-panel-input input { flex: 1; min-width: 0;')
    expect(baseCss).toContain('.curated-filter-tab.active,')
    expect(baseCss).toContain('background: Highlight !important;')
    expect(baseCss).toContain('color: HighlightText !important;')

    const shellCss = readWeb('assets/css/shell.css')
    expect(shellCss).toMatch(/\.public-shell-chrome\.is-home-page:not\(\.scrolled\)\s+\.public-shell-search\s*\{[^}]*overflow:\s*hidden;/)
  })

  it('Stage 9: fixes FilterChips forced-colors contrast on /tao-lich-trinh & catalog pages, approves forced-colors contrast tuples, fixes Windows CDP close hang, and cleans HomeAtmosphereControl slop', () => {
    const filterChips = readWeb('components/FilterChips.vue')
    expect(filterChips).toContain('.fc-chip.active { border: 2px solid Highlight; background: Highlight; color: HighlightText; }')
    expect(filterChips).toContain('.fc-chip.active .fc-count,')

    expect(existsSync(resolve(root, 'components/home/HomeAtmosphereControl.vue'))).toBe(false)
    expect(existsSync(resolve(root, 'assets/css/fonts.css'))).toBe(false)

    const a11yScript = readWeb('scripts/check-public-accessibility.mjs')
    expect(a11yScript).toContain('this.socket.onclose = () =>')

    const contrastScript = readWeb('scripts/check-tri-region-contrast.mjs')
    expect(contrastScript).toContain("'.btn-primary,.curated-filter-tab.active,[role=\"tab\"][aria-selected=\"true\"],[data-color-role=\"action-primary\"]', 'background', 'Highlight !important'")
  })

  it('Stage 11: enforces Web Interface Guidelines scroll containment, explicit img dimensions, typographic ellipses, semantic sheet radii & post-merger directory hygiene', () => {
    const baseCss = readWeb('assets/css/base.css')
    expect(baseCss).toContain('[role="dialog"], .modal, .modal-overlay, .onboarding-sheet, .chat-panel-msgs {')
    expect(baseCss).toContain('overscroll-behavior: contain;')

    for (const rel of [
      'components/CommandPalette.vue',
      'components/SearchDrawer.vue',
      'components/PocketPassModal.vue',
      'components/SourceTrustDrawer.vue',
      'components/WhyThisDrawer.vue',
      'components/planner/PlannerMobilePassModal.vue',
      'components/planner/PlannerSmartStudio.vue',
      'pages/tuyen-duong.vue',
      'pages/nguoi-dung/[id].vue',
    ]) {
      expect(readWeb(rel), `${rel} should enforce overscroll-behavior: contain`).toContain('overscroll-behavior: contain')
    }

    // Semantic sheet radius unification (DESIGN.md §3.1)
    const cmd = readWeb('components/CommandPalette.vue')
    expect(cmd).toContain('border-radius: var(--radius-sheet);')
    expect(cmd).not.toContain('border-radius: 16px')
    const rm = readWeb('components/ReportModal.vue')
    expect(rm).toContain('border-radius: var(--radius-sheet);')
    expect(rm).not.toContain('border-radius: 18px')

    // Explicit width/height on public non-lightbox images (CLS prevention)
    expect(readWeb('components/AvatarPlaceholder.vue')).toContain('width="80"')
    expect(readWeb('components/AvatarPlaceholder.vue')).toContain('height="80"')
    expect(readWeb('components/FramedDossier.vue')).toContain('width="1200" height="750"')

    // Typographic ellipsis "…" instead of ASCII "..." in public templates
    for (const rel of [
      'pages/cai-dat.vue',
      'components/community/CommunityScheduledPosts.vue',
      'components/planner/PlannerSmartStudio.vue',
      'components/planner/PlannerStopPickerModal.vue',
      'components/settings/SettingsPreferencesTab.vue',
    ]) {
      const tpl = readWeb(rel).split('</template>')[0] ?? ''
      expect(tpl, `${rel} template should use typographic ellipsis …`).not.toContain('...')
    }
    expect(readWeb('pages/da-luu.vue')).toContain("activeLoading ? 'Đang đồng bộ…' : 'Đồng bộ'")

    // Post-merger directory curated address hygiene
    expect(readWeb('utils/directoryCuratedData.ts')).not.toContain('TP. Trà Vinh')
    expect(readWeb('public/data/directory-curated.json')).not.toContain('TP. Trà Vinh')
  })

  it('Stage 12: closes Stage 11 overscroll, typographic ellipsis, semantic radius & LF line-ending gaps', () => {
    // Remaining scrollable overlays/drawers/lists enforce overscroll-behavior: contain
    for (const rel of [
      'components/NotificationBell.vue',
      'components/OfflineTerroirPanel.vue',
      'pages/tao-lich-trinh.vue',
      'pages/tim-kiem.vue',
      'assets/css/shell.css',
    ]) {
      expect(readWeb(rel), `${rel} should enforce overscroll-behavior: contain`).toContain('overscroll-behavior: contain')
    }

    // Remaining public template ASCII "..." replaced with typographic ellipsis "…"
    expect(readWeb('components/ChatWidget.vue')).toContain('aria-label="Đang trả lời…"')
    expect(readWeb('components/ChatWidget.vue')).not.toContain('aria-label="Đang trả lời..."')
    expect(readWeb('pages/huong-dan.vue')).toContain('placeholder="Tìm trong hướng dẫn…"')
    expect(readWeb('pages/huong-dan.vue')).not.toContain('placeholder="Tìm trong hướng dẫn..."')

    // Semantic radius unification on detail, components & feed
    const detailCss = readWeb('assets/css/detail.css')
    expect(detailCss).not.toMatch(/border-radius:\s*(?:4|6|8|12|999)px/)
    expect(readWeb('assets/css/components.css')).not.toContain('.skeleton-text { height: 12px; border-radius: 6px;')
    expect(readWeb('components/EntityFeed.vue')).not.toContain('.ef-sk-line { height: 10px; border-radius: 4px;')

    // AvatarPlaceholder.vue uses clean LF line endings (no CRLF regression)
    expect(readWeb('components/AvatarPlaceholder.vue')).not.toContain('\r\n')
  })

  it('Stage 13: removes inline layout styles on /ban-do and /lich-trinh, wires areaAeoDigest into live FAQ, and enforces LF on /lich-van-nien', () => {
    const mapPage = readWeb('pages/ban-do.vue')
    expect(mapPage).toContain('class="search-state-notice map-route-notice"')
    expect(mapPage).not.toContain('style="display:flex;flex-wrap:wrap;justify-content:space-between')

    const itinIndex = readWeb('pages/lich-trinh/index.vue')
    expect(itinIndex).toContain('class="card planner-boot-fallback"')
    expect(itinIndex).not.toContain('style="padding: var(--space-6); text-align: center; color: var(--muted)"')

    const areaPage = readWeb('pages/khu-vuc/[area].vue')
    expect(areaPage).not.toContain('areaAeoDigest')
    expect(areaPage).not.toContain('buildFaqPageSchema')

    expect(readWeb('pages/lich-van-nien.vue')).not.toContain('\r\n')
  })

  it('Stage 14: closes all real-Chrome WCAG 2.2 violations on /lich-trinh, /lich-van-nien & /dia-diem/[id]', () => {
    // Planner schematic SVG uses role="group" (no nested-interactive with child role="button")
    expect(readWeb('components/planner/PlannerSchematicMap.vue')).toContain('role="group"')
    expect(readWeb('components/planner/PlannerSchematicMap.vue')).not.toContain('role="img"')

    // Hidden JSON import file input carries accessible aria-label
    expect(readWeb('components/planner/PlannerSmartStudio.vue')).toContain('aria-label="Nhập tệp lịch trình (.json)"')

    // Stop card heading follows h2 -> h3 order (no skipped h3 -> h4)
    expect(readWeb('components/planner/PlannerSmartStopCard.vue')).toContain('<h3 class="ps-serif">')
    expect(readWeb('components/planner/PlannerSmartStopCard.vue')).not.toContain('<h4 class="ps-serif">')

    // Contrast fixes: sticky phone CTA, peak month strip, lunar calendar cells, Mekong water badge
    const detailCss = readWeb('assets/css/detail.css')
    expect(detailCss).toMatch(/\.sticky-cta-bar\s+\.scta-phone[\s\S]*?color:\s*var\(--color-on-action\)/)
    expect(detailCss).toContain('background: var(--harvest-700);')
    expect(detailCss).toContain('.dark .ms-cell.on.peak { background: var(--color-material-amber); color: var(--color-on-action); border-color: var(--color-material-amber); }')

    const lvn = readWeb('pages/lich-van-nien.vue')
    expect(lvn).toContain('.lvn-cell.is-today .lvn-lunar { color: var(--ink-secondary); }')
    expect(lvn).toContain('.lvn-cell.is-full .lvn-lunar { color: var(--harvest-700);')

    const mwb = readWeb('components/MekongWaterBadge.vue')
    expect(mwb).not.toMatch(/\.mwb-lunar\s*\{[^}]*opacity:\s*0\.85/)
    expect(mwb).not.toMatch(/\.mwb-sublabel\s*\{[^}]*opacity:\s*0\.75/)
  })

  it('Stage 15: removes remaining UI clutter/inline styles, enforces dvh/scale/tabular-nums/semantic radii/typographic ellipses & standard Vietnamese copy', () => {
    // 1. Motion & viewport & typographic discipline
    expect(readWeb('components/ToastContainer.vue')).toContain('transform: scale(0.85)')
    expect(readWeb('components/ToastContainer.vue')).not.toContain('transform: scale(0)')

    const shellCss = readWeb('assets/css/shell.css')
    expect(shellCss).toContain('min-height: 100dvh;')

    const baseCss = readWeb('assets/css/base.css')
    expect(baseCss).toContain('border-radius: var(--radius-full);')
    expect(baseCss).toContain('.stat-num, .ec-day, .type-count, .gazetteer-tab-badge, .podium-points, .bxh-points, .fc-count { font-variant-numeric: tabular-nums; }')

    expect(readWeb('assets/css/events.css')).not.toContain('border-radius: 3px;')
    expect(readWeb('pages/cai-dat.vue')).not.toContain('border-radius: 11px')
    expect(readWeb('components/community/CommunitySchedulePicker.vue')).not.toContain('border-radius: 11px')

    // 2. Zero static inline styles on homepage fallback & planner insights
    const indexVue = readWeb('pages/index.vue')
    expect(indexVue).not.toContain('style="min-height: 240px;"')
    expect(indexVue).not.toContain('class="ac-neutral"')
    expect(indexVue).toContain('data-home-section="recovery"')
    expect(indexVue).not.toContain('sắc hoa gốm đỏ')

    const insights = readWeb('components/planner/PlannerSmartInsights.vue')
    expect(insights).not.toContain('style="background:')
    expect(insights).toContain('lg-dot--brand')
    expect(insights).toContain('font-variant-numeric: tabular-nums;')

    // 3. Remove duplicate OCOP hero count badge & hardcoded stay count/English loanwords
    const ocop = readWeb('pages/ocop.vue')
    expect(ocop).not.toContain('vòng kiểm định')
    expect(ocop).not.toContain('khả năng vươn xa')
    expect(ocop).not.toContain('câu chuyện sản phẩm rõ ràng')
    expect(ocop).not.toContain('<IconLine name="chart" /> {{ allOcop.length }} sản phẩm')

    const luuTru = readWeb('pages/luu-tru.vue')
    expect(luuTru).not.toContain('Danh bạ 164')
    expect(luuTru).not.toContain('ecolodge')
    expect(luuTru).not.toContain('Ba kiểu qua đêm')
    expect(luuTru).not.toContain('mở mắt buổi sáng')
    expect(luuTru).not.toContain('Chọn thức dậy ở đâu')

    // 4. Standard plain Vietnamese copy (no chatty slang / AI hype / calques)
    expect(readWeb('pages/san-pham.vue')).not.toContain('ngon nhất, rẻ nhất')
    expect(readWeb('pages/san-pham.vue')).not.toContain('xem sổ vàng')
    expect(readWeb('pages/theo-mua.vue')).not.toContain('không nên bỏ lỡ')
    expect(readWeb('pages/tao-lich-trinh.vue')).not.toContain('trong 1 chạm')
    expect(readWeb('pages/lien-he.vue')).not.toContain('thẩm định 3 tầng')
    expect(readWeb('pages/nguoi-dung/[id].vue')).not.toContain('Sổ hành trình thành viên')
    expect(readWeb('pages/tai-khoan.vue')).not.toContain('Sức khỏe bảo mật')
    expect(readWeb('error.vue')).not.toContain('nha.')
    expect(readWeb('error.vue')).not.toContain('nhé!')
    expect(readWeb('utils/routesContent.ts')).not.toContain('Mang dạ dày trống')
    expect(readWeb('composables/useSeoHelpers.ts')).not.toContain('Sổ vàng sản phẩm OCOP')
    expect(readRepo('config/province.config.json')).not.toContain('bờ biển phù sa')

    // 5. Typographic ellipsis "…" instead of ASCII "..." across FULL root <template> (not truncated at nested </template>)
    // (da-luu.vue entities & tai-khoan.vue activity strings are locked by user-collections-portfolio-craft.test.ts)
    const extractFullTemplate = (src: string) => {
      const scriptIdx = src.indexOf('\n<script')
      const styleIdx = src.indexOf('\n<style')
      const endIdx = scriptIdx !== -1 ? scriptIdx : (styleIdx !== -1 ? styleIdx : src.length)
      return src.slice(0, endIdx)
    }
    for (const rel of [
      'pages/cai-dat.vue',
      'pages/danh-ba.vue',
      'pages/nguoi-dung/[id].vue',
      'pages/thong-bao.vue',
      'pages/lich-trinh/[id].vue',
      'pages/tao-lich-trinh.vue',
      'components/planner/PlannerSmartStopCard.vue',
      'components/admin/SettingsForm.vue',
      'pages/admin/danh-ba.vue',
    ]) {
      const tpl = extractFullTemplate(readWeb(rel))
      expect(tpl, `${rel} full template should not use ASCII "..."`).not.toContain('...')
    }
    expect(readWeb('pages/da-luu.vue')).toContain('Đang đồng bộ bài viết đã lưu…')
    expect(readWeb('pages/da-luu.vue')).toContain('Đang đồng bộ lịch trình đã lưu…')
    expect(readWeb('pages/tai-khoan.vue')).toContain("accountRefreshing ? 'Đang thử lại…' : 'Thử lại'")
    expect(readWeb('pages/tai-khoan.vue')).toContain("activityLoadingMore ? 'Đang tải…' : 'Xem thêm hoạt động'")
    expect(JSON.stringify(guideSections)).not.toContain('...')
    expect(JSON.stringify(guideTroubleshooting)).not.toContain('...')
    expect(readWeb('public/data/guide-content.json')).not.toContain('...')

    // 6. Stage 15 review hardening: zero remaining public static inline styles, complete copy/heading consistency,
    //    and real-Chrome WCAG 2.2 contrast/ARIA/touch-target/heading fixes
    expect(extractFullTemplate(readWeb('components/planner/PlannerSmartStudio.vue'))).not.toMatch(/\sstyle="/)
    expect(extractFullTemplate(readWeb('pages/huong-dan.vue'))).not.toMatch(/\sstyle="/)
    expect(extractFullTemplate(readWeb('pages/nguoi-dung/[id].vue'))).not.toMatch(/\sstyle="/)
    expect(ocop).not.toContain('câu chuyện sản phẩm')
    expect(readWeb('pages/danh-ba.vue')).not.toContain('Chủ vườn Cây ăn trái')
    expect(readWeb('pages/danh-ba.vue')).not.toContain('Bến tàu Vượt sông')

    expect(readWeb('assets/css/components.css')).toContain('.btn-secondary { background: var(--color-success); color: var(--on-secondary); }')
    expect(readWeb('assets/css/events.css')).toContain('.register-toggle-tab.is-active.tone-amber { color: var(--color-warning); }')
    expect(readWeb('pages/kham-pha/[interest].vue')).toContain('<CatalogPageShell')
    expect(readWeb('components/CatalogPageShell.vue')).toContain('class="catalog-sticky-bar"')
    expect(readWeb('pages/lien-he.vue')).not.toContain('var(--mangthit-500)')
    expect(readWeb('pages/huong-dan-thanh-vien.vue')).not.toContain('var(--amber-500)')
    expect(readWeb('pages/huong-dan-thanh-vien.vue')).not.toContain('var(--amber-700)')
    expect(readWeb('pages/theo-mua.vue')).toContain('class="catalog-sticky-bar"')
    expect(readWeb('components/planner/PlannerSteps.vue')).not.toContain('role="button"')
    expect(readWeb('components/planner/PlannerSteps.vue')).toContain('<button type="button" class="planner-step-btn"')
    expect(readWeb('components/planner/PlannerSmartStudio.vue')).toContain('min-height: var(--touch-min, 44px)')
    expect(readWeb('components/planner/PlannerSmartStudio.vue')).not.toContain('min-height: 36px')
    expect(readWeb('pages/da-luu.vue')).toContain('.sugg-clay { background: transparent;')
    expect(readWeb('pages/da-luu.vue')).toContain('.sugg-leaf { background: transparent;')
    expect(readWeb('pages/tai-khoan.vue')).toContain(':heading-level="1"')
    expect(readWeb('error.vue')).toContain('.error-search-input:focus-visible')
    expect(readWeb('error.vue')).toContain('color: var(--color-on-action);')
  })

  it('Stage 16: closes live-backend real-Chrome WCAG 2.2 defects (ARIA list, heading order, target-size, content-visibility theme/rect bugs), eliminates all 9 admin inline styles & standardizes plain Vietnamese', () => {
    const extractFullTemplate = (src: string) => {
      const scriptIdx = src.indexOf('\n<script')
      const styleIdx = src.indexOf('\n<style')
      const endIdx = scriptIdx !== -1 ? scriptIdx : (styleIdx !== -1 ? styleIdx : src.length)
      return src.slice(0, endIdx)
    }

    // 1. Live-backend WCAG 2.2 fixes: ARIA list children, H1->H2->H3 order, not-found H1s, touch targets, focus-visible
    const amThuc = readWeb('pages/am-thuc.vue')
    expect(amThuc).not.toContain('role="list"')
    expect(amThuc).toContain('<CatalogPageShell')
    expect(readWeb('components/CatalogPageShell.vue')).toContain('class="catalog-head"')

    const placesIndex = readWeb('pages/dia-diem/index.vue')
    expect(placesIndex).not.toContain('role="list"')

    for (const rel of [
      'pages/xa-phuong/[id].vue',
      'pages/dia-diem/[id].vue',
      'pages/lich-trinh/[id].vue',
      'pages/lich-trinh-chia-se/[id].vue',
      'pages/nguoi-dung/[id].vue',
    ]) {
      expect(readWeb(rel), `${rel} should render h1 on not-found/error EmptyState`).toContain(':heading-level="1"')
    }

    // Prevent content-visibility: auto from leaving stale theme colors on footer or obscuring mobile touch targets
    expect(readWeb('assets/css/base.css')).not.toMatch(/\.site-footer\s*\{[^}]*content-visibility:\s*auto/)
    expect(readWeb('assets/css/cards.css')).not.toContain('content-visibility: auto')
    expect(readWeb('assets/css/detail.css')).not.toContain('.detail-main > :nth-child(n+8) { content-visibility: auto;')

    // Touch targets & focus-visible & dvh progressive enhancement
    expect(readWeb('components/home/HomeCuratedShowcase.vue')).toContain('min-height: 44px;')
    expect(readWeb('assets/css/catalog.css')).toContain('.map-result-row__title { min-height: 44px; }')
    expect(readWeb('components/SearchDrawer.vue')).toContain('.search-drawer-input:focus-visible')
    expect(readWeb('pages/tuyen-duong.vue')).toContain('.route-waypoint-pin:focus-visible')
    expect(readWeb('assets/css/components.css')).toContain('max-height: min(90dvh, calc(100dvh - 40px));')
    expect(readWeb('components/ReportModal.vue')).toContain('max-height: min(90dvh, calc(100dvh - 40px));')
    expect(readWeb('public/css/admin-bundle.css')).toContain('min-height: 100dvh;')
    expect(readWeb('pages/huong-dan.vue')).toContain('max-height: calc(100dvh - 88px);')

    // 2. Zero static inline styles across all admin pages & components
    for (const rel of [
      'pages/admin/ai.vue',
      'pages/admin/data-quality.vue',
      'pages/admin/entities.vue',
      'pages/admin/lich-trinh.vue',
      'pages/admin/media.vue',
      'components/admin/AdminEntityRelationshipsEditor.vue',
    ]) {
      expect(extractFullTemplate(readWeb(rel)), `${rel} should not have static inline style="..."`).not.toMatch(/\sstyle="/)
    }
    expect(readWeb('components/admin/AdminEntityRelationshipsEditor.vue')).not.toContain('\r\n')

    // 3. Plain standard Vietnamese copy (anti-slop, zero English jargon & exclamation clichés)
    const settings = readWeb('pages/cai-dat.vue')
    expect(settings).not.toContain('Xóa cache thiết bị')
    expect(settings).not.toContain('không gắn tracker')
    expect(settings).not.toContain('không SDK quảng cáo')
    expect(settings).toContain('Xóa bộ nhớ đệm thiết bị')

    expect(readWeb('pages/huong-dan.vue')).not.toContain('lightbox/chat')
    expect(readWeb('pages/tuyen-duong.vue')).not.toContain('xem offline khi đi')
    expect(readWeb('components/community/CommunityFeedEmptyStates.vue')).not.toContain('biểu tượng bookmark')
    expect(readWeb('components/community/CommunityFeedEmptyStates.vue')).not.toContain('Hãy là người đầu tiên chia sẻ!')
    expect(readWeb('components/EntityReviews.vue')).not.toContain('Hãy là người đầu tiên!')
    expect(readWeb('components/PersonalizeSetupSheet.vue')).not.toContain('Token vị trí đã cũ')
    expect(readWeb('components/NotificationBell.vue')).not.toContain('Sổ tay của bạn')
    expect(readWeb('components/UserMenu.vue')).not.toContain('Sổ tay của bạn')
    expect(readWeb('pages/huong-dan-thanh-vien.vue')).not.toContain('SỔ TAY CỘNG ĐỒNG')
    expect(readWeb('pages/tao-lich-trinh.vue')).not.toContain('Sổ tay hành trình')
    expect(readWeb('components/AISearchAssist.vue')).not.toContain('Sổ tay tìm kiếm')
    expect(readWeb('utils/guideContent.ts')).not.toContain('sổ tay hỏi đáp')
    expect(readWeb('public/data/guide-content.json')).not.toContain('sổ tay hỏi đáp')
    expect(readWeb('pages/admin/data-quality.vue')).not.toContain('evidence-only')
    expect(readWeb('pages/admin/media.vue')).not.toContain('thiếu credit')
  })

  it('Stage 17: removes duplicate UI chrome & broken 404 link, closes all remaining dvh/reduced-motion/img-dimension/ARIA/popover-origin gaps, and finishes plain Vietnamese typography', () => {
    // 1. UI decluttering & navigation fixes
    const notFound = readWeb('pages/[...slug].vue')
    expect(notFound).toContain("{ label: 'Ẩm thực', to: '/am-thuc', icon: 'bowl' }")
    expect(notFound).not.toContain("{ label: 'Ẩm thực', to: '/san-pham'")
    expect(notFound).toContain('min-height: 70dvh;')

    const ocop = readWeb('pages/ocop.vue')
    expect(ocop).not.toContain('class="hero-creds"')
    expect(ocop).not.toContain('class="honor-banner"')

    const routes = readWeb('pages/tuyen-duong.vue')
    expect(routes).not.toContain('class="route-meta"')
    expect(routes).not.toContain('<NuxtLink to="/ban-do" no-prefetch class="btn btn-ghost btn-sm">')
    expect(routes).toContain('max-height: 90dvh;')
    expect(routes).toContain('max-height: calc(90dvh - 80px);')

    const regionalStrip = readWeb('components/home/HomeRegionalDirectoryStrip.vue')
    expect(regionalStrip).not.toContain('home-regional-strip__eyebrow')
    expect(regionalStrip).toContain('mùa trái cây')

    const showcase = readWeb('components/home/HomeCuratedShowcase.vue')
    expect(showcase).not.toContain('role="list"')
    expect(showcase).not.toContain('role="listitem"')

    expect(readWeb('components/shell/DisplaySettingsPopover.vue')).not.toContain('display-settings-footer')
    expect(readWeb('pages/luu-tru.vue')).not.toContain('rw-thumb')

    // 2. Plain Vietnamese, anti-AI-slop & matching typographic quotes
    expect(readWeb('pages/du-lich.vue')).not.toContain('metadata nguồn')
    expect(readWeb('pages/dia-diem/[id].vue')).toContain('<SourceMark')
    expect(readWeb('pages/am-thuc.vue')).toContain('<CatalogPageShell')
    expect(readWeb('components/CatalogPageShell.vue')).toContain('enterkeyhint="search"')
    expect(readWeb('pages/su-kien.vue')).not.toContain('chỉ một chạm')
    expect(readWeb('pages/su-kien.vue')).not.toContain('Chọn sổ lễ hội')
    expect(readWeb('pages/le-hoi.vue')).not.toContain('Chọn sổ lễ hội')
    expect(readWeb('pages/theo-mua.vue')).toContain('class="catalog-head"')
    expect(readWeb('pages/theo-mua.vue')).not.toContain('vòng quay này')
    expect(readWeb('pages/theo-mua.vue')).not.toContain('xứ ngập nước này')
    expect(readWeb('pages/tim-kiem.vue')).toContain('Tìm tất cả “{{ searchInput.trim() }}”')
    expect(readWeb('pages/tim-kiem.vue')).toContain('Kết quả tìm kiếm cho “{{ q }}”')
    expect(readWeb('pages/huong-dan.vue')).not.toContain('tab "Đã lưu"')
    expect(readWeb('pages/huong-dan.vue')).not.toContain('lên cloud')
    expect(readWeb('components/AuthModal.vue')).not.toContain('Sổ tay lịch trình')
    expect(readWeb('components/AuthModal.vue')).toContain('spellcheck="false"')
    expect(readWeb('components/community/CommunityAlmanacMasthead.vue')).not.toContain('SỔ TAY')
    expect(readWeb('components/PocketPassModal.vue')).toContain('<h3 id="pocket-emergency-heading"')
    expect(readWeb('components/PocketPassModal.vue')).not.toContain('<h4 id="pocket-emergency-heading"')
    expect(readWeb('components/PocketPassModal.vue')).toContain('max-height: 90dvh;')
    expect(readWeb('components/SearchDrawer.vue')).not.toContain('đối chiếu (')
    expect(readWeb('components/admin/SettingsForm.vue')).not.toContain('alt="Preview"')
    expect(readWeb('components/admin/SettingsForm.vue')).not.toContain('>Rollback<')

    // 3. Strictest modern web craft: dvh, popover transform-origin, overscroll-behavior, tabular-nums, img dimensions, reduced-motion, focus-visible
    const shellCss = readWeb('assets/css/shell.css')
    expect(shellCss).toContain('transform-origin: top right;')
    expect(shellCss).toContain('max-height: min(70dvh, 620px);')
    expect(shellCss).toContain('.popover-fade-enter-active,')

    expect(readWeb('assets/css/base.css')).toContain('.result-meta, .rstat-num, .quick-pick-count, .pace-chip-count, .lb-counter, .char-count { font-variant-numeric: tabular-nums; }')
    expect(readWeb('assets/css/detail-shared.css')).toContain('max-height: 85dvh;')
    expect(readWeb('components/CommandPalette.vue')).toContain('max-height: 85dvh;')
    expect(readWeb('components/CommandPalette.vue')).not.toContain('opacity: .6;')
    expect(readWeb('components/ImageLightbox.vue')).toContain('width="1200"')
    expect(readWeb('components/ImageLightbox.vue')).toContain('height: min(70dvh, 640px);')
    expect(readWeb('components/OfflineTerroirPanel.vue')).toContain('max-height: 85dvh;')
    expect(readWeb('components/NotificationBell.vue')).toContain('max-height: 60dvh;')
    expect(readWeb('components/planner/PlannerMobilePassModal.vue')).toContain('max-height: 90dvh;')
    expect(readWeb('components/planner/PlannerMobilePassModal.vue')).toContain('.planner-pass-modal__btn-done:focus-visible')
    expect(readWeb('components/planner/PlannerSmartStudio.vue')).toContain('max-height: 85dvh;')
    expect(readWeb('error.vue')).toContain('min-height: 80dvh;')
    expect(readWeb('pages/nguoi-dung/[id].vue')).toContain('max-height: 80dvh;')
    const adminBundleCss = readWeb('public/css/admin-bundle.css')
    expect(adminBundleCss).toContain('@media (prefers-reduced-motion: reduce)')
    expect(readWeb('pages/admin/media.vue')).toContain('width="800"')
    expect(adminBundleCss).toContain('max-height: 60dvh;')
    expect(readWeb('pages/cai-dat.vue')).toContain('autocomplete="email" spellcheck="false"')
    expect(readWeb('components/cases/CorrectionIntakeForm.vue')).toContain('spellcheck="false"')
    expect(adminBundleCss).not.toMatch(/border-radius:\s*(?:3|4|6|8|10|100)px/)
  })

  it('Stage 18: fixes real-Chrome WCAG 2.2 contrast/target-size/modal-ARIA defects, removes Stage 17 dead CSS & prohibited aria-label regressions, and finishes admin plain Vietnamese', () => {
    // 1. Real-Chrome WCAG 2.2 contrast & target-size fixes on /le-hoi and /su-kien
    const eventsCss = readWeb('assets/css/events.css')
    expect(eventsCss).toContain('.ledger-status.is-soon { color: var(--color-warning); }')
    expect(eventsCss).toContain('.register-su-kien .ledger-status.is-now { color: var(--color-warning); }')
    expect(eventsCss).toContain('.register-su-kien .now-banner-countdown { color: var(--color-warning); }')
    expect(eventsCss).toMatch(/\.lunar-ribbon-tick\s*\{[\s\S]*?width:\s*24px;[\s\S]*?height:\s*24px;/)

    const leHoi = readWeb('pages/le-hoi.vue')
    expect(leHoi).toContain('class="catalog-head register-le-hoi"')
    expect(leHoi).not.toMatch(/<button[\s\S]*?class="lunar-ribbon-tick"/)

    const suKien = readWeb('pages/su-kien.vue')
    expect(suKien).toContain('class="catalog-head register-su-kien"')
    expect(suKien).not.toMatch(/<button[\s\S]*?class="lunar-ribbon-tick"/)

    // 2. Real-Chrome RoutePreviewModal ARIA fixes & dead CSS cleanup on /tuyen-duong
    const routes = readWeb('pages/tuyen-duong.vue')
    expect(routes).not.toContain('<header class="route-preview-header"')
    expect(routes).not.toContain('role="img"\n                  aria-label="Sơ đồ không gian các điểm dừng"')
    expect(routes).toContain('role="group"\n                  aria-label="Sơ đồ không gian các điểm dừng"')
    expect(routes).toContain('<li\n                  v-for="(stop, idx) in previewRoute.stops"\n                  :key="idx"\n                  class="preview-rail-li"')
    expect(routes).not.toContain('.route-meta {')
    expect(routes).toContain('.route-header .route-name {')
    expect(routes).toContain('.route-header.area-ben-tre { border-block-start-color: var(--color-material-leaf); }')
    expect(routes).toContain('max-height: 95dvh;')

    // 3. Stage 17 dead CSS, prohibited generic aria-label, geometry, quotes & inputmode fixes
    expect(readWeb('assets/css/shell.css')).not.toContain('.display-settings-footer')
    expect(readWeb('components/home/HomeCuratedShowcase.vue')).not.toContain('<div class="home-curated-satellites" aria-label=')
    expect(readWeb('components/shell/DisplaySettingsPopover.vue')).not.toContain('aria-label="Số chế độ đang bật"')
    expect(readWeb('components/CatalogSpotlight.vue')).toContain('class="cspot-satellites" role="group" aria-label="Gợi ý cùng chuyên mục"')
    expect(readWeb('pages/am-thuc.vue')).not.toContain('aria-label="Danh sách món ẩm thực"')
    expect(readWeb('pages/ocop.vue')).toContain('<CatalogPageShell')
    expect(readWeb('components/CatalogPageShell.vue')).toContain('class="catalog-sticky-bar"')
    expect(readWeb('components/CatalogPageShell.vue')).toContain('type="search"')
    expect(readWeb('components/planner/PlannerSmartStudio.vue')).toContain('Nhấn “Chọn thêm điểm” hoặc “Tạo lịch trình” để bắt đầu.')
    expect(readWeb('pages/cai-dat.vue')).not.toContain('v-model="disableCode" type="text" inputmode="numeric"')
    const adminBundleCss = readWeb('public/css/admin-bundle.css')
    expect(adminBundleCss).toContain('.ent-skel-check { width: 18px; height: 18px; border-radius: calc(var(--radius-control) / 2);')
    expect(adminBundleCss).toContain('.ent-season-swatch { width: 12px; height: 12px; border-radius: calc(var(--radius-control) / 2);')
    expect(adminBundleCss).not.toContain('border-radius: 4px;')

    // 4. Admin plain Vietnamese & icon-link accessibility
    expect(readWeb('pages/admin/users.vue')).toContain('<h1>Quản lý người dùng</h1>')
    expect(readWeb('pages/admin/users.vue')).toContain('role="group" aria-label="Số lượng người dùng theo vai trò"')
    expect(readWeb('pages/admin/ai.vue')).not.toContain('Budget near capacity')
    expect(readWeb('pages/admin/ai.vue')).not.toContain('>Subsystems<')
    expect(readWeb('pages/admin/thong-ke.vue')).not.toContain('Knowledge gaps')
    expect(readWeb('pages/admin/thong-ke.vue')).not.toContain('<title>Trend</title>')
    expect(readWeb('pages/admin/thong-ke.vue')).toContain('aria-label="Tìm mục dữ liệu"')
    expect(readWeb('pages/admin/thong-ke.vue')).toContain('aria-label="Tạo mục dữ liệu mới"')
    expect(readWeb('pages/admin/cai-dat/chat-ai.vue')).not.toContain('Chat widget')
  })

  it('Stage 19: isolates RoutePreviewModal with #__nuxt inert and fixes all real-Chrome authenticated /admin WCAG 2.2 defects', () => {
    const tuyenDuong = readWeb('pages/tuyen-duong.vue')
    expect(tuyenDuong).toContain('ref="routePreviewDialog"')
    expect(tuyenDuong).toContain('useModalA11y(isRoutePreviewOpen, routePreviewDialog, { onClose: closeRoutePreview, inertBackground: true })')

    const users = readWeb('pages/admin/users.vue')
    expect(users).toContain('<th scope="col" :aria-sort="ariaSort(\'display_name\')">')
    expect(users).not.toMatch(/<button[^>]*class="usr-sort-th"[^>]*:aria-sort=/)

    const adminBundleCss = readWeb('public/css/admin-bundle.css')
    const duyetAnh = readWeb('pages/admin/duyet-anh.vue')
    expect(duyetAnh).toContain('<div v-if="queue.length" class="img-legend">')
    expect(duyetAnh).not.toContain('<div v-if="queue.length" class="img-legend" aria-hidden="true">')
    expect(adminBundleCss).toContain('.img-lic-badge.lic-warn { background: var(--surface); border: 1px solid rgba(var(--danger-rgb),.38); color: var(--error); }')

    const adminLayout = readWeb('layouts/admin.vue')
    expect(adminLayout).toContain('<div class="admin-workstream">')
    expect(adminLayout).not.toContain('<div class="admin-workstream" aria-label=')
    expect(adminBundleCss).toContain('.admin-empty-state-hint { font-size: .8rem; color: var(--muted); }')
    expect(adminBundleCss).toContain('.dark .admin-empty-state-hint { color: var(--muted); }')
    expect(adminBundleCss).toContain('text-decoration: underline;')

    const dq = readWeb('pages/admin/data-quality.vue')
    expect(dq).toContain('<th scope="col" class="dq-th-checkbox"><span class="sr-only">Chọn</span></th>')
    expect(readWeb('pages/admin/cai-dat/danh-muc.vue')).toContain('<pre tabindex="0">')
    expect(readWeb('pages/admin/danh-ba.vue')).not.toContain('<h3 class="db-form-title">')
    expect(readWeb('pages/admin/cai-dat/trang/index.vue')).toContain('<h2>{{ p.title }}</h2>')
  })

  it('Stage 20: unifies all remaining dialogs on useModalA11y/inert, closes dvh/focus-visible/dark-select/popover-motion/radius gaps, removes dead code & finishes admin plain Vietnamese', () => {
    // 1. All remaining public & planner dialogs use shared useModalA11y (focus trap, Escape, scroll lock, inert where teleported)
    const pocketPass = readWeb('components/PocketPassModal.vue')
    expect(pocketPass).toContain('useModalA11y(isOpen, containerRef, { onClose: closeModal, inertBackground: true })')
    expect(pocketPass).not.toContain('closeBtnRef')
    expect(pocketPass).toContain('max-height: 88dvh;')
    expect(pocketPass).toContain('In hoặc lưu thẻ PDF')

    const searchDrawer = readWeb('components/SearchDrawer.vue')
    expect(searchDrawer).toContain('useModalA11y(isOpen, drawerRef, { onClose: closeDrawer, inertBackground: true, initialFocus: inputRef })')
    expect(searchDrawer).not.toContain('<header class="search-drawer-header">')
    expect(searchDrawer).not.toContain('<footer class="search-drawer-footer">')
    expect(searchDrawer).not.toContain('closeBtnRef')
    expect(searchDrawer).toContain('Tìm kiếm địa điểm và khu vực')

    const confirmDialog = readWeb('components/ConfirmDialog.vue')
    expect(confirmDialog).toContain('useModalA11y(isOpen, boxRef,')
    expect(confirmDialog).toContain('inertBackground: true')
    expect(confirmDialog).toContain('initialFocus: cancelBtn')

    const mobilePass = readWeb('components/planner/PlannerMobilePassModal.vue')
    expect(mobilePass).toContain('useModalA11y(isOpen, modalRef, { onClose: close })')
    expect(mobilePass).not.toContain('<header class="planner-pass-modal__head">')
    expect(mobilePass).not.toContain('<footer class="planner-pass-modal__foot">')
    expect(mobilePass).toContain('<span class="sr-only" role="status" aria-live="polite">')
    expect(mobilePass).toContain('Đường dây nóng')
    expect(mobilePass).not.toContain('· Hotline')

    const stopPicker = readWeb('components/planner/PlannerStopPickerModal.vue')
    expect(stopPicker).toContain("useModalA11y(isOpen, dialogRef, { onClose: () => emit('close') })")
    expect(stopPicker).toContain(':aria-pressed="category === cat.key"')
    expect(stopPicker).toContain('enterkeyhint="search"')

    const studio = readWeb('components/planner/PlannerSmartStudio.vue')
    expect(studio).toContain('useModalA11y(qrModalOpen, qrDialogRef, { onClose: () => { qrModalOpen.value = false } })')
    expect(studio).not.toContain('Sao chép link')
    expect(studio).toContain('Sao chép liên kết')
    expect(studio).toContain('aria-haspopup="menu"')

    const profile = readWeb('pages/nguoi-dung/[id].vue')
    expect(profile).not.toContain('<header class="fm-head">')
    expect(profile).toContain('<div class="fm-head">')

    // 2. Web Interface Guidelines: native dark <select>, :focus-visible, dvh, popover origin/reduced-motion, semantic radius & dead code cleanup
    const baseCss = readWeb('assets/css/base.css')
    expect(baseCss).toContain('select option, select optgroup { background-color: var(--card); color: var(--ink); }')
    expect(baseCss).toContain('max-height: min(85dvh, calc(100dvh - 140px - var(--bottom-dock-offset, 0px)));')
    expect(baseCss).toContain('transform-origin: top right;')
    expect(baseCss).toContain('transform-origin: bottom left;')
    expect(baseCss).toContain('.thread-menu, .thread-repost-menu, .chat-panel-msgs .cmsg { animation: none; }')

    expect(readWeb('public/css/admin-bundle.css')).toContain('border-radius: calc(var(--radius-control) / 2);')
    expect(readWeb('components/SourceTrustDrawer.vue')).toContain('max-height: min(88dvh, 760px);')
    expect(readWeb('components/WhyThisDrawer.vue')).toContain('max-height: min(88dvh, 760px);')
    expect(readWeb('pages/403.vue')).toContain('min-height: min(72dvh, 760px);')
    expect(readWeb('pages/tao-lich-trinh.vue')).toContain('max-height: 50dvh;')
    expect(readWeb('pages/khu-vuc/[area].vue')).toContain('<CatalogPageShell')
    expect(readWeb('components/CatalogPageShell.vue')).toContain('class="catalog-head"')
    expect(readWeb('components/CatalogPageShell.vue')).toContain('<CatalogPagination')
    expect(readWeb('pages/lich-trinh/[id].vue')).toContain('height: clamp(240px, 50dvh, 400px);')
    expect(readWeb('pages/lich-trinh/[id].vue')).toContain('height: clamp(200px, 45dvh, 300px);')

    const home = readWeb('pages/index.vue')
    expect(home).not.toContain('function onImgError')
    expect(home).not.toContain('Chào mừng trở lại!')

    const seasonal = readWeb('pages/theo-mua.vue')
    expect(seasonal).not.toContain('Mười hai tháng, một nhịp sông')
    expect(seasonal).toContain('Lịch mùa vụ 12 tháng')

    // 3. Admin WCAG 2.2 fixes (no dead href="#", valid heading order, valid label, no dialog <header>, spellcheck) & plain Vietnamese
    const adminIndex = readWeb('pages/admin/index.vue')
    expect(adminIndex).toContain('<h1>Tổng quan quản trị</h1>')
    expect(adminIndex).not.toContain('Ops cockpit')
    expect(adminIndex).not.toContain('bấm "Làm mới"')
    expect(adminIndex).toContain('bấm “Làm mới”')

    const dq = readWeb('pages/admin/data-quality.vue')
    expect(dq).not.toContain("url.startsWith('http')")
    expect(dq).toContain('v-if="isHttpUrl(url)"')
    expect(dq).not.toContain('Entity public')
    expect(dq).not.toContain('Queue cache:')
    expect(dq).not.toContain('>Auto-apply<')
    expect(dq).not.toContain('Skipped cần rà soát')
    expect(dq).toContain('Mục bỏ qua cần rà soát')
    const adminBundleCss = readWeb('public/css/admin-bundle.css')
    expect(adminBundleCss).toContain('.dq-sev-error { background: var(--card); color: var(--error);')
    expect(adminBundleCss).toContain('.dq-skeleton .skel { animation: none; }')

    const ai = readWeb('pages/admin/ai.vue')
    expect(ai).not.toContain('>Response Times<')
    expect(ai).not.toContain('>Trigger Learn<')
    expect(ai).not.toContain('>Reload KB<')

    const settingsIndex = readWeb('pages/admin/cai-dat/index.vue')
    expect(settingsIndex).toContain('<nav class="cs-quick-links settings-nav-rail" aria-label="Lối tắt tác vụ thường dùng">')
    expect(settingsIndex).toContain('<h2 class="sr-only">Kết quả tìm kiếm cài đặt</h2>')
    expect(settingsIndex).not.toContain('mà không cần code')
    expect(settingsIndex).not.toContain('\r\n')

    const settingsFooter = readWeb('pages/admin/cai-dat/footer.vue')
    expect(settingsFooter).toContain('<h1>Chân trang</h1>')
    expect(settingsFooter).not.toContain('emoji + tên + URL')
    expect(settingsFooter).not.toContain('\r\n')

    const kbyg = readWeb('components/admin/AdminEntityKbygEditor.vue')
    expect(kbyg).not.toContain('<label class="form-label" id="kbyg-amenities-label">')
    expect(kbyg).toContain('<span class="form-label" id="kbyg-amenities-label">Tiện ích</span>')
    expect(kbyg).not.toContain('(KBYG)')

    const adminUsers = readWeb('pages/admin/users.vue')
    expect(adminUsers).not.toContain('<header class="ud-head">')
    expect(adminUsers).not.toContain('>Role<')
    expect(adminUsers).not.toContain('<option value="user">user</option>')
    expect(adminUsers).not.toContain('Không có user nào.')
    expect(adminUsers).toContain('roleLabel(detailUser.role)')
    expect(adminUsers).toContain(':aria-pressed="roleFilter === \'user\'"')

    const whyThis = readWeb('components/WhyThisDrawer.vue')
    expect(whyThis).toContain('<div class="why-signal-stack" role="group" aria-label="Các lý do khái quát">')
    expect(whyThis).toContain('<div class="why-secondary-actions" role="group" aria-label="Điều khiển đề xuất">')

    expect(readWeb('pages/tao-lich-trinh.vue')).not.toContain("import PlannerMobilePassModal from '~/components/planner/PlannerMobilePassModal.vue'")

    const auditLog = readWeb('pages/admin/nhat-ky.vue')
    expect(auditLog).toContain('<th scope="col">Đường dẫn</th>')
    expect(auditLog).not.toContain('<th scope="col">Path</th>')

    const settingsForm = readWeb('components/admin/SettingsForm.vue')
    expect(settingsForm).toContain('type="url" spellcheck="false"')
  })

  it('Stage 21: fixes PlannerSmartStudio modal focus restore & ARIA, coarse-pointer >=44px admin touch targets, and remaining admin plain Vietnamese / radius tokens', () => {
    // 1. PlannerSmartStudio & PlannerStopPickerModal ARIA and focus-return to connected trigger
    const studio = readWeb('components/planner/PlannerSmartStudio.vue')
    expect(studio).toContain('ref="exportMenuBtnRef"')
    expect(studio).toContain('exportMenuBtnRef.value?.focus(); offlineModalOpen.value = true')
    expect(studio).toContain('exportMenuBtnRef.value?.focus(); qrModalOpen.value = true')
    expect(studio).toContain('aria-labelledby="ps-qr-title"')
    expect(studio).toContain('aria-label="Đóng hộp thoại mã QR"')

    const picker = readWeb('components/planner/PlannerStopPickerModal.vue')
    expect(picker).toContain('aria-labelledby="ps-picker-title"')
    expect(picker).toContain('aria-label="Đóng hộp thoại chọn điểm dừng"')

    // 2. Coarse-pointer >=44px touch targets across admin tables and forms (consolidated in admin-bundle.css)
    const adminBundleCss = readWeb('public/css/admin-bundle.css')
    expect(adminBundleCss).toMatch(/@media \(pointer: coarse\)\s*\{[\s\S]*?\.dq-row-actions \.btn\s*\{[\s\S]*?min-height:\s*44px;/)
    expect(adminBundleCss).toMatch(/@media \(pointer: coarse\)\s*\{[\s\S]*?\.mod-tab\s*\{\s*min-height:\s*44px;\s*\}/)
    expect(adminBundleCss).toMatch(/@media \(pointer: coarse\)\s*\{[\s\S]*?\.img-entity-link,\s*(?:\.admin-page-duyet-anh\s+)?\.img-src-link[\s\S]*?min-height:\s*44px;/)
    expect(adminBundleCss).toMatch(/@media \(pointer: coarse\)\s*\{[\s\S]*?\.cpl-place-select[\s\S]*?min-height:\s*44px;/)
    expect(adminBundleCss).toMatch(/@media \(pointer: coarse\)\s*\{[\s\S]*?\.sf-history-rollback\s*\{\s*min-height:\s*44px;/)
    expect(adminBundleCss).toMatch(/@media \(pointer: coarse\)\s*\{[\s\S]*?min-height:\s*44px;/)
    expect(adminBundleCss).toMatch(/@media \(pointer: coarse\)\s*\{[\s\S]*?\.ent-kind-chip[\s\S]*?min-height:\s*44px;/)

    // 3. Plain Vietnamese & zero internal jargon across /admin/* and shared admin components
    const duyetAnh = readWeb('pages/admin/duyet-anh.vue')
    expect(duyetAnh).not.toContain('CLAUDE.md')
    expect(duyetAnh).not.toContain('pipeline')
    expect(duyetAnh).not.toContain('provenance')
    expect(duyetAnh).not.toContain('Xem entity')
    expect(duyetAnh).toContain('Xem mục dữ liệu')

    const ai = readWeb('pages/admin/ai.vue')
    expect(ai).not.toContain('Knowledge Agent')
    expect(ai).not.toContain('AUTONOMOUS_AGENT_ENABLED')
    expect(ai).toContain('<h1>Trợ lý tri thức AI</h1>')

    expect(readWeb('pages/admin/index.vue')).not.toContain('Knowledge Agent')
    expect(readWeb('pages/admin/index.vue')).not.toContain('AdminCP')
    expect(readWeb('pages/admin/entities.vue')).not.toContain('Quản lý Entities')
    expect(readWeb('pages/admin/entities.vue')).not.toContain('Tìm entity')
    expect(readWeb('pages/admin/chua-phan-loai.vue')).not.toContain('Entity nội dung')
    expect(readWeb('pages/admin/chua-phan-loai.vue')).not.toContain('danh sách entities')
    expect(readWeb('pages/admin/duyet-tu-hoc.vue')).not.toContain('entity provisional')
    expect(readWeb('pages/admin/duyet-tu-hoc.vue')).not.toContain('<dt>Place ID</dt>')
    expect(readWeb('pages/admin/cai-dat/chao-mung.vue')).not.toContain('(onboarding)')
    expect(readWeb('pages/admin/cai-dat/danh-muc.vue')).not.toContain('Loại entity:')
    expect(readWeb('pages/admin/cai-dat/seo.vue')).not.toContain('theme color')
    expect(readWeb('pages/admin/cai-dat/thong-bao.vue')).not.toContain('Banner thông báo')
    expect(readWeb('pages/admin/cai-dat/trang-chu.vue')).not.toContain('Hero text')
    expect(readWeb('pages/admin/cai-dat/phap-ly.vue')).not.toContain("'SEO title'")
    expect(readWeb('pages/admin/danh-ba.vue')).not.toContain('từ form phía trên')
    expect(readWeb('pages/admin/media.vue')).not.toContain('khỏi entity')
    expect(readWeb('pages/admin/thong-ke.vue')).not.toContain('Knowledge gap')
    expect(readWeb('components/admin/SortableList.vue')).not.toContain('placeholder="Label"')
    expect(readWeb('components/admin/SortableList.vue')).not.toContain('placeholder="/path"')
    expect(readWeb('components/admin/AdminEntityRelationshipsEditor.vue')).not.toContain('ID entity đích')
    expect(readWeb('components/admin/AdminEntityTableEmpty.vue')).not.toContain('Chưa có entity nào.')
    expect(readWeb('components/admin/AdminEntityKindOverview.vue')).not.toContain('}} entity<')
    expect(readWeb('components/admin/KindCompleteness.vue')).not.toContain('}} entity<')
  })

  it('Stage 22: fixes real-Chrome WCAG 2.2 contrast in PlannerMobilePassModal & /admin/entities, dropdown Escape focus-restore, coarse-pointer >=44px admin links/buttons, and remaining admin plain Vietnamese & radius tokens', () => {
    // 1. PlannerMobilePassModal WCAG 2.2 AA contrast (no low-contrast --mangthit-500 pill/step-num)
    const passModal = readWeb('components/planner/PlannerMobilePassModal.vue')
    expect(passModal).toContain('.planner-pass-modal__pill { font-size: var(--text-2xs); font-weight: var(--weight-bold); text-transform: uppercase; letter-spacing: var(--tracking-caps); color: var(--color-brand); }')
    expect(passModal).toContain('background: var(--color-action); color: var(--color-on-action); border: 2px solid var(--mangthit-500')
    expect(passModal).not.toContain('color: var(--mangthit-500')
    expect(passModal).not.toContain('background: var(--mangthit-500')

    // 2. PlannerSmartStudio dropdown Escape restores focus to trigger button
    const studio = readWeb('components/planner/PlannerSmartStudio.vue')
    expect(studio).toContain('ref="mapMenuBtnRef"')
    expect(studio).toContain('@keydown.escape="mapMenuOpen = false; mapMenuBtnRef?.focus()"')
    expect(studio).toContain('@keydown.escape="exportMenuOpen = false; exportMenuBtnRef?.focus()"')

    // 3. /admin/entities WCAG 2.2 AA badge contrast + >=44x44 coarse-pointer controls (in admin-bundle.css)
    const adminBundleCss = readWeb('public/css/admin-bundle.css')
    expect(adminBundleCss).not.toContain('color: rgb(var(--sys-green-rgb))')
    expect(adminBundleCss).not.toContain('color: rgb(var(--sys-brown-rgb))')
    expect(adminBundleCss).toContain('.admin-actions button { min-width: 44px; min-height: 44px;')
    expect(adminBundleCss).toContain('.ent-sort-btn { min-width: 44px; min-height: 44px;')
    expect(adminBundleCss).toContain('.ent-search-clear { width: 44px; height: 44px;')

    // 4. /admin/data-quality & layouts/admin.vue coarse-pointer links/actions >=44px
    const dq = readWeb('pages/admin/data-quality.vue')
    expect(adminBundleCss).toContain('.dq-row-actions .btn { min-width: 44px; min-height: 44px;')
    expect(adminBundleCss).toContain('.dq-table a { display: inline-flex; align-items: center; min-height: 44px; }')
    expect(dq).not.toContain('border-radius: 999px')

    const adminLayout = readWeb('layouts/admin.vue')
    expect(adminLayout).not.toContain('>AdminCP<')
    expect(adminLayout).toContain('>Quản trị<')
    expect(adminBundleCss).toContain('@media (pointer: coarse) { .cs-link { min-block-size: 44px; } }')
    expect(adminBundleCss).toContain('min-width: var(--admin-control-hit-area); min-height: var(--admin-control-hit-area);')
    expect(adminBundleCss).toContain('.sl-handle { min-width: 44px; width: 44px; }')

    // 5. Remaining plain-Vietnamese & zero internal jargon across admin nav, pages, and schema composable
    const adminNav = readWeb('utils/adminNavigation.ts')
    expect(adminNav).not.toContain('Knowledge Agent')
    expect(adminNav).toContain("label: 'Trợ lý tri thức AI'")
    expect(adminNav).toContain("'/admin/ai': 'Trợ lý tri thức AI'")

    const adminIndex = readWeb('pages/admin/index.vue')
    expect(adminIndex).not.toContain('quality_budget --record-db')
    expect(adminIndex).not.toContain('budget fail')
    expect(adminIndex).not.toContain('Chưa có snapshot')
    expect(adminIndex).not.toContain('<span>LLM:')

    const entitiesPage = readWeb('pages/admin/entities.vue')
    expect(entitiesPage).not.toContain('Bảng danh sách entity')
    expect(entitiesPage).not.toContain('Sửa Entity')
    expect(entitiesPage).not.toContain('Tạo Entity')
    expect(entitiesPage).not.toContain('Place ID')
    expect(entitiesPage).not.toContain('ID (slug)')
    expect(entitiesPage).toContain('aria-labelledby="ent-modal-title"')

    const dth = readWeb('pages/admin/duyet-tu-hoc.vue')
    expect(dth).not.toContain('Export JSON (DB)')
    expect(dth).not.toContain('data.json từ DB')
    expect(dth).not.toContain('Số entity')
    expect(dth).not.toContain('danh sách entity tự học')

    expect(readWeb('pages/admin/chua-phan-loai.vue')).not.toContain('Đã gán ${ok} entity')
    expect(readWeb('pages/admin/lich-trinh.vue')).not.toContain('Stops dạng JSON')
    expect(readWeb('pages/admin/lich-trinh.vue')).not.toContain('JSON stops không hợp lệ')
    expect(readWeb('pages/admin/ai.vue')).not.toContain('LLM tích lũy')
    expect(readWeb('pages/admin/ai.vue')).not.toContain("'LLM lỗi'")
    expect(readWeb('composables/useAdminEntitySchema.ts')).not.toContain('schema loại entity')
  })

  it('Stage 23: fixes logged-in 360px/375px public topbar overflow, upgrades admin table checkboxes to 44x44px hit targets, and closes all remaining real-Chrome /admin/* WCAG 2.2 contrast & coarse-pointer defects', () => {
    // 1. Public navbar logged-in 360px/375px/481px/641px/840px overflow & >=44x44 touch targets
    const shellCss = readWeb('assets/css/shell.css')
    expect(shellCss).toMatch(/\.public-shell \.brand\s*\{[\s\S]*?min-height:\s*44px;/)
    expect(shellCss).toMatch(/\.public-shell-command-row \.auth-user\s*\{[\s\S]*?min-width:\s*44px;[\s\S]*?min-height:\s*44px;/)
    expect(shellCss).toMatch(/\.public-shell-command-row \.auth-user-name\s*\{[\s\S]*?text-overflow:\s*ellipsis;/)
    expect(shellCss).toMatch(/\.public-shell-command-row \.auth-btn-label,\s*\.public-shell-command-row \.auth-user-name\s*\{\s*display:\s*none;/)
    expect(shellCss).toMatch(/@media \(pointer: coarse\), \(max-width: 840px\)\s*\{\s*\.display-settings-trigger\s*\{\s*width:\s*44px;\s*min-width:\s*44px;\s*min-height:\s*44px;/)
    expect(shellCss).not.toContain('.header-divider')
    expect(shellCss).toMatch(/@media \(max-width: 520px\)\s*\{[\s\S]*?\.public-shell-command-row \.display-settings-wrapper,[\s\S]*?\.public-shell-command-row \.notif-bell\s*\{\s*display:\s*none;/)

    const userMenu = readWeb('components/UserMenu.vue')
    expect(userMenu).toContain('auth-user-unread-dot')
    expect(userMenu).toContain('@media (max-width: 520px)')

    // 2. Shared 44x44px admin table checkbox wrapper, coarse-pointer .admin-help & light-mode .btn-danger contrast
    const adminBundleCss = readWeb('public/css/admin-bundle.css')
    expect(adminBundleCss).toMatch(/\.admin-check-label\s*\{[\s\S]*?min-width:\s*44px;[\s\S]*?min-height:\s*44px;/)
    expect(adminBundleCss).toContain('color: color-mix(in srgb, var(--error) 76%, var(--ink));')
    expect(adminBundleCss).toMatch(/@media \(pointer: coarse\)\s*\{\s*\.admin-help\s*\{[\s\S]*?min-width:\s*44px;\s*min-height:\s*44px;/)

    for (const rel of [
      'pages/admin/data-quality.vue',
      'pages/admin/entities.vue',
      'pages/admin/kiem-duyet.vue',
      'pages/admin/chua-phan-loai.vue',
      'pages/admin/bao-cao.vue',
    ]) {
      expect(readWeb(rel), `${rel} should wrap table checkboxes in .admin-check-label`).toContain('class="admin-check-label"')
    }

    // 3. Remaining real-Chrome /admin/* contrast, ARIA & coarse-pointer >=44px fixes
    const baoCao = readWeb('pages/admin/bao-cao.vue')
    expect(baoCao).not.toContain('opacity: (r.status || \'open\') === \'open\' ? 1 : .5')
    expect(baoCao).toContain('rpt-info-closed')
    expect(adminBundleCss).toContain('.rpt-target-link { min-inline-size: 44px; min-block-size: 44px; }')
    expect(adminBundleCss).toContain('.admin-link { min-block-size: 44px; }')

    const cpl = readWeb('pages/admin/chua-phan-loai.vue')
    expect(cpl).not.toContain("background: c + '1f'")
    expect(cpl).toContain('color-mix(in srgb, ${token} 65%, var(--ink))')

    expect(adminBundleCss).toContain('.tk-gap-action { min-width: 44px; min-height: 44px; }')
    expect(adminBundleCss).toContain('.audit-method.delete { background: rgba(var(--red-rgb),.12); color: color-mix(in srgb, var(--error) 76%, var(--ink)); }')
    expect(readWeb('pages/admin/lich-trinh.vue')).toContain('role="img" :title="stopStatus(s).title" :aria-label="stopStatus(s).title"')
    expect(adminBundleCss).toContain('.media-preview-meta a { min-height: 44px; }')
    expect(adminBundleCss).toContain('min-width: 44px; min-height: 44px;')
    expect(readWeb('components/admin/SettingsForm.vue')).toContain('{{ field.label || field.key }}')
    expect(adminBundleCss).toContain('.cs-view { min-block-size: 44px;')
    expect(readWeb('pages/admin/data-quality.vue')).toContain('class="dq-evidence-links"')
    expect(adminBundleCss).toContain('.dq-table a { min-width: 44px; }')
  })

  it('Stage 24: fixes blank /403 SystemStatePanel tag, JourneyBar/error.vue landmarks, CaseStatusTimeline crash guard & public coarse-pointer >=44px targets', () => {
    const page403 = readWeb('pages/403.vue')
    expect(page403).toContain('<SystemStatePanel')
    expect(page403).not.toContain('<SystemSystemStatePanel')

    const journeyBar = readWeb('components/JourneyBar.vue')
    expect(journeyBar).toContain('<aside v-if="count > 0 && isVisibleOnPage" class="journey-bar" aria-label="Địa điểm đã lưu">')

    const errPage = readWeb('error.vue')
    expect(errPage).toContain('<main class="error-page" data-color-system="tri-region-v1">')
    expect(errPage).toContain('<div class="error-technical-footer">')

    const timeline = readWeb('components/cases/CaseStatusTimeline.vue')
    expect(timeline).toContain('Array.isArray(props.status?.itemDecisions)')
    expect(timeline).toContain('Array.isArray(props.status?.itemPublicationStates)')

    expect(readWeb('components/planner/PlannerSchematicMap.vue')).toContain('r="34" fill="transparent"')
    expect(readWeb('components/planner/PlannerSmartStopCard.vue')).toContain('class="ps-box" role="region" aria-label="Gợi ý thay thế"')
    expect(readWeb('components/planner/PlannerSmartStudio.vue')).toMatch(/@media \(pointer: coarse\)\s*\{\s*\.ps-serif a\s*\{[\s\S]*?min-height:\s*44px;/)
    expect(readWeb('pages/huong-dan.vue')).toMatch(/@media \(pointer: coarse\)\s*\{\s*\.see-also-link,\s*\.topic-link\s*\{\s*min-height:\s*44px;/)
    expect(readWeb('pages/lich-van-nien.vue')).toMatch(/\.lvn-check input\s*\{[\s\S]*?min-width:\s*44px;\s*min-height:\s*44px;/)
  })

  it('Stage 25: fixes populated-SSR /lich-trinh heading-order, /cong-dong coarse targets, EntityReviews sr-only & eliminates all generic div/span aria-label repo-wide', () => {
    const itinDetail = readWeb('pages/lich-trinh/[id].vue')
    expect(itinDetail).toContain('<PocketPassModal')
    expect(itinDetail).not.toContain('pocket-pass-card')
    expect(readWeb('components/community/CommunitySidebar.vue')).toMatch(/@media \(pointer: coarse\)\s*\{\s*\.mention-link,\s*\.sidebar-more,\s*\.lb-row\s*\{\s*min-height:\s*44px;/)
    expect(readWeb('components/EntityReviews.vue')).toContain('class="rf-image-input sr-only"')

    const genericAriaPattern = /<(?:div|span)\b(?![^>]*\brole=)[^>]*\b:?aria-label=/
    const genericAriaHits: string[] = []
    const walkVueFiles = (dir: string, out: string[] = []): string[] => {
      for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const full = resolve(dir, entry.name)
        if (entry.isDirectory()) walkVueFiles(full, out)
        else if (entry.name.endsWith('.vue')) out.push(full)
      }
      return out
    }
    for (const sub of ['pages', 'components', 'layouts']) {
      for (const file of walkVueFiles(resolve(root, sub))) {
        const tpl = readFileSync(file, 'utf8').split('</template>')[0] ?? ''
        const lines = tpl.split(/\r?\n/)
        lines.forEach((line, idx) => {
          const clean = line.replace(/<!--.*?-->/g, '')
          if (genericAriaPattern.test(clean)) {
            genericAriaHits.push(`${relative(root, file).replace(/\\/g, '/')}:${idx + 1}`)
          }
        })
      }
    }
    expect(genericAriaHits).toEqual([])
  })

  it('Stage 26: enforces DESIGN.md Clean Utility Light-First constitution, drops Fraunces/Lora, purges error.vue slop/duplicate CTAs, and prunes dead files/CSS', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toContain('default_mode: "light"')
    expect(designMd).not.toContain('Bến Đò Lỡ Chuyến')
    expect(designMd).not.toContain('dfii_score')

    const nuxtCfg = readWeb('nuxt.config.ts')
    expect(nuxtCfg).toContain("preference: 'light'")
    expect(nuxtCfg).toContain("fallback: 'light'")
    expect(nuxtCfg).not.toContain("name: 'Fraunces'")
    expect(nuxtCfg).toContain('siteNoindex')
    expect(nuxtCfg).toContain("GTM-NWXP8RCD")

    const errPage = readWeb('error.vue')
    expect(errPage).toContain('Không tìm thấy trang')
    expect(errPage).toContain('Tạm thời không tải được trang')
    expect(errPage).not.toContain('Bến Đò Lỡ Chuyến')
    expect(errPage).not.toContain('Con Nước Tạm Đứng')
    expect(errPage).not.toContain('Ký Sự Ẩm Thực')
    expect(errPage).not.toContain('Chế độ Cứu hộ Ngoại tuyến')

    expect(readWeb('pages/ocop.vue')).not.toContain('guilloche-texture')
    expect(readWeb('pages/theo-mua.vue')).not.toContain('mênh mông')
    expect(readWeb('pages/index.vue')).not.toContain('editorial-italic-accent')
    expect(readWeb('layouts/default.vue')).not.toContain('applySolarThemeIfUnset')

    const homeCss = readWeb('assets/css/home-nocturne.css')
    expect(homeCss).not.toContain('.home-category-index')
    expect(homeCss).not.toContain('.home-native-stories')
    expect(homeCss).not.toContain('.home-ocop')
    expect(readWeb('assets/css/shell.css')).not.toContain('.public-context-bar')
    expect(readWeb('assets/css/components.css')).not.toContain('.why-this-control')
  })

  it('Stage 27: enforces DESIGN.md architecture, purges decorative textures/seals/interstitials, plain-Vietnamese copy, and dead CSS', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toContain('Warm Editorial Parchment')

    // Clean Utility: search input precedes result grid in source order via CatalogPageShell
    const catalogShellSrc = readWeb('components/CatalogPageShell.vue')
    const shellSearchIdx = catalogShellSrc.indexOf('type="search"')
    const shellItemSlotIdx = catalogShellSrc.indexOf('name="item"')
    expect(shellSearchIdx, 'CatalogPageShell missing search input').toBeGreaterThan(-1)
    expect(shellItemSlotIdx, 'CatalogPageShell missing item slot').toBeGreaterThan(-1)
    expect(shellSearchIdx, 'CatalogPageShell should place search bar before results').toBeLessThan(shellItemSlotIdx)
    for (const relPath of [
      'pages/luu-tru.vue',
      'pages/san-pham.vue',
      'pages/ocop.vue',
      'pages/dia-diem/index.vue',
    ]) {
      const src = readWeb(relPath)
      expect(src, `${relPath} missing CatalogPageShell`).toContain('<CatalogPageShell')
      expect(src, `${relPath} missing EntityCard grid`).toContain('<EntityCard')
    }

    // No redundant <CatalogInterstitial on catalog/route/seasonal/event pages
    for (const relPath of [
      'pages/am-thuc.vue',
      'pages/san-pham.vue',
      'pages/ocop.vue',
      'pages/dia-diem/index.vue',
      'pages/tuyen-duong.vue',
      'pages/theo-mua.vue',
      'pages/su-kien.vue',
    ]) {
      expect(readWeb(relPath), `${relPath} still contains CatalogInterstitial`).not.toContain('<CatalogInterstitial')
    }

    // No decorative overlays, seals, or clichés
    expect(readWeb('pages/ocop.vue')).not.toContain('wax-seal')
    expect(readWeb('pages/san-pham.vue')).not.toContain('woven-texture')
    expect(readWeb('pages/dia-diem/index.vue')).not.toContain('almanac-progress')
    expect(readWeb('pages/dia-diem/index.vue')).not.toContain('almanac-route')
    expect(readWeb('pages/gioi-thieu.vue')).not.toContain('bm-motif')
    expect(readWeb('pages/gioi-thieu.vue')).not.toContain('merge-tagline')
    expect(readWeb('pages/du-lich.vue')).not.toContain('catalog-route-trace')
    expect(readWeb('pages/du-lich.vue')).not.toContain('Đọc bằng chứng trước khi quyết định')
    expect(readWeb('pages/du-lich.vue')).not.toContain('Mang lựa chọn sang bản đồ hoặc lịch trình')
    expect(readWeb('pages/am-thuc.vue')).not.toContain('cuisine-divider')
    expect(readWeb('pages/luu-tru.vue')).not.toContain('region-windows')
    expect(readWeb('pages/nguoi-dung/[id].vue')).not.toContain('Bản đồ con nước')
    expect(readWeb('pages/nguoi-dung/[id].vue')).not.toContain('như con nước lớn')

    // Pruned dead CSS selectors must stay removed
    expect(readWeb('assets/css/catalog.css')).not.toContain('.catalog-route-trace')
    expect(readWeb('assets/css/dossier.css')).not.toContain('.dossier-line-item')
    expect(readWeb('assets/css/shell.css')).not.toContain('.tide-pulse-rong')
    expect(readWeb('assets/css/base.css')).not.toContain('.topbar-inner')
  })

  it('Stage 28: enforces DESIGN.md v6.0 across all remaining public hubs with zero spotlights, interstitials, dividers, or decorative hero gadgets', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toMatch(/version:\s*"[467]\.\d+"/)

    const collectPublicPages = (dir: string): string[] => {
      const out: string[] = []
      for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const full = resolve(dir, entry.name)
        const rel = relative(root, full).replace(/\\/g, '/')
        if (entry.isDirectory()) {
          if (rel === 'pages/admin') continue
          out.push(...collectPublicPages(full))
        } else if (entry.name.endsWith('.vue')) {
          out.push(rel)
        }
      }
      return out
    }

    const publicPages = collectPublicPages(resolve(root, 'pages'))
    expect(publicPages.length).toBeGreaterThan(20)
    for (const relPath of publicPages) {
      const src = readWeb(relPath)
      expect(src, `${relPath} must not use <CatalogSpotlight`).not.toContain('<CatalogSpotlight')
      expect(src, `${relPath} must not use <CatalogInterstitial`).not.toContain('<CatalogInterstitial')
      expect(src, `${relPath} must not contain catalog-divider`).not.toContain('catalog-divider')
    }

    expect(readWeb('pages/lich-trinh/index.vue')).not.toContain('day-arc-strip')
    expect(readWeb('pages/tuyen-duong.vue')).not.toContain('route-vignette')
    expect(readWeb('pages/tuyen-duong.vue')).not.toContain('Tiếp tục hành trình Vĩnh Long của bạn')
    expect(readWeb('pages/khu-vuc/[area].vue')).not.toContain('area-hero-bloom')
    expect(readWeb('pages/le-hoi.vue')).not.toContain('etiquette-box')
    expect(readWeb('pages/le-hoi.vue')).not.toContain('Ba dòng lễ hội')
    expect(readWeb('pages/le-hoi.vue')).toContain('type="search"')

    const catalogCss = readWeb('assets/css/catalog.css')
    expect(catalogCss).not.toContain('.catalog-divider')
    expect(catalogCss).toMatch(/\.afl-remove\s*\{[^}]*min-width:\s*44px;[^}]*min-height:\s*44px;/s)
    expect(catalogCss).toMatch(/\.afl-clear-all\s*\{[^}]*min-width:\s*44px;[^}]*min-height:\s*44px;/s)
    expect(readWeb('assets/css/events.css')).not.toContain('.etiquette-box')
  })

  it('Stage 29: enforces DESIGN.md v6.0 with zero decorative SVG hero motifs, halos, in-grid dividers, and non-Vietnamese typos', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toMatch(/version:\s*"[467]\.\d+"/)

    const collectPublicPages = (dir: string): string[] => {
      const out: string[] = []
      for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const full = resolve(dir, entry.name)
        const rel = relative(root, full).replace(/\\/g, '/')
        if (entry.isDirectory()) {
          if (rel === 'pages/admin') continue
          out.push(...collectPublicPages(full))
        } else if (entry.name.endsWith('.vue')) {
          out.push(rel)
        }
      }
      return out
    }

    const publicPages = collectPublicPages(resolve(root, 'pages'))
    expect(publicPages.length).toBeGreaterThan(20)
    for (const relPath of publicPages) {
      const src = readWeb(relPath)
      expect(src, `${relPath} must not contain bm-motif`).not.toContain('bm-motif')
      expect(src, `${relPath} must not contain wp-hero-motif`).not.toContain('wp-hero-motif')
      expect(src, `${relPath} must not contain int-grid-divider`).not.toContain('int-grid-divider')
      expect(src, `${relPath} must not contain int-halo-`).not.toContain('int-halo-')
      expect(src, `${relPath} must not contain empty-hint-halo`).not.toContain('empty-hint-halo')
      expect(src, `${relPath} must not contain non-Vietnamese opening quote „`).not.toContain('„')
    }

    expect(readWeb('pages/du-lich.vue')).not.toContain('nhịp hành trình')
    expect(readWeb('pages/tao-lich-trinh.vue')).not.toContain('tạo hành trình')
    expect(readWeb('pages/tim-kiem.vue')).toContain('“{{ q }}”')

    const catalogCss = readWeb('assets/css/catalog.css')
    expect(catalogCss).not.toContain('.type-pill')
    expect(catalogCss).not.toContain('.region-window')
    const darkOverridesCss = readWeb('assets/css/dark-overrides.css')
    expect(darkOverridesCss).not.toContain('.type-pill')
    expect(darkOverridesCss).not.toContain('.type-name')
  })

  it('Stage 30: enforces DESIGN.md v6.0 with zero SVG film-grain noise overlays, flat hero borders, and clean Vietnamese UI copy', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toMatch(/version:\s*"[467]\.\d+"/)

    const varsCss = readWeb('assets/css/variables.css')
    expect(varsCss).not.toContain('--grain')
    expect(varsCss).not.toContain('feTurbulence')

    const collectFiles = (dir: string, ext: string, skipAdmin = false): string[] => {
      const out: string[] = []
      for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const full = resolve(dir, entry.name)
        const rel = relative(root, full).replace(/\\/g, '/')
        if (entry.isDirectory()) {
          if (skipAdmin && rel === 'pages/admin') continue
          out.push(...collectFiles(full, ext, skipAdmin))
        } else if (entry.name.endsWith(ext)) {
          out.push(rel)
        }
      }
      return out
    }

    const targets = [
      ...collectFiles(resolve(root, 'assets/css'), '.css'),
      ...collectFiles(resolve(root, 'components'), '.vue'),
      ...collectFiles(resolve(root, 'pages'), '.vue', true),
    ]
    expect(targets.length).toBeGreaterThan(80)
    for (const relPath of targets) {
      const src = readWeb(relPath)
      expect(src, `${relPath} must not reference var(--grain)`).not.toContain('var(--grain)')
      expect(src, `${relPath} must not contain cover-grain`).not.toContain('cover-grain')
      expect(src, `${relPath} must not contain ehp-grain`).not.toContain('ehp-grain')
      expect(src, `${relPath} must not contain pg-empty-grain`).not.toContain('pg-empty-grain')
      expect(src, `${relPath} must not contain empty-illust-grain`).not.toContain('empty-illust-grain')
    }

    const catalogCss = readWeb('assets/css/catalog.css')
    expect(catalogCss).toContain('box-shadow: none;')
    expect(catalogCss).not.toContain('0 12px 36px')
    expect(catalogCss).not.toContain('0 16px 44px')

    expect(readWeb('components/ward/WardTerroirDigest.vue')).not.toContain('giao thoa')
    expect(readWeb('components/DetailAeoSummary.vue')).not.toContain('tận hưởng')
    expect(readWeb('pages/dia-diem/[id].vue')).toMatch(/desc-toggle-icon[\s\S]*?<IconLine\s+name="chevron-down"/)
  })

  it('Stage 31: enforces DESIGN.md v6.0 crisp opaque surfaces, zero flat-surface glassmorphism, and flat card borders', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toMatch(/version:\s*"[467]\.\d+"/)

    const catalogCss = readWeb('assets/css/catalog.css')
    expect(catalogCss).toMatch(/\.catalog-stats\s*\{[^}]*box-shadow:\s*none;/s)
    expect(catalogCss).toMatch(/\.wake-hero-stats\s*\{[^}]*box-shadow:\s*none;/s)
    expect(catalogCss).not.toContain('backdrop-filter: blur(14px)')

    const nocturneCss = readWeb('assets/css/home-nocturne.css')
    expect(nocturneCss).not.toContain('0 12px 28px')
    expect(nocturneCss).not.toContain('backdrop-filter')

    expect(readWeb('components/ItineraryCard.vue')).not.toContain('card-rule')
    expect(readWeb('components/SavedEntityCard.vue')).not.toContain('saved-card-rule')
    expect(readWeb('components/SkeletonGrid.vue')).not.toContain('sk-rule')

    const diaDiemVue = readWeb('pages/dia-diem/index.vue')
    expect(diaDiemVue).not.toContain('backdrop-filter')
    expect(diaDiemVue).toContain('<CatalogPageShell')

    expect(readWeb('pages/kham-pha/[interest].vue')).not.toContain('var(--color-material-river), var(--color-material-amber)')
    expect(readWeb('pages/danh-ba.vue')).not.toContain('var(--color-material-river) 0%, var(--color-material-amber)')
  })

  it('Stage 32: enforces DESIGN.md v6.0 browser-verified minimalism — zero SVG hero motifs/ghost photos/rainbow heading ticks, clean search/planner/contact/map surfaces, and properly capitalized plain Vietnamese', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toMatch(/version:\s*"[467]\.\d+"/)

    const varsCss = readWeb('assets/css/variables.css')
    expect(varsCss).not.toContain('--hero-motif-waves')
    expect(varsCss).not.toContain('linear-gradient(180deg, var(--river-600)')
    expect(varsCss).not.toContain('linear-gradient(180deg, var(--river-legacy-dark)')
    expect(varsCss).toContain('--sediment-tick: var(--color-action);')

    const catalogCss = readWeb('assets/css/catalog.css')
    expect(catalogCss).not.toContain('--hero-motif-waves')
    expect(catalogCss).not.toContain('.catalog-hero::before')
    expect(catalogCss).not.toContain("url('/img/cat-am-thuc.webp')")
    expect(catalogCss).not.toContain("url('/img/cat-ocop.webp')")
    expect(catalogCss).not.toContain("url('/img/cat-le-hoi.webp')")
    expect(catalogCss).not.toContain("url('/img/spread/cu-lao-an-binh-1024.webp')")
    expect(readWeb('pages/le-hoi.vue')).not.toContain("url('/img/cat-le-hoi.webp')")
    expect(readWeb('pages/su-kien.vue')).not.toContain("url('/img/cat-le-hoi.webp')")
    expect(readWeb('pages/theo-mua.vue')).not.toContain("url('/img/spread/cu-lao-an-binh-1024.webp')")

    const nocturneCss = readWeb('assets/css/home-nocturne.css')
    expect(nocturneCss).not.toContain('--hero-motif-waves')
    expect(nocturneCss).not.toContain('backdrop-filter: blur(16px)')
    expect(nocturneCss).not.toMatch(/\.home \.block\s*\{[^}]*content-visibility:\s*auto/)

    expect(readWeb('components/home/HomeCuratedShowcase.vue')).not.toContain('backdrop-filter: blur(8px)')
    expect(readWeb('components/home/HomeCuratedShowcase.vue')).not.toMatch(/\.home-curated-satellite__num\s*\{[^}]*font-style:\s*italic/)
    expect(readWeb('components/home/HomeCommunityFeed.vue')).not.toContain('box-shadow: var(--shadow-card-ambient)')

    const searchVue = readWeb('pages/tim-kiem.vue')
    expect(searchVue).not.toContain('.search-row-hero::before')
    expect(searchVue).not.toMatch(/\.search-row-hero \.search-input-wrap input::placeholder\s*\{[^}]*font-style:\s*italic/)
    expect(searchVue).not.toContain('Đang được hỏi nhiều')
    expect(searchVue).toContain('Tìm kiếm phổ biến')

    const duLichVue = readWeb('pages/du-lich.vue')
    expect(duLichVue).not.toContain('Đọc toàn bộ chỉ mục')
    expect(duLichVue).not.toContain('nhịp khám phá')
    expect(duLichVue).not.toContain('Dòng địa bàn phản ánh trực tiếp')
    expect(duLichVue).not.toContain('<p>Lọc theo nhu cầu</p>')
    expect(duLichVue).not.toContain('<p>Nguồn và độ mới</p>')

    const amThucVue = readWeb('pages/am-thuc.vue')
    expect(amThucVue).not.toContain('Nét riêng ẩm thực miệt vườn sông nước')
    expect(amThucVue).toContain('<CatalogPageShell')

    const mapVue = readWeb('pages/ban-do.vue')
    expect(mapVue).not.toContain('ngay cả khi bản đồ nền chưa tải')

    const plannerStudio = readWeb('components/planner/PlannerSmartStudio.vue')
    expect(plannerStudio).not.toContain('class="ps-row ps-scroll"')
    expect(plannerStudio).toContain('.builder-shell { padding: 0; box-shadow: none; overflow: hidden; }')

    const lienHeVue = readWeb('pages/lien-he.vue')
    expect(lienHeVue).not.toContain('ombudsman-tag')
    expect(lienHeVue).not.toContain('.card-icon::before')
    expect(lienHeVue).not.toMatch(/\.contact-card::before\s*\{[^}]*font-style:\s*italic/)

    const legalCss = readWeb('assets/css/legal.css')
    expect(legalCss).not.toMatch(/\.bm-sub\s*\{[^}]*font-style:\s*italic/)
    expect(legalCss).toMatch(/\.brand-masthead\s*\{[^}]*border-radius:\s*var\(--radius-surface\)/)

    const guideVue = readWeb('pages/huong-dan.vue')
    expect(guideVue).not.toContain('linear-gradient(120deg, color-mix(in srgb, var(--color-material-river)')

    const manifestTs = readWeb('utils/pageManifest.ts')
    expect(manifestTs).not.toContain('_PFULL.toLowerCase()')
    expect(manifestTs).toContain('const _PFULL_INLINE = `tỉnh ${_PNAME}`')
    expect(manifestTs).not.toContain('Miệt vườn sông nước, cù lao xanh mát')

    const detailVue = readWeb('pages/dia-diem/[id].vue')
    expect(detailVue).toContain('const localized = AREA_META[area]?.name || \'\'')

    // GTM & indexing settings must remain intact
    const nuxtCfg = readWeb('nuxt.config.ts')
    expect(nuxtCfg).toContain('GTM-NWXP8RCD')
    expect(nuxtCfg).toContain('siteNoindex')

    // Clean header placeholder & zero SVG waves in empty states
    const shellCss = readWeb('assets/css/shell.css')
    expect(shellCss).toMatch(/@media\s*\(max-width:\s*960px\)\s*\{[\s\S]*?\.public-shell-menu-button\s*\{[\s\S]*?display:\s*inline-flex;/)
    expect(shellCss).toContain('@media (max-width: 1240px) and (min-width: 961px)')
    expect(readWeb('layouts/default.vue')).toContain('placeholder="Tìm kiếm…"')

    expect(catalogCss).toContain('.catalog-sticky-bar')
    expect(catalogCss).not.toContain('.block .empty-state::before')

    // WCAG contrast & upright typography in events.css
    const eventsCss = readWeb('assets/css/events.css')
    expect(eventsCss).toContain('.register-su-kien .lunar-label { color: var(--color-warning); }')
    expect(eventsCss).not.toMatch(/\.lunar-label\s*\{[^}]*font-style:\s*italic/)

    // /theo-mua deduped hero subtitle & zero SVG flood wave texture
    const theoMuaVue = readWeb('pages/theo-mua.vue')
    expect(theoMuaVue).not.toContain('data:image/svg+xml')
    expect(theoMuaVue).not.toContain('${seasonQuarter.value.note} Khám phá')

    // /tao-lich-trinh unclipped placeholders, deduped tide badge, zero SVG wave empty state
    const taoLichTrinhVue = readWeb('pages/tao-lich-trinh.vue')
    expect(taoLichTrinhVue).not.toContain('planner-summary-water-row')
    expect(taoLichTrinhVue).not.toContain('.premium-empty-state::before')
    expect(taoLichTrinhVue).not.toContain('VD: 2 ngày khám phá Vĩnh Long')

    // /tuyen-duong, /luu-tru, /huong-dan, /dia-diem, CommunitySidebar clean upright craft
    const tuyenDuongVue = readWeb('pages/tuyen-duong.vue')
    expect(tuyenDuongVue).not.toContain('backdrop-filter: blur(6px)')
    expect(tuyenDuongVue).not.toContain('border-image: linear-gradient(90deg, var(--color-material-river)')
    expect(tuyenDuongVue).not.toMatch(/\.route-name\s*\{[^}]*font-style:\s*italic/)

    const luuTruVue = readWeb('pages/luu-tru.vue')
    expect(luuTruVue).not.toContain('stay-tile-motif')
    expect(luuTruVue).not.toMatch(/\.stay-tile::before\s*\{[^}]*font-style:\s*italic/)

    expect(guideVue).not.toMatch(/\.qs-num\s*\{[^}]*font-style:\s*italic/)
    expect(readWeb('pages/dia-diem/index.vue')).not.toMatch(/\.stamp-caption\s*\{[^}]*font-style:\s*italic/)
    expect(readWeb('components/community/CommunitySidebar.vue')).not.toMatch(/\.sidebar-kicker\s*\{[^}]*font-style:\s*italic/)
  })

  it('Stage 33: enforces DESIGN.md v6.0 shell/logo/search fix, banner catalog heads, 3-tier cards, single-color active chips, and zero remaining rainbow/italic/slop artifacts', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toContain('version: "7.0"')

    // 1. Shell logo deduplication ("Vĩnh Long 360 - " -> "Vĩnh Long 360.vn"), Vietnamese footer normalization & non-overlapping search
    const layoutVue = readWeb('layouts/default.vue')
    expect(layoutVue).toContain(".replace(/[-–—\\s]+$/g, '')")
    expect(layoutVue).toContain('PUBLIC_LEGAL_ROUTES')
    expect(layoutVue).toContain('footerDisclaimer')
    const shellCss = readWeb('assets/css/shell.css')
    expect(shellCss).toMatch(/\.public-shell-search\s+input\s*\{[^}]*width:\s*100%;[^}]*min-width:\s*0;[^}]*box-sizing:\s*border-box;/s)

    // 2. Single semantic action color for FilterChips, crisp flat cards, zero decorative counters/dots/sheen
    const varsCss = readWeb('assets/css/variables.css')
    expect(varsCss).toContain('--chip-active-bg: var(--color-action);')
    expect(varsCss).toContain('--chip-active-text: var(--color-on-action);')

    const cardsCss = readWeb('assets/css/cards.css')
    expect(cardsCss).not.toMatch(/\.card-dateline::before\s*\{[^}]*font-style:\s*italic/)
    expect(cardsCss).not.toContain('.card-type::before')
    expect(cardsCss).not.toContain('.card::before')
    expect(cardsCss).toMatch(/\.card\s*\{[^}]*box-shadow:\s*none;/s)

    const catalogCss = readWeb('assets/css/catalog.css')
    expect(catalogCss).not.toMatch(/\.card-dateline::before\s*\{[^}]*font-style:\s*italic/)
    expect(catalogCss).not.toContain('.result-meta::before')
    expect(catalogCss).toContain('.catalog-head')
    expect(catalogCss).toContain('.catalog-sticky-bar')

    // 3. SourceMark self-sized + quiet unknown compact state; FreshnessLine avoids contradictory unknown+date string
    const sourceMark = readWeb('components/SourceMark.vue')
    expect(sourceMark).toContain('align-self: flex-start;')
    expect(sourceMark).toContain(".source-mark--compact[data-source-tier='unknown']")
    const freshnessLine = readWeb('components/FreshnessLine.vue')
    expect(freshnessLine).toContain('showOnlyDate')

    // 4. Homepage clean 4-block utility layout without decorative italic counters or fallback hacks
    const nocturneCss = readWeb('assets/css/home-nocturne.css')
    expect(nocturneCss).not.toContain('.home-season-row__body::before')
    expect(nocturneCss).not.toContain('.hero-kicker::before')
    expect(nocturneCss).toContain('.home-bento-1-4')
    expect(readWeb('components/home/HomeCuratedShowcase.vue')).not.toContain('home-curated-showcase__eyebrow')
    const commFeed = readWeb('components/home/HomeCommunityFeed.vue')
    expect(commFeed).toContain('Hướng dẫn cho:')
    expect(commFeed).toContain('v-for="p in displayPosts"')
    expect(readWeb('components/home/HomeRegionalDirectoryStrip.vue')).not.toContain('Sông Tiền — Cổ Chiên')
    expect(readWeb('assets/css/base.css')).not.toContain('transition: background .35s var(--ease-out), color .35s var(--ease-out)')

    // 5. Zero remaining 3-color rainbow bars & plain Vietnamese across catalog/utility pages
    for (const rel of ['pages/san-pham.vue', 'pages/ocop.vue', 'pages/thong-bao.vue', 'pages/tuyen-duong.vue', 'components/SearchAutocomplete.vue']) {
      expect(readWeb(rel), `${rel} must not contain 3-color rainbow gradient`).not.toContain('var(--color-material-river) 0%, var(--color-material-amber)')
    }
    expect(readWeb('pages/du-lich.vue')).not.toContain('Danh mục du lịch Vĩnh Long')
    expect(readWeb('pages/san-pham.vue')).not.toContain('Phiên chợ')
    expect(readWeb('pages/san-pham.vue')).not.toContain('Chợ phiên')
    expect(readWeb('pages/am-thuc.vue')).not.toMatch(/\.cuisine-tile::before\s*\{[^}]*font-style:\s*italic/)
    expect(readWeb('pages/am-thuc.vue')).not.toContain('wake-hero-eyebrow')
    const luuTru = readWeb('pages/luu-tru.vue')
    expect(luuTru).not.toContain('wake-hero-eyebrow')
    expect(luuTru).toContain('<CatalogPageShell')
    expect(readWeb('pages/ban-do.vue')).not.toContain('dateline-eyebrow')

    const cfg = JSON.parse(readRepo('config/province.config.json'))
    expect(cfg.home.curatedShowcase.title).toBe('Điểm đến tiêu biểu Vĩnh Long')
    expect(cfg.home.curatedShowcase.lead.title).not.toContain('—')
    expect(cfg.home.culinaryTrail.title).toBe('Món ngon tiêu biểu Vĩnh Long')

    // GTM & indexing settings remain intact
    const nuxtCfg = readWeb('nuxt.config.ts')
    expect(nuxtCfg).toContain('GTM-NWXP8RCD')
    expect(nuxtCfg).toContain('siteNoindex')
  })

  it('Stage 33 review hardening: dark-mode badge contrast, SSR broken-img fallback, desktop FilterChips wrap, real Vinh Long start hubs, zero leaked jargon & zero residual rainbow gradients', () => {
    // 1. Dark-mode WCAG 2.2 AA badge contrast tokens
    const cardsCss = readWeb('assets/css/cards.css')
    expect(cardsCss).not.toContain('color: var(--night-clay, var(--color-material-clay))')
    expect(cardsCss).toContain('color: var(--color-action)')
    expect(cardsCss).toContain('color: var(--color-success)')

    // 2. EntityCard catches pre-hydration 404 images on mount
    const entityCard = readWeb('components/EntityCard.vue')
    expect(entityCard).toContain('checkHydratedBrokenImg')
    expect(entityCard).toContain('naturalWidth === 0')

    // 3. FilterChips wraps cleanly on desktop without unconditional fade clipping
    const filterChips = readWeb('components/FilterChips.vue')
    expect(filterChips).toContain('flex-wrap: wrap;')
    expect(filterChips).toContain('data-fade-right')

    // 4. Smart planner resolves Vinh Long start hubs (provinceSlug / province-vl) & unclipped title bar
    const plannerEngine = readWeb('utils/smartPlannerEngine.ts')
    expect(plannerEngine).toContain("provinceSlug === 'vinh-long'")
    expect(plannerEngine).toContain("provinceId === 'province-vl'")
    const plannerStudio = readWeb('components/planner/PlannerSmartStudio.vue')
    expect(plannerStudio).toContain('ps-title-group')

    // 5. Compact catalog headers & removed redundant single-area filters
    const catalogCss = readWeb('assets/css/catalog.css')
    expect(catalogCss).toContain('.catalog-head h1')
    expect(catalogCss).toContain('.catalog-sticky-bar')
    expect(readWeb('pages/dia-diem/index.vue')).not.toContain('areaFilterOptions')
    expect(readWeb('pages/ocop.vue')).not.toContain('areaFilterOptions')
    expect(readWeb('pages/le-hoi.vue')).toContain('v-if="allEvents.length > 0 && areaCounts.length > 1"')
    expect(readWeb('pages/tuyen-duong.vue')).toContain('v-if="Object.keys(CURRENT_AREA_META).length > 1"')
    expect(readWeb('pages/lich-trinh/index.vue')).not.toContain('124 xã, phường tỉnh Vĩnh Long')
    expect(readWeb('pages/tim-kiem.vue')).not.toContain('124 xã, phường tỉnh Vĩnh Long')

    // 6. Zero leaked dev jargon & AI-slop copy
    expect(readWeb('components/public/MapListSurface.vue')).not.toContain('nguồn đối chiếu chính')
    expect(readWeb('components/public/MapFallback.vue')).not.toContain('nguồn đối chiếu chính')
    expect(readWeb('utils/routesContent.ts')).not.toContain('Vòng lặp')
    expect(readWeb('utils/routesContent.ts')).not.toContain('chợ phiên')
    expect(readWeb('pages/bang-xep-hang.vue')).not.toMatch(/\.podium-quote\s*\{[^}]*font-style:\s*italic/)
    expect(readWeb('components/DetailAeoSummary.vue')).not.toContain('nhịp sống')
    expect(readWeb('components/DetailAeoSummary.vue')).not.toContain('quán bản địa')
    expect(readWeb('pages/theo-mua.vue')).not.toContain('nhịp sống')

    // 7. Zero residual 3-color rainbow gradients across ALL components and pages
    const formerRainbowFiles = [
      'pages/bang-xep-hang.vue',
      'pages/khu-vuc/[area].vue',
      'pages/lich-trinh/index.vue',
      'pages/lich-trinh/[id].vue',
      'pages/nguoi-dung/[id].vue',
      'pages/xa-phuong/[id].vue',
      'pages/tuyen-duong.vue',
      'components/AuthModal.vue',
      'components/EmptyState.vue',
      'components/EntityFeed.vue',
      'components/NearbyEntities.vue',
      'components/NotificationBell.vue',
      'components/OnboardingSheet.vue',
      'components/PostCard.vue',
      'components/ReviewStats.vue',
      'components/UserMenu.vue',
      'assets/css/events.css',
    ]
    for (const rel of formerRainbowFiles) {
      const content = readWeb(rel)
      expect(content, `${rel} must not contain 3-color light rainbow gradient`).not.toContain('var(--color-material-river) 0%, var(--color-material-amber)')
      expect(content, `${rel} must not contain 3-color dark rainbow gradient`).not.toContain('var(--river-legacy-dark), var(--amber-500)')
      expect(content, `${rel} must not contain 3-color dark rainbow gradient 0%`).not.toContain('var(--river-legacy-dark) 0%, var(--amber-500)')
    }

    // 8. Detail page: no nested sidebar scroll trap & no duplicate mobile primary CTA
    const detailCss = readWeb('assets/css/detail.css')
    expect(detailCss).not.toMatch(/\.detail-aside\s*\{[^}]*overflow-y:\s*auto/)
    expect(detailCss).toContain('body:has(.sticky-cta-bar) .detail-action-dock .action-dock__primary')

    // 9. Area catalog uses clean .catalog-head without translucent dark scrim overlays & route rail dots sit left of stop text
    expect(readWeb('pages/khu-vuc/[area].vue')).not.toContain('area-stats')
    expect(readWeb('pages/tuyen-duong.vue')).toContain('position: absolute; left: -31px; top: 1px;')
  })

  it('Stage 34: enforces DESIGN.md v6.0 browser-audited contrast, 44px touch targets, hydration safety, SSR legal titles/H1s, markdown-free cards, zero decorative counters & clean above-the-fold layouts', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toContain('version: "7.0"')

    // 1. WCAG 2.2 AA contrast fixes (.badge.ocop-5 & .auth-user-loading)
    const cardsCss = readWeb('assets/css/cards.css')
    expect(cardsCss).not.toContain('counter(editorial-plate')
    expect(cardsCss).toMatch(/\.badge\.ocop-5\s*\{[^}]*color:\s*var\(--color-warning\);/s)
    expect(readWeb('assets/css/components.css')).not.toContain('.auth-user-loading { opacity: .55; }')
    expect(readWeb('assets/css/components.css')).toContain('.auth-user-loading { opacity: 1;')

    // 2. 44px WCAG touch targets across desktop theme toggle, fact-copy, map row titles, offseason festival links & planner stops
    const shellCss = readWeb('assets/css/shell.css')
    expect(shellCss).toMatch(/\.theme-mode-control\s+button::before\s*\{[^}]*min-width:\s*44px;\s*min-height:\s*44px;/s)
    const detailCss = readWeb('assets/css/detail.css')
    expect(detailCss).toMatch(/\.fact-copy\s*\{[^}]*width:\s*44px;\s*height:\s*44px;/s)
    expect(detailCss).not.toContain('.key-fact-item::before')
    const catalogCss = readWeb('assets/css/catalog.css')
    expect(catalogCss).not.toContain('counter(discovery-plate')
    expect(catalogCss).toContain('.chip {')
    expect(catalogCss).toMatch(/\.chip\s*\{[^}]*gap:\s*var\(--space-2\);/s)
    expect(catalogCss).toContain('.page > :is(.catalog-hero, .wake-hero, .atlas-hero) + .block')
    expect(catalogCss).toMatch(/\.map-result-row__title\s*\{[^}]*min-height:\s*44px;/s)
    expect(catalogCss).toContain('max-height: min(65dvh, 560px);')
    const eventsCss = readWeb('assets/css/events.css')
    expect(eventsCss).not.toContain('.ledger-row::before')
    expect(eventsCss).toContain('.offseason-preview-item a {')
    expect(readWeb('components/planner/PlannerSmartStudio.vue')).toContain('.ps-serif a { display: inline-flex; align-items: center; min-height: 44px; }')

    // 3. Hydration-safe useScrollProgress, SSR-ready legal pages, non-contradictory /cong-dong error/empty states, markdown-free entity teasers
    const scrollProg = readWeb('composables/useScrollProgress.ts')
    expect(scrollProg).toContain('const isCssDriven = ref(false)')
    expect(scrollProg).toContain('isCssDriven.value = true')
    expect(readWeb('composables/useEntityStory.ts')).toContain('function stripMarkdown(')

    for (const [rel, sym] of [
      ['pages/gioi-thieu.vue', 'ABOUT_PAGE'],
      ['pages/chinh-sach-bao-mat.vue', 'LEGAL_PRIVACY'],
      ['pages/dieu-khoan-su-dung.vue', 'LEGAL_TERMS'],
    ] as const) {
      const src = readWeb(rel)
      expect(src, `${rel} should await legal-content fetch for SSR`).toContain('await useFetch')
      expect(src, `${rel} should use ${sym} SSR fallback`).toContain(sym)
    }
    expect(readWeb('pages/cong-dong.vue')).toContain('<CommunityFeedEmptyStates\n          v-if="!ugcUnavailable && !searchMode"')

    // 4. Layout & copy cleanup across homepage, catalog, seasonal, directory, contact, map, search & settings
    expect(readWeb('assets/css/base.css')).toContain('.footer-logo .logo .dot { color: var(--color-action); }')
    expect(readWeb('pages/du-lich.vue')).not.toContain('chỉ mục')
    expect(readWeb('pages/theo-mua.vue')).toContain('class="catalog-sticky-bar"')
    expect(readWeb('pages/theo-mua.vue')).not.toContain('— đi đâu, ăn gì?')
    expect(readWeb('pages/theo-mua.vue')).not.toContain('Sông nước dâng cao —')
    expect(readWeb('pages/danh-ba.vue')).toContain('.dir-emergency-head {')
    expect(readWeb('pages/danh-ba.vue')).not.toContain('<span class="stat-num">1</span>')
    expect(readWeb('pages/lien-he.vue')).not.toContain('<span aria-hidden="true">●</span>')
    expect(readWeb('pages/lien-he.vue')).not.toContain('có mã tra cứu — bạn')
    expect(readWeb('pages/tim-kiem.vue')).not.toContain('trending-dot')
    expect(readWeb('components/SmartRecommendations.vue')).toContain("v-if=\"title !== 'Địa điểm gợi ý'\"")
    expect(readWeb('pages/tao-lich-trinh.vue')).not.toContain('chuyến đi của bạn — chọn')
    expect(readWeb('pages/dia-diem/[id].vue')).not.toContain('nguồn công khai — chưa')
    expect(readWeb('pages/cai-dat.vue')).not.toContain('>TÀI KHOẢN<')
    expect(readWeb('components/home/HomeDecisionLedger.vue')).not.toContain('<p>Chọn nhanh</p>')
    expect(readWeb('pages/index.vue')).not.toMatch(/<template #fallback>[\s\S]*?<SkeletonGrid :count="2" \/>/)

    // 5. Stage 34 follow-up hardening: dark-mode .badge.new-badge WCAG AA contrast, 44px homepage satellite links,
    //    truthful/non-overflowing /ban-do count label, mobile /theo-mua non-clipping & dark active month,
    //    valid /tuyen-duong tri-region border colors, clean mobile legal masthead & zero stray breadcrumb hairline
    const entityCard = readWeb('components/EntityCard.vue')
    expect(entityCard).not.toContain('rgba(var(--success-rgb), .22)')
    expect(entityCard).toContain('color-mix(in srgb, var(--color-success) 30%, transparent)')

    const showcase = readWeb('components/home/HomeCuratedShowcase.vue')
    expect(showcase).toMatch(/\.home-curated-satellite__title\s+a\s*\{[^}]*min-height:\s*44px;/s)

    const banDo = readWeb('pages/ban-do.vue')
    expect(banDo).not.toContain('điểm gần nhất')
    expect(banDo).toMatch(/\.controls\.map-filters\s+\.result-meta\s*\{[^}]*white-space:\s*normal;/s)

    const theoMua = readWeb('pages/theo-mua.vue')
    expect(theoMua).toContain('class="catalog-sticky-bar"')
    expect(theoMua).toContain('aria-label="Chọn tháng"')

    const tuyenDuong = readWeb('pages/tuyen-duong.vue')
    expect(tuyenDuong).not.toContain('border-block-start-color: var(--cat-experience)')
    expect(tuyenDuong).toContain('border-block-start-color: var(--color-material-clay)')

    expect(readWeb('assets/css/legal.css')).toContain('align-items: stretch; text-align: left;')
    expect(readWeb('components/Breadcrumb.vue')).not.toContain('border-bottom: .5px solid var(--line);')
    expect(readWeb('pages/chinh-sach-bao-mat.vue')).not.toContain('bm-tick')
    expect(readWeb('pages/dieu-khoan-su-dung.vue')).not.toContain('bm-tick')
    expect(readWeb('pages/gioi-thieu.vue')).not.toContain('<cite>— Sứ mệnh vinhlong360</cite>')

    // 6. GTM & indexing settings remain intact
    const nuxtCfg = readWeb('nuxt.config.ts')
    expect(nuxtCfg).toContain('GTM-NWXP8RCD')
    expect(nuxtCfg).toContain('siteNoindex')

    // 7. v4.0 Clean Utility audit regression guards (detail evidence visible, remaining catalogs unified,
    //    Account/Settings/AdminCP Vietnamese normalization & River Teal accent)
    const detailCssAudit = readWeb('assets/css/detail.css')
    expect(detailCssAudit).not.toMatch(/\.fact-evidence\s*\{\s*display:\s*none\b/)
    expect(readWeb('pages/dia-diem/[id].vue')).toContain('Thêm vào lịch trình')

    for (const rel of ['pages/lich-trinh/index.vue', 'pages/danh-ba.vue', 'pages/tuyen-duong.vue', 'pages/theo-mua.vue']) {
      const src = readWeb(rel)
      expect(src, `${rel} must not contain .catalog-stats`).not.toContain('catalog-stats')
      expect(src, `${rel} must not contain grid--asymmetric`).not.toContain('grid--asymmetric')
    }

    expect(readWeb('pages/tim-kiem.vue')).toContain('cat-search')
    expect(readWeb('pages/ban-do.vue')).toContain('cat-map')
    expect(readWeb('pages/tim-kiem.vue')).toContain("freshness_status === 'stale'")

    expect(readWeb('pages/cai-dat.vue')).not.toContain('Quầy tiếp tân')
    expect(readWeb('pages/cai-dat.vue')).not.toContain('>Username ')
    expect(readWeb('pages/tai-khoan.vue')).not.toContain('Trung tâm tài khoản')
    expect(readWeb('components/AvatarPlaceholder.vue')).toContain('var(--color-brand)')

    const adminLayout = readWeb('layouts/admin.vue')
    expect(adminLayout).not.toContain('.admin-brand .dot { color: var(--color-material-amber);')
    expect(readWeb('public/css/admin-bundle.css')).not.toContain('.admin-brand .dot { color: var(--color-material-amber);')
    expect(adminLayout).toContain('formatAdminRole')
    const adminIndex = readWeb('pages/admin/index.vue')
    expect(adminIndex).toContain('Bảng điều khiển - Quản trị')
    expect(adminIndex).not.toContain('ops cockpit')
    expect(adminIndex).not.toContain("backup: 'backup'")
  })
})
