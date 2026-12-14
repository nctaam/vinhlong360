# DESIGN.md — Hiến Pháp Thiết Kế Vĩnh Long 360

> **Trạng thái:** Active (v3.7 — 2026-12-14)  
> **Hiến pháp chính thức (Single Source of Truth):** [`web-nuxt/DESIGN.md`](web-nuxt/DESIGN.md)

Tài liệu quy chuẩn toàn bộ hệ thống giao diện Vĩnh Long 360:
- **Mặc định Nền sáng (`parchment`)** đồng bộ ngay từ SSR, kèm nút chuyển chủ động sang **Nền tối (`nocturne`)** — không tự đổi theo giờ, không chớp nháy.
- **2 họ chữ chuẩn hóa:** `Be Vietnam Pro` cho giao diện/nội dung và `Lora` cho tiêu đề biên tập (loại bỏ font thừa và chữ nghiêng trang trí).
- **Thiết kế tối giản, ưu tiên khung nhìn đầu tiên & tiếng Việt phổ thông:** Thanh đầu trang chuẩn hóa không lặp thương hiệu `360 360` và không đè ô tìm kiếm lên nút công cụ; toàn bộ trang danh mục và chuyên mục dùng **Hero ngang gọn gàng → Tìm kiếm & bộ lọc → Lưới kết quả/Bản đồ** ngay trong khung nhìn đầu tiên; đồng nhất màu chip lọc hoạt động (`var(--color-action)`); loại bỏ hoàn toàn eyebrow lặp nghĩa, số thứ tự in nghiêng trang trí (`01 ·`), chấm màu trang trí, vạch đa sắc 3 màu, thẻ kính bóng mờ, trạng thái nguồn/độ mới gây nhiễu hoặc mâu thuẫn và từ sáo rỗng (`chỉ mục`, `chợ phiên`, `bếp quê châu thổ`, `người bản địa`).
- **Tiếp cận & Hiệu năng:** WCAG 2.2 AA/AAA (vùng chạm `>= 44px`, Chữ lớn `125%`, Tương phản ngoài trời `>= 14:1`, vòng tiêu điểm kép), ngân sách CSS tinh gọn.
- **Bất biến dữ liệu:** Tuân thủ B1, B6, B7 — giữ nguyên tuyệt đối `agent/data/vinhlong360.db` và `web/data.json`.
