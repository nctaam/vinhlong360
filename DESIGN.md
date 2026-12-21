---
name: VinhLong360 Contemporary River Magazine Constitution
version: "8.0"
project_id: "5074017185594308685"
title: "Vĩnh Long 360 - Cổng thông tin Du lịch, Địa điểm và Sản phẩm Vĩnh Long"
date: "2026-12-21"
status: "active"
standard: "Contemporary River Magazine / Tonal Gallery + 1px Hairline / WCAG 2.2 AAA / Core Web Vitals 2026"
invariants:
  - "B1: Database Immutable"
  - "B6: Sha256 Match"
  - "B7: Read-Only Sanctum"
  - "CLAUDE §1.7: Zero Fake Data & Graceful Collapse"
  - "A11Y: WCAG 2.2 AA/AAA (Contrast >= 4.5:1 / >= 7:1, High-Glare >= 14:1, Touch >= 44px, 100% Modal Teleport + inert)"
  - "R30.3: rawHex 0/0 outside variables.css/dark-overrides.css; pure var(--z-*) tokens only"
  - "R30.7: CSS public <= 580 KB raw / <= 100 KiB gz (ngưỡng cứng <= 187 KiB gz), JS gz <= 760 KiB, max chunk <= 60 KiB"
  - "R30.8: Strict 4-token radii (control 8px / surface 12px / sheet 20px / pill 999px)"
colors:
  default_mode: "light"
  primary: "#075562"
  primary-hover: "#013E48"
  accent-dark: "#6AC3CC"
  accent-dark-hover: "#87D3DB"
  success: "#215F37"
  warning: "#7C4B00"
  error: "#A8282A"
  canvas-light: "#FAFAF8"
  surface-light: "#FFFFFF"
  surface-subtle-light: "#F1F1EE"
  text-light: "#121616"
  text-muted-light: "#4C5353"
  border-light: "#E0E0DC"
  border-strong-light: "#B9B9B4"
  canvas-dark: "#0A0D0D"
  surface-dark: "#131717"
  surface-subtle-dark: "#181D1D"
  surface-raised-dark: "#1D2323"
  text-dark: "#F0F2F2"
  text-muted-dark: "#ABB3B3"
  border-dark: "#282E2E"
  border-strong-dark: "#3D4444"
  glare-canvas: "#FFFFFF"
  glare-ink: "#000000"
  glare-border: "#12100E"
typography:
  display-font: "Lora"
  primary-font: "Be Vietnam Pro"
  metadata-font: "ui-monospace"
  elder-scale: 1.25
  elder-line-height: 2.0
spacing:
  base: 4px
  scale: [4, 8, 12, 16, 24, 32, 48, 64, 80]
  max-width: 1280px
  measure-read: 64ch
radii:
  control: 8px
  surface: 12px
  sheet: 20px
  pill: 999px
---

# Hiến Pháp Thiết Kế Vĩnh Long 360 v8.0: Tạp Chí Sông Nước Đương Đại

> **Phiên bản:** 8.0 (2026-12-21)  
> **Trạng thái:** Hoạt động (Active), là nguồn quy chuẩn duy nhất cho giao diện Vĩnh Long 360 (`vinhlong360.vn`).  
> **Định hướng:** Tạp chí Sông nước Đương đại (Contemporary River Magazine — Kinfolk × Airbnb 2025 × Visit Norway × Apple Newsroom). Triết lý **Tonal Gallery + 1px Hairline**, xóa sổ hoàn toàn bệnh đóng hộp lồng hộp (Box-in-Box) và "nồi lẩu pill", tôn vinh nhiếp ảnh thực tế không viền (Borderless Photo-First), đạt chuẩn tương phản WCAG 2.2 AAA và Core Web Vitals 2026.  
> **Ranh giới phương tiện:** Không tự phát audio hay video; trải nghiệm dựa trên bố cục sạch, chữ rõ, ảnh trung thực, tốc độ tải nhanh.

---

## 1. Triết Lý Bề Mặt: Tonal Gallery + 1px Hairline (Xóa Sổ Box-in-Box)

