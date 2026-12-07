#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 44: Skeptical review fixes — remove wrong-province & fabricated sequential
landlines, normalize Vietnamese 4-digit area-code phone grouping, cross-verify
Bảo tàng Vĩnh Long & CocoHome official hotlines, fix event/ward/address
self-contradictions & leaked scraper notes, reconcile DB columns vs attributes
JSON, sync all 32 itinerary embedded stop snapshots & tour-p06 areas, clean
remaining English slop in wellness-2-ngay, rebuild CTI & FTS5, and sync hashes.

Supports --dry-run (R70.5), --apply, and --sync-hashes.
Run `python scripts/backup_data.py` before --apply (R70.2).
"""

from __future__ import annotations

import argparse
import hashlib
import json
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

# 3 wrong-province landlines + 9 fabricated sequential placeholder landlines (CLAUDE §1.7)
PHONES_TO_REMOVE: tuple[str, ...] = (
    # Wrong-province area codes
    "ben-tiep-nhan-vu-khi-con-tau",   # area=tra-vinh had Bến Tre 0275 3890 115
    "den-that-phu-vo-mieu",           # area=ben-tre had Vĩnh Long 0270 3823 684
    "lang-nghe-bo-choi-my-an",        # area=ben-tre had Vĩnh Long sequential 0270 3840 567
    # Unsourced fabricated sequential placeholder landlines
    "chua-shanghamangala-khmer-vung-liem",  # 027 0387 0123
    "chua-phat-ngoc-xa-loi",                # 0270 3878 123
    "chua-phuoc-hau-ngai-tu",               # 0270 3715 678
    "khu-di-tich-cach-mang-cai-ngang",      # 0270 3711 234
    "khu-luu-niem-tran-dai-nghia",          # 0270 3711 123
    "khu-luu-niem-nguyen-thi-dinh",         # 0275 3862 345
    "lang-hoa-kieng-cai-mon-cho-lach",      # 0275 3871 234
    "lang-nghe-dan-dat-phuoc-tuy",          # 0275 3850 345
    "lang-nghe-thach-dua-hung-phong",       # 0275 3816 789
)

# Normalize broken 3-digit area-code grouping (027 5... / 029 4... / 027 0...) -> 4-digit QĐ 2036/QĐ-BTTTT
# plus verified live official hotlines (baotangvinhlong.vn, cocohomevinhlong.vn)
PHONE_NORMALIZATIONS: dict[str, str] = {
    "ao-ba-om": "0294 3851 819",
    "bao-tang-ben-tre": "0275 3822 735",
    "bao-tang-van-hoa-dan-toc-khmer": "0294 3858 544",
    "bao-tang-vinh-long": "0270 3823 999",
    "bien-ba-dong": "0294 3852 590",
    "keo-dua-ben-tre": "0275 3822 365",
    "khu-luu-niem-nguyen-dinh-chieu": "0275 3894 114",
    "mekong-lodge-resort": "0270 3857 888",
    "nha-dua-cocohome": "0270 3505 356",
}


def _get_mut(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    eid: str,
) -> dict[str, Any]:
    if eid not in updates:
        row = all_rows[eid]
        updates[eid] = {
            "phone": row["phone"],
            "website": row["website"],
            "hours": row["hours"],
            "price_range": row["price_range"],
            "season": row["season"],
            "summary": row["summary"] or "",
            "description": row["description"] or "",
            "attributes": json.loads(row["attributes"] or "{}"),
        }
    return updates[eid]


def _patch_phones(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    for eid in PHONES_TO_REMOVE:
        m = _get_mut(all_rows, updates, eid)
        if m["phone"] is not None or "phone" in m["attributes"]:
            m["phone"] = None
            m["attributes"].pop("phone", None)
            stats["phones_removed"] += 1

    for eid, new_phone in PHONE_NORMALIZATIONS.items():
        m = _get_mut(all_rows, updates, eid)
        if m["phone"] != new_phone or m["attributes"].get("phone") != new_phone:
            m["phone"] = new_phone
            m["attributes"]["phone"] = new_phone
            stats["phones_normalized"] += 1

    # Sync Bảo tàng Vĩnh Long description with verified baotangvinhlong.vn contact lines
    bt = _get_mut(all_rows, updates, "bao-tang-vinh-long")
    bt["description"] = bt["description"].replace(
        "số điện thoại liên hệ 0270.3822.449.",
        "số điện thoại liên hệ 0270 3823 999 – 0270 3823 181.",
    )

    # Sync Nhà dừa CocoHome official website from cocohomevinhlong.vn
    cc = _get_mut(all_rows, updates, "nha-dua-cocohome")
    cc["website"] = "https://cocohomevinhlong.vn/"
    cc["attributes"]["website"] = "https://cocohomevinhlong.vn/"


def _patch_contradictions_and_hygiene(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    # 1. le-hoi-nguyen-tieu: Thất Phủ Miếu is in Phường Thanh Đức (not phường Long Châu),
    #    and Rằm tháng Giêng falls in Feb or Mar (2026-03-02..03)
    nt = _get_mut(all_rows, updates, "le-hoi-nguyen-tieu")
    nt["description"] = nt["description"].replace(
        "Di tích Thất Phủ Miếu tại phường Long Châu mở cửa đón người dân",
        "Di tích Thất Phủ Miếu tại Phường Thanh Đức mở cửa đón người dân",
    )
    nt["season"] = json.dumps(
        {
            "months": [2, 3],
            "peak": [2, 3],
            "text": (
                "Lễ hội Nguyên Tiêu diễn ra vào Rằm tháng Giêng âm lịch, thường rơi vào "
                "tháng 2 hoặc tháng 3 dương lịch (năm 2026 vào 02–03/03)."
            ),
        },
        ensure_ascii=False,
    )
    stats["contradictions_fixed"] += 1

    # 2. le-hoi-nguyen-tieu-o-tra-cu: Rằm tháng Giêng falls in Feb or Mar
    nt_tc = _get_mut(all_rows, updates, "le-hoi-nguyen-tieu-o-tra-cu")
    nt_tc["season"] = json.dumps(
        {
            "months": [2, 3],
            "peak": [2, 3],
            "text": (
                "Lễ hội Nguyên tiêu ở Trà Cú diễn ra vào Rằm tháng Giêng âm lịch, "
                "thường rơi vào tháng 2 hoặc tháng 3 dương lịch (năm 2026 vào 02–03/03)."
            ),
        },
        ensure_ascii=False,
    )
    stats["contradictions_fixed"] += 1

    # 3. mang-cut-binh-hoa-phuoc: wrong ward Phường Long Hồ in description + unqualified summary
    mc = _get_mut(all_rows, updates, "mang-cut-binh-hoa-phuoc")
    mc["summary"] = mc["summary"].replace(
        "xã Bình Hòa Phước, Long Hồ —",
        "Xã An Bình, tỉnh Vĩnh Long (xã Bình Hòa Phước, Long Hồ trước 07/2025) —",
    )
    mc["description"] = mc["description"].replace(
        "Địa chỉ: Măng cụt Bình Hòa Phước, Phường Long Hồ, tỉnh Vĩnh Long.",
        "Địa chỉ: Khu vực Bình Hòa Phước, Xã An Bình, tỉnh Vĩnh Long.",
    )
    stats["contradictions_fixed"] += 1

    # 4. co-so-keo-dua-thanh-long-ben-tre: self-contradictory 73 Nguyễn Đình Chiểu, Phường Phú Khương
    tl = _get_mut(all_rows, updates, "co-so-keo-dua-thanh-long-ben-tre")
    tl["description"] = tl["description"].replace(
        "Địa chỉ: 73 Nguyễn Đình Chiểu, Phường Phú Khương, tỉnh Vĩnh Long.",
        "Địa chỉ: Phường Phú Khương, tỉnh Vĩnh Long (cơ sở sáng lập năm 1970 tại 73 Nguyễn Đình Chiểu, nay thuộc Phường An Hội).",
    )
    stats["contradictions_fixed"] += 1

    # 5. khu-du-lich-sinh-thai-anh-ba-khia: wrong ward Phường Bình Đại in description tail
    abk = _get_mut(all_rows, updates, "khu-du-lich-sinh-thai-anh-ba-khia")
    abk["description"] = abk["description"].replace(
        "Địa chỉ: Khu du lịch sinh thái Anh Ba Khía, Phường Bình Đại, tỉnh Vĩnh Long.",
        "Địa chỉ: Ấp Phước Hòa, Xã Thạnh Phước, tỉnh Vĩnh Long.",
    )
    stats["contradictions_fixed"] += 1

    # 6. lang-nghe-bo-choi-my-an: Xã Mỹ An merged into Xã Thạnh Phú
    bcma = _get_mut(all_rows, updates, "lang-nghe-bo-choi-my-an")
    bcma["description"] = bcma["description"].replace(
        "Làng nghề bó chổi Mỹ An thuộc Xã Mỹ An, tỉnh Vĩnh Long (vùng Thạnh Phú trước tháng 7/2025;",
        "Làng nghề bó chổi Mỹ An thuộc Xã Thạnh Phú, tỉnh Vĩnh Long (xã Mỹ An, vùng Thạnh Phú trước tháng 7/2025;",
    )
    stats["contradictions_fixed"] += 1

    # 7. rung-duoc-long-khanh: clean leaked scraper/LLM failure notes (CLAUDE §1.7)
    rd = _get_mut(all_rows, updates, "rung-duoc-long-khanh")
    clean_hours = "Khu rừng tự nhiên, tham quan ban ngày quanh năm"
    rd["hours"] = clean_hours
    rd["attributes"]["hours"] = clean_hours
    if "Không tìm được" in str(rd["attributes"].get("admission", "")):
        rd["attributes"].pop("admission", None)
    rd["description"] = rd["description"].replace(
        "Giờ mở cửa: Không tìm được giờ mở cửa chính thức — khu rừng tự nhiên, có thể tham quan quanh năm.",
        "Giờ mở cửa: Khu rừng tự nhiên, có thể tham quan ban ngày quanh năm.",
    )
    stats["contradictions_fixed"] += 1

    # 8. Missing sentence periods + unqualified abolished former communes/districts/provinces
    text_patches: list[tuple[str, str, str, str]] = [
        (
            "chua-vien-minh-ben-tre",
            "description",
            "giữa phường An Hội Đây là một trong các ngôi chùa Bắc tông lâu đời nhất Bến Tre",
            "giữa Phường An Hội. Đây là một trong các ngôi chùa Bắc tông lâu đời của vùng Bến Tre cũ",
        ),
        (
            "chua-vien-minh-ben-tre",
            "description",
            "lâu đời nhất vùng Bến Tre",
            "lâu đời của vùng Bến Tre cũ",
        ),
        (
            "chua-vien-minh-ben-tre",
            "summary",
            "lâu đời nhất Bến Tre —",
            "lâu đời của vùng Bến Tre cũ —",
        ),
        (
            "chua-vien-minh-ben-tre",
            "summary",
            "lâu đời nhất vùng Bến Tre —",
            "lâu đời của vùng Bến Tre cũ —",
        ),
        (
            "di-chi-khao-co-hoc-thanh-moi",
            "summary",
            "ở xã Trung Hiệp, Vũng Liêm Đây là một trong các dấu vết",
            "tại Xã Trung Hiệp, tỉnh Vĩnh Long (vùng Vũng Liêm trước 07/2025). Đây là một trong các dấu vết",
        ),
        (
            "dinh-phu-le",
            "summary",
            "đình Phú Lễ ở vùng Ba Tri (trước 7-2025) Đây là một trong các ngôi đình gỗ sơn son thếp vàng còn nguyên vẹn nhất Bến Tre,",
            "đình Phú Lễ tại Xã Tân Xuân, tỉnh Vĩnh Long (xã Phú Lễ, vùng Ba Tri trước 07/2025). Đây là một trong các ngôi đình gỗ sơn son thếp vàng còn nguyên vẹn nhất vùng Bến Tre,",
        ),
        (
            "chua-lo-gach",
            "summary",
            "tại xã Lương Hòa, Châu Thành, Trà Vinh.",
            "tại Xã Song Lộc, tỉnh Vĩnh Long (xã Lương Hòa, Châu Thành, Trà Vinh trước 07/2025).",
        ),
        (
            "banh-trang-nem-cu-lao-may",
            "summary",
            "tại xã Lục Sỹ Thành, Trà Ôn —",
            "tại Xã Lục Sĩ Thành, tỉnh Vĩnh Long (vùng Trà Ôn trước 07/2025) —",
        ),
        (
            "bung-lac-dia",
            "summary",
            "tại ấp Phú Khương, xã Phú Lễ, Ba Tri —",
            "tại ấp Phú Khương, Xã Tân Xuân, tỉnh Vĩnh Long (xã Phú Lễ, Ba Tri trước 07/2025) —",
        ),
        (
            "con-oc",
            "summary",
            "thuộc xã Hưng Phong, Giồng Trôm —",
            "thuộc Xã Phước Long, tỉnh Vĩnh Long (xã Hưng Phong, Giồng Trôm trước 07/2025) —",
        ),
        (
            "dinh-long-phung",
            "summary",
            "ở ấp Long Hòa 2 (xã Long Định, Bình Đại)",
            "ở ấp Long Hòa 2, Xã Phú Thuận, tỉnh Vĩnh Long (xã Long Định, Bình Đại trước 07/2025)",
        ),
        (
            "dinh-long-phung",
            "description",
            "ở ấp Long Hòa 2 (xã Long Định, Bình Đại)",
            "ở ấp Long Hòa 2, Xã Phú Thuận, tỉnh Vĩnh Long (xã Long Định, Bình Đại trước 07/2025)",
        ),
        (
            "khu-du-lich-dai-loc",
            "summary",
            "tại ấp Sơn Châu, xã Sơn Định, Chợ Lách —",
            "tại ấp Sơn Châu, Xã Phú Phụng, tỉnh Vĩnh Long (xã Sơn Định, Chợ Lách trước 07/2025) —",
        ),
        (
            "khu-luu-niem-truong-vinh-ky",
            "summary",
            "tại xã Vĩnh Thành, Chợ Lách —",
            "tại Xã Vĩnh Thành, tỉnh Vĩnh Long (vùng Chợ Lách trước 07/2025) —",
        ),
        (
            "lang-nghe-com-dep-ba-so",
            "summary",
            "khắp ấp Ba So, xã Nhị Trường, Cầu Ngang —",
            "khắp ấp Ba So, Xã Nhị Trường, tỉnh Vĩnh Long (vùng Cầu Ngang trước 07/2025) —",
        ),
        (
            "lang-nghe-dan-gio-cong-dua-hung-phong",
            "summary",
            "trên Cồn Ốc (Hưng Phong, Giồng Trôm)",
            "trên Cồn Ốc, Xã Phước Long, tỉnh Vĩnh Long (xã Hưng Phong, Giồng Trôm trước 07/2025)",
        ),
        (
            "lang-nghe-dan-gio-cong-dua-hung-phong",
            "description",
            "trên Cù lao Ốc (xã Hưng Phong, Giồng Trôm)",
            "trên Cù lao Ốc, Xã Phước Long, tỉnh Vĩnh Long (xã Hưng Phong, Giồng Trôm trước 07/2025)",
        ),
        (
            "lang-nghe-dan-gio-cong-dua-hung-phong",
            "description",
            " Nét đặc trưng: Chế biến dừa, Đan lát.",
            "",
        ),
        (
            "nha-tho-duc-my-cho-cua",
            "summary",
            "tại xã Đức Mỹ, Càng Long —",
            "tại Xã Nhị Long, tỉnh Vĩnh Long (xã Đức Mỹ, Càng Long trước 07/2025) —",
        ),
        (
            "rung-ngap-man-thanh-phong",
            "summary",
            "tại xã Thạnh Phong, Thạnh Phú —",
            "tại Xã Thạnh Phong, tỉnh Vĩnh Long (vùng Thạnh Phú trước 07/2025) —",
        ),
        (
            "chua-ong-met-bodonisaraj",
            "summary",
            "nằm trên đường Lê Lợi giữa lòng thành phố.",
            "nằm trên đường Lê Lợi, Phường Trà Vinh, tỉnh Vĩnh Long.",
        ),
    ]
    for eid, fld, old, new in text_patches:
        m = _get_mut(all_rows, updates, eid)
        if old in m[fld]:
            m[fld] = m[fld].replace(old, new)
            stats["editorial_hygiene_fixed"] += 1


def _reconcile_stop_fields(stop: dict[str, Any], entity: dict[str, Any]) -> bool:
    changed = False
    for fld in ("name", "type", "area", "placeId"):
        if fld in stop and stop[fld] != entity[fld]:
            stop[fld] = entity[fld]
            changed = True
    if "summary" in stop and "phù sa" in stop["summary"].lower():
        stop["summary"] = stop["summary"].replace("đất sét phù sa", "đất sét")
        changed = True
    return changed


def _reconcile_stop_geo(stop: dict[str, Any], entity: dict[str, Any], places: dict[str, str]) -> bool:
    changed = False
    expected_place = places.get(entity["placeId"])
    if "place_name" in stop and expected_place and stop["place_name"] != expected_place:
        stop["place_name"] = expected_place
        changed = True
    raw_coords = entity.get("coordinates")
    if "coordinates" in stop and raw_coords:
        db_coords = json.loads(raw_coords)
        if stop["coordinates"] != db_coords:
            stop["coordinates"] = db_coords
            changed = True
    return changed


def _reconcile_itinerary_row(
    it: sqlite3.Row,
    ents: dict[str, dict[str, Any]],
    places: dict[str, str],
) -> tuple[bool, str, list[str], list[Any]]:
    stops = json.loads(it["stops"] or "[]")
    orig_summary = it["summary"] or ""
    new_summary = orig_summary.replace(
        "2 ngày wellness phục hồi sức khỏe:",
        "2 ngày thư giãn và phục hồi sức khỏe:",
    )
    flags = [new_summary != orig_summary]
    stop_areas: set[str] = set()
    for stop in stops:
        if not isinstance(stop, dict):
            continue
        entity = ents.get(stop.get("id") or stop.get("entity_id"))
        if not entity:
            continue
        if entity["area"]:
            stop_areas.add(entity["area"])
        flags.append(_reconcile_stop_fields(stop, entity))
        flags.append(_reconcile_stop_geo(stop, entity, places))
    stored_areas = json.loads(it["areas"] or "[]")
    new_areas = stored_areas or sorted(stop_areas)
    flags.append(new_areas != stored_areas)
    return any(flags), new_summary, new_areas, stops


def _sync_itineraries(
    conn: sqlite3.Connection,
    dry_run: bool,
    stats: dict[str, int],
) -> None:
    ents = {r["id"]: dict(r) for r in conn.execute("SELECT id, name, type, area, placeId, summary, coordinates FROM entities")}
    places = {eid: e["name"] for eid, e in ents.items() if e["type"] == "place"}
    for it in conn.execute("SELECT id, title, area, areas, summary, stops FROM itineraries ORDER BY id").fetchall():
        changed, new_summary, new_areas, stops = _reconcile_itinerary_row(it, ents, places)
        if not changed:
            continue
        stats["itineraries_reconciled"] += 1
        if not dry_run:
            conn.execute(
                "UPDATE itineraries SET summary = ?, areas = ?, stops = ? WHERE id = ?",
                (new_summary, json.dumps(new_areas, ensure_ascii=False), json.dumps(stops, ensure_ascii=False), it["id"]),
            )


def sync_hashes() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"]["dataJsonSha256"] = hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    cfg["dataHashes"]["dbSha256"] = hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", json.dumps(cfg["dataHashes"], indent=2))


def apply_wave44(dry_run: bool) -> dict[str, Any]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    all_rows = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}

    updates: dict[str, dict[str, Any]] = {}
    stats = {
        "phones_removed": 0,
        "phones_normalized": 0,
        "contradictions_fixed": 0,
        "editorial_hygiene_fixed": 0,
        "itineraries_reconciled": 0,
    }

    _patch_phones(all_rows, updates, stats)
    _patch_contradictions_and_hygiene(all_rows, updates, stats)
    stats["total_entities_changed"] = len(updates)

    if dry_run:
        _sync_itineraries(conn, dry_run=True, stats=stats)
        print("DRY RUN Wave 44 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
        print("Entities to update:", sorted(updates.keys()))
        conn.close()
        return stats

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with conn:
        for eid, upd in updates.items():
            conn.execute(
                """
                UPDATE entities
                SET phone = ?, website = ?, hours = ?, price_range = ?, season = ?,
                    summary = ?, description = ?, attributes = ?, updatedAt = ?
                WHERE id = ?
                """,
                (
                    upd["phone"],
                    upd["website"],
                    upd["hours"],
                    upd["price_range"],
                    upd["season"],
                    upd["summary"],
                    upd["description"],
                    json.dumps(upd["attributes"], ensure_ascii=False),
                    now_iso,
                    eid,
                ),
            )

        _sync_itineraries(conn, dry_run=False, stats=stats)

        ensure_schema_sqlite(conn)
        for row in conn.execute("SELECT id, type, attributes FROM entities"):
            sync_entity_details(conn, False, row["id"], row["type"], json.loads(row["attributes"] or "{}"))
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")

    conn.close()
    print("APPLIED Wave 44 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Wave 44 phone/factual/itinerary/column precision fixes")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying SQLite")
    parser.add_argument("--apply", action="store_true", help="Apply Wave 44 changes to SQLite")
    parser.add_argument("--sync-hashes", action="store_true", help="Sync dataHashes in config/province.config.json")
    args = parser.parse_args()

    if args.sync_hashes:
        sync_hashes()
        return
    if not args.dry_run and not args.apply:
        parser.error("Specify --dry-run, --apply, or --sync-hashes")
    apply_wave44(dry_run=not args.apply)


if __name__ == "__main__":
    main()
