---
name: VinhLong360 Minimalist Editorial & Local Guide Constitution
version: "3.8"
project_id: "5074017185594308685"
title: "VinhLong360 - Cổng thông tin Du lịch, Địa điểm & Sản phẩm Vĩnh Long"
date: "2026-12-14"
status: "active"
standard: "Minimalist Editorial UI / WCAG 2.2 AA-AAA / Core Web Vitals"
invariants:
  - "B1: Database Immutable"
  - "B6: Sha256 Match"
  - "B7: Read-Only Sanctum"
  - "CLAUDE §1.7: Zero Fake Data & Graceful Collapse"
  - "A11Y: WCAG 2.2 AA/AAA (Contrast >= 4.5:1 / >= 7:1, High-Glare >= 14:1, Touch >= 44px)"
colors:
  default_mode: "parchment"
  primary: "#035A69"
  primary-hover: "#00434E"
  brand: "#95402B"
  brand-hover: "#722B1A"
  success: "#255D34"
  warning: "#855A16"
  error: "#BD413F"
  canvas-light: "#F9F7F1"
  surface-light: "#FDFCF9"
  surface-raised-light: "#FFFFFF"
  text-light: "#081A16"
  text-muted-light: "#415450"
  border-light: "#DBD7CD"
  canvas-dark: "#071210"
  surface-dark: "#111D1B"
  surface-raised-dark: "#1D2927"
  text-dark: "#EDEBE5"
  text-muted-dark: "#A4B1AE"
  action-dark: "#7DAEBA"
  brand-dark: "#C78575"
  glare-canvas: "#ffffff"
  glare-ink: "#000000"
  glare-border: "#12100e"
typography:
  editorial-font: "Lora"
  body-font: "Be Vietnam Pro"
  metadata-font: "ui-monospace"
  elder-scale: 1.25
  elder-line-height: 2.0
spacing:
  base: 4px
  scale: [4, 8, 12, 16, 24, 32, 48, 64]
  max-width: 1280px
  measure-read: 68ch
radii:
  control: 8px
  surface: 12px
  sheet: 20px
  pill: 999px
---

# Hiến Pháp Thiết Kế Vĩnh Long 360 v3.8 — Giao Diện Tối Giản & Chuẩn Mực Địa Phương

> **Phiên bản:** 3.8 (Cập nhật: 2026-12-14)  
> **Trạng thái:** Hoạt động (Active) — Nguồn quy chuẩn duy nhất cho giao diện Vĩnh Long 360.  
> **Định hướng:** Hiện đại, tối giản, rõ ràng theo hướng Tourism-First (ưu tiên tra cứu điểm đến, tìm kiếm nhanh, ẩm thực, OCOP, bản đồ và lịch trình).  
> **Ranh giới phương tiện:** Không tự phát audio hay video; trải nghiệm dựa trên bố cục sạch, chữ rõ, tốc độ tải nhanh.

---

## 1. Nguyên Tắc Thiết Kế Cốt Lõi