1. **Luật 0-Hộp mặc định:** Không bọc nội dung vào hộp viền chỉ để nhóm. Tách vùng nội dung bằng **khoảng trắng lớn (`48px–88px`)**, **sắc độ bề mặt tinh tế (`--color-canvas` vs `--color-surface-subtle`)**, và **đường kẻ hairline `1px` (`--color-border`)**.
2. **Ảnh là bề mặt chủ (Borderless Photo-First):** Thẻ địa điểm, món ngon, OCOP và nơi lưu trú không vẽ khung viền bao quanh cả chữ lẫn ảnh. Khung ảnh bo sắc `12px` (`--radius-surface`) kèm viền nội biên siêu mảnh chống lẫn nền, phần chữ đặt trực tiếp trên canvas với mép trái căn thẳng theo mép ảnh.
3. **Lớp nổi có điều kiện (`--shadow-float`):** Chỉ dùng nền `--color-surface`, viền hairline `1px` và bóng khuếch tán nhuộm tông mực (`--shadow-float`, opacity `<= 0.09`) cho 4 vật thể nổi thực sự: thanh tìm kiếm nổi, thẻ tác vụ sticky trang chi tiết, popover/dropdown và modal/drawer.
4. **Sụp đổ thanh lịch & Bất biến dữ liệu (B1, B6, B7, CLAUDE §1.7):** Cơ sở dữ liệu `agent/data/vinhlong360.db` và `web/data.json` luôn chỉ đọc. Khi thiếu ảnh thực tế, dùng **Khung Biên Tập Tối Giản** (`--color-surface-subtle` + hairline `1px` + biểu tượng nét mảnh + chú thích `Chưa có ảnh thực tế`), tuyệt đối không tạo ảnh giả hay gradient màu mè.

---

## 2. Bảng Màu Sứ Trung Tính / Than Đá Đạt Chuẩn WCAG 2.2 AAA

Tất cả màu giao diện đi qua semantic token `--color-*` trong `web-nuxt/assets/css/variables.css` (cặp OKLCH hiện đại + sRGB fallback), khóa **0 mã hex thô** ngoài `variables.css`/`dark-overrides.css` (`R30.3`) và **1 màu nhấn duy nhất** (Deep River Teal / Mist Teal).

| Vai trò Token | Sáng (Porcelain & Deep River Teal) | Tối (Obsidian River & Mist Teal) | Tương phản đo được (sRGB / OKLCH) |
|---|---|---|---|
| `--color-canvas` (`--alluvial-paper` / `--night-canvas`) | `#FAFAF8` · `oklch(98.5% 0.003 105)` | `#0A0D0D` · `oklch(15.5% 0.005 195)` | Nền chính sứ trung tính (bỏ vàng ố) |
| `--color-surface` (`--surface-white` / `--night-surface`) | `#FFFFFF` · `oklch(100% 0 0)` | `#131717` · `oklch(20.0% 0.006 195)` | Bề mặt nổi / modal / input / dock |
| `--color-surface-subtle` | `#F1F1EE` · `oklch(95.7% 0.004 105)` | `#181D1D` · `oklch(22.5% 0.007 195)` | Dải footer, chip nghỉ, khung thiếu ảnh |
| `--color-surface-raised` (`--night-raised`) | `#FFFFFF` · `oklch(100% 0 0)` | `#1D2323` · `oklch(25.0% 0.008 195)` | Lớp nổi chế độ tối |
| `--color-border` (`--alluvial-line`) | `#E0E0DC` · `oklch(90.5% 0.005 105)` | `#282E2E` · `oklch(29.5% 0.008 195)` | Đường kẻ hairline `1px` sắc nét |
| `--color-border-strong` | `#B9B9B4` · `oklch(78.5% 0.007 105)` | `#3D4444` · `oklch(38.0% 0.010 195)` | Viền control / input rõ nét |
| `--color-text` (`--mekong-ink` / `--night-text`) | `#121616` · `oklch(19.5% 0.006 200)` | `#F0F2F2` · `oklch(96.0% 0.003 195)` | **17.44 / 17.50:1** (Sáng) · **17.36 / 17.40:1** (Tối) — AAA |
| `--color-text-muted` (`--mekong-muted` / `--night-muted`) | `#4C5353` · `oklch(43.5% 0.008 200)` | `#ABB3B3` · `oklch(76.0% 0.009 195)` | **7.53 / 7.57:1** (Sáng) · **>= 7.5:1** (Tối) — AAA |
| `--color-action` / `--color-brand` (`--river-600` / `--night-river`) | `#075562` · `oklch(41.5% 0.070 212)` | `#6AC3CC` · `oklch(76.5% 0.086 204)` | **8.09 / 8.05:1** (Sáng) · **9.56 / 8.85 / 7.81:1** (Tối) — AAA |
| `--color-action-hover` (`--river-700` / `--night-river-hover`) | `#013E48` · `oklch(33.5% 0.058 212)` | `#87D3DB` · `oklch(82.0% 0.076 204)` | `on-action`: **8.45:1** (Sáng) · **9.56:1** (Tối) |
| `--color-success` / `warning` / `error` | `#215F37` / `#7C4B00` / `#A8282A` | `#7EB38C` / `#D9AB6E` / `#E58179` | **6.69–7.43:1** (Sáng) · **7.20–9.49:1** (Tối) |

