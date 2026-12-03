// B5 — canonical default content for the legal pages (privacy, terms).
// Stored as { title, updated_date, seo_title, seo_description, intro, sections }
// where intro/section bodies are markdown-lite (rendered via utils/mdLite).
// The CMS stores an override under `legal.privacy` / `legal.terms`; the page
// merges override-over-default so it renders identically until edited, and an
// admin clearing the override reverts to this (legally-reviewed) default.

import privacyPolicy from '#privacy-policy'
import { mergeLegalDoc } from '../lib/legalMerge'
import type {
  CookieInventoryItem,
  LegalChange,
  LegalDoc,
  LegalMetadata,
  LegalSection,
} from '../lib/legalMerge'

export { mergeLegalDoc }
export type { CookieInventoryItem, LegalChange, LegalDoc, LegalMetadata, LegalSection }

export const decisionRequired = {
  sla_24h_48h: 'Quy trình 24/48 giờ là mục tiêu đang chờ DPO/luật sư phê duyệt, không phải cam kết dịch vụ.',
  residency: 'Nơi lưu trữ dữ liệu cần được xác minh theo hạ tầng thực tế trước khi công bố.',
  processors_subprocessors: 'Danh sách bên xử lý/bên xử lý phụ cần được phê duyệt và công bố theo hợp đồng hiện hành.',
  public_indexing: 'Phạm vi lập chỉ mục công khai cần quyết định riêng; không mặc định nội dung là public-indexed.',
} as const

import { PROVINCE_CONFIG } from './provinceConfig'

const BRAND_NAME = PROVINCE_CONFIG.identity.brandName
const SITE_DOMAIN = PROVINCE_CONFIG.identity.domain
const PROVINCE_NAME = PROVINCE_CONFIG.identity.provinceName
const AREA_COUNT = PROVINCE_CONFIG.areas.items.length
const MERGED_FROM_CSV = PROVINCE_CONFIG.identity.mergedFrom.join(', ')
const MERGED_DATE = PROVINCE_CONFIG.identity.mergedDate