1. **Rõ ràng trước, trang trí sau (Catalog-First & Above-the-Fold):** Mọi thành phần trên màn hình phải phục vụ trực tiếp nhu cầu tra cứu của người dùng (tìm kiếm địa điểm, xem chi tiết, mở bản đồ, lập lịch trình, tra cứu thời tiết và danh bạ). Hero danh mục (`.catalog-hero`, `.wake-hero`, `.atlas-hero`) phải giữ bố cục ngang gọn gàng, rút gọn đệm trên của khối lọc liền sau hero (`padding-top: var(--space-3)`) để bộ lọc, lưới kết quả và bản đồ (`/ban-do`) hiện rõ ngay trong khung nhìn đầu tiên. Toàn bộ trang công khai loại bỏ hoàn toàn `<CatalogSpotlight>`, `<CatalogInterstitial>`, `.catalog-divider`, eyebrow lặp nghĩa sát ngay trên tiêu đề (`H1`/`H2`, kể cả `Chọn nhanh`, `TÀI KHOẢN`, `VỀ VINHLONG360`, `LIÊN HỆ`), số thứ tự trang trí trên thẻ/danh sách (`01 ·`, `.card-dateline::before`, `.key-fact-item::before`, `.ledger-row::before`, `.home-season-row__body::before`, `.cuisine-tile::before`), chấm màu trang trí (`.card-type::before`, `.result-meta::before`, `.trending-dot`), gạch ngang trang trí trước kicker (`.hero-kicker::before`), dải đa sắc 3 màu còn sót, huy hiệu giả lập, họa tiết SVG Hero không tương tác, ảnh nền mờ chìm dưới chữ trên hub Hero, hào quang icon, lớp nhiễu hạt SVG (`--grain`), thẻ kính bóng mờ (`.card::before`), và không hiển thị trùng lặp đồng thời trạng thái lỗi dịch vụ (`503`) với trạng thái trống. Mọi trích đoạn mô tả trên thẻ bắt buộc bóc tách sạch cú pháp Markdown thô (`##`, `**`, link) trước khi hiển thị.
2. **Tiếng Việt phổ thông chuẩn mực & Anti AI Slop:** Ngôn ngữ ngắn gọn, chính xác, tự nhiên như người địa phương sử dụng hằng ngày, viết hoa đúng danh từ riêng (`tỉnh Vĩnh Long`, tuyệt đối không viết thường `tỉnh vĩnh long` và không để lộ mã slug thô hoặc chữ tiếng Anh như `Admin` trên giao diện công khai). Chuẩn hóa tên thương hiệu đầu và chân trang đồng bộ màu điểm nhấn `360` (`var(--color-brand)`), tuyệt đối không lặp `360 360`, không hiển thị mâu thuẫn độ mới hoặc số lượng bản đồ (`414` so với `120`), không để bài hướng dẫn nội bộ (`Hướng dẫn cho:`) lọt vào trích dẫn cộng đồng. Cấm từ sáo rỗng, sến súa (`chỉ mục`, `nhịp khám phá`, `chợ phiên`, `sổ vàng`, `bếp quê châu thổ`, `người bản địa`), dấu gạch dài thừa (`—`) trong văn bản giao diện, dấu chấm than thừa, eyebrow lặp sát ngay trên tiêu đề cùng nghĩa, emoji thay thế icon điều hướng, gradient màu tím/cyan SaaS hoặc biểu tượng lấp lánh (sparkle). Các trang pháp lý và giới thiệu (`/gioi-thieu`, `/chinh-sach-bao-mat`, `/dieu-khoan-su-dung`) phải có `await useFetch` kèm dữ liệu dự phòng chính thức ngay từ SSR để không bao giờ trống `<h1>` hoặc `<title>`.
3. **Sụp đổ thanh lịch (CLAUDE §1.7):** Khi dữ liệu phụ trợ (thời tiết, cộng đồng, API ngoài) chưa sẵn sàng, giao diện thu gọn hoặc hiển thị trạng thái trung thực — tuyệt đối không bịa số liệu, không đánh giá giả.
4. **Tính bất biến dữ liệu (B1, B6, B7):** Cơ sở dữ liệu sản xuất `agent/data/vinhlong360.db` và `web/data.json` luôn ở trạng thái chỉ đọc (read-only), giữ nguyên mã băm SHA-256.

---

## 2. Chế Độ Màu Sáng/Tối & Bảng Màu Chuẩn

### 2.1. Chế độ mặc định (Light-First Default)
- **Mặc định công khai (`parchment` / Nền sáng):** Hệ thống luôn khởi tạo với nền sáng giấy ấm `#F9F7F1` và bề mặt `#FDFCF9` / `#FFFFFF` ngay từ SSR để hình ảnh địa phương, bản đồ và thông tin hiển thị rõ ràng, quen thuộc và không nháy màn hình lúc tải trang.
- **Chuyển chế độ chủ động (`nocturne` / Nền tối):** Người dùng có thể chuyển sang nền tối (`#071210` / `#111D1B` / `#1D2927`) qua nút chuyển giao diện trên thanh điều hướng hoặc trang `/cai-dat`. Hệ thống **không tự ý đổi giao diện theo giờ** để tránh gây bất ngờ hoặc nhấp nháy thị giác.

### 2.2. Bảng màu ngữ nghĩa (Design Tokens — `assets/css/variables.css`)
- **Nền & Bề mặt sáng:** `--color-canvas` (`#F9F7F1`), `--color-surface` (`#FDFCF9`), `--color-surface-raised` (`#FFFFFF`), `--color-border` (`#DBD7CD`).
- **Chữ sáng:** `--color-text` (`#081A16`), `--color-text-muted` (`#415450`).
- **Hành động & Nhấn:** `--color-action` (`#035A69`, hover `#00434E`), `--color-brand` (`#95402B`), `--color-success` (`#255D34`), `--color-warning` (`#855A16`), `--color-error` (`#BD413F`).
- **Nền tối (`nocturne`):** `--night-canvas` (`#071210`), `--night-surface` (`#111D1B`), `--night-raised` (`#1D2927`), `--night-text` (`#EDEBE5`), `--night-muted` (`#A4B1AE`), `--night-river` (`#7DAEBA`), `--night-clay` (`#C78575`).
- **Hợp đồng token màu:** Mọi màu hiển thị phải đi qua semantic token (`--color-*`), không khai báo mã màu hex/rgb thô trong component `.vue` hoặc CSS mới (`check-tri-region-color-debt.mjs` = 0 nợ).