---

## 3. Hệ Thống Typography Tiếng Việt (`Lora` + `Be Vietnam Pro`)

- **`Lora` (`500` / `600`, không dùng `700` cho display lớn):** Chỉ dành cho H1 trang chủ/danh mục/chi tiết, H2 chuyên mục trang chủ, tiêu đề thẻ dẫn đầu (Lead feature) và thương hiệu `Vĩnh Long 360`. Đồng bộ `config/ui-token-registry.json` (`typography.editorial = "Lora"`).
- **`Be Vietnam Pro` (`400` / `500` / `600`):** Dùng cho toàn bộ điều hướng, bộ lọc, tên thẻ lưới chuẩn 3–4 cột, siêu dữ liệu (`font-variant-numeric: tabular-nums`) và đoạn văn đọc dài (`17px / 1.68`, `--measure-read: 64ch`).
- **Bảo vệ dấu chồng tiếng Việt:** Giữ `line-height >= 1.16` cho Display H1, `>= 1.22` cho Page H1, `>= 1.35` cho các bậc chữ lớn nhiều dòng, `text-wrap: balance` cho tiêu đề và `text-wrap: pretty` cho đoạn văn.

---

## 4. Bo Góc R30.8, Chuyển Động & Danh Sách Cấm Anti AI Slop v8.0

### 4.1. Khóa cứng 4 token R30.8
- `--radius-control: 8px` (nút, ô nhập, select, thanh tìm kiếm header)
- `--radius-surface: 12px` (khung ảnh thẻ, popover, thẻ tác vụ sticky)
- `--radius-sheet: 20px` (Hero toàn cảnh, modal, bottom sheet)
- `--radius-pill: 999px` (chỉ dành cho filter chip chọn lọc và nút tròn icon đơn — **cấm** biến thanh điều hướng thành pill-in-pill)

### 4.2. Chuyển động tiết chế
- Popover/dropdown: `180ms cubic-bezier(0.23, 1, 0.32, 1)` từ `scale(0.96); opacity: 0` đúng `transform-origin`.
- Mọi hiệu ứng `:hover` chuyển động bọc trong `@media (hover: hover) and (pointer: fine)`; nút điều khiển có phản hồi `:active { transform: scale(0.97); }`; tắt sạch khi `prefers-reduced-motion: reduce`.

