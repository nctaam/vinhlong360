#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 43: Entity-by-entity factual precision, lunar-oracle Ok Om Bok 2026 fix,
cross-entity ward/GPS reconciliation (`com-dep-tra-vinh`, `keo-me-mang-cau`,
`le-hoi-ok-om-bok`), impossible 11-digit phone removal (`le-ngan-homestay`),
root province capital description parity, abolished `TT`/district attribute
hygiene, and Vietnamese itinerary title standardization.

Fixes:
  1. Event accuracy & self-contradiction fixes:
     - `le-hoi-ok-om-bok`: Rằm 15/10 AL 2026 = `2026-11-23` (was off by +1 day
       at `2026-11-24`), align coordinates to Ao Bà Om (`[9.917667, 106.304031]`),
       and clean abolished `(phường 4)` / `(phường 8)` in `waterway_access`.
     - `le-chol-chhnam-thmay`: align `description` opening sentence from
       `13 đến 15 tháng 4` to `14 đến 16 tháng 4` (matching `summary`, `hours`,
       and `2026-04-14..2026-04-16`).
     - `le-hoi-cau-ngu`: align `attributes.thang` from `(tháng 2–3 Dương lịch)`
       to `Rằm tháng 2 Âm lịch (thường vào tháng 3–4 Dương lịch)` matching
       `date_start = 2026-04-02`.
     - `ngay-hoi-thanh-tra`: fix typo `trước 06/2026` -> `trước 07/2025` in address.
  2. Ward/GPS & phone integrity fixes:
     - `com-dep-tra-vinh`: move from wrong `xa-nhi-long` (Càng Long cũ, ~30 km
       off) to `xa-nhi-truong` (Ấp Ba So, Xã Nhị Trường, matching sibling
       `lang-nghe-com-dep-ba-so`), update coords, address, description, origin,
       `located_in`, and rebuild symmetric `near` edges.
     - `keo-me-mang-cau`: move from `p-phu-khuong` to `p-mo-cay` matching its
       cited producer (`Công ty TNHH MTV Tuyết Phụng, 56B Khu phố 7, Phường Mỏ Cày`),
       clean `TT Mỏ Cày` / `Mỏ Cày Nam, Bến Tre`, update coords, `located_in`,
       and symmetric `near` edges.
     - Reconcile Section 2 live entity counts/lists in the 4 affected ward
       descriptions (`xa-nhi-long`, `xa-nhi-truong`, `p-phu-khuong`, `p-mo-cay`).
     - `le-ngan-homestay`: remove impossible 11-digit mobile phone `09111177761`
       per CLAUDE §1.7 (Zero Fake Data / Graceful Collapse) and clean marketing
       filler `, Gia chủ nhiệt tình` from `hours`.
  3. Root province & entity factual/editorial precision:
     - `vinh-long`: align `description` capital sentence to `Tỉnh lỵ đặt tại Phường Long Châu.`
       matching `attributes.capital`.
     - `khu-du-lich-vinh-sang`: fix factually wrong `cách TP Vĩnh Long (trước 7-2025) 16 km`
       to ~2,8 km qua sông Cổ Chiên (khoảng 10–15 phút đi đò/tàu từ bến tàu Phường Long Châu).
     - `con-quy`: replace AI-slop summary with factual summary.
     - `chua-khai-tuong`, `tuong-dai-chien-thang-mau-than-vinh-long`,
       `bun-nuoc-leo-cay-sung-tra-vinh`, `cha-hoa-nam-thuy`,
       `lang-nghe-dan-non-la-tt-long-ho`, `chao-dua-thuan-duyen-tam-binh`:
       eliminate abolished `TT Long Hồ`, stale pre-merger addresses/summaries,
       and `xã Sông Phú` -> `Xã Song Phú` spelling typo.
  4. Structured attribute & caption hygiene across 21 additional entities:
     - Clean abolished `thị trấn` / `huyện lỵ` / unqualified pre-merger district
       & province strings and AI-slop `vương quốc` in `image_caption`, `origin`,
       `role`, `waterway_access`, `heritage`, `districts`, `scope`, `significance`,
       and `address`.
  5. Standardize 3 English AI-slop itinerary titles to natural Vietnamese
     (`cuoi-tuan-2-ngay`, `wellness-2-ngay`, `tour-p09`).
  6. Sync SQLite CTI (`entity_details`) + rebuild `entities_fts` + hash sync.

