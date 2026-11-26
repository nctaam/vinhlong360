// A2 — Per-page content manifest.
// Single source of truth for: (1) the default hero/SEO text of each content
// page, and (2) the admin field metadata that drives the reusable page editor
// at /admin/cai-dat/trang/[slug]. Adding a page = one entry here + one
// usePageContent() call in the page. No new admin component, no new backend.
//
// The CMS stores overrides under the single key `page.<slug>` (a JSON object of
// {field: value}). usePageContent(slug).f(field) returns the override when set,
// else the `default` below. So these defaults stay the canonical content and
// the site renders identically when no override exists / Postgres is down.

import { PROVINCE_CONFIG } from './provinceConfig'

const _BRAND = PROVINCE_CONFIG.identity.brandName
const _DOMAIN = PROVINCE_CONFIG.identity.domain
const _PNAME = PROVINCE_CONFIG.identity.provinceName
const _PFULL = PROVINCE_CONFIG.identity.provinceFullName
const _WARD_COUNT = PROVINCE_CONFIG.identity.wardCount
const _AREA_COUNT = PROVINCE_CONFIG.areas.items.length
const _MERGED_DATE = PROVINCE_CONFIG.identity.mergedDate
const _LEGACY_CSV = PROVINCE_CONFIG.identity.legacyProvinceNames.join(', ')
const _MERGED_FROM_DOTS = PROVINCE_CONFIG.identity.mergedFrom.join(' · ')
const _LEGACY_NOTE = _LEGACY_CSV ? `gồm các vùng ${_LEGACY_CSV} trước ${_MERGED_DATE}` : `${_AREA_COUNT} vùng trước ${_MERGED_DATE}`
const _MERGED_TAG = `${_AREA_COUNT} vùng trước ${_MERGED_DATE}`

export type PageFieldType = 'text' | 'textarea' | 'url'

export interface PageField {
  field: string
  label: string
  input_type: PageFieldType
  description?: string
  default: string
}

export interface PageManifest {
  slug: string        // settings slug → key `page.<slug>`
  title: string       // admin display name
  icon: string        // hub card emoji
  route: string       // public route (for the "view page" link)
  fields: PageField[]
}

/** Standard hero + SEO field set shared by catalog pages. */
function heroSeoFields(o: {
  heroTitle: string
  heroSubtitle: string
  seoTitle: string
  seoDescription: string
  ogTitle?: string
  ogDescription?: string
}): PageField[] {
  return [
    { field: 'hero_title', label: 'Tiêu đề hero (H1)', input_type: 'text', default: o.heroTitle, description: 'Tiêu đề lớn đầu trang' },
    { field: 'hero_subtitle', label: 'Mô tả hero', input_type: 'textarea', default: o.heroSubtitle, description: 'Dòng mô tả dưới tiêu đề' },
    { field: 'seo_title', label: 'SEO title', input_type: 'text', default: o.seoTitle, description: 'Thẻ <title> cho công cụ tìm kiếm' },
    { field: 'seo_description', label: 'SEO description', input_type: 'textarea', default: o.seoDescription, description: 'Meta description' },
    { field: 'og_title', label: 'OG title (chia sẻ MXH)', input_type: 'text', default: o.ogTitle ?? o.seoTitle, description: 'Tiêu đề khi chia sẻ link' },
    { field: 'og_description', label: 'OG description', input_type: 'textarea', default: o.ogDescription ?? o.seoDescription, description: 'Mô tả khi chia sẻ link' },
  ]
}

