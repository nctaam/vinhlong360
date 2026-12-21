---
name: VinhLong360 Warm Editorial Parchment & River Teal Constitution
version: "7.0"
project_id: "5074017185594308685"
title: "Vĩnh Long 360 - Cổng thông tin Du lịch, Địa điểm và Sản phẩm Vĩnh Long"
date: "2026-12-21"
status: "active"
standard: "Warm Editorial Parchment / River Teal / WCAG 2.2 AA-AAA / Core Web Vitals 2026"
invariants:
  - "B1: Database Immutable"
  - "B6: Sha256 Match"
  - "B7: Read-Only Sanctum"
  - "CLAUDE §1.7: Zero Fake Data & Graceful Collapse"
  - "A11Y: WCAG 2.2 AA/AAA (Contrast >= 4.5:1 / >= 7:1, High-Glare >= 14:1, Touch >= 44px, 100% Modal Teleport + inert)"
  - "R30.7: CSS public <= 900 KB raw / <= 135 KiB gz (ngưỡng cứng <= 187 KiB gz), JS gz <= 760 KiB (target <= 695 KiB), max chunk <= 60 KiB"
colors:
  default_mode: "light"
  primary: "#035A69"
  primary-hover: "#00434E"
  accent-dark: "#5EB1C0"
  success: "#1E6B42"
  warning: "#8A5608"
  error: "#B92E2C"
  canvas-light: "#FAF7F0"
  surface-light: "#FFFFFF"
  surface-subtle-light: "#F3EDE2"
  text-light: "#1C1917"
  text-muted-light: "#57534E"
  border-light: "#E7DFD2"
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
  display-font: "Lora"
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
  control: 10px
  surface: 16px
  sheet: 24px
  pill: 999px
---

# Hiến Pháp Thiết Kế Vĩnh Long 360 v7.0: Giấy Ấm Tạp Chí và River Teal

> **Phiên bản:** 7.0 (2026-12-21)  
> **Trạng thái:** Hoạt động (Active), là nguồn quy chuẩn duy nhất cho giao diện Vĩnh Long 360 (`vinhlong360.vn`).  
> **Định hướng:** Giao diện tạp chí địa phương ấm áp và tối giản (Clean Utility, 2-Surface Hairline Discipline), giữ bản sắc River Teal Vĩnh Long, phân trang SSR `12/24`, chuẩn WCAG 2.2 AA/AAA và Core Web Vitals 2026.  
> **Ranh giới phương tiện:** Không tự phát audio hay video; trải nghiệm dựa trên bố cục sạch, chữ rõ, tốc độ tải nhanh.

---

## 1. Nguyên Tắc Thiết Kế Cốt Lõi

1. **Tiện ích tra cứu trước, không chi tiết thừa (Clean Utility & Search-First):** Mọi khối giao diện phải phục vụ trực tiếp nhu cầu tra cứu thực tế (tìm kiếm địa điểm, lọc danh mục, mở bản đồ, lập lịch trình, xem mùa vụ và danh bạ). Loại bỏ hoàn toàn chi tiết trang trí rườm rà, eyebrow lặp nghĩa trên tiêu đề, số thứ tự trang trí (`01 ·`, `.card-dateline`), dải đa sắc, khối cộng đồng trống trên trang chủ, thẻ dossier tách rời trên Hero, thống kê đếm trang trí (`.catalog-stats`, `.wake-hero-stats`), `.mode-dial`, `.star-jump`, spotlight/interstitial, và nhãn "Chưa rõ nguồn" trên từng thẻ danh sách. Mọi trích đoạn mô tả phải bóc sạch cú pháp Markdown thô (`##`, `**`).
2. **Tiếng Việt phổ thông chuẩn mực và Anti AI Slop:** Ngôn ngữ ngắn gọn, chính xác, tự nhiên như người địa phương sử dụng hằng ngày. Viết hoa đúng danh từ riêng (`tỉnh Vĩnh Long`), chuẩn dấu thanh mới (`xóa`, `tùy chọn`, `hòa`), không để lộ mã slug nội bộ (như `core_anchor`, `auto-learn`) hay nhãn tiếng Anh (`Admin`, `Rollback`) trên giao diện người dùng. Thống nhất thương hiệu **`Vĩnh Long 360`** đi kèm tên miền **`vinhlong360.vn`** với một điểm nhấn màu River Teal cho `360`, tuyệt đối không lặp `360 360`. Cấm từ sáo rỗng, dấu gạch dài thừa (`—`), dấu `&` hay `+` ghép ý trong văn xuôi tiếng Việt, dấu chấm than thừa, emoji điều hướng, và gradient tím/cyan SaaS.
3. **Sụp đổ thanh lịch (CLAUDE §1.7):** Khi dữ liệu phụ trợ (đánh giá, bài viết cộng đồng, thời tiết, API ngoài) chưa sẵn sàng hoặc trống, giao diện ẩn gọn hoặc thu gọn thanh lịch, không hiện khối lỗi đỏ gây nhiễu trên trang chi tiết và không hiện khung rỗng chiếm màn hình trên trang chủ.
4. **Tính bất biến dữ liệu (B1, B6, B7):** Cơ sở dữ liệu sản xuất `agent/data/vinhlong360.db` và `web/data.json` luôn ở trạng thái chỉ đọc (read-only), giữ nguyên mã băm SHA-256.