const LEGAL_OWNER = `Chủ quản trị ${BRAND_NAME}`
const LEGAL_CONTACT = '/lien-he (mục “Dữ liệu cá nhân & pháp lý”)'
const COOKIE_INVENTORY: CookieInventoryItem[] = [
  { name: 'vl360_token', runtimeRole: 'issued', owner: BRAND_NAME, purpose: 'Duy trì phiên đăng nhập OTP.', expiry: '30 ngày (SESSION_EXPIRE_DAYS)', sameSite: 'Lax', secure: 'production-only', httpOnly: true, consentControl: 'Cookie cần thiết; được tạo khi đăng nhập và không dùng cho quảng cáo.', retention: 'Xoá khi đăng xuất hoặc hết hạn phiên.', deletion: { path: '/', sameSite: 'Lax', secure: 'production-only', httpOnly: true } },
  { name: 'token', runtimeRole: 'accepted-legacy', owner: BRAND_NAME, purpose: 'Tên cookie phiên cũ vẫn được đọc và xoá để không giữ phiên cũ sau khi đăng xuất.', expiry: 'Không phát hành mới; nếu còn trên trình duyệt thì tuân theo hạn phiên cũ.', sameSite: 'Lax', secure: 'production-only', httpOnly: true, consentControl: 'Tương thích bắt buộc cho phiên cũ; không dùng cho quảng cáo.', retention: 'Xoá khi đăng xuất; không được phát hành bởi phiên bản hiện tại.', deletion: { path: '/', sameSite: 'Lax', secure: 'production-only', httpOnly: true }, deprecation: 'Alias tương thích cũ; client mới chỉ nhận vl360_token.', expiryDecision: 'Chưa có ngày gỡ bỏ trong runtime; chỉ gỡ đọc/xoá sau quyết định của chủ hệ thống.' },
  { name: 'session_token', runtimeRole: 'accepted-legacy', owner: BRAND_NAME, purpose: 'Tên cookie phiên cũ vẫn được đọc và xoá để không giữ phiên cũ sau khi đăng xuất.', expiry: 'Không phát hành mới; nếu còn trên trình duyệt thì tuân theo hạn phiên cũ.', sameSite: 'Lax', secure: 'production-only', httpOnly: true, consentControl: 'Tương thích bắt buộc cho phiên cũ; không dùng cho quảng cáo.', retention: 'Xoá khi đăng xuất; không được phát hành bởi phiên bản hiện tại.', deletion: { path: '/', sameSite: 'Lax', secure: 'production-only', httpOnly: true }, deprecation: 'Alias tương thích cũ; client mới chỉ nhận vl360_token.', expiryDecision: 'Chưa có ngày gỡ bỏ trong runtime; chỉ gỡ đọc/xoá sau quyết định của chủ hệ thống.' },
  { name: 'vl360_trusted', runtimeRole: 'issued', owner: BRAND_NAME, purpose: 'Ghi nhớ thiết bị đã vượt qua thử thách 2FA.', expiry: '90 ngày', sameSite: 'Lax', secure: 'production-only', httpOnly: true, consentControl: 'Cookie cần thiết, chỉ tạo khi người dùng chọn ghi nhớ thiết bị.', retention: 'Xoá khi hết hạn hoặc người dùng xoá thiết bị tin cậy.', deletion: { path: '/', sameSite: 'Lax', secure: 'production-only', httpOnly: true, mechanism: 'Không có phản hồi xoá cookie riêng; xoá thiết bị sẽ thu hồi bản ghi máy chủ, cookie còn lại tự hết hạn.' } },
  { name: 'vl360_chat_owner', runtimeRole: 'issued', owner: BRAND_NAME, purpose: 'Liên kết phiên khách ẩn danh với lịch sử trò chuyện.', expiry: '365 ngày', sameSite: 'Lax', secure: 'production-only', httpOnly: true, consentControl: 'Cookie cần thiết cho chat ẩn danh; không dùng cho quảng cáo.', retention: 'Xoá khi hết hạn hoặc khi người dùng xoá cookie.', deletion: { path: '/', sameSite: 'Lax', secure: 'production-only', httpOnly: true, mechanism: 'Không có phản hồi xoá cookie riêng; người dùng có thể xoá cookie trong trình duyệt.' } },
  { name: 'vl360_case_access', runtimeRole: 'issued', owner: BRAND_NAME, purpose: 'Cấp quyền truy cập tạm thời vào hồ sơ yêu cầu sửa thông tin.', expiry: '15 phút', sameSite: 'Lax', secure: 'production-only', httpOnly: true, consentControl: 'Cookie cần thiết khi đổi biên nhận hồ sơ; không dùng cho quảng cáo.', retention: 'Tự hết hạn sau 15 phút hoặc bị thu hồi.', deletion: { path: '/api/cases', sameSite: 'Lax', secure: 'production-only', httpOnly: true } },
  { name: 'vl360_case_csrf', runtimeRole: 'issued', owner: BRAND_NAME, purpose: 'Double-submit token chống giả mạo thao tác trên hồ sơ yêu cầu sửa thông tin.', expiry: '15 phút', sameSite: 'Lax', secure: 'production-only', httpOnly: false, consentControl: 'Cookie cần thiết cho bảo vệ biểu mẫu; không dùng cho quảng cáo.', retention: 'Tự hết hạn cùng phiên truy cập hồ sơ hoặc bị xoá khi thu hồi.', deletion: { path: '/api/cases', sameSite: 'Lax', secure: 'production-only', httpOnly: false } },
]
const CHANGE_HISTORY: LegalChange[] = [
  { version: '2026.09', date: '02/09/2026', summary: 'Bổ sung danh mục cookie, đầu mối liên hệ và các mục cần phê duyệt trước khi công bố.' },
  { version: '2026.07', date: '29/07/2026', summary: 'Làm rõ thời hạn lưu trữ và quyền yêu cầu xoá dữ liệu.' },
]

const LEGAL_METADATA: LegalMetadata = {
  policyVersion: '2026.09',
  updatedDate: '02/09/2026',
  owner: LEGAL_OWNER,
  contact: LEGAL_CONTACT,
  cookieInventory: COOKIE_INVENTORY,
  changeHistory: CHANGE_HISTORY,
}

export const policyVersion = LEGAL_METADATA.policyVersion
export const updatedDate = LEGAL_METADATA.updatedDate
export const owner = LEGAL_METADATA.owner
export const contact = LEGAL_METADATA.contact
export const cookieInventory = LEGAL_METADATA.cookieInventory
export const changeHistory = LEGAL_METADATA.changeHistory

