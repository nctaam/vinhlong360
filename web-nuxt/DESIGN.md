---
name: VinhLong360 Clean Utility Local Discovery Constitution
version: "4.0"
project_id: "5074017185594308685"
title: "VinhLong360 - Cổng thông tin Du lịch, Địa điểm & Sản phẩm Vĩnh Long"
date: "2026-12-15"
status: "active"
standard: "Clean Utility UI / WCAG 2.2 AA-AAA / Core Web Vitals"
invariants:
  - "B1: Database Immutable"
  - "B6: Sha256 Match"
  - "B7: Read-Only Sanctum"
  - "CLAUDE §1.7: Zero Fake Data & Graceful Collapse"
  - "A11Y: WCAG 2.2 AA/AAA (Contrast >= 4.5:1 / >= 7:1, High-Glare >= 14:1, Touch >= 44px)"
colors:
  default_mode: "light"
  primary: "#035A69"
  primary-hover: "#00434E"
  accent-dark: "#5EB1C0"
  success: "#1E6B42"
  warning: "#925E0C"
  error: "#C13533"
  canvas-light: "#F7F8F7"
  surface-light: "#FFFFFF"
  surface-subtle-light: "#F1F3F2"
  text-light: "#111817"
  text-muted-light: "#4B5755"
  border-light: "#E2E6E5"
  canvas-dark: "#0D1110"
  surface-dark: "#141918"
  surface-raised-dark: "#1D2423"
  text-dark: "#F1F4F3"
  text-muted-dark: "#A3AEAC"
  border-dark: "#252D2B"
  glare-canvas: "#FFFFFF"
  glare-ink: "#000000"
  glare-border: "#12100E"
typography:
  primary-font: "Be Vietnam Pro"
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

# Hiến Pháp Thiết Kế Vĩnh Long 360 v4.0 — Clean Utility & Tối Giản Chuẩn Mực

> **Phiên bản:** 4.0 (Cập nhật v5.0: 2026-12-16)  
> **Trạng thái:** Hoạt động (Active) — Nguồn quy chuẩn duy nhất cho giao diện Vĩnh Long 360.  
> **Định hướng:** Hiện đại, đơn giản, tiện ích tra cứu địa phương (Search-First Local Discovery & Utility).  
> **Ranh giới phương tiện:** Không tự phát audio hay video; trải nghiệm dựa trên bố cục sạch, chữ rõ, tốc độ tải nhanh.

---

## 1. Nguyên Tắc Thiết Kế Cốt Lõi

1. **Tiện ích tra cứu trước, không chi tiết thừa (Clean Utility & Search-First):** Mọi khối giao diện phải phục vụ trực tiếp nhu cầu tra cứu thực tế (tìm kiếm địa điểm, lọc danh mục, mở bản đồ, lập lịch trình, xem mùa vụ và danh bạ). Loại bỏ hoàn toàn chi tiết trang trí rườm rà, eyebrow lặp nghĩa trên tiêu đề, số thứ tự trang trí (`01 ·`, `.card-dateline`), dải đa sắc, khối cộng đồng trống trên trang chủ, thẻ dossier tách rời trên Hero, thống kê đếm trang trí (`.catalog-stats`, `.wake-hero-stats`), `.mode-dial`, `.star-jump`, spotlight/interstitial, và nhãn "Chưa rõ nguồn" trên từng thẻ danh sách. Mọi trích đoạn mô tả phải bóc sạch cú pháp Markdown thô (`##`, `**`).
2. **Tiếng Việt phổ thông chuẩn mực & Anti AI Slop:** Ngôn ngữ ngắn gọn, chính xác, tự nhiên như người địa phương sử dụng hằng ngày. Viết hoa đúng danh từ riêng (`tỉnh Vĩnh Long`), không để lộ mã slug nội bộ (như `core_anchor`) hay nhãn tiếng Anh (`Admin`) trên giao diện người dùng. Chuẩn hóa thương hiệu `vinhlong360.vn` đồng nhất một điểm nhấn màu River Teal cho `360`, tuyệt đối không lặp `360 360`. Cấm từ sáo rỗng, dấu gạch dài thừa (`—`) trong văn bản giao diện, dấu chấm than thừa, emoji điều hướng, và gradient tím/cyan SaaS.
3. **Sụp đổ thanh lịch (CLAUDE §1.7):** Khi dữ liệu phụ trợ (đánh giá, bài viết cộng đồng, thời tiết, API ngoài) chưa sẵn sàng hoặc trống, giao diện ẩn gọn hoặc thu gọn thanh lịch — không hiện khối lỗi đỏ gây nhiễu trên trang chi tiết và không hiện khung rỗng chiếm màn hình trên trang chủ.
4. **Tính bất biến dữ liệu (B1, B6, B7):** Cơ sở dữ liệu sản xuất `agent/data/vinhlong360.db` và `web/data.json` luôn ở trạng thái chỉ đọc (read-only), giữ nguyên mã băm SHA-256.