---

## 2. Bảng Màu Giấy Ấm, Kỷ Luật 2 Bề Mặt và River Teal

### 2.1. Mặc định giấy ấm (`#FAF7F0`) và Tối trung tính (`#0D1110`)
- **Chế độ sáng mặc định (`light` / `#FAF7F0`, `#F3EDE2`, `#FFFFFF`):** Khởi tạo ngay từ SSR, nền tổng thể giấy ấm `#FAF7F0` (`--color-canvas`), bề mặt phụ cát ấm `#F3EDE2` (`--color-surface-subtle`), thẻ phẳng `#FFFFFF` (`--color-surface`), viền mảnh `1px` `#E7DFD2` (`--color-border`), chữ chính `#1C1917`, chữ phụ `#57534E`.
- **Chế độ tối trung tính (`dark` / `#0D1110` và `#141918`):** Chuyển chủ động qua nút trên thanh điều hướng hoặc `/cai-dat`, không tự đổi theo giờ. Nền `#0D1110`, bề mặt `#141918`, bề mặt nổi `#1D2423`, viền `#252D2B`, chữ chính `#F1F4F3`, chữ phụ `#A3AEAC`.
- **Kỷ luật 2 bề mặt viền mảnh (2-Surface Hairline Discipline):** Tách lớp nội dung bằng hai bề mặt phẳng `--color-canvas` và `--color-surface` kèm đường viền `1px` `--color-border`; chỉ dành `box-shadow` cho lớp nổi thực sự (Modal, Drawer, Popover, Toast).

### 2.2. Một màu nhấn chính duy nhất: River Teal
- **Hành động và Thương hiệu (`--color-action` / `--color-brand`):** River Teal `#035A69` (hover `#00434E`) ở nền sáng, `#5EB1C0` ở nền tối. Mọi nút chính, chip đang chọn, tab hoạt động, liên kết nhấn và vòng tiêu điểm thống nhất dùng River Teal.
- **Màu trạng thái ngữ nghĩa (chỉ dùng cho thông báo và huy hiệu):** Thành công (`--color-success`: `#1E6B42`), Cảnh báo (`--color-warning`: `#8A5608`), Lỗi (`--color-error`: `#B92E2C`).
- **Hợp đồng token màu:** Mọi màu hiển thị đi qua semantic token (`--color-*`) khai báo trong `assets/css/variables.css` (kết hợp lớp nguyên thủy `oklch()` và `color-mix(in oklch, ...)` cho trình duyệt hiện đại cùng fallback sRGB), 0 mã màu hex thô trong component `.vue` hoặc CSS khác (`check-tri-region-color-debt.mjs` = `0/0`).
- **Nhịp chuyển động (`--ease-ui`) và Bo góc mềm:** Dùng `cubic-bezier(0.23, 1, 0.32, 1)` dưới 220ms cho phản hồi bật/mở; thang 4 token R30.8 (`control: 10px`, `surface: 16px`, `sheet: 24px`, `pill: 999px`) kết hợp viền `1px` phẳng.

---

## 3. Hệ Thống Chữ Tạp Chí (`Lora` và `Be Vietnam Pro`)

1. **Chữ hiển thị và tiêu đề (`Lora` — `--font-editorial` / `--font-display`):** Tự host qua `@nuxt/fonts` (`500, 600, 700`), dùng cho H1/H2/H3, thương hiệu đầu trang, tiêu đề bài viết và tên thẻ địa điểm nhằm tạo sắc thái ấm áp, có chiều sâu như báo và tạp chí địa phương. Không dùng `Fraunces`.
2. **Chữ giao diện và nội dung đọc (`Be Vietnam Pro` — `--font-sans`):** Tự host (`400, 500, 600, 700`), dùng cho toàn bộ điều hướng, bộ lọc, nhãn thẻ, biểu mẫu, bảng biểu và đoạn văn dài (`font-variant-numeric: tabular-nums` cho số liệu).
3. **Mã kỹ thuật (`ui-monospace` — `--font-mono`):** Dùng cho mã kỹ thuật, tọa độ hoặc bảng nhật ký trong khu vực quản trị.
4. **Độ rộng dòng đọc và Chống từ mồ côi:** Khống chế `--measure-read: 68ch`, `--leading-heading: 1.2`, `--leading-body: 1.6`, `text-wrap: balance` cho tiêu đề, `text-wrap: pretty` cho đoạn văn. Thống nhất khung nội dung `--maxw: 1280px` trên toàn bộ shell, trang chủ, danh mục và chi tiết.

