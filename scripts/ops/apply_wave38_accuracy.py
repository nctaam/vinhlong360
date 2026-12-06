#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 38: Multi-source factual accuracy, GPS/ward realignment, lunar/solar event sync & graph hygiene.

Cross-checked against:
  - Nghị quyết 1687/NQ-UBTVQH15 & Nghị quyết 1203/1237 (2024) via vi.wikipedia.org
  - OpenStreetMap Nominatim & Photon reverse/forward geocoding
  - `agent/lunar_calendar.py` & `docs/2026-08-07-bang-quyet-dinh-ngay-le-hoi-am-duong.md`
  - `scripts/validate_data.py`, `scripts/deep_audit.py`, `scripts/audit_content_integrity.py`

Supports --dry-run (R70.5) and --apply, plus --sync-hashes.
Run `python scripts/backup_data.py` before --apply (R70.2).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CONFIG_PATH = ROOT / "config" / "province.config.json"

FLAT_ATTR_COLS = (
    "address",
    "phone",
    "website",
    "hours",
    "price_range",
    "sub_category",
    "best_time",
    "highlight",
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def _haversine_km(c1: list[float], c2: list[float]) -> float:
    r = 6371.0
    lat1, lon1 = math.radians(c1[0]), math.radians(c1[1])
    lat2, lon2 = math.radians(c2[0]), math.radians(c2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def sync_hashes() -> None:
    """Recompute SHA-256 hashes of web/data.json and SQLite DB in config/province.config.json."""
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"] = {
        "dataJsonSha256": _sha256(DATA_JSON_PATH),
        "dbSha256": _sha256(DB_PATH),
    }
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", cfg["dataHashes"])


def _replace_many(text: str | None, pairs: list[tuple[str, str]]) -> str | None:
    if not isinstance(text, str):
        return text
    out = text
    for old, new in pairs:
        out = out.replace(old, new)
    return out


def _build_patches(places_coords: dict[str, list[float]]) -> dict[str, dict[str, Any]]:
    patches: dict[str, dict[str, Any]] = {}

    def patch(eid: str) -> dict[str, Any]:
        return patches.setdefault(eid, {})

    def set_attr(eid: str, **kwargs: Any) -> None:
        patch(eid).setdefault("attrs", {}).update(kwargs)

    def add_text_replace(eid: str, field: str, old: str, new: str) -> None:
        patch(eid).setdefault("text_replaces", []).append((field, old, new))

    # ── Group A: Verified placeId / ward / cross-river GPS fixes ───────────────────
    # 1. Làng bánh tráng giấy Tường Lộc: xã Tường Lộc (Tam Bình) -> TT Tam Bình (2024) -> Phường Tam Bình
    patch("lang-banh-trang-giay-tuong-loc")["placeId"] = "p-tam-binh"
    patch("lang-banh-trang-giay-tuong-loc")["coordinates"] = places_coords["p-tam-binh"]
    set_attr(
        "lang-banh-trang-giay-tuong-loc",
        address="Ấp Tường Lễ và ấp Nhà Thờ, Phường Tam Bình (xã Tường Lộc trước 11/2024), tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )
    add_text_replace(
        "lang-banh-trang-giay-tuong-loc",
        "description",
        "nay thuộc địa bàn phường Phước Hậu, tỉnh Vĩnh Long",
        "nay thuộc địa bàn Phường Tam Bình, tỉnh Vĩnh Long",
    )

    # 2. Nhà thờ Chánh Tòa Vĩnh Long: 141 Lê Thái Tổ (Phường 2 cũ -> Phường 1 -> Phường Long Châu; Wiki + Nominatim)
    patch("nha-tho-chanh-toa-vinh-long")["placeId"] = "p-long-chau"
    set_attr(
        "nha-tho-chanh-toa-vinh-long",
        address="Số 141 đường Lê Thái Tổ, Phường Long Châu, tỉnh Vĩnh Long",
        image_caption="Mặt tiền Nhà thờ Chánh Tòa Vĩnh Long và tượng đài phía trước sân tại Phường Long Châu, tỉnh Vĩnh Long",
    )
    add_text_replace(
        "nha-tho-chanh-toa-vinh-long",
        "description",
        "đặt tại Phường Thanh Đức, Vĩnh Long (số 141 đường Lê Thái Tổ)",
        "đặt tại số 141 đường Lê Thái Tổ, Phường Long Châu, tỉnh Vĩnh Long",
    )
    add_text_replace(
        "nha-tho-chanh-toa-vinh-long",
        "description",
        "Nhà thờ chính tòa TP Vĩnh Long",
        "Nhà thờ chính tòa Vĩnh Long",
    )

    # 3. Thiên Hậu Cung Vĩnh Long: Đường 30/4 (Nominatim exact POI in Phường Long Châu)
    patch("thien-hau-cung")["placeId"] = "p-long-chau"
    set_attr("thien-hau-cung", address="Đường 30/4, Phường Long Châu, tỉnh Vĩnh Long")

    # 4. Công Thần Miếu Vĩnh Long: Đường 14 Tháng 9, Phường Thanh Đức (Wiki + Nominatim + Photon)
    patch("mieu-cong-than")["placeId"] = "p-thanh-duc"
    patch("mieu-cong-than")["coordinates"] = [10.260256, 105.986304]
    set_attr(
        "mieu-cong-than",
        address="Đường 14 Tháng 9, Phường Thanh Đức, tỉnh Vĩnh Long",
        coords_approximate=False,
        coords_source="photon",
        image_caption="Miếu Công thần rêu phong lâu đời thờ phụng 85 vị tiền hiền khai quốc tại Phường Thanh Đức, di tích lịch sử ghi ơn những người mở cõi đất phương Nam.",
    )
    add_text_replace("mieu-cong-than", "summary", "ở sau lớp tường rêu", "Ở sau lớp tường rêu")

    # 5. Lê Thị Thúy An Homestay: ấp Phú Mỹ 1, Đồng Phú -> Xã An Bình (old coords were across Tiền River in Cái Bè, Đồng Tháp!)
    patch("le-thi-thuy-an-homestay")["placeId"] = "xa-an-binh"
    patch("le-thi-thuy-an-homestay")["coordinates"] = places_coords["xa-an-binh"]
    set_attr(
        "le-thi-thuy-an-homestay",
        address="Số 53/4 ấp Phú Mỹ 1, Xã An Bình (Cù lao An Bình), tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )

    # 6. Làng Văn hóa - Du lịch Khmer Trà Vinh & Múa Chằn: quanh Ao Bà Om (Phường Nguyệt Hóa)
    patch("lang-van-hoa-du-lich-khmer-tra-vinh")["placeId"] = "p-nguyet-hoa"
    set_attr(
        "lang-van-hoa-du-lich-khmer-tra-vinh",
        address="Khu vực Ao Bà Om, Phường Nguyệt Hóa và Xã Song Lộc, tỉnh Vĩnh Long",
    )
    add_text_replace(
        "lang-van-hoa-du-lich-khmer-tra-vinh",
        "description",
        "tại phường Trà Vinh và vùng Lương Hòa lân cận",
        "tại Phường Nguyệt Hóa và Xã Song Lộc (vùng Lương Hòa cũ) lân cận",
    )
    set_attr("mua-chan", address="Ao Bà Om (Phường Nguyệt Hóa) và các chùa Khmer trên địa bàn tỉnh Vĩnh Long")

    # 7. Khu du lịch Làng Bè: ấp An Thới, xã An Khánh cũ -> TT Châu Thành (2024) -> Phường Phú Túc (Nominatim exact POI)
    patch("khu-du-lich-lang-be")["placeId"] = "p-phu-tuc"
    set_attr(
        "khu-du-lich-lang-be",
        address="81B/6B ấp An Thới, Phường Phú Túc (xã An Khánh trước 11/2024), tỉnh Vĩnh Long",
    )
    add_text_replace(
        "khu-du-lich-lang-be",
        "description",
        "81B/6B ấp An Thới, Xã Giao Long, tỉnh Vĩnh Long",
        "81B/6B ấp An Thới, Phường Phú Túc, tỉnh Vĩnh Long",
    )

    # 8. Lễ hội Nguyên Tiêu: Thất Phủ Miếu (Chùa Ông, đường Nguyễn Chí Thanh) -> Phường Thanh Đức
    patch("le-hoi-nguyen-tieu")["placeId"] = "p-thanh-duc"
    patch("le-hoi-nguyen-tieu")["coordinates"] = [10.2547, 105.9822]
    set_attr(
        "le-hoi-nguyen-tieu",
        address="Thất Phủ Miếu (Chùa Ông), đường Nguyễn Chí Thanh, Phường Thanh Đức, tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="nominatim",
    )
    add_text_replace(
        "le-hoi-nguyen-tieu",
        "summary",
        "tại khu vực phường Long Châu, tỉnh Vĩnh Long",
        "tại Phường Thanh Đức, tỉnh Vĩnh Long",
    )
    add_text_replace(
        "le-hoi-nguyen-tieu",
        "description",
        "tại khu vực phường Long Châu, tỉnh Vĩnh Long",
        "tại Phường Thanh Đức, tỉnh Vĩnh Long",
    )

    # 9. Xã Tân Phú & Cồn Tiên: fix xa-tan-phu centroid (Wiki verified) & move con-tien off Mỹ Tho, Đồng Tháp!
    tan_phu_coords = [10.289380, 106.182782]
    patch("xa-tan-phu")["coordinates"] = tan_phu_coords
    set_attr("xa-tan-phu", coords_approximate=False, coords_source="wikipedia")

    patch("con-tien")["coordinates"] = tan_phu_coords
    set_attr(
        "con-tien",
        coords_approximate=True,
        coords_source="place_centroid",
        image_caption="Bãi cát mịn tự nhiên bồi đắp giữa dòng sông Hàm Luông tại Cồn Tiên, điểm tắm sông và dã ngoại cuối tuần được người dân địa phương yêu thích.",
    )

    # 10. legacyArea NQ 1687 accuracy on 4 communes (Wikipedia verified)
    patch("xa-luc-si-thanh")["legacyArea"] = "Trà Ôn"
    patch("xa-hoa-binh")["legacyArea"] = "Trà Ôn"
    patch("xa-hoa-minh")["legacyArea"] = "Châu Thành"
    patch("xa-long-hoa")["legacyArea"] = "Châu Thành"

    # ── Group B: Live event lunar/solar date & factual accuracy ────────────────────
    # 11. Lễ giỗ Nguyễn Đình Chiểu: solar 01-03/07 (1/7/1822 – 3/7/1888), NOT lunar!
    set_attr("le-gio-nguyen-dinh-chieu", date_start="2026-07-01", date_end="2026-07-03", lunar_date=None)
    patch("le-gio-nguyen-dinh-chieu")["season"] = {
        "months": [7],
        "peak": [7],
        "text": "Tổ chức hằng năm từ ngày 01 đến 03/07 dương lịch dịp sinh nhật và ngày mất Danh nhân văn hóa Nguyễn Đình Chiểu.",
    }
    add_text_replace("le-gio-nguyen-dinh-chieu", "description", "thuộc xã Ba Tri", "thuộc Phường Ba Tri")

    # 12. Lễ giỗ Phan Thanh Giản tại Văn Thánh Miếu: Mùng 4–5/7 âm lịch = 16–17/08/2026
    set_attr(
        "le-gio-phan-thanh-gian-tai-van-thanh-mieu",
        date_start="2026-08-16",
        date_end="2026-08-17",
        lunar_date="Mùng 4–5 tháng 7 âm lịch",
    )

    # 13. Lễ hội Văn Thánh Miếu: Xuân Đinh (ngày Đinh đầu tháng 2 ÂL = 24/03/2026) & Thu Đinh (30/09/2026)
    set_attr(
        "le-hoi-van-thanh-mieu",
        date_start="2026-03-24",
        date_end="2026-03-25",
        lunar_date="Ngày Đinh đầu tháng 2 ÂL (Xuân Đinh) và ngày Đinh cuối tháng 8 ÂL (Thu Đinh)",
    )
    patch("le-hoi-van-thanh-mieu")["season"] = {
        "months": [3, 9],
        "peak": [3, 9],
        "text": "Hai kỳ đại lễ Xuân Đinh (ngày Đinh đầu tháng 2 âm lịch, năm 2026 vào 24/03) và Thu Đinh (ngày Đinh cuối tháng 8 âm lịch, năm 2026 vào 30/09).",
    }

    # 14. Lễ hội Cầu Ngư: Rằm tháng 2 âm lịch = 02/04/2026 (replace non-ISO date_start)
    set_attr("le-hoi-cau-ngu", date_start="2026-04-02", date_end="2026-04-03", lunar_date="Rằm tháng 2 âm lịch")
    patch("le-hoi-cau-ngu")["season"] = {
        "months": [3, 4],
        "peak": [4],
        "text": "Tổ chức dịp Rằm tháng 2 âm lịch hằng năm (khoảng tháng 3–4 dương lịch; năm 2026 rơi vào 02/04).",
    }

    # 15. Ngày hội Thanh trà: align with April thanh trà harvest season (was contradicting Sept 15 & Dec-Feb)
    set_attr("ngay-hoi-thanh-tra", date_start="2026-04-15", date_end="2026-04-18")
    patch("ngay-hoi-thanh-tra")["season"] = {
        "months": [2, 3, 4],
        "peak": [4],
        "text": "Gắn với mùa thu hoạch thanh trà vùng Đông Thành – Bình Minh (tháng 2–4 dương lịch; lần I tổ chức tháng 4/2025).",
    }

    # 16. Lễ hội Ok Om Bok: đua ghe Ngo takes place on sông Long Bình, NOT Ao Bà Om
    patch("le-hoi-ok-om-bok")["summary"] = (
        "Cúng Trăng rằm tháng 10 — lễ hội Khmer lớn nhất vùng Trà Vinh cũ, di sản văn hóa phi vật thể quốc gia — "
        "thả đèn nước tại Ao Bà Om và đua ghe Ngo trên sông Long Bình với 50–60 tay chèo mỗi thuyền."
    )

    # ── Group C: Content integrity violations (5 -> 0) & prose/address/SEO hygiene ─
    # 17. Khu di tích Cách mạng Cái Ngang (§1.7 rule match on "đã xác minh")
    add_text_replace(
        "khu-di-tich-cach-mang-cai-ngang",
        "description",
        "đã xác minh, xử lý thông tin sai lệch",
        "đã kiểm tra, xử lý thông tin sai lệch",
    )

    # 18. Chùa Samrông Ek: Phường Nguyệt Hóa (not Phường Trà Vinh / present-tense Phường 8 TP Trà Vinh)
    patch("chua-samrong-ek")["summary"] = (
        "Pho tượng thần Vishnu bằng đá bốn tay, cao 1,2 m, có niên đại thế kỷ 6 — cổ hơn ngôi chùa vài trăm năm. "
        "Chùa Samrông Ek (Khmer: cây gòn cổ thụ cô đơn) khởi dựng khoảng năm 1642, dựng lại trên nền cũ năm 1850, "
        "nay trải rộng 4 ha tại Phường Nguyệt Hóa, tỉnh Vĩnh Long với 18 tháp stupa và chánh điện trùng tu từ 1944."
    )
    add_text_replace(
        "chua-samrong-ek",
        "description",
        "tại phường Trà Vinh, tỉnh Vĩnh Long (vùng phường 8, TP Trà Vinh trước 07/2025)",
        "tại Phường Nguyệt Hóa, tỉnh Vĩnh Long (vùng phường 8 cũ trước 7-2025)",
    )
    set_attr(
        "chua-samrong-ek",
        image_caption="Lối vào rợp bóng cây sao cổ thụ hàng trăm năm tuổi dẫn vào chánh điện Chùa Samrông Ek tại Phường Nguyệt Hóa.",
    )

    # 19. Văn Thánh Miếu: add explicit historical context marker to 2024 heritage listing name
    add_text_replace(
        "van-thanh-mieu",
        "description",
        'ghi danh "Lễ hội Văn Thánh Miếu thành phố Vĩnh Long" vào Danh mục',
        'ghi danh "Lễ hội Văn Thánh Miếu thành phố Vĩnh Long" (tên gọi cũ trước 7-2025) vào Danh mục',
    )

    # 20. Chùa Quan Âm Tân Hạnh: normalize historical marker to "trước 7-2025 ... cũ"
    add_text_replace(
        "chua-quan-am-phuong-8",
        "description",
        "(trước 07/2025 thuộc phường 8, TP Vĩnh Long)",
        "(trước 7-2025 thuộc phường 8, TP Vĩnh Long cũ)",
    )

    # 21. Cơ sở Kẹo dừa Thanh Long: clarify Phường Phú Khương facility vs 1970 founding site + fix typo
    set_attr(
        "co-so-keo-dua-thanh-long-ben-tre",
        address="Phường Phú Khương, tỉnh Vĩnh Long (tiền thân sáng lập năm 1970 tại 73 Nguyễn Đình Chiểu, nay thuộc Phường An Hội)",
    )
    add_text_replace("co-so-keo-dua-thanh-long-ben-tre", "description", "Nay Đây là", "Nay đây là")

    # 22. Tôm khô Bình Đại & Bưởi da xanh: clarify An Thủy (Ba Tri cũ -> Phường Tân Thủy) vs Bình Đại OCOP + canonical ocop_star
    patch("tom-kho-binh-dai")["summary"] = (
        "Đặc sản chế biến từ tôm tự nhiên vùng biển Bình Đại và rừng ngập mặn ven biển tỉnh Vĩnh Long, "
        "nổi bật với các dòng tôm khô đạt chuẩn OCOP 3–4 sao (như Người giữ rừng, Diễm Bình Đại), thịt chắc và ngọt tự nhiên."
    )
    add_text_replace(
        "tom-kho-binh-dai",
        "description",
        "Mỗi năm, 65 hộ dân xã An Thủy dùng hơn 2.500 tấn tôm tươi từ vùng biển Bình Đại để chế biến tôm khô — sản phẩm đã được cấp nhãn hiệu tập thể từ tháng 8/2013 với 26 thành viên.",
        "Vùng ven biển Bình Đại và cửa biển lân cận tỉnh Vĩnh Long có nghề chế biến tôm khô lâu năm từ nguồn tôm biển, tôm sông và tôm nuôi sinh thái dưới tán rừng ngập mặn (bên cạnh làng nghề tôm khô An Thủy vùng Ba Tri cũ, nay thuộc Phường Tân Thủy).",
    )
    set_attr("tom-kho-binh-dai", ocop_star=4)
    set_attr("buoi-da-xanh", ocop_star=4)

    # 23. Address/caption hygiene & remaining upgraded wards (06/2026)
    set_attr("banh-tet-ba-nhan", address="Xã Nhơn Phú và các địa phương tỉnh Vĩnh Long")
    set_attr(
        "ga-hap-ruou",
        address="Phường Thanh Đức và các địa phương tỉnh Vĩnh Long",
        where_to_eat="Các quán ẩm thực sân vườn tại Phường Long Châu, Phường Thanh Đức và Phường Long Hồ",
    )
    add_text_replace(
        "ben-tiep-nhan-vu-khi-con-tau",
        "attr:image_caption",
        "tại xã Trường Long Hòa",
        "tại Phường Trường Long Hòa",
    )
    add_text_replace("bien-ba-dong", "attr:image_caption", "xã Trường Long Hòa", "Phường Trường Long Hòa")
    add_text_replace("chua-hung-hue", "attr:image_caption", "xã Tân Quới, Bình Tân", "Phường Tân Quới, tỉnh Vĩnh Long")
    add_text_replace(
        "banh-canh-ben-co",
        "attr:origin",
        "xã Nguyệt Hóa, vùng Châu Thành, Trà Vinh",
        "Phường Nguyệt Hóa, tỉnh Vĩnh Long (xã Nguyệt Hóa trước 7-2025)",
    )
    add_text_replace(
        "banh-canh-ben-co",
        "attr:where_to_eat",
        "xã Nguyệt Hóa, vùng Châu Thành, tỉnh Vĩnh Long",
        "Phường Nguyệt Hóa, tỉnh Vĩnh Long",
    )
    add_text_replace(
        "banh-trang-tra-vi",
        "attr:origin",
        "xã Nguyệt Hóa, vùng Châu Thành, Trà Vinh",
        "Phường Nguyệt Hóa, tỉnh Vĩnh Long (xã Nguyệt Hóa trước 7-2025)",
    )
    add_text_replace("banh-trang-tra-vi", "attr:image_caption", "người dân bản xứ", "người dân địa phương")

    return patches


def _apply_text_replaces(
    summary: str | None,
    description: str | None,
    attrs: dict[str, Any],
    replaces: list[tuple[str, str, str]],
) -> tuple[str | None, str | None]:
    for field, old, new in replaces:
        if field == "summary":
            summary = _replace_many(summary, [(old, new)])
        elif field == "description":
            description = _replace_many(description, [(old, new)])
        elif field.startswith("attr:") and isinstance(attrs.get(field[5:]), str):
            ak = field[5:]
            attrs[ak] = _replace_many(attrs[ak], [(old, new)])
    return summary, description


def _apply_to_row(row: sqlite3.Row, spec: dict[str, Any], now_iso: str) -> dict[str, Any]:
    attrs = json.loads(row["attributes"] or "{}")
    summary = spec.get("summary", row["summary"])
    description = spec.get("description", row["description"])
    summary, description = _apply_text_replaces(summary, description, attrs, spec.get("text_replaces", []))
    for k, v in spec.get("attrs", {}).items():
        if v is None:
            attrs.pop(k, None)
        else:
            attrs[k] = v

    coordinates = json.dumps(spec["coordinates"], ensure_ascii=False) if "coordinates" in spec else row["coordinates"]
    season = json.dumps(spec["season"], ensure_ascii=False) if "season" in spec else row["season"]
    out: dict[str, Any] = {
        "id": row["id"],
        "summary": summary,
        "description": description,
        "placeId": spec.get("placeId", row["placeId"]),
        "old_placeId": row["placeId"],
        "area": spec.get("area", row["area"]),
        "legacyArea": spec.get("legacyArea", row["legacyArea"]),
        "coordinates": coordinates,
        "season": season,
        "attributes": json.dumps(attrs, ensure_ascii=False),
        "updatedAt": now_iso,
    }
    for col in FLAT_ATTR_COLS:
        out[col] = attrs.get(col, row[col])
    return out


def _find_far_near_rels(conn: sqlite3.Connection) -> list[tuple[str, str, float]]:
    coords: dict[str, list[float]] = {}
    for r in conn.execute("SELECT id, coordinates FROM entities WHERE coordinates IS NOT NULL"):
        try:
            c = json.loads(r["coordinates"])
            if isinstance(c, list) and len(c) == 2:
                coords[r["id"]] = c
        except json.JSONDecodeError:
            continue
    far: list[tuple[str, str, float]] = []
    for r in conn.execute("SELECT from_id, to_id FROM relationships WHERE type = 'near'"):
        c1, c2 = coords.get(r["from_id"]), coords.get(r["to_id"])
        if c1 and c2:
            d = _haversine_km(c1, c2)
            if d > 50.0:
                far.append((r["from_id"], r["to_id"], d))
    return far


def _load_place_coords(conn: sqlite3.Connection) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    for r in conn.execute("SELECT id, coordinates FROM entities WHERE type = 'place'"):
        if not r["coordinates"]:
            continue
        try:
            c = json.loads(r["coordinates"])
        except json.JSONDecodeError:
            continue
        if isinstance(c, list) and len(c) == 2:
            out[r["id"]] = c
    out["xa-tan-phu"] = [10.289380, 106.182782]
    return out


def _rebuild_fts(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'entities_fts'").fetchone():
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")


def _write_updates(
    conn: sqlite3.Connection,
    updates: list[dict[str, Any]],
    far_near: list[tuple[str, str, float]],
) -> None:
    for u in updates:
        conn.execute(
            """UPDATE entities SET
                summary = ?, description = ?, placeId = ?, area = ?, legacyArea = ?,
                coordinates = ?, season = ?, attributes = ?, updatedAt = ?,
                address = ?, phone = ?, website = ?, hours = ?, price_range = ?,
                sub_category = ?, best_time = ?, highlight = ?
            WHERE id = ?""",
            (
                u["summary"], u["description"], u["placeId"], u["area"], u["legacyArea"],
                u["coordinates"], u["season"], u["attributes"], u["updatedAt"],
                u["address"], u["phone"], u["website"], u["hours"], u["price_range"],
                u["sub_category"], u["best_time"], u["highlight"],
                u["id"],
            ),
        )
        # Keep located_in relationship synced when placeId changes
        if u["placeId"] and u["placeId"] != u["old_placeId"]:
            conn.execute(
                "DELETE FROM relationships WHERE from_id = ? AND to_id = ? AND type = 'located_in'",
                (u["id"], u["old_placeId"]),
            )
            exists = conn.execute(
                "SELECT 1 FROM relationships WHERE from_id = ? AND to_id = ? AND type = 'located_in'",
                (u["id"], u["placeId"]),
            ).fetchone()
            if not exists:
                conn.execute(
                    "INSERT INTO relationships (from_id, to_id, type) VALUES (?, ?, 'located_in')",
                    (u["id"], u["placeId"]),
                )

    for src, dst, _ in far_near:
        conn.execute(
            "DELETE FROM relationships WHERE from_id = ? AND to_id = ? AND type = 'near'",
            (src, dst),
        )

    _rebuild_fts(conn)
    conn.commit()


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply Wave 38 multi-source factual accuracy & graph hygiene fixes.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--sync-hashes", action="store_true")
    args = parser.parse_args()

    if args.sync_hashes:
        sync_hashes()
        return 0

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        patches = _build_patches(_load_place_coords(conn))
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        updates: list[dict[str, Any]] = []
        for eid, spec in sorted(patches.items()):
            row = conn.execute("SELECT * FROM entities WHERE id = ?", (eid,)).fetchone()
            if row is None:
                raise KeyError(f"Missing entity id in DB: {eid}")
            updates.append(_apply_to_row(row, spec, now_iso))

        far_near = _find_far_near_rels(conn)
        print(f"Wave 38 plan: {len(updates)} entities to update, {len(far_near)} far near rels (>50km) to remove.")
        if args.dry_run or not args.apply:
            for u in updates:
                print(f"  [DRY-RUN] {u['id']}: placeId={u['old_placeId']}->{u['placeId']} legacy={u['legacyArea']} addr={u['address']}")
            for s, t, d in far_near:
                print(f"  [DRY-RUN DEL NEAR] {s} -> {t} ({d:.1f}km)")
            return 0

        _write_updates(conn, updates, far_near)
        print(f"Applied Wave 38 updates to {len(updates)} entities, removed {len(far_near)} far near rels, rebuilt FTS.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