Supports --dry-run (R70.5), --apply, and --sync-hashes.
Run `python scripts/backup_data.py` before --apply (R70.2).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
AGENT_DIR = ROOT / "agent"
if str(AGENT_DIR) not in sys.path:
    sys.path.insert(0, str(AGENT_DIR))

from entity_details import ensure_schema_sqlite, sync_entity_details  # noqa: E402

DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CONFIG_PATH = ROOT / "config" / "province.config.json"

TYPE_ORDER = {
    "attraction": 0,
    "history": 1,
    "nature": 2,
    "craft_village": 3,
    "dish": 4,
    "product": 5,
    "event": 6,
    "experience": 7,
    "accommodation": 8,
    "restaurant": 9,
    "person": 10,
    "facility": 11,
}

TYPE_LABEL_VI = {
    "attraction": "điểm tham quan",
    "history": "di tích lịch sử – văn hóa",
    "nature": "cảnh quan sinh thái",
    "craft_village": "làng nghề truyền thống",
    "dish": "ẩm thực địa phương",
    "product": "nông sản – đặc sản",
    "event": "lễ hội – sự kiện",
    "experience": "trải nghiệm văn hóa",
    "accommodation": "cơ sở lưu trú",
    "restaurant": "điểm ăn uống",
    "person": "nhân vật lịch sử – văn hóa",
    "facility": "tiện ích du lịch",
}

ITINERARY_TITLE_UPDATES: dict[str, str] = {
    "cuoi-tuan-2-ngay": "Nghỉ cuối tuần Vĩnh Long 2 ngày",
    "wellness-2-ngay": "Thư giãn và tái tạo sức khỏe 2 ngày",
    "tour-p09": "Hành trình nhiếp ảnh: Gốm đỏ – Ao Bà Om – Ba Động",
}


