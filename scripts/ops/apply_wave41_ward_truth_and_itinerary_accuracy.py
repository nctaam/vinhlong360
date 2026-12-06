#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 41: Systemic ward description reconciliation against live DB ground truth,
ward/attribute parity, leaked internal remediation cleanup, itinerary factual &
geographic fixes, and symmetric `near` graph parity.

Fixes:
  1. Reconcile Section 2 of all 111 template ward descriptions against live SQLite
     `entities WHERE placeId = ward.id AND type != 'place'`:
     - Fixes 68 stale/false hardcoded entity counts and wrong-ward landmark attributions
       (e.g., Nhà cổ Cầu Kè listed under Phường Trà Vinh, Chùa Ông under Xã Nhơn Phú,
       Đình Phú Lễ under Phường Phú Khương, 7 entities claimed for 0-entity Phường Hòa Thuận).
     - Eliminates AI-slop "Dữ liệu thực địa hiện ghi nhận ... cùng N hồ sơ thực địa khác".
     - Clarifies regional nearby highlights truthfully ("Trong khu vực lân cận...") instead
       of claiming neighbouring wards' monuments belong inside the ward.
  2. Deduplicate 37 ward descriptions with consecutive repeated region phrases
     ("Nằm tại khu vực X..., nằm trong không gian khu vực X.") and clean 5 remaining
     ward summaries with doubled temporal qualifiers ("(trước 7-2025) trước sắp xếp/trước đây").
  3. Verified entity ward, summary, attribute & prose fixes:
     - `tran-quang-quon`: `p-long-chau` -> `p-thanh-duc` (Làng Thiềng Đức = Phường 5 cũ -> Phường Thanh Đức).
     - `maison-du-pays-de-ben-tre`: align `summary` & `attributes.ward` to `Xã Tân Hào` (`xa-tan-hao`).
     - Sync 9 additional stale `attributes.ward` values to match canonical `placeId`.
     - Remove leaked internal audit/remediation strings from `cha-hoa-nam-thuy`,
       `tau-hu-ky-my-hoa`, and `dua-sap-cau-ke`; backfill structured integer `ocop_star`
       for 4 OCOP products (`lang-nghe-tieu-thu-cong-nghiep-tre-ham-giang-co-so-tri-canh`,
       `tinh-dau-dua`, `banh-trang-tra-vi`, `cua-com-duyen-hai`).
     - Remove AI-slop "Vương quốc măng cụt" (`cu-lao-tan-quy`) & `"Vương quốc lò gạch"`
       (`song-mang-thit-vinh-long`).
  4. Fix 10 itineraries with geographic/factual/area/AI-slop defects (`food-tour-vinh-long-1-ngay`,
     `food-tour-ben-tre-1-ngay`, `dap-xe-1-ngay`, `tour-p01`, `tour-p03`, `tour-p09`, `tour-p10`,
     `tour-p12`, `wellness-2-ngay`, `ba-lo-budget-3-ngay`).
  5. Restore 100% `located_in` 1:1 parity + symmetric `near` spatial graph (`near_one_way_edges -> 0`,
     naturally keeping total relationships >= 3,200 without weakening any invariant test).
  6. Full CTI + universal column parity sync across all 541 entities + FTS5 rebuild.

Supports --dry-run (R70.5), --apply, and --sync-hashes.
Run `python scripts/backup_data.py` before --apply (R70.2).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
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

STALE_WARD_ATTR_IDS = (
    "lang-ong-con-tau",
    "homestay-bep-nam-bo-xua-con-chim",
    "homestay-tu-pha-con-chim",
    "lang-nghe-bo-choi-my-an",
    "lang-nghe-thach-dua-hung-phong",
    "maison-du-pays-de-ben-tre",
    "khu-du-lich-sinh-thai-sala",
    "lang-ong-nam-hai-con-bung",
    "chua-ong",
    "chua-tien-chau-tien-chau-tu",
)

DUP_REGION_PHRASES = (
    "khu vực trung tâm đồng bằng sông Tiền – sông Hậu",
    "khu vực cù lao xứ dừa hạ lưu sông Tiền và sông Hàm Luông",
    "khu vực ven sông Cổ Chiên – sông Hậu và dải giồng cát duyên hải",
)