### 4.3. Danh sách Cấm Tuyệt Đối (Hard Bans v8.0)
1. **Cấm dấu gạch dài `—`** trong mọi chuỗi UI, tiêu đề, chú thích tiếng Việt.
2. **Cấm hộp lồng hộp (Box-in-Box):** không vẽ viền bao quanh thanh lọc chứa input viền bên trong, không đóng hộp tiêu đề danh mục nền xám/be viền kín.
3. **Cấm "nồi lẩu pill" trên Header:** thanh điều hướng phẳng `64px` desktop / `56px` mobile, chữ trần, active bằng gạch chân mảnh `2px`, tiện ích hiển thị thu gọn thành nút ghost `Aa` (`44×44`) đồng bộ nút Theme.
4. **Cấm badge/pill phân loại đè góc ảnh và dòng lặp chân thẻ:** đưa phân loại xuống dòng meta dưới ảnh; xóa bỏ dòng `Chi tiết ->` và nhãn `Minh họa AI` hiện lặp trên mặt từng thẻ (chuyển công bố nguồn ảnh vào `.sr-only` + `aria-describedby` và colophon cuối trang để bảo toàn `R20.10` / `B7`).
5. **Cấm eyebrow ALL-CAPS vô nghĩa** (`VĨNH LONG 360 · TÀI KHOẢN`, `DANH SÁCH ĐIỂM ĐẾN DU LỊCH`) và dấu vạch dọc `.sediment-tick` bên cạnh H2.
6. **Cấm Drop-cap cổ lỗ** trên trang chi tiết và bài giới thiệu.
7. **Cấm ô bộ lọc `0 kết quả` chiếm chỗ trên đầu trang** (ẩn các nút khu vực có `0 sự kiện`).
8. **Cấm pha màu nhấn thứ hai** vào thành phần điều hướng/lọc; khóa 100% Deep River Teal / Mist Teal.
9. **Cấm FAB Chat che lưới lịch/bản đồ trên mobile:** ẩn `.chat-fab` trên `.map-list-surface`, `.lvn-cal`, `.calendar` (`<= 820px`) và cung cấp lối mở `Hỏi đáp Vĩnh Long` ngay trong mobile drawer.

---

## 5. Kiến Trúc Màn Hình Trọng Tâm (v8.0)

1. **Header & Mobile Shell (`layouts/default.vue`, `shell.css`):** Thanh phẳng `64px` desktop (`56px` mobile), hairline đáy `1px` khi cuộn, liên kết nav chữ trần + gạch chân active `2px`, ô tìm kiếm `var(--radius-control)` (`176px -> 220px` khi focus), cụm phải chỉ còn nút ghost Theme (`44×44`), nút ghost `Aa` (`44×44`) và nút `Đăng nhập` mảnh `var(--radius-control)`.
2. **Trang chủ (`pages/index.vue`, `home-nocturne.css`):** Hero ảnh toàn cảnh bo `20px` không viền ngoài (`min-height: clamp(500px, 64vh, 620px)`), scrim đơn mượt từ đáy lên `58%`, 1 khung tìm kiếm nổi duy nhất (có vạch đứng hairline `1px` trước `Gần bạn`), và **1 thanh chân biên tập liền mạch** (`.home-hero__editorial-bar`) gồm chú thích ảnh dạng text-link bên trái + 6 nút chuyển cảnh typographic tối giản bên phải (mobile thu gọn thành `< 1 / 6 >`). 4 khối dưới giữ 4 hình học lưới riêng (Bento `1+4`, Split `1+3`, OCOP 4 cột, Lưu trú Trio 3 cột) với khoảng thở `clamp(3rem, 5vw, 4.5rem)` và nút lưu tròn kính mờ `36×36` (vùng chạm `44×44`).
3. **Danh mục & Thẻ `EntityCard`:** Đầu trang mở thoáng trực tiếp trên canvas + hairline đáy `1px`; toàn bộ lưới đồng nhất 1 giải phẫu thẻ không viền Photo-First (3 cột desktop / 2 tablet / 1 mobile), không spotlight overlay lệch kiểu.
4. **Trang chi tiết (`/dia-diem/[id]`):** Cụm tiêu đề biên tập sạch -> ảnh bìa sạch không badge đè -> thân bài `17px / 1.68` `64ch` không drop-cap -> cột phải sticky architectural fact sheet (`Chỉ đường` -> `Lưu` + `Chia sẻ` -> bảng thông số `dl` hairline -> khối tin cậy & `Góp ý chỉnh sửa` ở chân cột phải).