def _haversine_km(c1: list[float], c2: list[float]) -> float:
    r = 6371.0
    lat1, lon1 = math.radians(c1[0]), math.radians(c1[1])
    lat2, lon2 = math.radians(c2[0]), math.radians(c2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _parse_coords(raw: Any) -> list[float] | None:
    if not raw:
        return None
    if isinstance(raw, list) and len(raw) == 2:
        return [float(raw[0]), float(raw[1])]
    if isinstance(raw, str):
        try:
            v = json.loads(raw)
            if isinstance(v, list) and len(v) == 2:
                return [float(v[0]), float(v[1])]
        except Exception:
            return None
    return None


def _build_ward_section2(ward_name: str, members: list[dict[str, Any]], old_sec2: str) -> str:
    """Rebuild the first sentence of Section 2 to match live DB entity counts."""
    members_sorted = sorted(
        members,
        key=lambda e: (TYPE_ORDER.get(e["type"], 99), e["name"]),
    )
    count = len(members_sorted)
    if count == 0:
        first_sent = (
            f"Danh mục hiện chưa ghi nhận điểm tham quan hoặc sản vật riêng nằm trực tiếp "
            f"trong ranh giới {ward_name}."
        )
    else:
        seen_types: list[str] = []
        for m in members_sorted:
            lbl = TYPE_LABEL_VI.get(m["type"])
            if lbl and lbl not in seen_types:
                seen_types.append(lbl)
            if len(seen_types) == 3:
                break
        types_str = ", ".join(seen_types)
        shown = [m["name"] for m in members_sorted[:4]]
        rest = count - len(shown)
        names_str = ", ".join(shown)
        if rest > 0:
            first_sent = (
                f"Danh mục hiện ghi nhận {count} địa điểm và sản vật trên địa bàn {ward_name} "
                f"({types_str}), tiêu biểu gồm {names_str} cùng {rest} địa điểm và sản vật khác."
            )
        else:
            first_sent = (
                f"Danh mục hiện ghi nhận {count} địa điểm và sản vật trên địa bàn {ward_name} "
                f"({types_str}), tiêu biểu gồm {names_str}."
            )

    # Preserve the existing "Trong khu vực lân cận..." follow-up sentence verbatim
    idx = old_sec2.find("Trong khu vực lân cận")
    if idx != -1:
        return f"{first_sent} {old_sec2[idx:].strip()}"
    return first_sent


ATTR_HYGIENE_PATCHES: dict[str, dict[str, Any]] = {
    "tep-kho-my-long": {
        "image_caption": "Mẻ tép khô Mỹ Long phơi nắng giòn đều, sắc cam óng ánh đậm vị mặn mòi gió biển của Xã Mỹ Long ven biển."
    },
    "xa-cai-nhum": {
        "image_caption": "Làng lò gạch Mang Thít lâu đời bên bờ kênh Thầy Cai thuộc vùng di sản đương đại tại Xã Cái Nhum."
    },
    "p-tieu-can": {
        "image_caption": "Khu trung tâm thương mại sầm uất trên tuyến Quốc lộ 60 kết nối liên vùng tại Phường Tiểu Cần."
    },
    "thach-oai": {
        "role": "Trụ trì chùa Ông Mẹt, Phó Chủ tịch Thường trực Hội Đoàn kết sư sãi yêu nước tỉnh"
    },
    "cu-lao-minh": {
        "image_caption": "Dải Cù lao Minh dài tít tắp kẹp giữa hai nhánh sông Cổ Chiên và Hàm Luông với những rặng dừa cao vút ngát xanh.",
        "heritage": "Khu di tích Đồng Khởi (Xã Đồng Khởi), chùa Tuyên Linh",
        "districts": "Gồm các xã, phường thuộc vùng Chợ Lách, Mỏ Cày và Thạnh Phú (trước 07/2025)",
    },
    "dinh-ran-dinh-thuy": {
        "image_caption": "Địa điểm tụ nghĩa lịch sử và nơi họp bàn phát động phong trào Đồng Khởi năm 1960 tại Đình Rắn Định Thủy, Xã Đồng Khởi."
    },
    "lang-nghe-san-xuat-chi-xo-dua-an-thanh": {
        "waterway_access": "Ngay bờ sông Thom tại Phường Mỏ Cày (khu vực xã An Thạnh trước 07/2025)"
    },
    "khu-di-tich-dong-khoi": {
        "scope": "Ba xã cũ Định Thủy, Phước Hiệp, Bình Khánh (nay thuộc Xã Đồng Khởi và khu vực Mỏ Cày, tỉnh Vĩnh Long)"
    },
    "song-thom-rach-thom-ben-tre": {
        "significance": (
            "Tuyến đường thủy nội địa quan trọng của vùng Mỏ Cày (trước 07/2025 gồm Mỏ Cày Bắc và Mỏ Cày Nam), "
            "chảy qua vùng vườn dừa lâu năm. Gắn với nghề thủ công truyền thống: kẹo dừa, chỉ xơ dừa. "
            "Các hộ làm nghề dừa nằm sát bờ rạch, có thể quan sát trực tiếp."
        )
    },
    "mam-cong-ben-tre": {
        "origin": "Xã Thạnh Phú và khu vực Châu Bình (vùng Giồng Trôm – Thạnh Phú trước 07/2025), tỉnh Vĩnh Long"
    },
    "banh-u-da-loc": {
        "origin": "Ấp Hương Phụ, Xã Châu Thành, tỉnh Vĩnh Long (xã Đa Lộc trước 07/2025)"
    },
    "ca-khoai-tra-vinh": {
        "origin": "Biển Ba Động, Phường Trường Long Hòa, tỉnh Vĩnh Long (vùng Duyên Hải trước 07/2025)"
    },
    "tom-su-nuong-than-binh-dai": {
        "origin": "Vùng nước lợ Phường Bình Đại, tỉnh Vĩnh Long (vùng Bình Đại, Bến Tre trước 07/2025)"
    },
    "cua-com-duyen-hai": {
        "origin": "Phường Duyên Hải và Xã Long Hữu, tỉnh Vĩnh Long (nuôi ao ven biển vùng Duyên Hải trước 07/2025)"
    },
    "banh-tet-ba-nhan": {
        "origin": "Xã Nhơn Phú và vùng Vũng Liêm, tỉnh Vĩnh Long"
    },
    "nem-vung-liem": {
        "origin": "Phường Vũng Liêm, tỉnh Vĩnh Long"
    },
    "oc-gao-cu-lao-dai": {
        "origin": "Cù Lao Dài, Xã Quới Thiện, tỉnh Vĩnh Long (vùng Vũng Liêm trước 07/2025)"
    },
    "hoi-thi-giong-ca-cai-luong-ut-tra-on": {
        "address": "Phường Trà Ôn, tỉnh Vĩnh Long"
    },
    "mieu-quan-tien-hien-phan-cong-an": {
        "address": "Phường Tam Bình, tỉnh Vĩnh Long"
    },
}


def _get_mut(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    eid: str,
) -> dict[str, Any]:
    if eid not in updates:
        row = all_rows[eid]
        updates[eid] = {
            "name": row["name"],
            "placeId": row["placeId"],
            "address": row["address"],
            "phone": row["phone"],
            "hours": row["hours"],
            "coordinates": row["coordinates"],
            "summary": row["summary"] or "",
            "description": row["description"] or "",
            "attributes": json.loads(row["attributes"] or "{}"),
        }
    return updates[eid]


def _patch_events_and_wards(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    ok = _get_mut(all_rows, updates, "le-hoi-ok-om-bok")
    ok["coordinates"] = all_rows["ao-ba-om"]["coordinates"]
    ok["attributes"]["date_start"] = "2026-11-22"
    ok["attributes"]["date_end"] = "2026-11-23"
    ok["attributes"]["oracle_2026_equivalent"] = "2026-11-23"
    ok["attributes"]["coords_source"] = "ao-ba-om"
    if isinstance(ok["attributes"].get("waterway_access"), str):
        ok["attributes"]["waterway_access"] = (
            ok["attributes"]["waterway_access"]
            .replace("(phường 4)", "(Phường Long Đức)")
            .replace("(phường 8)", "(Phường Nguyệt Hóa)")
        )
    stats["events_fixed"] += 1
    stats["ward_gps_reconciled"] += 1

    cct = _get_mut(all_rows, updates, "le-chol-chhnam-thmay")
    cct["description"] = (
        cct["description"]
        .replace(
            "trong ba ngày từ 13 đến 15 tháng 4 dương lịch (hoặc bốn ngày vào năm nhuận)",
            "trong ba ngày từ 14 đến 16 tháng 4 dương lịch (từ 13 đến 16 tháng 4 vào năm nhuận)",
        )
        .replace(
            "từ 13 đến 15 tháng 4 dương lịch hằng năm",
            "từ 14 đến 16 tháng 4 dương lịch hằng năm (từ 13 đến 16/4 vào năm nhuận)",
        )
    )
    stats["events_fixed"] += 1

    cn = _get_mut(all_rows, updates, "le-hoi-cau-ngu")
    cn["attributes"]["thang"] = "Rằm tháng 2 Âm lịch (thường vào tháng 3–4 Dương lịch)"
    stats["events_fixed"] += 1

    tt = _get_mut(all_rows, updates, "ngay-hoi-thanh-tra")
    tt["address"] = (tt["address"] or "").replace("trước 06/2026", "trước 07/2025")
    tt["attributes"]["address"] = tt["address"]
    stats["events_fixed"] += 1

    cd = _get_mut(all_rows, updates, "com-dep-tra-vinh")
    cd["placeId"] = "xa-nhi-truong"
    cd["coordinates"] = all_rows["xa-nhi-truong"]["coordinates"]
    cd["address"] = "Ấp Ba So, Xã Nhị Trường, tỉnh Vĩnh Long"
    cd["description"] = cd["description"].replace(
        "ấp Ba So, xã Nhị Long, tỉnh Vĩnh Long",
        "ấp Ba So, Xã Nhị Trường, tỉnh Vĩnh Long",
    )
    cd["attributes"]["address"] = cd["address"]
    cd["attributes"]["origin"] = (
        "Làng cốm dẹp Ba So, Xã Nhị Trường, tỉnh Vĩnh Long (vùng Cầu Ngang trước 07/2025)"
    )
    stats["ward_gps_reconciled"] += 1

    km = _get_mut(all_rows, updates, "keo-me-mang-cau")
    km["placeId"] = "p-mo-cay"
    km["coordinates"] = all_rows["p-mo-cay"]["coordinates"]
    km["address"] = "56B Khu phố 7, Phường Mỏ Cày, tỉnh Vĩnh Long"
    km["summary"] = (
        "Me chua rim đường trộn cùng mãng cầu chín — viên kẹo nâu vàng bóng, vị chua ngọt quyện thơm "
        "mãng cầu, sản phẩm đặc trưng của Công ty Tuyết Phụng tại Phường Mỏ Cày, tỉnh Vĩnh Long."
    )
    km["description"] = km["description"].replace(
        "phổ biến tại Phường Phú Khương và khu vực Mỏ Cày Nam, tỉnh Vĩnh Long (vùng Bến Tre trước tháng 7/2025)",
        "phổ biến tại Phường Mỏ Cày, tỉnh Vĩnh Long (vùng Mỏ Cày Nam, Bến Tre trước tháng 7/2025)",
    )
    km["attributes"]["address"] = km["address"]
    km["attributes"]["origin"] = "Phường Mỏ Cày, tỉnh Vĩnh Long (vùng Mỏ Cày Nam, Bến Tre trước 07/2025)"
    km["attributes"]["producer"] = (
        "Công ty TNHH MTV Tuyết Phụng (56B Khu phố 7, Phường Mỏ Cày, tỉnh Vĩnh Long)"
    )
    stats["ward_gps_reconciled"] += 1

    ln = _get_mut(all_rows, updates, "le-ngan-homestay")
    ln["phone"] = None
    ln["attributes"].pop("phone", None)
    ln["hours"] = "Nhận phòng: 13:30 – Trả phòng: 11:30"
    ln["attributes"]["hours"] = ln["hours"]
    stats["phones_cleaned"] += 1


def _patch_editorial_and_attributes(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    vl = _get_mut(all_rows, updates, "vinh-long")
    vl["description"] = vl["description"].replace(
        "Tỉnh lỵ đặt tại thành phố Vĩnh Long (trước 7-2025).",
        "Tỉnh lỵ đặt tại Phường Long Châu.",
    )
    stats["contradictions_fixed"] += 1

    vs = _get_mut(all_rows, updates, "khu-du-lich-vinh-sang")
    vs["description"] = vs["description"].replace(
        "Trên cù lao giữa sông Cổ Chiên, cách TP Vĩnh Long (trước 7-2025) 16 km, khu du lịch nằm ở ấp An Thuận, xã An Bình, vùng Long Hồ (trước 7-2025).",
        "Trên Cù lao An Bình giữa sông Cổ Chiên, cách bến tàu Phường Long Châu khoảng 3 km đường thủy (10–15 phút đi tàu/đò), khu du lịch nằm tại ấp An Thuận, Xã An Bình, tỉnh Vĩnh Long.",
    )
    vs["summary"] = vs["summary"].replace(
        "trên cù lao An Bình, Long Hồ —",
        "tại ấp An Thuận, Xã An Bình (Cù lao An Bình), tỉnh Vĩnh Long —",
    )
    stats["contradictions_fixed"] += 1

    cq = _get_mut(all_rows, updates, "con-quy")
    cq["summary"] = (
        "Cù lao thuộc cụm Long – Lân – Quy – Phụng giữa sông Tiền tại Phường Phú Túc, tỉnh Vĩnh Long, "
        "nổi bật với vườn cây ăn trái phù sa, du lịch xuồng chèo và đờn ca tài tử Nam Bộ."
    )
    stats["contradictions_fixed"] += 1

    ckt = _get_mut(all_rows, updates, "chua-khai-tuong")
    ckt["summary"] = ckt["summary"].replace(
        "Chùa Phật giáo tại xã Phú Lễ, vùng Ba Tri (trước 7-2025)",
        "Chùa Phật giáo tại khu vực Phú Lễ, Xã Tân Xuân, tỉnh Vĩnh Long (vùng Ba Tri trước 07/2025)",
    )
    stats["contradictions_fixed"] += 1

    td = _get_mut(all_rows, updates, "tuong-dai-chien-thang-mau-than-vinh-long")
    td["summary"] = td["summary"].replace(
        "tại ngã ba Chiều Tím, TP Vĩnh Long (trước 7-2025)",
        "tại ngã ba Chiều Tím, Phường Phước Hậu, tỉnh Vĩnh Long",
    )
    td["description"] = td["description"].replace(
        "tại ngã ba Chiều Tím — giao đường Mậu Thân và đường Phó Cơ Điều, TP Vĩnh Long (trước 7-2025).",
        "tại ngã ba Chiều Tím — giao đường Mậu Thân và đường Phó Cơ Điều, Phường Phước Hậu, tỉnh Vĩnh Long.",
    )
    if isinstance(td["attributes"].get("image_caption"), str):
        td["attributes"]["image_caption"] = td["attributes"]["image_caption"].replace(
            "tượng đài chiến thắng lịch sử ngã ba Chiều Tím thành phố Vĩnh Long.",
            "tượng đài chiến thắng lịch sử ngã ba Chiều Tím, Phường Phước Hậu, tỉnh Vĩnh Long.",
        )
    stats["contradictions_fixed"] += 1

    bnl = _get_mut(all_rows, updates, "bun-nuoc-leo-cay-sung-tra-vinh")
    bnl["summary"] = bnl["summary"].replace(
        "số 676 Võ Nguyên Giáp, Phường 8, TP. Trà Vinh (trước 7-2025)",
        "số 676 Võ Nguyên Giáp, Phường Nguyệt Hóa, tỉnh Vĩnh Long (Phường 8 cũ)",
    )
    stats["contradictions_fixed"] += 1

    chnt = _get_mut(all_rows, updates, "cha-hoa-nam-thuy")
    chnt["address"] = "42–44 Phạm Thái Bường, Phường Trà Vinh, tỉnh Vĩnh Long"
    chnt["attributes"]["address"] = chnt["address"]
    stats["contradictions_fixed"] += 1

    nl = _get_mut(all_rows, updates, "lang-nghe-dan-non-la-tt-long-ho")
    nl["name"] = "Làng nghề đan nón lá Long Hồ"
    nl["address"] = "Phường Long Hồ, tỉnh Vĩnh Long"
    nl["attributes"]["ward"] = "Phường Long Hồ"
    nl["attributes"]["address"] = nl["address"]
    stats["contradictions_fixed"] += 1

    cdtd = _get_mut(all_rows, updates, "chao-dua-thuan-duyen-tam-binh")
    cdtd["summary"] = cdtd["summary"].replace("xã Sông Phú", "Xã Song Phú")
    cdtd["attributes"]["origin"] = "Xã Song Phú, tỉnh Vĩnh Long (vùng Tam Bình trước 07/2025)"
    cdtd["attributes"]["producer"] = (
        "Cơ sở sản xuất Thuận Duyên (Thuận Duyên Food), ấp Phú Thành, Xã Song Phú, tỉnh Vĩnh Long"
    )
    stats["contradictions_fixed"] += 1

    for eid, patch in ATTR_HYGIENE_PATCHES.items():
        m = _get_mut(all_rows, updates, eid)
        for k, v in patch.items():
            m["attributes"][k] = v
            if k == "address":
                m["address"] = v
        stats["attrs_hygiene_cleaned"] += 1

    bdx = _get_mut(all_rows, updates, "buoi-da-xanh")
    kf = bdx["attributes"].get("key_facts")
    if isinstance(kf, list):
        bdx["attributes"]["key_facts"] = [
            s.replace(
                "Nguồn gốc từ xã Tân Thanh, vùng Mỏ Cày Bắc, Bến Tre;",
                "Nguồn gốc từ khu vực Tân Thanh (vùng Mỏ Cày Bắc, Bến Tre cũ trước 07/2025);",
            ).replace(
                "vùng Châu Thành, Giồng Trôm, Chợ Lách, Mỏ Cày Bắc và Phường Bến Tre;",
                "các khu vực Châu Thành, Giồng Trôm, Chợ Lách, Mỏ Cày (trước 07/2025) và Phường Bến Tre;",
            )
            for s in kf
        ]
        stats["attrs_hygiene_cleaned"] += 1


def _reconcile_affected_wards(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    final_place = {
        eid: (updates[eid]["placeId"] if eid in updates else r["placeId"])
        for eid, r in all_rows.items()
    }
    final_name = {
        eid: (updates[eid]["name"] if eid in updates else r["name"])
        for eid, r in all_rows.items()
    }
    for wid in ("xa-nhi-long", "xa-nhi-truong", "p-phu-khuong", "p-mo-cay"):
        wrow = all_rows[wid]
        parts = (wrow["description"] or "").split("\n\n## ", 1)
        if len(parts) != 2:
            continue
        sec2_header, sec2_body = parts[1].split("\n\n", 1)
        members = [
            {"id": eid, "type": r["type"], "name": final_name[eid]}
            for eid, r in all_rows.items()
            if r["type"] != "place" and final_place[eid] == wid
        ]
        new_sec2_body = _build_ward_section2(wrow["name"], members, sec2_body)
        if new_sec2_body != sec2_body:
            wm = _get_mut(all_rows, updates, wid)
            wm["description"] = f"{parts[0]}\n\n## {sec2_header}\n\n{new_sec2_body}"
            stats["ward_descriptions_reconciled"] += 1


def _compute_entity_patches(all_rows: dict[str, dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    updates: dict[str, dict[str, Any]] = {}
    stats = {
        "events_fixed": 0,
        "ward_gps_reconciled": 0,
        "phones_cleaned": 0,
        "contradictions_fixed": 0,
        "attrs_hygiene_cleaned": 0,
        "ward_descriptions_reconciled": 0,
    }
    _patch_events_and_wards(all_rows, updates, stats)
    _patch_editorial_and_attributes(all_rows, updates, stats)
    _reconcile_affected_wards(all_rows, updates, stats)
    return updates, stats


def _sync_moved_entity_relationships(
    conn: sqlite3.Connection,
    moved_ids: tuple[str, ...],
    all_coords: dict[str, list[float]],
    final_place_ids: dict[str, str],
) -> dict[str, int]:
    """Maintain 1:1 located_in parity and symmetric <= 50km near edges for moved entities."""
    rel_stats = {"located_in_updated": 0, "near_pruned": 0, "near_added": 0}
    for eid in moved_ids:
        new_pid = final_place_ids[eid]
        conn.execute(
            "DELETE FROM relationships WHERE from_id = ? AND type = 'located_in'",
            (eid,),
        )
        conn.execute(
            "INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, 'located_in')",
            (eid, new_pid),
        )
        rel_stats["located_in_updated"] += 1

        # Remove any existing `near` edges involving eid that now exceed 50 km
        c_self = all_coords.get(eid)
        if not c_self:
            continue
        rows = conn.execute(
            "SELECT from_id, to_id FROM relationships WHERE type = 'near' AND (from_id = ? OR to_id = ?)",
            (eid, eid),
        ).fetchall()
        for f_id, t_id in rows:
            other = t_id if f_id == eid else f_id
            c_other = all_coords.get(other)
            if c_other and _haversine_km(c_self, c_other) > 50.0:
                conn.execute(
                    "DELETE FROM relationships WHERE type = 'near' AND ((from_id = ? AND to_id = ?) OR (from_id = ? AND to_id = ?))",
                    (eid, other, other, eid),
                )
                rel_stats["near_pruned"] += 1

        # Ensure eid has symmetric `near` edges to its new ward and up to 3 closest peers in new ward
        peers = [
            (other_id, _haversine_km(c_self, c_other))
            for other_id, c_other in all_coords.items()
            if other_id != eid and final_place_ids.get(other_id) == new_pid and _haversine_km(c_self, c_other) <= 15.0
        ]
        peers.sort(key=lambda x: x[1])
        for other_id, _ in peers[:4]:
            for a, b in ((eid, other_id), (other_id, eid)):
                cur = conn.execute(
                    "INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, 'near')",
                    (a, b),
                )
                rel_stats["near_added"] += cur.rowcount

    return rel_stats


def sync_hashes() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"]["dataJsonSha256"] = hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    cfg["dataHashes"]["dbSha256"] = hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", json.dumps(cfg["dataHashes"], indent=2))


def apply_wave43(dry_run: bool) -> dict[str, Any]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    all_rows = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}

    updates, stats = _compute_entity_patches(all_rows)
    stats["total_entities_changed"] = len(updates)
    stats["itineraries_renamed"] = len(ITINERARY_TITLE_UPDATES)

    if dry_run:
        print("DRY RUN Wave 43 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
        print("Entities to update:", sorted(updates.keys()))
        conn.close()
        return stats

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with conn:
        for eid, upd in updates.items():
            conn.execute(
                """
                UPDATE entities
                SET name = ?, placeId = ?, address = ?, phone = ?, hours = ?,
                    coordinates = ?, summary = ?, description = ?, attributes = ?, updatedAt = ?
                WHERE id = ?
                """,
                (
                    upd["name"],
                    upd["placeId"],
                    upd["address"],
                    upd["phone"],
                    upd["hours"],
                    upd["coordinates"],
                    upd["summary"],
                    upd["description"],
                    json.dumps(upd["attributes"], ensure_ascii=False),
                    now_iso,
                    eid,
                ),
            )

        for iid, new_title in ITINERARY_TITLE_UPDATES.items():
            conn.execute("UPDATE itineraries SET title = ? WHERE id = ?", (new_title, iid))

        # Rebuild coordinates & placeId map for graph sync
        all_coords: dict[str, list[float]] = {}
        final_place_ids: dict[str, str] = {}
        for r in conn.execute("SELECT id, placeId, coordinates FROM entities"):
            final_place_ids[r["id"]] = r["placeId"]
            c = _parse_coords(r["coordinates"])
            if c:
                all_coords[r["id"]] = c

        rel_stats = _sync_moved_entity_relationships(
            conn,
            ("com-dep-tra-vinh", "keo-me-mang-cau", "le-hoi-ok-om-bok"),
            all_coords,
            final_place_ids,
        )
        stats.update(rel_stats)

        ensure_schema_sqlite(conn)
        for row in conn.execute("SELECT id, type, attributes FROM entities"):
            sync_entity_details(conn, False, row["id"], row["type"], json.loads(row["attributes"] or "{}"))
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")

    conn.close()
    print("APPLIED Wave 43 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Wave 43 entity precision, lunar/GPS/ward reconciliation & hygiene")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying SQLite")
    parser.add_argument("--apply", action="store_true", help="Apply Wave 43 changes to SQLite")
    parser.add_argument("--sync-hashes", action="store_true", help="Sync dataHashes in config/province.config.json")
    args = parser.parse_args()

    if args.sync_hashes:
        sync_hashes()
        return
    if not args.dry_run and not args.apply:
        parser.error("Specify --dry-run, --apply, or --sync-hashes")
    apply_wave43(dry_run=not args.apply)


if __name__ == "__main__":
    main()