---

## 4. Kiến Trúc Màn Hình Trọng Tâm và Thành Phần Thích Ứng

1. **Thanh đầu trang viên thuốc và Chân trang (`layouts/default.vue`):**
   - Header 1 hàng (`68px`, khung `1280px`) gồm thương hiệu `Vĩnh Long 360` / `vinhlong360.vn` (`Lora`), cụm điều hướng viên thuốc (`.public-shell-nav-capsule`) bọc 5 mục chính (`Du lịch`, `Địa điểm`, `Ẩm thực và OCOP`, `Lịch trình`, `Bản đồ`) và nút `Tiện ích` (`/theo-mua`, `/le-hoi`, `/danh-ba`, `/lich-van-nien`, `/tuyen-duong`), thanh tìm kiếm pill (`>= 44px`, phím tắt `/`), nút chuyển sáng/tối, hiển thị cỡ chữ và đăng nhập/tài khoản, không tràn ngang ở reflow `320px`.
   - Footer chuẩn 3 cột (`Khám phá`, `Bản đồ và Tiện ích`, `Hỗ trợ`) trên nền cát ấm `#F3EDE2` (sáng) kèm vùng chạm liên kết `>= 44px`, kết thúc bằng hàng bản quyền, lưu ý tham khảo và liên kết pháp lý công khai (`Bảo mật`, `Điều khoản`).
   - Thanh điều hướng đáy di động (`PublicBottomNav.vue`) gồm 5 lối vào trực tiếp (`Trang chủ`, `Du lịch`, `Địa điểm`, `Bản đồ`, `Tài khoản`), vùng chạm `>= 48px` (`52px`), tách lớp rõ với nút trợ lý AI và thanh hành động trang chi tiết.
2. **Trang chủ tối giản với Hero v12.1 (6 điểm đến 3 vùng) và 4 khối chuyên mục (`pages/index.vue`):**
   - Khối 1: Khung ảnh lớn bo góc `24px` (`.home-hero-stage`) giới thiệu **6 điểm đến tiêu biểu đại diện 3 vùng (Vĩnh Long, Bến Tre, Trà Vinh)** cùng lớp phủ tối đa tầng đảm bảo tương phản chữ trắng, tiêu đề `Lora`, mô tả 1 dòng, thanh tìm kiếm nổi kèm `Gần bạn` (không gắn các pill lối tắt thừa bên trong khung ảnh), và không lặp thực thể đầu khối 2.
   - 4 khối chuyên mục độc lập nối tiếp với 4 hình học lưới khác biệt (tổng 16 thẻ `EntityCard` ở chế độ `surface="home"` ẩn chrome thừa, nút lưu dịu nền trên ảnh, thứ tự Tab đi qua tên thẻ trước nút lưu): **Điểm đến và Di tích** (Bento `1+4` trên lưới 4 cột), **Món ngon và Quán ăn** (Split `1+3`), **Đặc sản OCOP** (Grid 4 cột), **Nơi lưu trú** (Trio 3 cột tỷ lệ `16:10`), kèm 1 dòng chú thích nguồn ảnh tách viền mỏng ở cuối trang.
3. **Banner danh mục cát ấm và `EntityCard` dùng `@container` (`Catalog`, `EntityCard.vue`, `cards.css`):**
   - Mọi trang danh mục dùng cấu trúc: **Breadcrumb -> Banner cát ấm bo `24px` (H1 `Lora` + mô tả) -> Thanh lọc pill cố định khi cuộn -> Lưới kết quả đồng nhất tỷ lệ `4:3` + Phân trang SSR `12/24`**.
   - `EntityCard.vue` hiển thị 3 tầng cân bằng: ảnh `4:3` (tối đa 1 nhãn và nút lưu `>= 44px`), tiêu đề `Lora` kèm địa điểm, trích đoạn 1 dòng và chân thẻ có dấu chỉ `Chi tiết ->`.
   - **Thích ứng theo ngữ cảnh ô chứa (`@container`):** `.card` khai báo `container-type: inline-size; container-name: entity-card;` cùng bố cục **`display: flex; flex-direction: column; height: 100%;`** vững chắc (**tuyệt đối không dùng `grid-template-rows: subgrid`** để tránh hồi quy sập chiều cao thẻ). Truy vấn `@container entity-card (max-width: 340px)` (và `240px` cho ô siêu hẹp) tự động thu gọn padding, cỡ chữ tiêu đề, vị trí nhãn/nút lưu và chân thẻ trên mọi bề mặt lưới (Bento, Split, Trio, Tìm kiếm, Chi tiết) mà không phụ thuộc viewport.
