# DESIGN.md — Hiến Pháp Thiết Kế Vĩnh Long 360

> **Trạng thái:** Active (v3.8 — 2026-12-14)  
> **Hiến pháp chính thức (Single Source of Truth):** [`web-nuxt/DESIGN.md`](web-nuxt/DESIGN.md)

Tài liệu quy chuẩn toàn bộ hệ thống giao diện Vĩnh Long 360:
- **Mặc định Nền sáng (`parchment`)** đồng bộ ngay từ SSR, kèm nút chuyển chủ động sang **Nền tối (`nocturne`)** — không tự đổi theo giờ, không chớp nháy.
- **2 họ chữ chuẩn hóa:** `Be Vietnam Pro` cho giao diện/nội dung và `Lora` cho tiêu đề biên tập (loại bỏ font thừa và chữ nghiêng trang trí).
- **Thiết kế tối giản, ưu tiên khung nhìn đầu tiên & tiếng Việt phổ thông:** Thanh đầu trang và chân trang chuẩn hóa đồng bộ thương hiệu `vinhlong360.vn` không lặp `360 360`; toàn bộ trang danh mục và chuyên mục dùng **Hero ngang gọn → Tìm kiếm & bộ lọc sát ngay dưới Hero → Lưới kết quả/Bản đồ** ngay trong khung nhìn đầu tiên; bóc sạch cú pháp Markdown thô (`##`, `**`) trên thẻ nội dung; đồng nhất màu chip lọc hoạt động (`var(--color-action)`); loại bỏ hoàn toàn eyebrow lặp nghĩa, số thứ tự trang trí (`01 ·`, `.card-dateline::before`, `.key-fact-item::before`, `.ledger-row::before`), chấm màu trang trí, vạch đa sắc 3 màu, thẻ kính bóng mờ, trạng thái lỗi chồng lên trạng thái trống, mâu thuẫn số lượng trên bản đồ và từ sáo rỗng (`chỉ mục`, `chợ phiên`, `bếp quê châu thổ`, `người bản địa`).
- **Tiếp cận, Hydration & Hiệu năng:** WCAG 2.2 AA/AAA (vùng chạm `>= 44px` kể cả nút chuyển sáng/tối trên desktop, `.fact-copy`, `.map-result-row__title`, `.ps-serif a`; tương phản `.badge.ocop-5` và `.auth-user-loading` >= `4.5:1`; trang pháp lý/giới thiệu đầy đủ `<h1>` và `<title>` ngay từ SSR; không lỗi hydration mismatch), Chữ lớn `125%`, Tương phản ngoài trời `>= 14:1`, vòng tiêu điểm kép, ngân sách CSS tinh gọn.
- **Bất biến dữ liệu:** Tuân thủ B1, B6, B7 — giữ nguyên tuyệt đối `agent/data/vinhlong360.db` và `web/data.json`.