---

## 2. Bảng Màu Clean Utility & Chế Độ Sáng/Tối

### 2.1. Mặc định sáng thuần khiết & Tối trung tính
- **Chế độ sáng mặc định (`light` / `#FFFFFF` & `#F7F8F7`):** Khởi tạo ngay từ SSR, nền tổng thể `#F7F8F7`, bề mặt thẻ/bảng `#FFFFFF`, viền mảnh `#E2E6E5`, chữ chính `#111817`, chữ phụ `#4B5755`.
- **Chế độ tối trung tính (`dark` / `#0D1110` & `#141918`):** Chuyển chủ động qua nút trên thanh điều hướng hoặc `/cai-dat` — không tự đổi theo giờ. Nền `#0D1110`, bề mặt `#141918`, bề mặt nổi `#1D2423`, viền `#252D2B`, chữ chính `#F1F4F3`, chữ phụ `#A3AEAC`.

### 2.2. Một màu nhấn chính duy nhất: River Teal
- **Hành động & Thương hiệu (`--color-action` / `--color-brand`):** River Teal `#035A69` (hover `#00434E`) ở nền sáng, `#5EB1C0` ở nền tối. Mọi nút chính, chip đang chọn, tab hoạt động, liên kết nhấn và vòng tiêu điểm thống nhất dùng River Teal.
- **Màu trạng thái ngữ nghĩa (chỉ dùng cho thông báo/huy hiệu):** Thành công (`--color-success`: `#1E6B42`), Cảnh báo (`--color-warning`: `#925E0C`), Lỗi (`--color-error`: `#C13533`).
- **Hợp đồng token màu:** Mọi màu hiển thị đi qua semantic token (`--color-*`) khai báo trong `assets/css/variables.css` (kết hợp lớp nguyên thủy `oklch()` và `color-mix(in oklch, ...)` cho trình duyệt hiện đại cùng fallback sRGB), 0 mã màu hex thô trong component `.vue` hoặc CSS khác (`check-tri-region-color-debt.mjs` = 0 nợ).
- **Nhịp chuyển động (`--ease-ui`):** Dùng `cubic-bezier(0.23, 1, 0.32, 1)` dưới 220ms cho phản hồi bật/mở; viền `1px` phẳng thay cho bóng đổ nặng.

---

## 3. Hệ Thống Chữ (Single-Font `Be Vietnam Pro`)

1. **Họ chữ duy nhất (`Be Vietnam Pro` — `--font-sans`):** Dùng cho toàn bộ giao diện, tiêu đề lớn, thẻ, biểu mẫu, bảng biểu, số liệu và nội dung đọc (tự host qua `@nuxt/fonts` với các weight `400, 500, 600, 700`). Đã gỡ hoàn toàn `Lora` khỏi `@nuxt/fonts` và `variables.css`. Số liệu dùng `font-variant-numeric: tabular-nums`.
2. **Mã kỹ thuật (`ui-monospace` — `--font-mono`):** Dùng cho mã kỹ thuật, tọa độ hoặc bảng nhật ký trong AdminCP.
3. **Độ rộng dòng đọc & Chống từ mồ côi:** Khống chế `--measure-read: 68ch`, `--leading-heading: 1.2`, `--leading-body: 1.6`, `text-wrap: balance` cho tiêu đề, `text-wrap: pretty` cho đoạn văn. Thống nhất khung nội dung `--maxw: 1280px` trên toàn bộ shell, trang chủ, danh mục và chi tiết.

---

## 4. Kiến Trúc Màn Hình Trọng Tâm