export const LEGAL_PRIVACY: LegalDoc = {
  title: 'Chính sách bảo mật',
  updated_date: LEGAL_METADATA.updatedDate,
  seo_title: `Chính sách bảo mật — ${BRAND_NAME}`,
  seo_description: `Chính sách bảo mật dữ liệu cá nhân của ${SITE_DOMAIN} theo Luật Bảo vệ dữ liệu cá nhân Việt Nam.`,
  intro: `${SITE_DOMAIN} ("chúng tôi") tôn trọng quyền riêng tư của bạn và tuân thủ Luật Bảo vệ dữ liệu cá nhân (Luật 91/2025/QH15) cùng Nghị định 356/2025/NĐ-CP của Việt Nam.`,
  ...LEGAL_METADATA,
  sections: [
    {
      heading: '1. Dữ liệu chúng tôi thu thập',
      body: '- **Số điện thoại** — để xác thực đăng nhập bằng OTP.\n- **Tên hiển thị, ảnh đại diện** (tuỳ chọn) — để hiển thị trong cộng đồng.\n- **Nội dung bạn đăng** — bài viết, đánh giá, bình luận, ảnh.\n- **Dữ liệu sử dụng** — truy vấn tìm kiếm/hỏi đáp để cải thiện dịch vụ (ẩn danh khi có thể).',
    },
    {
      heading: '2. Mục đích sử dụng',
      body: 'Xác thực tài khoản, hiển thị nội dung cộng đồng, kiểm duyệt, cải thiện chất lượng tìm kiếm và gợi ý du lịch. Chúng tôi **không bán** dữ liệu cá nhân của bạn.',
    },
    {
      heading: '3. Lưu trữ & bảo mật',
      body: `Dữ liệu được lưu trên hạ tầng có kiểm soát truy cập. Mã OTP được băm (hash), không lưu dạng thô. Chúng tôi giữ dữ liệu trong thời gian cần thiết cho mục đích nêu trên hoặc theo yêu cầu pháp luật.

**Với yêu cầu sửa thông tin**, thời hạn là cụ thể chứ không chung chung:
- **Số điện thoại bạn để lại**: xoá sau **90 ngày** kể từ khi hồ sơ được khép lại.
- **Nội dung riêng tư bạn gửi kèm** (ảnh, tài liệu, giá trị bạn báo): xoá sau **365 ngày**.
- **Liên kết thống kê vận hành**: gỡ danh tính sau **730 ngày**; phần còn lại là số liệu ẩn danh.

Bạn có thể rút lại đồng ý bất cứ lúc nào mà không cần chờ hết thời hạn — xem mục 4.`,
    },
    {
      heading: '4. Quyền của bạn',
      body: `- **Truy cập / chỉnh sửa** thông tin tài khoản — phản hồi trong vòng 10 ngày.\n- **Rút lại đồng ý** — trong vòng 15 ngày.\n- **Xoá tài khoản & dữ liệu** — chậm nhất ${privacyPolicy.accountErasureDeadlineDays} ngày kể từ khi yêu cầu xoá tài khoản. Bạn có thể tự xoá trong phần tài khoản, hoặc gửi yêu cầu qua trang [Liên hệ](/lien-he).`,
    },
    {
      heading: '5. Sự cố dữ liệu',
      body: 'Khi xảy ra rò rỉ dữ liệu cá nhân, chúng tôi thông báo cho cơ quan có thẩm quyền trong vòng 72 giờ và thông báo cho người dùng bị ảnh hưởng theo quy định.',
    },
    {
      heading: '6. Liên hệ',
      body: 'Mọi yêu cầu về dữ liệu cá nhân, vui lòng liên hệ qua trang [Liên hệ](/lien-he).',
    },
  ],
}