export const PAGE_MANIFESTS: Record<string, PageManifest> = {
  du_lich: {
    slug: 'du_lich', title: 'Du lịch & trải nghiệm', icon: 'leaf', route: '/du-lich',
    fields: heroSeoFields({
      heroTitle: 'Du lịch & trải nghiệm',
      heroSubtitle: `Miệt vườn sông nước, cù lao xanh mát, làng nghề trăm năm — khám phá ${_PNAME} theo cách của người bản địa.`,
      seoTitle: `Du lịch ${_PFULL} hợp nhất (${_MERGED_TAG}) — ${_BRAND}`,
      seoDescription: `Trải nghiệm bản địa, điểm tham quan, lưu trú, làng nghề và ẩm thực khắp ${_PFULL.toLowerCase()} hợp nhất (${_LEGACY_NOTE}). Lọc theo loại hình, mùa vụ và khu vực.`,
      ogTitle: `Du lịch ${_PNAME} — ${_BRAND}`,
      ogDescription: `Trải nghiệm miệt vườn, điểm tham quan, làng nghề và ẩm thực khắp ${_PNAME}.`,
    }),
  },
  ocop: {
    slug: 'ocop', title: 'Sản phẩm OCOP', icon: 'star', route: '/ocop',
    fields: heroSeoFields({
      heroTitle: 'Sản phẩm OCOP',
      heroSubtitle: `Mỗi xã một sản phẩm — sản phẩm đạt chuẩn OCOP từ ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}), chất lượng được chứng nhận.`,
      seoTitle: `Sản phẩm OCOP ${_PNAME} — Mỗi xã một sản phẩm — ${_BRAND}`,
      seoDescription: `Sản phẩm đạt chuẩn OCOP (Mỗi xã một sản phẩm) từ ${_PFULL.toLowerCase()} hợp nhất (${_LEGACY_NOTE}) — đặc sản theo mùa, xếp hạng sao. Lọc theo số sao, khu vực và mùa vụ.`,
      ogTitle: `Sản phẩm OCOP ${_PNAME} — ${_BRAND}`,
      ogDescription: `Sản phẩm đạt chuẩn OCOP 3-5 sao từ ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).`,
    }),
  },
  san_pham: {
    slug: 'san_pham', title: 'Đặc sản địa phương', icon: 'shopping-bag', route: '/san-pham',
    fields: heroSeoFields({
      heroTitle: 'Đặc sản địa phương',
      heroSubtitle: 'Trái cây theo mùa, đặc sản làm quà, sản phẩm OCOP — biết mùa nào ngon, mua ở đâu, ai sản xuất.',
      seoTitle: `Đặc sản & sản phẩm OCOP ${_PNAME} — ${_BRAND}`,
      seoDescription: `Đặc sản & sản phẩm OCOP ${_PNAME} theo mùa — biết mùa nào ngon, mua ở đâu, ai sản xuất. Lọc theo mùa vụ, sao OCOP và khu vực.`,
      ogTitle: `Đặc sản ${_PNAME} theo mùa — ${_BRAND}`,
      ogDescription: 'Sản phẩm OCOP, trái cây, đặc sản miệt vườn theo mùa vụ.',
    }),
  },
  luu_tru: {
    slug: 'luu_tru', title: 'Lưu trú', icon: 'home', route: '/luu-tru',
    fields: heroSeoFields({
      heroTitle: 'Lưu trú',
      heroSubtitle: `Homestay miệt vườn, nhà nghỉ ven sông, khách sạn phố — chọn nơi nghỉ phù hợp cho chuyến đi ${_PNAME}.`,
      seoTitle: `Lưu trú ${_PNAME} — Homestay, nhà vườn, khách sạn — ${_BRAND}`,
      seoDescription: `Homestay, nhà vườn, khách sạn và nơi nghỉ ở ${_PFULL.toLowerCase()} hợp nhất (${_LEGACY_NOTE}) — chọn chỗ ở phù hợp cho chuyến đi.`,
      ogTitle: `Lưu trú ${_PNAME} — ${_BRAND}`,
      ogDescription: `Homestay, nhà vườn, khách sạn và nơi nghỉ ở ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).`,
    }),
  },
  le_hoi: {
    slug: 'le_hoi', title: 'Lễ hội truyền thống', icon: 'calendar', route: '/le-hoi',
    fields: heroSeoFields({
      heroTitle: 'Lễ hội truyền thống',
      heroSubtitle: `Lễ hội đình miếu, văn hóa dân gian, giỗ danh nhân — truyền thống văn hóa ${_AREA_COUNT} vùng ${_PFULL.toLowerCase()} hợp nhất (trước ${_MERGED_DATE}).`,
      seoTitle: `Lễ hội truyền thống — ${_BRAND}`,
      seoDescription: `Lễ hội đình miếu, văn hóa dân gian, giỗ danh nhân — truyền thống văn hóa ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).`,
      ogTitle: `Lễ hội truyền thống — ${_BRAND}`,
      ogDescription: `Lịch lễ hội truyền thống ${_PNAME}: lễ hội dân gian, văn hóa cộng đồng, giỗ danh nhân và hơn thế.`,
    }),
  },
  su_kien: {
    slug: 'su_kien', title: 'Sự kiện', icon: 'calendar', route: '/su-kien',
    fields: heroSeoFields({
      heroTitle: 'Sự kiện',
      heroSubtitle: `Sự kiện văn hóa, hội chợ, festival và hoạt động sắp diễn ra tại ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).`,
      seoTitle: `Sự kiện — ${_BRAND}`,
      seoDescription: `Sự kiện văn hóa, hội chợ, festival và hoạt động sắp diễn ra tại ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).`,
      ogTitle: `Sự kiện — ${_BRAND}`,
      ogDescription: `Lịch sự kiện ${_PNAME}: hội chợ, festival, hoạt động cộng đồng và hơn thế.`,
    }),
  },
  theo_mua: {
    slug: 'theo_mua', title: 'Theo mùa', icon: 'calendar', route: '/theo-mua',
    fields: [
      { field: 'hero_title', label: 'Tiêu đề hero (H1)', input_type: 'text', default: 'Tháng {month} — đi đâu, ăn gì?', description: 'Để trống = tự điền tháng hiện tại. Nhập text = cố định (mất số tháng động).' },
      { field: 'hero_subtitle', label: 'Mô tả hero', input_type: 'textarea', default: `Trải nghiệm, đặc sản & món ăn đang vào mùa ở ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).` },
      { field: 'seo_title', label: 'SEO title', input_type: 'text', default: `Theo mùa: đi đâu, ăn gì ở ${_PNAME} — ${_BRAND}`, description: 'Để trống = tự điền tháng hiện tại.' },
      { field: 'seo_description', label: 'SEO description', input_type: 'textarea', default: `Trải nghiệm, đặc sản và món ăn đang vào mùa theo từng tháng tại ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).` },
      { field: 'og_title', label: 'OG title (chia sẻ MXH)', input_type: 'text', default: `Bản đồ trải nghiệm theo mùa — ${_BRAND}` },
      { field: 'og_description', label: 'OG description', input_type: 'textarea', default: `Tháng này ${_PNAME} có gì? Khám phá đặc sản & trải nghiệm đúng mùa.` },
    ],
  },
  danh_ba: {
    slug: 'danh_ba', title: 'Danh bạ hành chính', icon: 'building', route: '/danh-ba',
    fields: heroSeoFields({
      heroTitle: 'Danh bạ hành chính',
      heroSubtitle: `Địa chỉ & liên hệ UBND, công an và cơ quan công vụ theo từng xã/phường của ${_PFULL.toLowerCase()} (sau hợp nhất: ${_MERGED_FROM_DOTS} trước ${_MERGED_DATE}).`,
      seoTitle: `Danh bạ hành chính xã/phường — ${_BRAND}`,
      seoDescription: `Địa chỉ, số điện thoại UBND, công an và cơ quan công vụ theo ${_WARD_COUNT} xã/phường ${_PFULL.toLowerCase()} hợp nhất (${_LEGACY_NOTE}).`,
      ogTitle: `Danh bạ hành chính xã/phường — ${_BRAND}`,
      ogDescription: `Địa chỉ, số điện thoại UBND, công an và cơ quan công vụ theo ${_WARD_COUNT} xã/phường ${_PFULL.toLowerCase()} hợp nhất (${_LEGACY_NOTE}).`,
    }),
  },
  tuyen_duong: {
    slug: 'tuyen_duong', title: 'Tuyến đường gợi ý', icon: 'compass', route: '/tuyen-duong',
    fields: heroSeoFields({
      heroTitle: 'Tuyến đường gợi ý',
      heroSubtitle: 'Các vòng khám phá tự lái / xe máy qua miệt vườn, làng nghề và văn hóa bản địa — chọn vòng, lên xe và đi.',
      seoTitle: `Tuyến đường gợi ý — Vòng khám phá ${_PNAME} — ${_BRAND}`,
      seoDescription: `Các tuyến đường tự khám phá qua miệt vườn, làng nghề và văn hóa ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).`,
      ogTitle: `Tuyến đường gợi ý — ${_BRAND}`,
      ogDescription: `Tuyến tự khám phá miệt vườn, làng nghề và văn hóa ${_PNAME}.`,
    }),
  },
  cong_dong: {
    slug: 'cong_dong', title: 'Cộng đồng', icon: 'message', route: '/cong-dong',
    fields: [
      { field: 'hero_title', label: 'Tiêu đề (ẩn, cho screen-reader & SEO)', input_type: 'text', default: `Cộng đồng ${_BRAND}` },
      { field: 'seo_title', label: 'SEO title', input_type: 'text', default: `Cộng đồng du lịch ${_PNAME} — ${_BRAND}` },
      { field: 'seo_description', label: 'SEO description', input_type: 'textarea', default: `Chia sẻ trải nghiệm, đánh giá và kết nối với cộng đồng yêu du lịch ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).` },
      { field: 'og_title', label: 'OG title (chia sẻ MXH)', input_type: 'text', default: `Cộng đồng — ${_BRAND}` },
      { field: 'og_description', label: 'OG description', input_type: 'textarea', default: `Chia sẻ trải nghiệm, đánh giá và kết nối với cộng đồng yêu du lịch ${_PNAME}.` },
    ],
  },
  tim_kiem: {
    slug: 'tim_kiem', title: 'Tìm kiếm', icon: 'search', route: '/tim-kiem',
    fields: heroSeoFields({
      heroTitle: 'Tìm kiếm',
      heroSubtitle: `Tìm đặc sản, trải nghiệm, lưu trú, lễ hội — mọi thứ về ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG}).`,
      seoTitle: `Tìm kiếm — ${_BRAND}`,
      seoDescription: `Tìm kiếm đặc sản, trải nghiệm, lưu trú tại ${_PNAME}.`,
      ogTitle: `Tìm kiếm — ${_BRAND}`,
      ogDescription: `Tìm kiếm đặc sản, trải nghiệm, lưu trú tại ${_PNAME}.`,
    }),
  },
  lich_van_nien: {
    slug: 'lich_van_nien', title: 'Lịch vạn niên', icon: 'moon', route: '/lich-van-nien',
    fields: heroSeoFields({
      heroTitle: 'Lịch vạn niên',
      heroSubtitle: 'Đối chiếu dương lịch và âm lịch Việt Nam (múi giờ UTC+7), can chi và tiết khí. Toàn bộ con số trên trang được tính tại chỗ theo thuật toán thiên văn, không tra bảng chép sẵn.',
      seoTitle: `Lịch vạn niên — âm lịch, can chi, tiết khí | ${_BRAND}`,
      seoDescription: 'Tra âm lịch, can chi ngày/tháng/năm và tiết khí theo múi giờ Việt Nam UTC+7. Đổi ngày dương sang âm và ngược lại. Không có mục ngày tốt — ngày xấu.',
      ogTitle: `Lịch vạn niên — ${_BRAND}`,
      ogDescription: 'Âm lịch, can chi và tiết khí tính theo giờ Việt Nam. Đổi ngày hai chiều.',
    }),
  },
  lien_he: {
    slug: 'lien_he', title: 'Liên hệ', icon: 'mail', route: '/lien-he',
    fields: heroSeoFields({
      heroTitle: 'Liên hệ',
      heroSubtitle: `${_DOMAIN} — Nền tảng du lịch & đặc sản ${_PFULL.toLowerCase()} hợp nhất (${_MERGED_TAG})`,
      seoTitle: `Liên hệ — ${_BRAND}`,
      seoDescription: `Liên hệ ${_DOMAIN}: yêu cầu dữ liệu cá nhân, báo cáo vi phạm, khiếu nại bản quyền, đăng ký quản lý trang.`,
      ogTitle: `Liên hệ — ${_BRAND}`,
      ogDescription: `Liên hệ ${_DOMAIN}: yêu cầu, báo cáo vi phạm, hợp tác quảng bá.`,
    }),
  },
}

export const PAGE_MANIFEST_LIST: PageManifest[] = Object.values(PAGE_MANIFESTS)

export function getPageManifest(slug: string): PageManifest | undefined {
  return PAGE_MANIFESTS[slug]
}

export function pageFieldDefault(slug: string, field: string): string {
  return PAGE_MANIFESTS[slug]?.fields.find(f => f.field === field)?.default ?? ''
}