---

## 3. Hệ Thống Chữ (Typography)

Giới hạn đúng **2 họ chữ tiếng Việt chính** (tự host qua `@nuxt/fonts`, bỏ font thừa thứ ba):
1. **`Be Vietnam Pro`** (`--font-sans`): Dùng cho toàn bộ giao diện, điều hướng, biểu mẫu, nút bấm, thẻ thông tin, bảng biểu, số liệu và nội dung đọc chính. Số liệu dùng `font-variant-numeric: tabular-nums`.
2. **`Lora`** (`--font-editorial`): Dùng có kiểm soát cho tiêu đề lớn trang chủ, tiêu đề bài viết/địa điểm. Không ép in nghiêng trang trí nửa tiêu đề (`.editorial-italic-accent` bị loại bỏ).
3. **`ui-monospace`** (`--font-mono`): Dùng cho mã kỹ thuật, tọa độ hoặc nhật ký hệ thống.
- **Độ rộng dòng đọc:** Khống chế tại `--measure-read: 68ch` (`max-width: 65ch–68ch`) cho văn bản mô tả và bài viết.
- **Lệnh cấm:** Tuyệt đối không dùng `Times New Roman`, `Arial` hay tải thêm font không cần thiết.

---

## 4. Bố Cục, Bo Góc & Chuyển Động

- **Thang bo góc cố định 4 bậc:**
  * `--radius-control: 8px` (nút bấm, ô nhập, chip lọc)
  * `--radius-surface: 12px` (thẻ nội dung, bảng thông tin)
  * `--radius-sheet: 20px` (modal, drawer trượt)
  * `--radius-full: 9999px` / `--radius-pill: 999px` (avatar, huy hiệu tròn, pill trạng thái)
- **Mặt phẳng, Chip & Đổ bóng:** Ưu tiên đường viền mảnh `1px solid var(--color-border)` trên nền đục (`var(--color-surface)`) và bo góc nhất quán (`var(--radius-surface)`) cho toàn bộ hub hero, thẻ nội dung (`.card`) và khối thông tin với `box-shadow: none;`. Mọi chip lọc đang chọn (`--chip-active-bg` / `--chip-active-text`, `.chip.active`, `.curated-filter-tab.active`) thống nhất dùng duy nhất một màu hành động ngữ nghĩa (`var(--color-action)` / `var(--color-on-action)`). Thanh tìm kiếm trên đầu trang phải luôn co giãn đúng khung (`min-width: 0; width: 100%;`), không bao giờ đè lên phím tắt `⌘K` hay nút chuyển sáng/tối. Bóng đổ và hiệu ứng mờ nền (`backdrop-filter`) chỉ dùng cho lớp nổi thực sự (dropdown, popover, modal, thanh điều hướng cố định). Cấm hoàn toàn lớp nhiễu hạt SVG (`--grain`), thẻ kính bóng mờ (`.card::before`), họa tiết SVG nền Hero, chấm màu trang trí, số thứ tự in nghiêng và vạch đa sắc 3 màu trang trí.
- **Bố cục trang chủ, bản đồ & danh mục:** Tỉ lệ phân cấp rõ ràng giữa tiêu điểm chính và danh sách phụ, ưu tiên lưới phản hồi theo ngữ cảnh nội dung, đảm bảo ô nhập tìm kiếm và nhóm nút chọn nhanh không bị cắt chữ hoặc tràn ngang, và trang `/ban-do` hiển thị bản đồ/danh sách ngay trong khung nhìn đầu tiên.
- **Chuyển động tiết chế:** Chuyển trạng thái nhẹ (`150ms–350ms`), nút bấm có phản hồi nhấn nhẹ (`scale(0.98)`), hiệu ứng hiện nội dung `.reveal` biên độ nhỏ (`12px`) không gây khoảng trắng trễ khi cuộn, tuân thủ tuyệt đối `@media (prefers-reduced-motion: reduce)`.

---

## 5. Chuẩn Tiếp Cận (WCAG 2.2 AA/AAA) & Công Thái Học

