# DESIGN.md — Hiến Pháp Thiết Kế Vĩnh Long 360

> **Trạng thái:** Active (v4.0 — 2026-12-15)  
> **Hiến pháp chính thức (Single Source of Truth):** [`web-nuxt/DESIGN.md`](web-nuxt/DESIGN.md)

Tài liệu quy chuẩn toàn bộ hệ thống giao diện Vĩnh Long 360 theo hướng **Clean Utility (Tiện ích tra cứu địa phương hiện đại, tối giản)**:
- **Bề mặt sáng thuần khiết (`#ffffff` / `#f7f8f7`)** đồng bộ ngay từ SSR, kèm chế độ **Nền tối trung tính (`#0d1110` / `#141918`)** chuyển chủ động — không tự đổi theo giờ, không chớp nháy.
- **Một họ chữ duy nhất: `Be Vietnam Pro`** cho toàn bộ giao diện, tiêu đề, nội dung, thẻ thông tin và AdminCP (loại bỏ hoàn toàn font serif `Lora` và chữ nghiêng trang trí).
- **Một màu nhấn chính: River Teal (`#035A69` sáng / `#5EB1C0` tối)** cho điều hướng, hành động chính, chip đang chọn và vòng tiêu điểm.
- **Trang chủ Search-First 4 khối:** (1) Thanh đầu trang tối giản 5 mục + Hero tìm kiếm trung tâm cùng lối tắt chuyên mục; (2) Điểm nổi bật chuyển nhanh theo tab (`Điểm đến`, `Ẩm thực`, `Đặc sản OCOP`, `Lưu trú`); (3) Dải tiện ích thực tế (`Bản đồ`, `Lịch trình`, `Theo mùa`, `Danh bạ`); (4) Chân trang tối giản 2 hàng. Loại bỏ khối cộng đồng trống, thẻ dossier tách rời và mọi dải nội dung lặp lại.
- **Bố cục danh mục thống nhất & Thẻ `EntityCard` 3 tầng:** Đầu trang danh mục chỉ gồm `H1` + mô tả 1 dòng + 1 hàng thanh lọc dính gọn (gỡ bỏ `.catalog-stats`, `.mode-dial`, `.star-jump` và bộ lọc khu vực đơn lẻ thừa); `EntityCard` chuẩn 3 tầng (ảnh `4:3` tối đa 1 nhãn, tiêu đề & địa điểm, trích đoạn 1 dòng; đưa đối chiếu nguồn/độ mới vào trang chi tiết).
- **Đồng bộ Tài khoản, Cài đặt & AdminCP:** Áp dụng đồng nhất bảng màu Clean Utility, phông `Be Vietnam Pro` và tiếng Việt phổ thông chuẩn mực (không sáo ngữ, không lộ mã kỹ thuật thô).
- **Tiếp cận, Hydration & Hiệu năng:** WCAG 2.2 AA/AAA (vùng chạm `>= 44px`, tương phản `>= 4.5:1`, Chữ lớn `125%`, Tương phản ngoài trời `>= 14:1`, vòng tiêu điểm kép, ngân sách CSS tinh gọn).
- **Bất biến dữ liệu:** Tuân thủ B1, B6, B7 — giữ nguyên tuyệt đối `agent/data/vinhlong360.db` và `web/data.json`.