export const LEGAL_TERMS: LegalDoc = {
  title: 'Điều khoản sử dụng',
  updated_date: LEGAL_METADATA.updatedDate,
  seo_title: `Điều khoản sử dụng — ${BRAND_NAME}`,
  seo_description: `Điều khoản sử dụng nền tảng ${SITE_DOMAIN}: tài khoản, nội dung người dùng, báo cáo & gỡ nội dung.`,
  intro: `Khi sử dụng ${SITE_DOMAIN}, bạn đồng ý với các điều khoản dưới đây.`,
  ...LEGAL_METADATA,
  sections: [
    {
      heading: '1. Tài khoản',
      body: 'Bạn đăng nhập bằng số điện thoại qua mã OTP. Bạn chịu trách nhiệm về hoạt động dưới tài khoản của mình và phải xác thực số điện thoại trước khi đăng nội dung.',
    },
    {
      heading: '2. Nội dung người dùng',
      body: '- Bạn giữ quyền với nội dung mình đăng, nhưng cấp cho chúng tôi quyền hiển thị nội dung đó trên nền tảng.\n- Không đăng nội dung vi phạm pháp luật, sai sự thật, xúc phạm, spam, hoặc xâm phạm bản quyền/quyền riêng tư của người khác.\n- Chúng tôi có quyền gỡ nội dung vi phạm và khoá tài khoản tái phạm.',
    },
    {
      heading: '3. Báo cáo & gỡ nội dung',
      body: `Bạn có thể **báo cáo** nội dung vi phạm bằng nút Báo cáo. Thời gian xử lý phụ thuộc vào mức độ, bằng chứng và nguồn lực tại thời điểm tiếp nhận. Mọi mốc 24/48 giờ là **decisionRequired** — mục tiêu dự kiến đang chờ DPO/luật sư phê duyệt, không phải cam kết dịch vụ.`,
    },
    {
      heading: '4. Nội dung từ nguồn bên thứ ba',
      body: 'Một số thông tin được tổng hợp từ nguồn công khai, có **trích dẫn nguồn và liên kết gốc**. Bản quyền thuộc về tác giả/đơn vị gốc.',
    },
    {
      heading: '5. Miễn trừ trách nhiệm',
      body: 'Thông tin du lịch/đặc sản mang tính tham khảo; giá, giờ mở cửa, mùa vụ có thể thay đổi. Vui lòng kiểm chứng trước khi sử dụng.',
    },
    {
      heading: '6. Liên hệ',
      body: 'Thắc mắc về điều khoản: xem trang [Liên hệ](/lien-he). Xem thêm [Chính sách bảo mật](/chinh-sach-bao-mat).',
    },
  ],
}

const ABOUT_AREA_LIST = PROVINCE_CONFIG.areas.items
  .map((a, idx) => `- **Khu vực ${a.name} (${idx === 0 ? 'trung tâm' : 'cũ'})** — ${a.blurb}`)
  .join('\n')