- **Độ tương phản:** Chữ thường đạt tối thiểu `4.5:1`, văn bản chính đạt `>= 7:1` trên nền mặc định; các nhãn trạng thái đặc biệt (`.badge.ocop-5`, `.auth-user-loading`) bắt buộc dùng màu ngữ nghĩa đạt chuẩn WCAG AA (`>= 4.5:1`), cấm giảm `opacity` làm tụt tương phản.
- **Vùng chạm tối thiểu (`>= 44×44px`):** Mọi nút bấm, liên kết điều hướng, nút chuyển sáng/tối trên desktop, nút sao chép (`.fact-copy`), liên kết bản đồ (`.map-result-row__title`), liên kết lịch trình (`.ps-serif a`) và thẻ lọc trên toàn hệ thống phải đạt kích thước tiếp xúc tối thiểu `44×44px` (`--touch-min: 44px`). Thanh tiến trình cuộn (`useScrollProgress`) phải khởi tạo đồng nhất giữa SSR và client trước khi nâng cấp sau `onMounted` để tránh tuyệt đối lỗi hydration mismatch.
- **Chế độ chữ lớn (Elder Mode — §9.1, phím tắt `Alt+E`):** Phóng to cỡ chữ `125%` (`--font-scale-elder: 1.25`), giãn dòng `2.0` (`--line-height-elder: 2.0`), tăng vùng chạm tối thiểu lên `52px` (`--elder-touch-target: 52px`) và giảm chuyển động.
- **Chế độ tương phản ngoài trời (High-Glare Mode — §9.2, phím tắt `Alt+S`):** Kích hoạt `[data-outdoor-contrast="high"]` với nền trắng `#ffffff`, chữ đen `#000000` (tương phản `21:1`), viền `#12100e`, bộ lọc bản đồ `--contrast-glare-map-filter: contrast(1.6) saturate(1.2) brightness(0.95)`, loại bỏ độ mờ nền kính.
- **Vòng tiêu điểm kép & Bàn phím:** `:focus-visible` hiển thị 2 tầng viền (`--focus-ring-inner` + `--focus-ring-outer`), cô lập nền (`inert`) khi mở modal/drawer, hỗ trợ đầy đủ `Escape`, `Tab`, `Skip Link` (`#main-content`), `/` mở tìm kiếm, `J`/`K` chuyển mục.
- **Phóng đại 200%:** Toàn trang không tràn ngang ở `200%` text-scale và browser zoom.

---

## 6. Đồng Bộ Các Phân Hệ Giao Diện & Hiệu Năng

1. **Khung điều hướng (`layouts/default.vue`):** Thanh đầu trang gọn nhẹ, 1 hàng điều hướng chính trên desktop + thanh đáy trên mobile, tích hợp khay tìm kiếm (`SearchDrawer.vue`) và tùy chọn giao diện/trợ năng rõ ràng.
2. **Trang chủ (`pages/index.vue`):** Hero gọn tập trung vào thanh tìm kiếm đa tiêu chí, lối tắt chuyên mục, một thẻ điểm đến tiêu điểm (`HomeFeatureDossier.vue`), khối giới thiệu tuyển chọn (`HomeCuratedShowcase.vue`), gợi ý chọn nhanh, lịch sự kiện/mùa vụ và cộng đồng.
3. **Danh mục, Hub chuyên mục & Chi tiết (`du-lich`, `am-thuc`, `luu-tru`, `san-pham`, `ocop`, `dia-diem`, `le-hoi`, `su-kien`, `khu-vuc/[area]`, `kham-pha/[interest]`, `xa-phuong/[id]`, `lich-trinh`, `tuyen-duong`, `theo-mua`, `dia-diem/[id]`, `bai-viet/[id]`):** Bố cục ưu tiên tra cứu (**Hero gọn → Thanh tìm kiếm & bộ lọc → Lưới kết quả**), phần giải thích ngữ cảnh và FAQ đặt bên dưới lưới; không chèn spotlight/interstitial/divider/strip/motif SVG trang trí dư thừa; đối chiếu nguồn tin minh bạch, hình ảnh đúng tỉ lệ (`CLS <= 0.1`).
4. **Bản đồ & Lịch trình (`ban-do`, `tuyen-duong`, `tao-lich-trinh`, `lich-trinh/[id]`):** Bản đồ tràn khung nhìn cùng thanh công cụ dễ với tay, lịch trình hỗ trợ xem nhanh và in/tải thẻ hành trình (`PocketPassModal.vue`).
5. **Trang lỗi (`error.vue`):** Thông báo trực tiếp nguyên nhân (`Không tìm thấy trang` / `Tạm thời không tải được trang`), một ô tìm kiếm nhanh (cho 404), một lưới 4 lối đi chính không trùng lặp, nút `Về trang chủ` duy nhất và tùy chọn xem thông tin ngoại tuyến (`OfflineTerroirPanel.vue`).
6. **Hiệu năng & Cổng kiểm định:** Tổng CSS gzip duy trì gọn nhẹ dưới ngưỡng ngân sách (`bundle-budget.json`), đảm bảo 0 lỗi `typecheck`, `run_hard.py --all` sạch, `check-tri-region-color-debt.mjs` = 0 nợ, và `check:public-accessibility` đạt chuẩn không vi phạm.