1. **Thanh đầu trang & Chân trang (`layouts/default.vue`):**
   - Header 1 hàng gọn (`64–68px`, `--shell-public-header-height: 68px`, khung `1280px`) gồm thương hiệu `vinhlong360.vn`, 5 mục điều hướng chính (`Khám phá`, `Điểm đến`, `Ẩm thực & OCOP`, `Lịch trình`, `Bản đồ`), menu mở nhanh `Tiện ích` (`/theo-mua`, `/le-hoi`, `/danh-ba`, `/lich-van-nien`, `/tuyen-duong`), thanh tìm kiếm nhanh (`>= 44px`, `⌘K`), nút chuyển sáng/tối, trợ năng và đăng nhập/tài khoản. Không bọc khung viên thuốc cồng kềnh quanh nhóm điều hướng.
   - Footer chuẩn 3 cột gọn (`Khám phá`, `Tiện ích & Bản đồ`, `Thông tin & Hỗ trợ`) kèm vùng chạm liên kết `>= 44px`, kết thúc bằng hàng bản quyền, lưu ý tham khảo và liên kết pháp lý/quản trị.
   - Thanh điều hướng đáy di động (`PublicBottomNav.vue`) gồm 5 lối vào trực tiếp (`Trang chủ`, `Du lịch`, `Địa điểm`, `Bản đồ`, `Cá nhân`), vùng chạm `>= 48px` (`52px`), tách lớp rõ với nút trợ lý AI và thanh hành động trang chi tiết.
2. **Trang chủ Search-First 4 khối (`pages/index.vue`):**
   - Khối 1: Hero gọn với tiêu đề rõ, ô tìm kiếm trung tâm (`SearchAutocomplete`) + `Tìm quanh tôi` + 4 lối tắt chuyên mục (`Điểm đến`, `Ẩm thực`, `Đặc sản OCOP`, `Lưu trú`).
   - Khối 2: Điểm nổi bật theo 4 tab chuyển nhanh (`Điểm đến`, `Ẩm thực`, `Đặc sản OCOP`, `Lưu trú`), hiển thị lưới 4 thẻ `EntityCard` cân đối.
   - Khối 3: Dải tiện ích thực tế 4 mục (`Bản đồ địa điểm`, `Lịch trình gợi ý`, `Theo mùa & Lễ hội`, `Danh bạ hành chính`).
   - Khối 4: Chân trang tối giản.
3. **Trang danh mục thống nhất & `EntityCard` 3 tầng:**
   - Mọi trang danh mục dùng cấu trúc: **Breadcrumb → Đầu trang gọn (H1 + mô tả 1 dòng) → Thanh lọc 1 hàng cố định khi cuộn (Tìm kiếm + bộ lọc chính + sắp xếp + đổi lưới/danh sách) → Lưới kết quả**.
   - `EntityCard.vue` hiển thị đúng 3 tầng: (1) Ảnh `4:3` kèm tối đa 1 nhãn ngắn và nút lưu; (2) Tiêu đề + địa điểm; (3) Trích đoạn 1 dòng. Thông tin nguồn/độ mới và thông số chi tiết đặt trong trang chi tiết.
4. **Chi tiết địa điểm, Tài khoản, Cài đặt & AdminCP:**
   - Trang chi tiết loại bỏ thuộc tính slug nội bộ thô (`core_anchor`), chống trùng lặp danh sách liên kết/gợi ý, thu gọn phần đánh giá khi hệ thống cộng đồng chưa kết nối, và giữ đầy đủ bảng thông tin đối chiếu nguồn/độ mới.
   - `/tai-khoan`, `/cai-dat` và `/admin/*` đồng nhất token màu Clean Utility, phông `Be Vietnam Pro`, viền mảnh rõ ràng và tiếng Việt phổ thông tự nhiên.

---

## 5. Chuẩn Tiếp Cận (WCAG 2.2 AA/AAA) & Cổng Kiểm Định

- **Độ tương phản:** Văn bản thường `>= 4.5:1` (mục tiêu `>= 7:1` cho văn bản chính) ở cả chế độ sáng và tối.
- **Vùng chạm tối thiểu (`>= 44×44px`):** Toàn bộ nút, liên kết điều hướng, chip lọc, điều khiển bản đồ và nút đóng mở.
- **Chế độ chữ lớn (`Alt+E`, `125%`), Tương phản ngoài trời (`Alt+S`, `>= 14:1`), Vòng tiêu điểm kép & `forced-colors`:** Hoạt động đầy đủ và không tràn ngang ở zoom `200%`.
- **Cổng kiểm định:** `typecheck`, `vitest run`, `npm run build`, `check_bundle.py`, `run_hard.py --all`, `check-tri-region-color-debt.mjs`, `check:public-accessibility` và kiểm tra trực tiếp trên trình duyệt thật đều đạt.
