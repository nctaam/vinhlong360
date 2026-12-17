# DESIGN.md — Hiến Pháp Thiết Kế Vĩnh Long 360

> **Trạng thái:** Active (v6.0 — 2026-12-17)  
> **Hiến pháp chính thức (Single Source of Truth):** [`web-nuxt/DESIGN.md`](web-nuxt/DESIGN.md)

Tài liệu quy chuẩn toàn bộ hệ thống giao diện Vĩnh Long 360 theo định hướng **Warm Editorial Parchment & River Teal** (kế thừa bố cục & cảm hứng tạp chí địa phương của `bentre.net`, kết hợp chuẩn mực tra cứu, phân trang `12/24` và WCAG 2.2 AA/AAA):
- **Nền giấy ấm (`#FAF7F0` / cát ấm `#F3EDE2` / thẻ trắng `#FFFFFF`)** đồng bộ ngay từ SSR, kèm chế độ **Nền tối trung tính (`#0D1110` / `#141918`)** chuyển chủ động — không tự đổi theo giờ, không chớp nháy.
- **Cặp chữ tạp chí địa phương: `Lora` (tiêu đề, hiển thị, tên thẻ) + `Be Vietnam Pro` (điều hướng, nội dung, bộ lọc)** tự host hoàn toàn qua `@nuxt/fonts` (không dùng `Fraunces`).
- **Một màu nhấn chính: River Teal (`#035A69` sáng / `#5EB1C0` tối)** cho điều hướng, hành động chính, chip đang chọn và vòng tiêu điểm.
- **Header viên thuốc nổi & Trang chủ ảnh khung lớn:** Header 1 hàng có cụm điều hướng viên thuốc ở giữa + nút tròn phải; Hero ảnh toàn khung bo góc `24px` kèm thanh tìm kiếm nổi và lối tắt tra cứu; các phần dưới giữ nhịp portal (`4 cửa ngõ`, `Lúc này ở Vĩnh Long`, `Nổi bật`, `Sự kiện & Làng nghề`, `Tiện ích & 124 xã, phường`).
- **Banner danh mục cát ấm & Lưới tiêu điểm `2:1` có phân trang `12/24`:** Đầu trang danh mục bo tròn `24px` nền cát ấm `#F3EDE2`, thanh lọc pill, thẻ đầu tiên tràn `2` cột (`2:1`) trên màn rộng (vẫn giữ phân trang SSR `12/24` và bố cục thẻ cuối không mồ côi).
- **Đồng bộ Trang chi tiết, Tài khoản & AdminCP:** Khung ảnh chi tiết bo góc `24px` nằm gọn trong lưới `1280px`, sidebar thông tin bo `18px`, tiếng Việt phổ thông chuẩn mực (không sáo ngữ, không `—`).
- **Tiếp cận, Hydration & Hiệu năng:** WCAG 2.2 AA/AAA (vùng chạm `>= 44px`, tương phản `>= 4.5:1`, Chữ lớn `125%`, Tương phản ngoài trời `>= 14:1`, vòng tiêu điểm kép, ngân sách CSS tinh gọn).
- **Bất biến dữ liệu:** Tuân thủ B1, B6, B7 — giữ nguyên tuyệt đối `agent/data/vinhlong360.db` và `web/data.json`.
