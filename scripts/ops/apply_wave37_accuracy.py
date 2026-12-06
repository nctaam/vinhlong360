#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 37: Multi-source factual accuracy, NQ 1687 merger alignment, sub_category & GPS hygiene.

Cross-checked against:
  - Nghị quyết 1687/NQ-UBTVQH15 (xaydungchinhsach.chinhphu.vn)
  - Báo Tuổi Trẻ 06/2026 (16 communes upgraded to wards)
  - Official commune portal https://caingang.vinhlong.gov.vn/
  - OpenStreetMap / Photon geocoding & Haversine spatial audit

Supports --dry-run (R70.5) and --apply, plus --sync-hashes.
Run `python scripts/backup_data.py` before --apply (R70.2).
"""

from __future__ import annotations

import argparse
import hashlib
import json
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


def _patch_nq1687_and_hallucinations(
    patch: Any,
    set_attr: Any,
    add_text_replace: Any,
) -> None:
    """Group A: NQ 1687/NQ-UBTVQH15 official merger alignment and hallucination fixes."""
    # 1. xa-quoi-thien + Cù lao Dài entities: eliminate AI translation hallucination "Yên tĩnh" -> "Thanh Bình"
    set_attr("xa-quoi-thien", merged_from=["xã Thanh Bình", "xã Quới Thiện"])
    for field in ("summary", "description", "attr:administrative_history"):
        add_text_replace("xa-quoi-thien", field, "xã Yên tĩnh", "xã Thanh Bình")
    set_attr(
        "khu-mo-than-nhan-thoai-ngoc-hau",
        address="Ấp Thái Bình, Xã Quới Thiện (xã Thanh Bình, cù lao Dài trước 07/2025), tỉnh Vĩnh Long",
    )
    for field in ("summary", "description"):
        add_text_replace("cu-lao-dai", field, "hai xã Yên tĩnh và Quới Thiện", "hai xã Thanh Bình và Quới Thiện (nay là Xã Quới Thiện)")
    set_attr(
        "cu-lao-dai",
        address="Cù lao Dài, Xã Quới Thiện, tỉnh Vĩnh Long",
        communes="Xã Quới Thiện (trước 07/2025: xã Thanh Bình và xã Quới Thiện, vùng Vũng Liêm)",
    )
    add_text_replace("lang-det-chieu-cu-lao-dai", "description", "thuộc địa bàn Yên tĩnh – Quới Thiện", "thuộc địa bàn Thanh Bình – Quới Thiện")
    add_text_replace("oc-gao-cu-lao-dai", "attr:where_to_eat", "xã Yên tĩnh", "Xã Quới Thiện (xã Thanh Bình trước 07/2025)")

    # 2. p-ben-tre, xa-hung-nhuong, xa-nhuan-phu-tan: fix constituent commune typos (NQ 1687)
    set_attr("p-ben-tre", merged_from=["Phường 7", "xã Bình Phú", "xã Thanh Tân"])
    for field in ("summary", "description", "attr:administrative_history"):
        add_text_replace("p-ben-tre", field, "xã Thạnh Tân", "xã Thanh Tân")

    set_attr("xa-hung-nhuong", merged_from=["xã Tân Thanh", "xã Hưng Lễ", "xã Hưng Nhượng"])
    for field in ("summary", "description", "attr:administrative_history"):
        add_text_replace("xa-hung-nhuong", field, "xã Tân Thành", "xã Tân Thanh")

    set_attr("xa-nhuan-phu-tan", merged_from=["xã Khánh Thạnh Tân", "xã Tân Thanh Tây", "xã Nhuận Phú Tân"])
    for field in ("summary", "description", "attr:administrative_history"):
        add_text_replace("xa-nhuan-phu-tan", field, "xã Tân Thành Tây", "xã Tân Thanh Tây")

    # 3. Missing legacyArea on 3 places + accurate coords on p-tra-on & xa-thanh-phong
    patch("p-vung-liem")["legacyArea"] = "Vũng Liêm"
    patch("xa-thanh-phong")["legacyArea"] = "Thạnh Phú"
    patch("xa-thanh-phong")["coordinates"] = [9.850569, 106.630775]
    set_attr("xa-thanh-phong", coords_approximate=False, coords_source="photon")

    patch("p-tra-on")["coordinates"] = [9.965542, 105.922314]
    set_attr("p-tra-on", coords_approximate=False, coords_source="photon")

    # xa-hau-loc: keep id/name per tests/test_place_admin_code.py owner exception, add legacyArea & official NQ 1687 note + portal
    patch("xa-hau-loc")["legacyArea"] = "Tam Bình"
    add_text_replace(
        "xa-hau-loc",
        "description",
        "Xã Hậu Lộc (mã hành chính 29728) trực thuộc tỉnh Vĩnh Long theo Nghị quyết 1687/NQ-UBTVQH15",
        "Xã Hậu Lộc (tên chính thức theo Nghị quyết 1687/NQ-UBTVQH15 là Xã Cái Ngang, mã hành chính 29728) trực thuộc tỉnh Vĩnh Long theo Nghị quyết 1687/NQ-UBTVQH15",
    )
    patch("xa-hau-loc")["append_source"] = {
        "url": "https://caingang.vinhlong.gov.vn/",
        "title": "Trang thông tin điện tử UBND xã Cái Ngang (mã hành chính 29728)",
    }


def _patch_places_and_addresses(
    places_coords: dict[str, list[float]],
    patch: Any,
    set_attr: Any,
    add_text_replace: Any,
) -> None:
    """Group B: placeId, area, address, stale Xã->Phường & leaked meta-audit prose fixes."""
    # Ao Bà Om & Chùa Âng: Khóm 4, Phường 8 (TP Trà Vinh cũ) -> Phường Nguyệt Hóa
    patch("ao-ba-om")["placeId"] = "p-nguyet-hoa"
    set_attr("ao-ba-om", address="Ao Bà Om, Khóm 4, Phường Nguyệt Hóa, tỉnh Vĩnh Long")
    add_text_replace("ao-ba-om", "description", "Phường Long Đức", "Phường Nguyệt Hóa")
    add_text_replace("ao-ba-om", "summary", "Phường Long Đức", "Phường Nguyệt Hóa")

    patch("chua-ang")["placeId"] = "p-nguyet-hoa"
    set_attr("chua-ang", address="Chùa Âng, Khóm 4, Phường Nguyệt Hóa, tỉnh Vĩnh Long")
    add_text_replace("chua-ang", "summary", "năm 990, Đây là", "năm 990, đây là")
    add_text_replace("chua-ang", "description", "Phường Long Đức", "Phường Nguyệt Hóa")

    # Biển Ba Động, Bưởi Năm Roi, Cua biển, Tôm càng xanh, Sông Hậu
    patch("bien-ba-dong")["placeId"] = "p-truong-long-hoa"
    set_attr("bien-ba-dong", address="Biển Ba Động, Phường Trường Long Hòa, tỉnh Vĩnh Long", sub_category="beach")
    add_text_replace("bien-ba-dong", "description", "tại Phường Duyên Hải, tỉnh Vĩnh Long", "tại Phường Trường Long Hòa, tỉnh Vĩnh Long")

    patch("buoi-nam-roi-binh-minh")["placeId"] = "p-cai-von"
    set_attr("buoi-nam-roi-binh-minh", address="Cù lao Mỹ Hòa, Phường Cái Vồn, tỉnh Vĩnh Long (điểm bán: Nhà lồng chợ Mỹ Hòa, Phường Cái Vồn)")

    set_attr("cua-bien-ben-tre", address="Xã Thạnh Phú và vùng ven biển tỉnh Vĩnh Long")
    set_attr("tom-cang-xanh-ben-tre", address="Xã Thạnh Phú và vùng ven biển tỉnh Vĩnh Long", sub_category="seafood")
    set_attr("song-hau-doan-cua-dinh-an-tra-vinh", sub_category="waterway")

    # Làng nghề dệt chiếu Cà Hom - Bến Bạ: xã Hàm Tân cũ -> Xã Hàm Giang (update coords too!)
    patch("lang-nghe-det-chieu-ca-hom-ben-ba")["placeId"] = "xa-ham-giang"
    patch("lang-nghe-det-chieu-ca-hom-ben-ba")["coordinates"] = places_coords["xa-ham-giang"]
    set_attr(
        "lang-nghe-det-chieu-ca-hom-ben-ba",
        address="Ấp Cà Hom – Bến Bạ, Xã Hàm Giang (xã Hàm Tân trước 07/2025), tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )
    add_text_replace("lang-nghe-det-chieu-ca-hom-ben-ba", "description", "tại xã Hàm Tân, tỉnh Vĩnh Long", "tại Xã Hàm Giang, tỉnh Vĩnh Long")

    # Cồn Hô: ấp Mỹ Hiệp A, xã Đức Mỹ cũ -> Xã Nhị Long (NQ 1687)
    patch("con-ho")["placeId"] = "xa-nhi-long"
    set_attr("con-ho", address="Ấp Mỹ Hiệp A, Xã Nhị Long (xã Đức Mỹ trước 07/2025), tỉnh Vĩnh Long")

    # Chả hoa Năm Thụy: 42-44 Phạm Thái Bường (P.3 TP Trà Vinh cũ -> Phường Trà Vinh; Nominatim verified)
    patch("cha-hoa-nam-thuy")["placeId"] = "p-tra-vinh"
    patch("cha-hoa-nam-thuy")["coordinates"] = [9.936513, 106.341767]
    set_attr(
        "cha-hoa-nam-thuy",
        address="42-44 Phạm Thái Bường, Phường Trà Vinh (Phường 3, TP Trà Vinh trước 07/2025), tỉnh Vĩnh Long",
        coords_approximate=False,
        coords_source="nominatim",
    )

    # Nhà dừa CocoHome: 203A/12 ấp Hòa Quí, Xã An Bình (clean meta-audit description too!)
    patch("nha-dua-cocohome")["placeId"] = "xa-an-binh"
    patch("nha-dua-cocohome")["area"] = "vinh-long"
    patch("nha-dua-cocohome")["coordinates"] = [10.271254, 105.987124]
    set_attr(
        "nha-dua-cocohome",
        address="203A/12 ấp Hòa Quí, Xã An Bình, tỉnh Vĩnh Long",
        coords_approximate=False,
        coords_source="photon",
    )
    patch("nha-dua-cocohome")["summary"] = (
        "Nhà dừa CocoHome tại số 203A/12 ấp Hòa Quí, Xã An Bình (Cù lao An Bình), tỉnh Vĩnh Long — "
        "công trình nhà ba gian làm từ hơn 4.000 cây dừa lão, mở cửa đón khách tham quan và trải nghiệm miệt vườn."
    )
    patch("nha-dua-cocohome")["description"] = (
        "## Kiến trúc nhà ba gian bằng gỗ dừa trên Cù lao An Bình\n\n"
        "Nhà dừa CocoHome nằm tại số 203A/12 ấp Hòa Quí, Xã An Bình, tỉnh Vĩnh Long "
        "(xã Hòa Ninh trên Cù lao An Bình trước 07/2025). Công trình dựng theo nếp nhà ba gian hai chái truyền thống "
        "Nam Bộ từ hơn 4.000 cây dừa lão trên 80 năm tuổi trong khuôn viên vườn cây ăn trái rộng khoảng 4.000 m².\n\n"
        "## Tham quan và trải nghiệm\n\n"
        "Cơ sở mở cửa đón khách tham quan kiến trúc gỗ dừa, dùng món ăn miệt vườn và trải nghiệm sinh hoạt cù lao; "
        "du khách nên liên hệ trực tiếp trước khi đến để xác nhận khung giờ đón khách, giá vé tham quan và dịch vụ lưu trú theo mùa."
    )

    # Chùa Long Bửu: remove internal correction-log wording from public description
    add_text_replace("chua-long-buu", "description", "## Đính chính địa bàn và vị trí hiện tại", "## Vị trí và không gian chùa")
    add_text_replace("chua-long-buu", "description", "; dữ liệu cũ từng ghi nhầm về Phường Long Châu", "")

    # Sầu riêng Ri6, Phạm Hùng, Võ Văn Kiệt, Trần Đại Nghĩa, Nguyễn Đình Chiểu, Nguyễn Thị Định, Thành Tôn
    patch("sau-rieng-ri6")["placeId"] = "xa-an-binh"
    set_attr("sau-rieng-ri6", address="Ấp Phước Định 1, Xã An Bình, tỉnh Vĩnh Long", coords_approximate=True, coords_source="place_centroid")
    patch("sau-rieng-ri6")["coordinates"] = places_coords["xa-an-binh"]

    patch("pham-hung")["placeId"] = "p-long-ho"
    set_attr("pham-hung", address="Ấp Long Thuận A, Phường Long Hồ, tỉnh Vĩnh Long", coords_approximate=True, coords_source="place_centroid")
    patch("pham-hung")["coordinates"] = places_coords["p-long-ho"]

    patch("vo-van-kiet")["placeId"] = "p-vung-liem"
    patch("vo-van-kiet")["coordinates"] = [10.084959, 106.190624]
    set_attr(
        "vo-van-kiet",
        address="Xã Trung Hiệp, tỉnh Vĩnh Long (quê hương); Khu lưu niệm tại số 102 đường Nam Kỳ Khởi Nghĩa, Phường Vũng Liêm, tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="landmark_memorial",
    )

    patch("tran-dai-nghia")["placeId"] = "p-tam-binh"
    patch("tran-dai-nghia")["coordinates"] = [10.05, 105.93]
    set_attr("tran-dai-nghia", address="Ấp Mỹ Phú 1, Phường Tam Bình, tỉnh Vĩnh Long", coords_approximate=True, coords_source="landmark_memorial")

    patch("nguyen-dinh-chieu")["placeId"] = "p-ba-tri"
    patch("nguyen-dinh-chieu")["coordinates"] = [10.0381, 106.5862]
    set_attr("nguyen-dinh-chieu", address="Khu di tích Quốc gia Đặc biệt Nguyễn Đình Chiểu, Phường Ba Tri, tỉnh Vĩnh Long", coords_approximate=True, coords_source="landmark_memorial")

    patch("nguyen-thi-dinh")["placeId"] = "xa-luong-hoa"
    patch("nguyen-thi-dinh")["coordinates"] = [10.1776886, 106.4498259]
    set_attr("nguyen-thi-dinh", address="Ấp Phong Điền, Xã Lương Hòa, tỉnh Vĩnh Long", coords_approximate=True, coords_source="landmark_memorial")

    patch("thanh-ton")["placeId"] = "xa-quoi-an"
    patch("thanh-ton")["coordinates"] = places_coords["xa-quoi-an"]
    set_attr("thanh-ton", address="Xã Quới An (vùng Vũng Liêm trước 07/2025), tỉnh Vĩnh Long", coords_approximate=True, coords_source="place_centroid")

    # Events: Lễ hội Đom Lơng Néak Tà (Di sản văn hóa phi vật thể quốc gia của cộng đồng Khmer Trà Vinh, 2024) & Ngày hội Thanh trà (Phường Đông Thành)
    patch("le-hoi-dom-long-neak-ta")["placeId"] = "p-tra-vinh"
    patch("le-hoi-dom-long-neak-ta")["area"] = "tra-vinh"
    patch("le-hoi-dom-long-neak-ta")["coordinates"] = places_coords["p-tra-vinh"]
    set_attr(
        "le-hoi-dom-long-neak-ta",
        address="Các phum sóc Khmer tại Phường Trà Vinh và toàn tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )

    patch("ngay-hoi-thanh-tra")["placeId"] = "p-dong-thanh"
    patch("ngay-hoi-thanh-tra")["coordinates"] = places_coords["p-dong-thanh"]
    set_attr(
        "ngay-hoi-thanh-tra",
        address="Phường Đông Thành (xã Đông Thành trước 06/2026), tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )
    add_text_replace("ngay-hoi-thanh-tra", "summary", "tại xã Đông Thành (vùng Bình Minh, Vĩnh Long)", "tại xã Đông Thành cũ (nay là Phường Đông Thành, tỉnh Vĩnh Long)")
    add_text_replace("ngay-hoi-thanh-tra", "description", "tại xã Đông Thành (vùng Bình Minh, tỉnh Vĩnh Long)", "tại xã Đông Thành cũ (nay là Phường Đông Thành, tỉnh Vĩnh Long)")

    # Bánh ú Đa Lộc & Rượu Phú Lễ
    patch("banh-u-da-loc")["placeId"] = "xa-chau-thanh"
    set_attr("banh-u-da-loc", address="Ấp Hương Phụ, Xã Châu Thành (xã Đa Lộc trước 07/2025), tỉnh Vĩnh Long", coords_approximate=True, coords_source="place_centroid")
    patch("banh-u-da-loc")["coordinates"] = places_coords["xa-chau-thanh"]
    add_text_replace("banh-u-da-loc", "description", "nay thuộc phường Hòa Thuận, tỉnh Vĩnh Long", "nay thuộc Xã Châu Thành, tỉnh Vĩnh Long")

    patch("ruou-phu-le")["placeId"] = "xa-tan-xuan"
    set_attr("ruou-phu-le", address="Xã Tân Xuân (xã Phú Lễ trước 07/2025), tỉnh Vĩnh Long", coords_approximate=True, coords_source="place_centroid")
    patch("ruou-phu-le")["coordinates"] = places_coords["xa-tan-xuan"]


def _patch_stale_text_and_addresses(set_attr: Any, add_text_replace: Any) -> None:
    """Group B2: Address formatting, typos, defunct commune names & stale Xã->Phường copy."""
    set_attr("chua-hoi-tong-ben-tre", address="Ấp 8, Xã Giao Long (xã Quới Sơn trước 07/2025), tỉnh Vĩnh Long")
    set_attr("khu-du-lich-lan-vuong", address="Ấp 2, Phường An Hội (xã Phú Nhuận trước 07/2025), tỉnh Vĩnh Long")
    set_attr("dinh-hoa-ninh", address="Đình Hoà Ninh, Xã An Bình, tỉnh Vĩnh Long")
    set_attr("chua-samrong-ek", address="Chùa Samrông Ek, Khóm 2, Phường Nguyệt Hóa, tỉnh Vĩnh Long")
    set_attr("ben-pha-dai-ngai-dau-cau-quan-tra-vinh-tra-vinh", address="Đầu Cầu Quan trên Quốc lộ 60, Phường Tân Hoà, tỉnh Vĩnh Long")
    set_attr("xoai-tu-quy", address="Xã Thới Thuận, tỉnh Vĩnh Long")
    set_attr("dau-phong-tra-vinh", address="Xã Cầu Ngang, tỉnh Vĩnh Long")
    set_attr("tinh-dau-dua", address="Các cơ sở sản xuất tại Phường Mỏ Cày, tỉnh Vĩnh Long")
    add_text_replace("chua-vien-minh-ben-tre", "summary", "giữa phường An Hội Đây là", "giữa phường An Hội. Đây là")
    add_text_replace(
        "den-tho-chu-tich-ho-chi-minh-long-duc",
        "summary",
        "ấp Vĩnh Hội, xã Long Đức, TP Trà Vinh (trước 7-2025)",
        "ấp Vĩnh Hội, Phường Long Đức, tỉnh Vĩnh Long (xã Long Đức, TP Trà Vinh trước 07/2025)",
    )

    set_attr("lang-nghe-san-xuat-chi-xo-dua-an-thanh", address="Ấp Vĩnh Khánh, Phường Mỏ Cày (xã An Thạnh trước 07/2025), tỉnh Vĩnh Long")
    add_text_replace("lang-nghe-san-xuat-chi-xo-dua-an-thanh", "description", "tại ấp Vĩnh Khánh, xã An Thạnh, tỉnh Vĩnh Long", "tại ấp Vĩnh Khánh, Phường Mỏ Cày (xã An Thạnh trước 07/2025), tỉnh Vĩnh Long")

    set_attr("lang-ong-nam-hai-binh-thang", address="Phường Bình Đại (xã Bình Thắng trước 07/2025), tỉnh Vĩnh Long")
    add_text_replace("lang-ong-nam-hai-binh-thang", "description", "tại Xã Bình Đại, tỉnh Vĩnh Long", "tại Phường Bình Đại, tỉnh Vĩnh Long")

    set_attr("hoa-cuc-mam-xoi-long-thoi", address="Xã Chợ Lách (xã Long Thới trước 07/2025), tỉnh Vĩnh Long")
    set_attr("lang-nghe-bo-choi-my-an", address="Xã Thạnh Phú (xã Mỹ An trước 07/2025), tỉnh Vĩnh Long")

    set_attr("le-gio-nguyen-dinh-chieu", address="Khu di tích Quốc gia Đặc biệt Nguyễn Đình Chiểu, Phường Ba Tri, tỉnh Vĩnh Long")
    add_text_replace("le-gio-nguyen-dinh-chieu", "summary", "ở xã Ba Tri, tỉnh Vĩnh Long", "ở Phường Ba Tri, tỉnh Vĩnh Long")
    add_text_replace("le-gio-nguyen-dinh-chieu", "description", "tại xã Ba Tri, tỉnh Vĩnh Long", "tại Phường Ba Tri, tỉnh Vĩnh Long")

    set_attr("lang-ong-tien-quan-thong-che-dieu-bat", address="Ấp Giồng Thanh Bạch, Phường Trà Ôn (xã Thiện Mỹ trước đây), tỉnh Vĩnh Long")
    set_attr("lang-ong-tien-quan-thong-che-dieu-bat-tuong-quan-nguyen-van-", address="Ấp Giồng Thanh Bạch, Phường Trà Ôn (xã Thiện Mỹ trước đây), tỉnh Vĩnh Long")

    add_text_replace("cu-lao-long-tri", "description", "thuộc xã Long Đức,", "thuộc Phường Long Đức,")
    add_text_replace("chua-van-phuoc-binh-dai", "description", "ấp Bình Chiến, Xã Bình Đại, tỉnh Vĩnh Long", "ấp Bình Chiến, Phường Bình Đại, tỉnh Vĩnh Long")
    add_text_replace("tran-dai-nghia", "description", "Tại ấp Mỹ Phú, xã Tam Bình,", "Tại ấp Mỹ Phú, Phường Tam Bình,")
    add_text_replace("tran-dai-nghia", "description", "viếng khu lưu niệm tại xã Tam Bình", "viếng khu lưu niệm tại Phường Tam Bình")
    add_text_replace("cang-ca-binh-thang", "summary", "tại Xã Bình Đại, tỉnh Vĩnh Long", "tại Phường Bình Đại, tỉnh Vĩnh Long")
    add_text_replace("cang-ca-binh-thang", "description", "tại Xã Bình Đại, tỉnh Vĩnh Long", "tại Phường Bình Đại, tỉnh Vĩnh Long")
    add_text_replace("banh-canh-ben-co", "summary", "ấp Bến Có, xã Nguyệt Hóa,", "ấp Bến Có, Phường Nguyệt Hóa,")
    add_text_replace("coconut-homestay", "summary", "ấp Tân Phước, xã Mỏ Cày, tỉnh Vĩnh Long", "ấp Tân Phước, Phường Mỏ Cày, tỉnh Vĩnh Long")
    add_text_replace("coconut-homestay", "description", "khu vực Xã Mỏ Cày, tỉnh Vĩnh Long", "Phường Mỏ Cày, tỉnh Vĩnh Long")
    add_text_replace("le-ngan-homestay", "summary", "ấp Lê Văn Quới, xã Tập Ngãi, tỉnh Vĩnh Long", "ấp Lê Văn Quới, Phường Tập Ngãi, tỉnh Vĩnh Long")
    add_text_replace("le-ngan-homestay", "description", "ấp Lê Văn Quới, Xã Tập Ngãi, tỉnh Vĩnh Long", "ấp Lê Văn Quới, Phường Tập Ngãi, tỉnh Vĩnh Long")
    add_text_replace("banh-trang-tra-vi", "summary", "ấp Trà Vi, xã Nguyệt Hóa", "ấp Trà Vi, Phường Nguyệt Hóa")
    add_text_replace("banh-trang-tra-vi", "description", "tại xã Nguyệt Hóa", "tại Phường Nguyệt Hóa")
    set_attr("ben-xe-mien-tay-hcm", address="395 Kinh Dương Vương, Phường An Lạc, TP. Hồ Chí Minh (quận Bình Tân trước 07/2025)")
    add_text_replace("ben-xe-mien-tay-hcm", "summary", "tại 395 Kinh Dương Vương, quận Bình Tân,", "tại 395 Kinh Dương Vương, Phường An Lạc, TP. Hồ Chí Minh (quận Bình Tân trước 07/2025),")


def _patch_subcategories_and_coords(
    places_coords: dict[str, list[float]],
    patch: Any,
    set_attr: Any,
    add_text_replace: Any,
) -> None:
    """Groups C, D & E: sub_category hygiene, GPS accuracy, and anti-slop cleanup."""
    subcat_fixes = {
        "buoi-nam-roi-binh-minh": "fruit",
        "xoai-cat-num-vung-liem": "fruit",
        "quyt-duong-cau-ke": "fruit",
        "cay-giong-hoa-kieng-cho-lach": "ornamental-plant",
        "bo-to-ba-tri---cac-mon-bo": "restaurant",
        "cang-thi-ba-vat-di-chi-khao-co": "archaeological-site",
        "mo-va-khu-luu-niem-vo-truong-toan": "memorial",
        "mo-nha-tho-nhieu-tam": "memorial",
        "toa-thanh-cao-dai-ban-chinh-dao": "temple",
        "thanh-tinh-ngoc-son-quang": "temple",
        "ao-ba-om": "lake",
        "bao-tang-dua-sap-tra-vinh": "museum",
        "bao-tang-van-hoa-dan-toc-khmer": "museum",
        "nha-co-cai-cuong": "heritage-house",
        "canh-dong-dien-gio-ngoai-khoi-ba-dong": "wind-farm",
        "lo-gach-mang-thit": "craft-workshop",
        "cang-ca-binh-thang": "waterway",
        "khu-du-lich-sinh-thai-huynh-kha": "eco-tourism",
        "san-chim-vam-ho": "eco-tourism",
        "vuon-dua-sap-cau-ke-phong-thanh": "eco-tourism",
        "vung-nuoi-so-huyet-tom-quang-canh-thanh-tri": "eco-tourism",
        "bun-nuoc-leo-cay-sung-tra-vinh": "noodle-soup",
        "bun-suong-du-van-tra-vinh": "noodle-soup",
        "khu-pho-am-thuc-bo-ho": "street-food",
    }
    for eid, sc in subcat_fixes.items():
        set_attr(eid, sub_category=sc)

    # Verified Photon GPS hits:
    patch("chua-ong")["coordinates"] = [10.255913, 105.976589]
    set_attr("chua-ong", coords_approximate=False, coords_source="photon")

    patch("song-hau-doan-cua-dinh-an-tra-vinh")["coordinates"] = [9.583467, 106.302197]
    set_attr("song-hau-doan-cua-dinh-an-tra-vinh", coords_approximate=False, coords_source="photon")

    patch("chua-phat-ngoc-xa-loi")["coordinates"] = [10.261383, 105.927087]
    set_attr("chua-phat-ngoc-xa-loi", coords_approximate=False, coords_source="photon")

    # Aligned to verified parent landmark / ward centroid (honest coords_approximate=True):
    centroid_align: dict[str, list[float]] = {
        "cua-com-duyen-hai": places_coords["p-duyen-hai"],
        "cua-bien-ben-tre": places_coords["xa-thanh-phu"],
        "tom-cang-xanh-ben-tre": places_coords["xa-thanh-phu"],
        "oc-gao-phu-da": [10.2516753, 106.0655419],  # con-phu-da
        "nha-san-ong-muoi-day": places_coords["xa-an-binh"],
        "lo-com-cuu-long-vlt": places_coords["xa-an-binh"],
        "ca-loc-nuong-trui": places_coords["xa-an-binh"],
        "nghe-don-ca-tai-tu": places_coords["xa-an-binh"],
        "khu-du-lich-dai-loc": places_coords["xa-phu-phung"],
        "chua-kompong-tung-hung-my": places_coords["xa-ham-giang"],
        "chua-kompong-ksan": places_coords["p-tra-vinh"],
        "dinh-dai-dien": places_coords["xa-dai-dien"],
        "lang-nghe-nau-ruou-phu-le": places_coords["xa-tan-xuan"],
        "lang-nghe-dan-dat-phuoc-tuy": places_coords["xa-tan-xuan"],
        "dinh-vang-quoi": places_coords["xa-loc-thuan"],
        "dinh-long-thanh-w3": places_coords["xa-phu-thuan"],
        "chua-hung-hue": places_coords["p-tan-quoi"],
        "mo-nha-tho-nhieu-tam": places_coords["p-thanh-duc"],
        "khu-sinh-thai-gio-duoc-thanh-phu-ben-tre": places_coords["xa-thanh-hai"],
        "vuon-sau-rieng-bay-thao": places_coords["xa-vinh-thanh"],
        "toa-thanh-cao-dai-ban-chinh-dao": places_coords["p-ben-tre"],
        "lang-nghe-thach-dua-hung-phong": places_coords["xa-phuoc-long"],
        "lang-nghe-dan-gio-cong-dua-hung-phong": places_coords["xa-phuoc-long"],
        "lang-det-chieu-cu-lao-dai": places_coords["xa-quoi-thien"],
        "lang-dan-luc-binh-ngai-tu": places_coords["xa-ngai-tu"],
        "lang-ong-tien-quan-thong-che-dieu-bat-tuong-quan-nguyen-van-": places_coords["p-tra-on"],
        "ca-chay-tra-on-rim-kho": places_coords["p-tra-on"],
        "ut-tra-on": places_coords["p-tra-on"],
        "ca-chay-tra-on": places_coords["p-tra-on"],
        "hoi-thi-giong-ca-cai-luong-ut-tra-on": places_coords["p-tra-on"],
        "cam-xoan-tra-on": places_coords["p-tra-on"],
        "rung-ngap-man-thanh-phong": places_coords["xa-thanh-phong"],
        "bun-suong": places_coords["p-tra-vinh"],
        "chua-phno-om-pung-chua-long-truong": places_coords["xa-long-hiep"],
        "lang-nghe-com-dep-ba-so": places_coords["xa-nhi-truong"],
    }
    for eid, coords in centroid_align.items():
        patch(eid)["coordinates"] = coords
        set_attr(eid, coords_approximate=True, coords_source="place_centroid")

    # Group E: Remove last 3 AI-slop phrase occurrences (audit_anti_slop_data -> 0)
    add_text_replace("con-phu-da", "description", "tại vùng sông nước Nam Bộ", "tại hạ lưu sông Cổ Chiên (Nam Bộ)")
    add_text_replace("khu-du-lich-sinh-thai-sala", "summary", "tại xã Mỹ Thạnh Trung,", "tại Phường Tam Bình (xã Mỹ Thạnh Trung trước 07/2025),")
    add_text_replace("khu-du-lich-sinh-thai-sala", "description", "văn hóa sông nước Nam Bộ", "không gian miệt vườn Nam Bộ")
    add_text_replace("mam-tep-chua", "summary", "vùng sông nước Vĩnh Long và Bến Tre cũ", "vùng Vĩnh Long và Bến Tre (trước 07/2025)")


def _build_patches(places_coords: dict[str, list[float]]) -> dict[str, dict[str, Any]]:
    """Return structured, deterministic per-entity patches for Wave 37."""
    patches: dict[str, dict[str, Any]] = {}

    def patch(eid: str) -> dict[str, Any]:
        return patches.setdefault(eid, {})

    def set_attr(eid: str, **kv: Any) -> None:
        patch(eid).setdefault("attrs", {}).update(kv)

    def add_text_replace(eid: str, field: str, old: str, new: str) -> None:
        patch(eid).setdefault("text_replaces", []).append((field, old, new))

    _patch_nq1687_and_hallucinations(patch, set_attr, add_text_replace)
    _patch_places_and_addresses(places_coords, patch, set_attr, add_text_replace)
    _patch_stale_text_and_addresses(set_attr, add_text_replace)
    _patch_subcategories_and_coords(places_coords, patch, set_attr, add_text_replace)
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


def _parse_source_list(source_raw: str | None) -> list[Any] | None:
    if not source_raw:
        return []
    try:
        parsed = json.loads(source_raw)
    except json.JSONDecodeError:
        return [source_raw]
    return parsed if isinstance(parsed, list) else None


def _append_source_citation(source_raw: str | None, attrs: dict[str, Any], new_src: dict[str, str]) -> str | None:
    url = new_src["url"]
    cits = attrs.get("source_citations") if isinstance(attrs.get("source_citations"), list) else []
    if not any(isinstance(c, dict) and c.get("url") == url for c in cits):
        cits.insert(0, new_src)
    attrs["source_citations"] = cits

    src_list = _parse_source_list(source_raw)
    if src_list is None:
        return source_raw
    existing_urls = {x.get("url") if isinstance(x, dict) else x for x in src_list}
    if url not in existing_urls:
        src_list.insert(0, url)
    return json.dumps(src_list, ensure_ascii=False)


def _apply_to_row(row: sqlite3.Row, spec: dict[str, Any], now_iso: str) -> dict[str, Any]:
    attrs = json.loads(row["attributes"] or "{}")
    summary = spec.get("summary", row["summary"])
    description = spec.get("description", row["description"])
    summary, description = _apply_text_replaces(summary, description, attrs, spec.get("text_replaces", []))
    attrs.update(spec.get("attrs", {}))

    source_raw = row["source"]
    if "append_source" in spec:
        source_raw = _append_source_citation(source_raw, attrs, spec["append_source"])

    coordinates = json.dumps(spec["coordinates"], ensure_ascii=False) if "coordinates" in spec else row["coordinates"]
    out: dict[str, Any] = {
        "id": row["id"],
        "summary": summary,
        "description": description,
        "placeId": spec.get("placeId", row["placeId"]),
        "area": spec.get("area", row["area"]),
        "legacyArea": spec.get("legacyArea", row["legacyArea"]),
        "coordinates": coordinates,
        "source": source_raw,
        "attributes": json.dumps(attrs, ensure_ascii=False),
        "merged_from": attrs.get("merged_from") if isinstance(attrs.get("merged_from"), list) else None,
        "updatedAt": now_iso,
    }
    for col in FLAT_ATTR_COLS:
        out[col] = attrs.get(col, row[col])
    return out


def _rebuild_fts(conn: sqlite3.Connection) -> None:
    has_fts = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'entities_fts'"
    ).fetchone()
    if has_fts:
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")


def _load_place_coords(conn: sqlite3.Connection) -> dict[str, list[float]]:
    places_coords: dict[str, list[float]] = {}
    for row in conn.execute("SELECT id, coordinates FROM entities WHERE type = 'place'"):
        if not row["coordinates"]:
            continue
        try:
            coords = json.loads(row["coordinates"])
        except json.JSONDecodeError:
            continue
        if isinstance(coords, list) and len(coords) == 2:
            places_coords[row["id"]] = coords
    places_coords["p-tra-on"] = [9.965542, 105.922314]
    places_coords["xa-thanh-phong"] = [9.850569, 106.630775]
    return places_coords


def _sync_adminplace_details(conn: sqlite3.Connection, updates: list[dict[str, Any]]) -> None:
    has_tbl = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'entity_adminplace_details'"
    ).fetchone()
    if not has_tbl:
        return
    for u in updates:
        if u.get("merged_from") is not None:
            conn.execute(
                "UPDATE entity_adminplace_details SET merged_from = ? WHERE entity_id = ?",
                (json.dumps(u["merged_from"], ensure_ascii=False), u["id"]),
            )


def _write_updates(conn: sqlite3.Connection, updates: list[dict[str, Any]]) -> None:
    for u in updates:
        conn.execute(
            """UPDATE entities SET
                summary = ?, description = ?, placeId = ?, area = ?, legacyArea = ?,
                coordinates = ?, source = ?, attributes = ?, updatedAt = ?,
                address = ?, phone = ?, website = ?, hours = ?, price_range = ?,
                sub_category = ?, best_time = ?, highlight = ?
            WHERE id = ?""",
            (
                u["summary"], u["description"], u["placeId"], u["area"], u["legacyArea"],
                u["coordinates"], u["source"], u["attributes"], u["updatedAt"],
                u["address"], u["phone"], u["website"], u["hours"], u["price_range"],
                u["sub_category"], u["best_time"], u["highlight"],
                u["id"],
            ),
        )
    _sync_adminplace_details(conn, updates)
    _rebuild_fts(conn)
    conn.commit()


def main() -> int:
    """CLI entrypoint for Wave 37 accuracy, taxonomy & spatial corrections."""
    parser = argparse.ArgumentParser(description="Apply Wave 37 factual accuracy, NQ 1687, taxonomy & GPS fixes.")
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

        print(f"Wave 37 plan: {len(updates)} entities to update.")
        if args.dry_run or not args.apply:
            for u in updates:
                print(f"  [DRY-RUN] {u['id']}: placeId={u['placeId']} legacy={u['legacyArea']} sub_cat={u['sub_category']} addr={u['address']}")
            return 0

        _write_updates(conn, updates)
        print(f"Applied Wave 37 updates to {len(updates)} entities and rebuilt entities_fts.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