4. **Chi tiết địa điểm, Tài khoản, Cài đặt và Quản trị:**
   - Khung ảnh bìa chi tiết bo `24px` nằm gọn trong `1280px` trên nền `#FAF7F0`, cột đọc `2/3` đi kèm thanh tác vụ bên `1/3`, đảm bảo tương phản nút phủ ảnh `>= 7:1` và hiển thị đầy đủ bảng thông tin đối chiếu nguồn/độ mới sạch bóng chuỗi kỹ thuật nội bộ.
   - `/tai-khoan`, `/cai-dat` và `/admin/*` đồng nhất token màu, viền mảnh rõ ràng và tiếng Việt phổ thông tự nhiên.

---

## 5. Kiến Trúc CSS, Tách Biệt Quản Trị và Ngân Sách Tải (R30.7)

1. **Tách 100% CSS `/admin` ra tệp tĩnh độc lập (`public/css/admin-bundle.css`):**
   - Toàn bộ kiểu dáng của `layouts/admin.vue`, `admin-shell`, `admin-entities`, 9 component trong `components/admin/**` và 25 trang trong `pages/admin/**` (`~210 KB` raw) được gom vào duy nhất một tệp **`web-nuxt/public/css/admin-bundle.css`** với phạm vi lớp `.admin-page-*` / lớp gốc component chống xung đột giữa các trang quản trị.
   - Tệp này chỉ được nạp trên route `/admin/*` thông qua `useHead({ link: [{ key: 'admin-bundle-css', rel: 'stylesheet', href: '/css/admin-bundle.css' }] })` trong `layouts/admin.vue`, giữ **`0`** selector `.admin-` trong gói CSS công khai.
   - Giữ `vite.build.cssCodeSplit: false` cho phần công khai để tránh nhân bản CSS giữa các chunk, đồng thời không thêm quy tắc cache wildcard `'/css/**'` vào `nitro.routeRules`.
2. **Ngân sách Bundle (R30.7):**
   - **CSS công khai:** Mục tiêu sau tách admin **`<= 900 KB` raw** / **`<= 135 KiB` gz** (ngưỡng cứng R30.7 **`<= 187 KiB` gz**).
   - **JS ứng dụng:** Trần tổng gzip **`<= 760 KiB`** (mục tiêu biên an toàn `<= 695 KiB` gz), kích thước chunk lớn nhất **`<= 60 KiB` gz** (ưu tiên `defineAsyncComponent`, `Lazy*`, và dynamic `import()` cho các modal, bộ soạn thảo và tác vụ xuất tệp nặng tại `/tao-lich-trinh` và `/admin/*`).
3. **Lộ trình CSS Cascade Layers (`@layer`):**
   - Quy hoạch kiến trúc phân tầng **`@layer tokens, base, shell, components, pages, overrides;`** để thay thế dần các khai báo `!important` còn lại trong `base.css`, `catalog.css`, `tri-region-color.css` và `dark-overrides.css`.
   - Việc đóng gói `@layer` được tách thành nhánh refactor CSS độc lập (sau Wave v14) kèm kiểm thử trực quan toàn bộ 16+ route và bảo toàn tuyệt đối các protected tuples của `check-tri-region-contrast.mjs`.

---

## 6. Chuẩn Tiếp Cận (WCAG 2.2 AA/AAA) và Cổng Kiểm Định

- **Độ tương phản:** Văn bản thường `>= 4.5:1` (mục tiêu `>= 7:1` cho văn bản chính và nút phủ ảnh) ở cả chế độ sáng và tối.
- **Vùng chạm tối thiểu (`>= 44×44px`):** Toàn bộ nút, liên kết điều hướng, chip lọc, điều khiển bản đồ, checkbox bảng quản trị (`.admin-check-label`) và nút đóng mở.
- **Cô lập Modal và Drawer (WAI-ARIA 1.2):** **Bắt buộc `100%` Modal và Drawer sử dụng `<Teleport to="body">` kết hợp `useModalA11y(..., { inertBackground: true })`** để bật `#__nuxt.inert = true` khi mở, giữ vòng lặp focus trap, đóng bằng phím `Escape` và trả focus về nút kích hoạt khi đóng.
- **Chế độ chữ lớn (`Alt+E`, `125%`), Tương phản ngoài trời (`Alt+S`, `>= 14:1`), Vòng tiêu điểm kép và `forced-colors`:** Hoạt động đầy đủ và không tràn ngang ở zoom `200%`.
- **Cổng kiểm định:** `typecheck`, `vitest run`, `npm run build`, `check_bundle.py`, `run_hard.py --all`, `check-tri-region-color-debt.mjs` (`0/0`), `check-tri-region-contrast.mjs`, `check:public-accessibility` và kiểm tra trực tiếp trên trình duyệt thật đều đạt.