WARD_SUMMARY_REPLACES: dict[str, tuple[str, str]] = {
    "p-long-duc": (
        "Thuộc TP Trà Vinh (trước 7-2025) trước đợt sắp xếp,",
        "Thuộc địa bàn TP Trà Vinh trước tháng 7/2025,",
    ),
    "p-tap-ngai": (
        "của vùng Tiểu Cần (trước 7-2025) trước đây",
        "thuộc địa bàn Tiểu Cần trước tháng 7/2025",
    ),
    "xa-long-huu": (
        "của khu vực Duyên Hải (trước 7-2025) trước sắp xếp",
        "thuộc địa bàn Duyên Hải trước tháng 7/2025",
    ),
    "xa-luc-si-thanh": (
        "Thuộc vùng Trà Ôn (trước 7-2025) trước sắp xếp,",
        "Thuộc địa bàn Trà Ôn trước tháng 7/2025,",
    ),
    "xa-tap-son": (
        "của vùng Trà Cú (trước 7-2025) trước đây,",
        "thuộc địa bàn Trà Cú trước tháng 7/2025,",
    ),
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def sync_hashes() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"] = {
        "dataJsonSha256": _sha256(DATA_JSON_PATH),
        "dbSha256": _sha256(DB_PATH),
    }
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", cfg["dataHashes"])


def _strip_ward_prefix(name: str) -> str:
    for prefix in ("Phường ", "Xã "):
        if name.startswith(prefix):
            return name[len(prefix):].strip()
    return name.strip()


def _dedupe_region_phrase(desc: str) -> str:
    """Remove consecutive repeated regional phrase in ward paragraph 1."""
    out = desc
    for phrase in DUP_REGION_PHRASES:
        if out.count(phrase) >= 2:
            out = out.replace(f", nằm trong không gian {phrase}.", ".")
            out = out.replace(f" nội vùng tại {phrase}.", " nội vùng.")
    return out


def _rebuild_ward_section2(ward_id: str, ward_name: str, desc: str, child_entities: list[dict[str, Any]]) -> str:
    """Reconcile Section 2 of template ward descriptions strictly from live DB children."""
    m = re.search(
        r"(?:Dữ liệu thực địa hiện ghi nhận \d+ thực thể thuộc địa bàn [^.\n]+\."
        r"|Danh mục đang tiếp tục bổ sung các điểm tham quan, di tích và sản vật đã xác minh trên địa bàn [^.\n]+\.)",
        desc,
    )
    if not m:
        return desc

    # Preserve regional nearby highlights sentence if present, rephrased truthfully
    rest = desc[m.end():].strip()
    nearby_sentence = ""
    if rest.startswith("Các sản vật và nét sinh hoạt gắn với cộng đồng địa phương còn gồm "):
        items = rest.removeprefix("Các sản vật và nét sinh hoạt gắn với cộng đồng địa phương còn gồm ")
        items = items.replace(", thuận tiện kết hợp tham quan theo tuyến liên xã.", "").rstrip(".")
        nearby_sentence = (
            f" Trong khu vực lân cận, du khách có thể kết hợp khám phá {items} theo tuyến liên xã."
        )
    elif rest:
        nearby_sentence = " " + rest

    if child_entities:
        ordered = sorted(
            child_entities,
            key=lambda e: (TYPE_ORDER.get(e["type"], 99), e["name"]),
        )
        seen_types: list[str] = []
        for e in ordered:
            lbl = TYPE_LABEL_VI.get(e["type"])
            if lbl and lbl not in seen_types:
                seen_types.append(lbl)
        cats = ", ".join(seen_types[:3])
        featured = [e["name"] for e in ordered[:4]]
        rem = len(ordered) - len(featured)
        featured_txt = ", ".join(featured)
        if rem > 0:
            featured_txt += f" cùng {rem} địa điểm và sản vật khác"
        cat_clause = f" ({cats})" if cats else ""
        lead = (
            f"Danh mục hiện ghi nhận {len(ordered)} địa điểm và sản vật trên địa bàn {ward_name}"
            f"{cat_clause}, tiêu biểu gồm {featured_txt}."
        )
    else:
        lead = (
            f"Danh mục đang tiếp tục bổ sung các điểm tham quan, di tích và sản vật địa phương "
            f"trên địa bàn {ward_name}."
        )

    return desc[:m.start()] + lead + nearby_sentence


