# DESIGN.md — Hiến Pháp Thiết Kế Vĩnh Long 360

> **Trạng thái:** Active (v3.1 — 2026-12-13)  
> **Hiến pháp chính thức (Single Source of Truth):** [`web-nuxt/DESIGN.md`](web-nuxt/DESIGN.md)

Tài liệu quy chuẩn toàn bộ hệ thống giao diện Vĩnh Long 360:
- **Mặc định Nền sáng (`parchment`)** đồng bộ ngay từ SSR, kèm nút chuyển chủ động sang **Nền tối (`nocturne`)** — không tự đổi theo giờ, không chớp nháy.
- **2 họ chữ chuẩn hóa:** `Be Vietnam Pro` cho giao diện/nội dung và `Lora` cho tiêu đề biên tập (loại bỏ font thừa và chữ nghiêng trang trí).
- **Thiết kế tối giản, ưu tiên tra cứu & tiếng Việt phổ thông:** Trang danh mục đặt **Hero → Tìm kiếm & bộ lọc → Lưới kết quả** ngay đầu trang; loại bỏ họa tiết nền giả lập, hộp dẫn lặp và từ sáo rỗng.
- **Tiếp cận & Hiệu năng:** WCAG 2.2 AA/AAA (vùng chạm `>= 44px`, Chữ lớn `125%`, Tương phản ngoài trời `>= 14:1`, vòng tiêu điểm kép), ngân sách CSS tinh gọn.
- **Bất biến dữ liệu:** Tuân thủ B1, B6, B7 — giữ nguyên tuyệt đối `agent/data/vinhlong360.db` và `web/data.json`.