export const ABOUT_PAGE: LegalDoc = {
  title: `Về ${BRAND_NAME}`,
  seo_title: `Về chúng tôi — ${BRAND_NAME}`,
  seo_description: `${SITE_DOMAIN} là nền tảng giới thiệu du lịch, đặc sản OCOP và cộng đồng cho tỉnh ${PROVINCE_NAME} hợp nhất (${AREA_COUNT} vùng trước ${MERGED_DATE}) — tổng hợp từ nguồn công khai, có trích dẫn.`,
  intro: `${SITE_DOMAIN} là một dự án độc lập, phi lợi nhuận-định-hướng, do một nhóm nhỏ thực hiện nhằm **giới thiệu** du lịch, đặc sản và đời sống cộng đồng của tỉnh ${PROVINCE_NAME} hợp nhất — bao gồm ${AREA_COUNT} khu vực ${MERGED_FROM_CSV} (trước ${MERGED_DATE}). Chúng tôi tổng hợp, sắp xếp lại và liên kết tới các nguồn thông tin công khai để người dân và du khách dễ khám phá vùng đất này.`,
  ...LEGAL_METADATA,
  // About content has its own reviewed publication date, independent of the
  // privacy/terms release metadata shared for ownership and inventory fields.
  updatedDate: '20/06/2026',
  updated_date: '20/06/2026',
  sections: [
    {
      heading: '1. Sứ mệnh',
      body: `Giúp mọi người **khám phá tỉnh ${PROVINCE_NAME} hợp nhất (${AREA_COUNT} vùng trước ${MERGED_DATE}) theo cách của người bản địa** — từ điểm đến, lễ hội, lưu trú đến đặc sản theo mùa và sản phẩm OCOP.\n\nChúng tôi muốn thông tin về vùng đất này trở nên dễ tìm, dễ hiểu và đáng tin cậy, đồng thời giới thiệu đầy đủ giá trị văn hoá, ẩm thực và sản vật địa phương.`,
    },
    {
      heading: `2. Phạm vi: ${AREA_COUNT} vùng đất`,
      body: `Nội dung tập trung vào **tỉnh ${PROVINCE_NAME} hợp nhất (${AREA_COUNT} vùng trước ${MERGED_DATE})** gồm:\n${ABOUT_AREA_LIST}\n\nMỗi vùng có bản sắc riêng, và chúng tôi cố gắng phản ánh điều đó một cách tôn trọng.`,
    },
    {
      heading: '3. Chỉ giới thiệu — không đặt hàng, không thanh toán',
      body: `${SITE_DOMAIN} là **kênh giới thiệu thông tin**, không phải sàn thương mại điện tử.\n- Chúng tôi **không nhận đặt hàng, đặt phòng (booking) hay thanh toán** trên trang.\n- Chúng tôi **không thu hoa hồng** trên bất kỳ giao dịch nào của bạn với cơ sở.\n- Khi bạn quan tâm một sản phẩm hay dịch vụ, chúng tôi chỉ cung cấp **thông tin liên hệ** (điện thoại, Zalo) để bạn trao đổi trực tiếp với cơ sở.\n\nMọi giao dịch, giá cả và cam kết là **giữa bạn và cơ sở cung cấp**; chúng tôi không phải một bên trong giao dịch đó.`,
    },
    {
      heading: '4. Nguồn dữ liệu & tính độc lập',
      body: 'Phần lớn thông tin được **tổng hợp từ các nguồn công khai** (cổng thông tin địa phương, báo chí, tài liệu mở) và đóng góp của cộng đồng.\n- Chúng tôi **trích dẫn nguồn và dẫn liên kết gốc**, không đăng lại nguyên văn các bài báo.\n- Chúng tôi **không sao chép, lưu trữ lại (re-host) nội dung hay hình ảnh có bản quyền**; bản quyền thuộc về tác giả/đơn vị gốc.\n- Thông tin **mùa vụ, giá, giờ mở cửa và địa điểm chỉ mang tính tham khảo** — vui lòng xác nhận với cơ sở hoặc địa phương trước khi sử dụng.\n\nDự án **độc lập về biên tập**; việc một cơ sở được giới thiệu nổi bật (nếu có) sẽ được ghi rõ ràng và không làm thay đổi thông tin khách quan.',
    },
    {
      heading: '5. Cộng đồng & kiểm duyệt',
      body: 'Người dùng có thể đóng góp bài viết, đánh giá, bình luận và hình ảnh.\n- Nội dung do cộng đồng đăng được **kiểm duyệt** nhằm hạn chế sai lệch, spam và vi phạm.\n- Bạn có thể **báo cáo** nội dung không phù hợp bằng nút Báo cáo; chúng tôi xem xét và xử lý các khiếu nại hợp lệ.\n- Vui lòng đóng góp thông tin trung thực và tôn trọng cộng đồng.',
    },
    {
      heading: '6. Bảo mật & pháp lý',
      body: 'Chúng tôi tôn trọng quyền riêng tư của bạn và tuân thủ **quy định pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và nội dung trực tuyến**.\n\nChi tiết về dữ liệu chúng tôi thu thập và quyền của bạn, xem [Chính sách bảo mật](/chinh-sach-bao-mat) và [Điều khoản sử dụng](/dieu-khoan-su-dung).',
    },
    {
      heading: '7. Liên hệ & hợp tác',
      body: 'Bạn là cơ sở muốn được giới thiệu, cập nhật thông tin, hay đề xuất hợp tác quảng bá? Chúng tôi rất mong nhận được phản hồi.\n\nLiên hệ qua trang [Liên hệ](/lien-he) hoặc gửi đề xuất hợp tác để chúng tôi cùng quảng bá vùng đất này tốt hơn.',
    },
  ],
}

// Stable camelCase metadata views keep legal consumers independent from the
// legacy snake_case CMS document shape.
export const privacy = {
  policyVersion: LEGAL_PRIVACY.policyVersion,
  updatedDate: LEGAL_PRIVACY.updatedDate,
  owner: LEGAL_PRIVACY.owner,
  contact: LEGAL_PRIVACY.contact,
  cookieInventory: LEGAL_PRIVACY.cookieInventory,
  changeHistory: LEGAL_PRIVACY.changeHistory,
  decisionRequired,
}

export const terms = {
  policyVersion: LEGAL_TERMS.policyVersion,
  updatedDate: LEGAL_TERMS.updatedDate,
  owner: LEGAL_TERMS.owner,
  contact: LEGAL_TERMS.contact,
  cookieInventory: LEGAL_TERMS.cookieInventory,
  changeHistory: LEGAL_TERMS.changeHistory,
  decisionRequired,
}

/**
 * Merge an admin override over the About page default. The About page shares the
 * exact LegalDoc shape, so this reuses mergeLegalDoc; kept as a named export so
 * the page reads `mergeAboutDoc(get('page.about', {}), ABOUT_PAGE)` clearly.
 */
export function mergeAboutDoc(override: unknown, def: LegalDoc = ABOUT_PAGE): LegalDoc {
  return mergeLegalDoc(override, def)
}