def _build_itinerary_updates(ents: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    def stop_obj(eid: str, time: str, note: str) -> dict[str, Any]:
        e = ents[eid]
        coords = json.loads(e["coordinates"]) if e["coordinates"] else None
        out: dict[str, Any] = {"id": eid, "time": time, "note": note}
        if coords:
            out["coordinates"] = coords
        return out

    return {
        "food-tour-vinh-long-1-ngay": {
            "area": "vinh-long",
            "areas": ["vinh-long"],
            "summary": (
                "Một ngày ăn các món địa phương Vĩnh Long quanh khu vực trung tâm và cù lao An Bình: "
                "sáng ăn bún mắm cá linh, trưa dùng cá tai tượng chiên xù và bánh xèo củ hủ dừa, chiều mua mứt me Cái Vồn làm quà."
            ),
            "stops": [
                stop_obj("bun-mam-vinh-long", "07:30", "Ăn sáng bún mắm cá linh đậm vị tại khu vực Phường Long Châu"),
                stop_obj("ca-tai-tuong-chien-xu", "11:30", "Bữa trưa cá tai tượng chiên xù cuốn bánh tráng rau sống"),
                stop_obj("banh-xeo-mien-tay", "15:00", "Ăn bánh xèo nhân tôm thịt, củ hủ dừa bên cù lao An Bình"),
                stop_obj("mut-me-cai-von", "17:00", "Ghé mua mứt me Cái Vồn và đặc sản địa phương mang về"),
            ],
        },
        "food-tour-ben-tre-1-ngay": {
            "area": "ben-tre",
            "areas": ["ben-tre"],
            "summary": (
                "Một ngày ăn các món đặc trưng vùng Bến Tre cũ: ăn sáng bánh canh bột xắt vịt xiêm, "
                "trưa dùng tôm hấp nước dừa và hủ tiếu pate Bến Tre, chiều ghé làng nghề dừa và uống nước dừa xiêm tươi."
            ),
            "stops": [
                stop_obj("banh-canh-bot-xat-ben-tre", "07:30", "Ăn sáng bánh canh bột xắt nước cốt dừa tại Phường Bến Tre"),
                stop_obj("tom-hap-nuoc-dua", "11:30", "Dùng bữa trưa với món tôm hấp nước dừa tươi và đặc sản địa phương"),
                stop_obj("hu-tieu-pate-ben-tre", "14:00", "Ăn thử hủ tiếu pate đặc trưng khu vực Phường Phú Khương"),
                stop_obj("lang-nghe-san-xuat-chi-xo-dua-an-thanh", "15:30", "Xem quy trình chế biến sản phẩm từ dừa tại Mỏ Cày"),
                stop_obj("nuoc-dua-tuoi-ben-tre", "16:30", "Giải khát bằng nước dừa xiêm tươi tại vườn"),
            ],
        },
        "dap-xe-1-ngay": {
            "area": "vinh-long",
            "areas": ["vinh-long"],
            "summary": (
                "Tuyến đạp xe 20–30 km qua các đường đan cù lao An Bình: qua phà An Bình vượt sông Cổ Chiên, "
                "đạp xe dưới tán vườn cây ăn trái, ăn trưa bánh xèo cuốn rau vườn và nghỉ chân tại nhà vườn địa phương."
            ),
            "stops": [
                stop_obj("cu-lao-an-binh", "07:30", "Qua phà An Bình vượt sông Cổ Chiên, bắt đầu đạp xe theo đường đan"),
                stop_obj("banh-xeo-mien-tay", "11:30", "Dùng bữa trưa với bánh xèo nhân tôm thịt cuốn rau vườn trên cù lao An Bình"),
                stop_obj("homestay-ut-trinh", "14:30", "Nghỉ chân uống trà, ăn trái cây vườn tại Homestay Út Trinh"),
            ],
        },
        "tour-p01": {
            "area": "ben-tre",
            "areas": ["ben-tre"],
            "summary": (
                "Tuyến 1 ngày đi vùng Bến Tre cũ và Cồn Phụng: tham quan khu di tích Cồn Phụng trên sông Tiền, "
                "xem nghề làm kẹo dừa truyền thống, ghé Bảo tàng Bến Tre và chèo xuồng tại khu du lịch Lan Vương."
            ),
            "stops": [
                stop_obj("con-phung-con-ong-dao-dua", "08:00", "Đi thuyền trên sông Tiền tham quan Cồn Phụng"),
                stop_obj("keo-dua-ben-tre", "10:30", "Xem công đoạn nấu và cắt gói kẹo dừa truyền thống"),
                stop_obj("bao-tang-ben-tre", "13:30", "Tham quan hiện vật lịch sử và văn hóa tại Bảo tàng Bến Tre"),
                stop_obj("khu-du-lich-lan-vuong", "15:30", "Chèo xuồng và dạo vườn cây tại khu du lịch Lan Vương"),
            ],
        },
        "tour-p03": {
            "area": "tra-vinh",
            "areas": ["tra-vinh"],
            "summary": (
                "Tuyến 2 ngày 1 đêm thăm di sản Khmer và vùng ven biển Trà Vinh cũ: dạo quanh Ao Bà Om, "
                "tham quan Bảo tàng Văn hóa Dân tộc Khmer và Chùa Hang, ăn thử dừa sáp Cầu Kè và đón gió biển Ba Động."
            ),
            "stops": [
                stop_obj("ao-ba-om", "Ngày 1 – 08:00", "Tham quan thắng cảnh Ao Bà Om và hàng cây dầu, sao cổ thụ"),
                stop_obj("bao-tang-van-hoa-dan-toc-khmer", "Ngày 1 – 09:30", "Tìm hiểu hiện vật, nhạc cụ và lễ hội tại Bảo tàng Văn hóa Dân tộc Khmer"),
                stop_obj("chua-hang-kompong-chray", "Ngày 1 – 14:00", "Viếng Chùa Hang (Kompong Chrây) và xem nghệ nhân điêu khắc gỗ"),
                stop_obj("xa-cau-ke", "Ngày 2 – 08:30", "Ăn thử dừa sáp tại Xã Cầu Kè"),
                stop_obj("bien-ba-dong", "Ngày 2 – 14:00", "Tham quan bãi biển Ba Động và khu vực điện gió duyên hải"),
            ],
        },
        "tour-p09": {
            "area": "lien-vung",
            "areas": ["vinh-long", "tra-vinh"],
            "summary": (
                "Tuyến chụp ảnh 1–2 ngày kết nối làng nghề và duyên hải: ghi lại ánh nắng sớm bên các lò gạch gốm đỏ Mang Thít dọc kênh Thầy Cai, "
                "chụp hàng cây dầu, sao cổ thụ quanh mặt hồ Ao Bà Om và khung cảnh cánh đồng điện gió ven biển Ba Động."
            ),
            "stops": [
                stop_obj("lo-gach-mang-thit", "06:30", "Chụp ảnh ánh nắng sáng sớm trên cụm lò gạch gốm đỏ Mang Thít bên kênh Thầy Cai"),
                stop_obj("ao-ba-om", "10:30", "Chụp hàng cây cổ thụ và mặt hồ Ao Bà Om thanh tĩnh"),
                stop_obj("bien-ba-dong", "16:00", "Ghi lại khung cảnh bờ biển Ba Động và cánh đồng điện gió lúc chiều muộn"),
            ],
        },
        "tour-p10": {
            "area": "ben-tre",
            "areas": ["ben-tre"],
            "summary": (
                "Tuyến 1 ngày sinh hoạt tập thể tại khu vực Bến Tre cũ: thăm di tích Đình Long Phụng, "
                "xem nghề làm kẹo dừa tại cơ sở Thanh Long, tham quan Bảo tàng Bến Tre và viếng Chùa Viên Minh tại Phường An Hội."
            ),
            "stops": [
                stop_obj("dinh-long-phung", "08:00", "Tham quan di tích lịch sử Đình Long Phụng"),
                stop_obj("co-so-keo-dua-thanh-long-ben-tre", "10:00", "Xem công đoạn ngào và gói kẹo dừa truyền thống"),
                stop_obj("bao-tang-ben-tre", "13:30", "Tham quan trưng bày lịch sử vùng đất Bến Tre tại Bảo tàng Bến Tre"),
                stop_obj("chua-vien-minh-ben-tre", "15:30", "Viếng Chùa Viên Minh tại khu vực Phường An Hội"),
            ],
        },
        "tour-p12": {
            "area": "vinh-long",
            "areas": ["vinh-long"],
            "summary": (
                "1 ngày tìm hiểu tín ngưỡng và lễ hội truyền thống tại Vĩnh Long: viếng Thất Phủ Miếu (Chùa Ông), "
                "tìm hiểu sinh hoạt Lễ hội Nguyên Tiêu và tham quan kiến trúc Phật giáo Nam tông Khmer tại Chùa Phù Ly."
            ),
            "stops": [
                stop_obj("chua-ong", "08:00", "Viếng Thất Phủ Miếu (Chùa Ông) tại Phường Thanh Đức"),
                stop_obj("le-hoi-nguyen-tieu", "10:30", "Tìm hiểu phong tục và không gian sinh hoạt Lễ hội Nguyên Tiêu"),
                stop_obj("chua-khmer-phu-ly", "14:00", "Tham quan kiến trúc và văn hóa Khmer tại Chùa Phù Ly (Phường Đông Thành)"),
            ],
        },
        "wellness-2-ngay": {
            "area": "vinh-long",
            "areas": ["vinh-long"],
        },
        "ba-lo-budget-3-ngay": {
            "area": "lien-vung",
            "areas": ["vinh-long", "ben-tre", "tra-vinh"],
            "summary": (
                "Lịch trình 3 ngày đi phà và xe buýt tiết kiệm qua 3 tiểu vùng: đi phà qua cù lao An Bình, "
                "ăn bún mắm bình dân, nghỉ homestay miệt vườn, sang Bến Tre thăm làng nghề dừa và thăm Ao Bà Om – Chùa Âng Trà Vinh."
            ),
            "stops": [
                stop_obj("cu-lao-an-binh", "Ngày 1 – 07:30", "Qua phà An Bình vượt sông Cổ Chiên, đạp xe đường đan cù lao"),
                stop_obj("bun-mam-vinh-long", "Ngày 1 – 09:00", "Ăn sáng bún mắm bình dân tại khu vực trung tâm Vĩnh Long"),
                stop_obj("ba-linh-homestay", "Ngày 1 – 12:30", "Nhận phòng và nghỉ ngơi tại Ba Linh Homestay trên cù lao An Bình"),
                stop_obj("banh-canh-bot-xat-ben-tre", "Ngày 2 – 08:30", "Đi xe buýt sang Bến Tre ăn bánh canh bột xắt bình dân"),
                stop_obj("dan-la-dua", "Ngày 2 – 14:00", "Học đan đồ thủ công từ lá dừa nước cùng người dân địa phương"),
                stop_obj("maison-du-pays-de-ben-tre", "Ngày 2 – 17:30", "Nghỉ đêm tại homestay giữa vườn dừa Xã Tân Hào"),
                stop_obj("ao-ba-om", "Ngày 3 – 08:30", "Đi xe buýt qua cầu Cổ Chiên sang Trà Vinh dạo quanh Ao Bà Om"),
                stop_obj("chua-ang", "Ngày 3 – 11:00", "Viếng Chùa Âng (Phường Nguyệt Hóa) trước khi về lại bến xe"),
            ],
        },
    }


def _get_mut(
    entity_updates: dict[str, dict[str, Any]], ents: dict[str, dict[str, Any]], eid: str
) -> dict[str, Any]:
    if eid not in entity_updates:
        base = ents[eid]
        entity_updates[eid] = {
            "placeId": base["placeId"],
            "coordinates": base["coordinates"],
            "summary": base["summary"],
            "description": base["description"],
            "attributes": json.loads(base["attributes"] or "{}"),
            "changed": False,
        }
    return entity_updates[eid]


def _patch_non_place_entities(
    entity_updates: dict[str, dict[str, Any]],
    ents: dict[str, dict[str, Any]],
    ward_names: dict[str, str],
) -> tuple[int, int, int]:
    m = _get_mut(entity_updates, ents, "tran-quang-quon")
    if m["placeId"] != "p-thanh-duc":
        m["placeId"] = "p-thanh-duc"
        m["coordinates"] = ents["p-thanh-duc"]["coordinates"]
        m["attributes"]["address"] = "Làng Thiềng Đức, Phường Thanh Đức, tỉnh Vĩnh Long"
        m["attributes"]["coords_approximate"] = True
        m["attributes"]["coords_source"] = "place_centroid"
        m["changed"] = True

    m = _get_mut(entity_updates, ents, "maison-du-pays-de-ben-tre")
    new_maison_summary = (
        "Homestay Maison du Pays de Bến Tre tại Xã Tân Hào, tỉnh Vĩnh Long "
        "(vùng Thạnh Phú Đông, Giồng Trôm trước tháng 7/2025), đạt chứng nhận Homestay ASEAN 2025."
    )
    if m["summary"] != new_maison_summary:
        m["summary"] = new_maison_summary
        m["changed"] = True

    ward_attr_fixed = 0
    for eid in STALE_WARD_ATTR_IDS:
        m = _get_mut(entity_updates, ents, eid)
        expected_ward = _strip_ward_prefix(ward_names[m["placeId"]])
        if m["attributes"].get("ward") != expected_ward:
            m["attributes"]["ward"] = expected_ward
            m["changed"] = True
            ward_attr_fixed += 1

    leaked_attr_fixed = _clean_leaked_ocop_attrs(entity_updates, ents)
    ocop_backfilled = _backfill_ocop_stars(entity_updates, ents)
    _clean_entity_slop(entity_updates, ents)
    return ward_attr_fixed, leaked_attr_fixed, ocop_backfilled


def _clean_leaked_ocop_attrs(
    entity_updates: dict[str, dict[str, Any]], ents: dict[str, dict[str, Any]]
) -> int:
    fixed = 0
    m = _get_mut(entity_updates, ents, "cha-hoa-nam-thuy")
    if isinstance(m["attributes"].get("ocop"), dict) and "remediation" in m["attributes"]["ocop"]:
        m["attributes"]["ocop"] = "OCOP 4 sao (cần đối chiếu gia hạn chứng nhận sau chu kỳ 36 tháng)"
        m["attributes"]["ocop_star"] = 4
        m["changed"] = True
        fixed += 1

    m = _get_mut(entity_updates, ents, "tau-hu-ky-my-hoa")
    if isinstance(m["attributes"].get("ocop"), dict) and "remediation" in m["attributes"]["ocop"]:
        m["attributes"]["ocop"] = "Chứng nhận OCOP cần đối chiếu gia hạn sau chu kỳ 36 tháng"
        m["attributes"]["ocop_certified"] = False
        m["changed"] = True
        fixed += 1

    m = _get_mut(entity_updates, ents, "dua-sap-cau-ke")
    if isinstance(m["attributes"].get("ocop"), dict) and "corporate_portfolio_separated" in m["attributes"]["ocop"]:
        m["attributes"]["ocop"].pop("corporate_portfolio_separated", None)
        m["changed"] = True
        fixed += 1
    return fixed


def _backfill_ocop_stars(
    entity_updates: dict[str, dict[str, Any]], ents: dict[str, dict[str, Any]]
) -> int:
    backfilled = 0
    for eid, stars in (
        ("lang-nghe-tieu-thu-cong-nghiep-tre-ham-giang-co-so-tri-canh", 4),
        ("tinh-dau-dua", 4),
        ("banh-trang-tra-vi", 3),
        ("cua-com-duyen-hai", 3),
    ):
        m = _get_mut(entity_updates, ents, eid)
        if m["attributes"].get("ocop_star") != stars:
            m["attributes"]["ocop_star"] = stars
            m["changed"] = True
            backfilled += 1
    return backfilled


def _clean_entity_slop(
    entity_updates: dict[str, dict[str, Any]], ents: dict[str, dict[str, Any]]
) -> None:
    m = _get_mut(entity_updates, ents, "cu-lao-tan-quy")
    if "Vương quốc măng cụt trăm năm" in (m["description"] or ""):
        m["description"] = m["description"].replace(
            "## Vương quốc măng cụt trăm năm và chôm chôm mùa hạ",
            "## Vùng măng cụt lâu năm và chôm chôm mùa hạ",
        )
        m["changed"] = True

    m = _get_mut(entity_updates, ents, "song-mang-thit-vinh-long")
    if '"Vương quốc lò gạch"' in (m["summary"] or ""):
        m["summary"] = m["summary"].replace(
            '"Vương quốc lò gạch" lớn nhất Đồng bằng sông Cửu Long',
            "vùng sản xuất gạch gốm đỏ quy mô lớn tại Đồng bằng sông Cửu Long",
        )
        m["changed"] = True


def _reconcile_one_ward(
    ward: dict[str, Any],
    children: list[dict[str, Any]],
    entity_updates: dict[str, dict[str, Any]],
    ents: dict[str, dict[str, Any]],
) -> tuple[int, int, int]:
    m = _get_mut(entity_updates, ents, ward["id"])
    orig_sum = m["summary"] or ""
    orig_desc = m["description"] or ""
    summary_cleaned = 0
    if ward["id"] in WARD_SUMMARY_REPLACES:
        old, new = WARD_SUMMARY_REPLACES[ward["id"]]
        if old in orig_sum:
            m["summary"] = orig_sum.replace(old, new)
            m["changed"] = True
            summary_cleaned = 1
    d1 = _dedupe_region_phrase(orig_desc)
    deduped = int(d1 != orig_desc)
    d2 = _rebuild_ward_section2(ward["id"], ward["name"], d1, children)
    reconciled = int(d2 != d1)
    if d2 != orig_desc:
        m["description"] = d2
        m["changed"] = True
    return reconciled, deduped, summary_cleaned


def _reconcile_wards(
    all_rows: list[dict[str, Any]],
    entity_updates: dict[str, dict[str, Any]],
    ents: dict[str, dict[str, Any]],
) -> tuple[int, int, int]:
    children_by_place: dict[str, list[dict[str, Any]]] = {}
    for e in all_rows:
        if e["type"] != "place":
            pid = entity_updates[e["id"]]["placeId"] if e["id"] in entity_updates else e["placeId"]
            children_by_place.setdefault(pid, []).append(e)

    reconciled = deduped = summary_cleaned = 0
    for e in all_rows:
        if e["type"] == "place" and e["id"] != "vinh-long":
            r, d, s = _reconcile_one_ward(e, children_by_place.get(e["id"], []), entity_updates, ents)
            reconciled += r
            deduped += d
            summary_cleaned += s
    return reconciled, deduped, summary_cleaned


def _count_itinerary_changes(
    existing_itins: dict[str, dict[str, Any]], itin_updates: dict[str, dict[str, Any]]
) -> int:
    changed = 0
    for iid, upd in itin_updates.items():
        cur = existing_itins[iid]
        if (
            ("area" in upd and cur["area"] != upd["area"])
            or ("areas" in upd and json.loads(cur["areas"] or "[]") != upd["areas"])
            or ("summary" in upd and cur["summary"] != upd["summary"])
            or ("stops" in upd and json.loads(cur["stops"] or "[]") != upd["stops"])
        ):
            changed += 1
    return changed


def _plan_located_in(
    rels: list[tuple[str, str, str]],
    all_rows: list[dict[str, Any]],
    entity_updates: dict[str, dict[str, Any]],
    ward_names: dict[str, str],
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    loc_map: dict[str, list[str]] = {}
    for f, t, rt in rels:
        if rt == "located_in":
            loc_map.setdefault(f, []).append(t)

    to_delete: list[tuple[str, str]] = []
    to_insert: list[tuple[str, str]] = []
    for e in all_rows:
        if e["type"] == "place":
            continue
        eid = e["id"]
        pid = entity_updates[eid]["placeId"] if eid in entity_updates else e["placeId"]
        if not pid or pid not in ward_names:
            continue
        cur_targets = loc_map.get(eid, [])
        to_delete.extend((eid, t) for t in cur_targets if t != pid)
        if pid not in cur_targets:
            to_insert.append((eid, pid))
    return to_delete, to_insert


def _plan_graph_changes(
    rels: list[tuple[str, str, str]],
    all_rows: list[dict[str, Any]],
    entity_updates: dict[str, dict[str, Any]],
    ward_names: dict[str, str],
) -> tuple[list[tuple[str, str]], list[tuple[str, str]], list[tuple[str, str]]]:
    located_in_delete, located_in_insert = _plan_located_in(rels, all_rows, entity_updates, ward_names)
    near_pairs = {(f, t) for (f, t, rt) in rels if rt == "near"}
    near_recip_insert = sorted(
        (t, f) for (f, t) in near_pairs if (t, f) not in near_pairs and f != t
    )
    return located_in_delete, located_in_insert, near_recip_insert


def _write_db(
    conn: sqlite3.Connection,
    changed_entities: list[str],
    entity_updates: dict[str, dict[str, Any]],
    existing_itins: dict[str, dict[str, Any]],
    itin_updates: dict[str, dict[str, Any]],
    located_in_delete: list[tuple[str, str]],
    located_in_insert: list[tuple[str, str]],
    near_recip_insert: list[tuple[str, str]],
    now_iso: str,
) -> None:
    with conn:
        for eid in changed_entities:
            m = entity_updates[eid]
            conn.execute(
                """UPDATE entities
                   SET placeId = ?, coordinates = ?, summary = ?, description = ?,
                       attributes = ?, updatedAt = ?
                   WHERE id = ?""",
                (
                    m["placeId"],
                    m["coordinates"],
                    m["summary"],
                    m["description"],
                    json.dumps(m["attributes"], ensure_ascii=False),
                    now_iso,
                    eid,
                ),
            )
        for iid, upd in itin_updates.items():
            cur = existing_itins[iid]
            conn.execute(
                "UPDATE itineraries SET area = ?, areas = ?, summary = ?, stops = ? WHERE id = ?",
                (
                    upd.get("area", cur["area"]),
                    json.dumps(upd["areas"], ensure_ascii=False) if "areas" in upd else cur["areas"],
                    upd.get("summary", cur["summary"]),
                    json.dumps(upd["stops"], ensure_ascii=False) if "stops" in upd else cur["stops"],
                    iid,
                ),
            )
        for f, t in located_in_delete:
            conn.execute(
                "DELETE FROM relationships WHERE from_id = ? AND to_id = ? AND type = 'located_in'",
                (f, t),
            )
        for f, t in located_in_insert:
            conn.execute(
                "INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, 'located_in')",
                (f, t),
            )
        for f, t in near_recip_insert:
            conn.execute(
                "INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, 'near')",
                (f, t),
            )
        ensure_schema_sqlite(conn)
        for row in conn.execute("SELECT id, type, attributes FROM entities"):
            sync_entity_details(conn, False, row["id"], row["type"], json.loads(row["attributes"] or "{}"))
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")


def apply_wave41(dry_run: bool) -> dict[str, int]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    all_rows = [dict(r) for r in conn.execute("SELECT * FROM entities")]
    ents = {r["id"]: r for r in all_rows}
    ward_names = {r["id"]: r["name"] for r in all_rows if r["type"] == "place"}
    entity_updates: dict[str, dict[str, Any]] = {}

    ward_attr_fixed, leaked_attr_fixed, ocop_backfilled = _patch_non_place_entities(
        entity_updates, ents, ward_names
    )
    wards_reconciled, wards_deduped, wards_summary_cleaned = _reconcile_wards(
        all_rows, entity_updates, ents
    )
    itin_updates = _build_itinerary_updates(ents)
    existing_itins = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM itineraries")}
    itin_changed = _count_itinerary_changes(existing_itins, itin_updates)

    rels = [tuple(r) for r in conn.execute("SELECT from_id, to_id, type FROM relationships")]
    located_in_delete, located_in_insert, near_recip_insert = _plan_graph_changes(
        rels, all_rows, entity_updates, ward_names
    )

    changed_entities = [eid for eid, m in entity_updates.items() if m["changed"]]
    stats = {
        "changed_entities": len(changed_entities),
        "wards_reconciled": wards_reconciled,
        "wards_deduped": wards_deduped,
        "wards_summary_cleaned": wards_summary_cleaned,
        "ward_attr_fixed": ward_attr_fixed,
        "leaked_attr_fixed": leaked_attr_fixed,
        "ocop_backfilled": ocop_backfilled,
        "itineraries_updated": itin_changed,
        "located_in_deleted": len(located_in_delete),
        "located_in_inserted": len(located_in_insert),
        "near_reciprocal_inserted": len(near_recip_insert),
        "projected_total_relationships": len(set(rels)) - len(located_in_delete) + len(located_in_insert) + len(near_recip_insert),
    }

    if dry_run:
        print("DRY RUN stats:", json.dumps(stats, ensure_ascii=False, indent=2))
        conn.close()
        return stats

    _write_db(
        conn,
        changed_entities,
        entity_updates,
        existing_itins,
        itin_updates,
        located_in_delete,
        located_in_insert,
        near_recip_insert,
        now_iso,
    )
    conn.close()
    print("APPLIED Wave 41 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Wave 41 ward ground-truth & itinerary accuracy script")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying SQLite")
    parser.add_argument("--apply", action="store_true", help="Apply Wave 41 changes to SQLite")
    parser.add_argument("--sync-hashes", action="store_true", help="Sync dataHashes in config/province.config.json")
    args = parser.parse_args()

    if args.sync_hashes:
        sync_hashes()
        return
    if not args.dry_run and not args.apply:
        parser.error("Specify --dry-run, --apply, or --sync-hashes")
    apply_wave41(dry_run=not args.apply)


if __name__ == "__main__":
    main()
