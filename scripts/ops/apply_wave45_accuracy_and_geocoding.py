#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 45: Multi-source factual & spatial accuracy fixes — resolve le-chol-chhnam-thmay
season/phone/waterway contradictions, reconcile duplicate pairs (coco-home -> nha-dua-cocohome
and chua-kompongnigrodha -> chua-hang-kompong-chray) with canonical archiving + merged data,
fix mekong-lodge-resort summary/description self-contradiction, fill missing/placeholder event
seasons, verify exact OSM POI coordinates (thien-hau-cung, dinh-binh-hoa), fix wrong-riverbank
pins on Cu lao An Binh, mark 13 ward-centroid pins honestly as coords_approximate=True, clean
remaining archaic 'co tu' and non-botanical 'ban dia' prose, rebuild CTI/FTS5/near parity,
and sync hashes.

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

# 13 physical entities sitting 0.0m-6.5m from their ward centroid with false coords_approximate=False
FALSE_PRECISE_CENTROID_IDS: tuple[str, ...] = (
    "thanh-tinh-ngoc-son-quang",
    "lang-nghe-dan-non-la-an-hiep",
    "dinh-than-an-ngai-trung",
    "chua-ang-ka-nguol-an-truong",
    "khu-can-cu-tinh-uy-ben-tre-chau-hoa",
    "dinh-lang-hieu-phung",
    "lang-nghe-cay-giong-uon-kieng-hung-khanh-trung",
    "lang-nghe-dan-trang-gio-cong-dua-luong-phu",
    "chua-can-tho-ngu-lac",
    "vuon-dua-sap-cau-ke-phong-thanh",
    "vung-chuyen-canh-sau-rieng-cu-lao-quoi-an",
    "chua-bang-trau-song-loc",
    "vung-nuoi-so-huyet-tom-quang-canh-thanh-tri",
)

# OSM-reverse-verified exact POIs currently carrying stale coords_approximate=True
OSM_VERIFIED_EXACT_IDS: tuple[str, ...] = (
    "thien-hau-cung",
    "dinh-binh-hoa",
)

# Entities on Cu lao An Binh (xa-an-binh) whose approximate pin sat across Co Chien River on mainland
AN_BINH_CENTROID = [10.280843, 105.997718]
WRONG_RIVERBANK_AN_BINH_IDS: tuple[str, ...] = (
    "vuon-chom-chom-ong-chin-hoan",
    "chua-tien-chau-tien-chau-tu",
)

# Targeted plain-Vietnamese replacements (preserves official proper names like "Hội Tông Cổ Tự"
# and genuine botanical/genetic usages like "thực vật bản địa", "nguồn gen bản địa", "cây bản địa")
PROSE_REPLACEMENTS: dict[str, list[tuple[str, str]]] = {
    "chua-vam-ray": [("Ngôi cổ tự nguyên danh", "Ngôi chùa cổ nguyên danh")],
    "chua-co-nodol": [("## Cổ tự Nam tông hơn ba thế kỷ", "## Chùa Nam tông cổ hơn ba thế kỷ")],
    "chua-phuoc-hau-ngai-tu": [("Đây là ngôi cổ tự thuộc dòng Lâm Tế", "Đây là ngôi chùa cổ thuộc dòng Lâm Tế")],
    "chua-tuyen-linh": [("## Ngôi cổ tự khai sơn năm 1861", "## Ngôi chùa cổ khai sơn năm 1861")],
    "chua-hang-kompong-chray": [("lịch sử bến cây đa cổ tự", "lịch sử bến cây đa cổ")],
    "chua-giac-thien-vinh-long": [
        ("Ngôi cổ tự Bắc tông khởi dựng năm 1906", "Ngôi chùa cổ Bắc tông khởi dựng năm 1906"),
        ("## Ngôi cổ tự khởi dựng năm 1906", "## Ngôi chùa cổ khởi dựng năm 1906"),
    ],
    "chua-ang": [("## Ngôi cổ tự Khmer có niên đại", "## Ngôi chùa Khmer cổ có niên đại")],
    "chua-ong-met-bodonisaraj": [
        ("là cổ tự lâu đời nhất Trà Vinh", "là ngôi chùa cổ lâu đời nhất vùng Trà Vinh"),
        ("## Kiến trúc cổ tự trong khuôn viên", "## Kiến trúc chùa cổ trong khuôn viên"),
    ],
    "chua-bo-de": [("Cổ tự dựng từ giữa thế kỷ XIX", "Ngôi chùa cổ dựng từ giữa thế kỷ XIX")],
    "chua-long-khanh": [("ngôi cổ tự dựng từ giữa thế kỷ XIX", "ngôi chùa cổ dựng từ giữa thế kỷ XIX")],
    "chua-tien-chau-tien-chau-tu": [
        ("Ngôi cổ tự gần 275 năm tuổi", "Ngôi chùa cổ gần 275 năm tuổi"),
        ("## Ngôi cổ tự trên Bãi Tiên", "## Ngôi chùa cổ trên Bãi Tiên"),
    ],
    "chua-giac-linh": [("Ngôi cổ tự khởi dựng năm 1871", "Ngôi chùa cổ khởi dựng năm 1871")],
    "cu-lao-an-binh": [("rau vườn bản địa", "rau vườn địa phương")],
    "nha-tho-chanh-toa-vinh-long": [
        ("## Kiến trúc hiện đại bản địa", "## Kiến trúc hiện đại thích ứng khí hậu địa phương"),
        ("vật liệu bản địa", "vật liệu địa phương"),
    ],
    "ca-chay-tra-on-rim-kho": [("nguồn thủy sản bản địa", "nguồn thủy sản địa phương")],
    "chieu-ca-hom": [("hoa văn bản địa sắc sảo", "hoa văn truyền thống địa phương sắc sảo")],
    "keo-dua-sap-vicosap": [("dừa sáp bản địa", "dừa sáp địa phương")],
    "rung-ngap-man-thanh-phong": [("theo người dân bản địa chèo xuồng", "theo người dân địa phương chèo xuồng")],
    "song-mang-thit-vinh-long": [("bảo tồn kiến trúc bản địa gắn với", "bảo tồn kiến trúc lò gạch truyền thống gắn với")],
    "bien-ba-dong": [("đời sống ngư dân bản địa", "đời sống ngư dân địa phương")],
}


def _hav_km(c1: list[float], c2: list[float]) -> float:
    r = 6371.0
    lat1, lon1 = math.radians(c1[0]), math.radians(c1[1])
    lat2, lon2 = math.radians(c2[0]), math.radians(c2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _get_mut(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    eid: str,
) -> dict[str, Any]:
    if eid not in updates:
        row = all_rows[eid]
        updates[eid] = {
            "status": row["status"],
            "address": row["address"],
            "coordinates": json.loads(row["coordinates"]) if row["coordinates"] else None,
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


def _patch_chol_chhnam_thmay(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    eid = "le-chol-chhnam-thmay"
    m = _get_mut(all_rows, updates, eid)
    changed = False

    season_obj = json.loads(m["season"] or "{}")
    expected_season_text = (
        "Chôl Chhnam Thmây là Tết năm mới của người Khmer Nam Bộ, diễn ra hằng năm trong 3 ngày "
        "từ ngày 14 đến 16 tháng 4 dương lịch (4 ngày từ 13 đến 16/4 vào năm nhuận). "
        "Đây là thời điểm cao điểm với các nghi lễ tại chùa và sinh hoạt cộng đồng."
    )
    if season_obj.get("text") != expected_season_text:
        season_obj["text"] = expected_season_text
        m["season"] = json.dumps(season_obj, ensure_ascii=False)
        changed = True

    new_waterway = (
        "Đò ngang và ca nô cập bến sông gần các cụm phum sóc Khmer tại các xã, phường "
        "vùng Trà Vinh và Vĩnh Long."
    )
    if m["attributes"].get("waterway_access") != new_waterway:
        m["attributes"]["waterway_access"] = new_waterway
        changed = True

    # Remove cross-area unsourced 0294 landline on area=vinh-long province-wide festival
    if m["phone"] is not None or "phone" in m["attributes"]:
        m["phone"] = None
        m["attributes"].pop("phone", None)
        changed = True

    if changed:
        stats["chol_chhnam_thmay_fixed"] += 1


def _patch_duplicates_and_canonical_merge(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    # 1. Merge coco-home unique verified facts into canonical nha-dua-cocohome, archive coco-home
    cc_canon = _get_mut(all_rows, updates, "nha-dua-cocohome")
    cc_dup = _get_mut(all_rows, updates, "coco-home")

    fixed_season = {
        "peak": [10, 11, 12, 1, 2, 3, 4],
        "text": (
            "Homestay và điểm tham quan đón khách quanh năm. Giai đoạn tháng 10–4 mát và ít mưa, "
            "phù hợp nghỉ dưỡng và trải nghiệm miệt vườn Cù lao An Bình, Vĩnh Long."
        ),
        "months": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    }
    cc_canon["season"] = json.dumps(fixed_season, ensure_ascii=False)
    cc_canon["coordinates"] = [10.271444, 105.987221]
    cc_canon["attributes"]["coords_source"] = "Google Maps"
    cc_canon["attributes"]["coords_approximate"] = False
    cc_canon["price_range"] = (
        "Từ 150.000 đ/khách (phòng tập thể nhóm; vé tham quan khu cốm kẹo 5.000 đ/khách; "
        "phòng riêng liên hệ cơ sở)"
    )
    cc_canon["attributes"]["price_range"] = cc_canon["price_range"]
    cc_canon["summary"] = (
        "Nhà dừa CocoHome tại số 203A/12 ấp Hòa Quí, Xã An Bình (Cù lao An Bình), tỉnh Vĩnh Long — "
        "công trình nhà ba gian làm từ hơn 4.000 cây dừa lão trên 80 năm tuổi, được công nhận Điểm du lịch "
        "cấp tỉnh đầu tiên của Vĩnh Long (QĐ 1397/QĐ-UBND, 2021)."
    )
    # Merge citations from coco-home without duplicates
    canon_cits = cc_canon["attributes"].get("source_citations") or []
    seen_urls = {c.get("url") for c in canon_cits if isinstance(c, dict)}
    for cit in cc_dup["attributes"].get("source_citations") or []:
        if isinstance(cit, dict) and cit.get("url") and cit["url"] not in seen_urls:
            canon_cits.append(cit)
            seen_urls.add(cit["url"])
    cc_canon["attributes"]["source_citations"] = canon_cits

    cc_dup["status"] = "archived"
    cc_dup["attributes"]["canonical_id"] = "nha-dua-cocohome"
    cc_dup["attributes"]["duplicate_of"] = "nha-dua-cocohome"
    cc_dup["attributes"]["coords_approximate"] = True
    stats["duplicates_reconciled"] += 1

    # 2. Merge chua-kompongnigrodha verified details into canonical chua-hang-kompong-chray, archive duplicate
    ch_canon = _get_mut(all_rows, updates, "chua-hang-kompong-chray")
    ch_dup = _get_mut(all_rows, updates, "chua-kompongnigrodha")

    ch_canon["address"] = "Khóm 4 (ấp Tầm Phương), Xã Châu Thành, tỉnh Vĩnh Long"
    ch_canon["attributes"]["address"] = ch_canon["address"]
    ch_canon["attributes"]["alternate_name"] = "Chùa Kompong Nigrodha (Kompongnikroth)"
    ch_canon["attributes"]["heritage_level"] = "Di tích lịch sử cấp tỉnh (xếp hạng tháng 6/2025)"

    ch_dup["status"] = "archived"
    ch_dup["attributes"]["canonical_id"] = "chua-hang-kompong-chray"
    ch_dup["attributes"]["duplicate_of"] = "chua-hang-kompong-chray"
    stats["duplicates_reconciled"] += 1


def _patch_contradictions_and_events(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    # 1. mekong-lodge-resort: align summary with its own description (outside Vinh Long on north bank of Tien River)
    ml = _get_mut(all_rows, updates, "mekong-lodge-resort")
    ml["summary"] = (
        "Khu nghỉ dưỡng bungalow sinh thái nằm bên bờ bắc sông Tiền (ngoài ranh tỉnh Vĩnh Long), "
        "thường đón khách lưu trú kết hợp đi tàu tham quan miệt vườn sang Cù lao An Bình, Vĩnh Long."
    )
    stats["contradictions_fixed"] += 1

    # 2. cocohut-homestay: clean old-commune address formatting
    ch = _get_mut(all_rows, updates, "cocohut-homestay")
    ch["address"] = "Ấp Hòa Trung, Phường Phú Túc (xã Sơn Hòa trước 07/2025), tỉnh Vĩnh Long"
    ch["attributes"]["address"] = ch["address"]
    stats["contradictions_fixed"] += 1

    # 3. Event season fixes
    ev_ut = _get_mut(all_rows, updates, "hoi-thi-giong-ca-cai-luong-ut-tra-on")
    ev_ut["season"] = json.dumps(
        {
            "peak": [10],
            "text": (
                "Hội thi giọng ca cải lương Giải Út Trà Ôn được tổ chức định kỳ theo kế hoạch của "
                "Đài Phát thanh – Truyền hình Vĩnh Long và địa phương, thường vào dịp tháng 10 dương lịch."
            ),
            "months": [10],
        },
        ensure_ascii=False,
    )
    stats["event_seasons_fixed"] += 1

    ev_fg = _get_mut(all_rows, updates, "festival-gach-gom-do-kinh-te-xanh-tinh-vinh-long-vinh-long")
    ev_fg["season"] = json.dumps(
        {
            "peak": [11],
            "text": (
                "Festival Gạch Gốm Đỏ – Kinh tế Xanh tỉnh Vĩnh Long lần I diễn ra từ 16–23/11/2024; "
                "các kỳ tiếp theo tổ chức định kỳ vào quý IV (tháng 10–11) theo kế hoạch tỉnh."
            ),
            "months": [10, 11],
        },
        ensure_ascii=False,
    )
    stats["event_seasons_fixed"] += 1

    ev_lo = _get_mut(all_rows, updates, "lang-ong-tien-quan-thong-che-dieu-bat-tuong-quan-nguyen-van-")
    ev_lo["season"] = json.dumps(
        {
            "peak": [2],
            "text": (
                "Lễ hội Lăng Ông Tiền quân Thống chế Điều bát Nguyễn Văn Tồn diễn ra hằng năm vào "
                "mùng 3–4 tháng Giêng âm lịch (thường rơi vào cuối tháng 1 đến giữa tháng 2 dương lịch; "
                "năm 2026 vào 19–20/02)."
            ),
            "months": [1, 2],
        },
        ensure_ascii=False,
    )
    ev_lo["summary"] = ev_lo["summary"].replace(
        "ấp Giồng Thanh Bạch, xã Thiện Mỹ,",
        "ấp Giồng Thanh Bạch, Phường Trà Ôn (xã Thiện Mỹ trước 07/2025),",
    )
    stats["event_seasons_fixed"] += 1

    ev_ml = _get_mut(all_rows, updates, "le-hoi-cung-bien-my-long")
    ml_season = json.loads(ev_ml["season"] or "{}")
    ml_season["text"] = (
        "Lễ hội Cúng biển Mỹ Long (Nghinh Ông) diễn ra hằng năm từ ngày 10 đến 12 tháng 5 âm lịch, "
        "thường rơi vào tháng 6–7 dương lịch (năm 2026 vào 24–26/06) với các nghi thức truyền thống."
    )
    ev_ml["season"] = json.dumps(ml_season, ensure_ascii=False)
    stats["event_seasons_fixed"] += 1


def _patch_coordinates_and_honesty(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    # 1. Promote OSM-verified exact POIs
    for eid in OSM_VERIFIED_EXACT_IDS:
        m = _get_mut(all_rows, updates, eid)
        m["attributes"]["coords_approximate"] = False
        m["attributes"]["coords_source"] = "OpenStreetMap"
        stats["coords_promoted_exact"] += 1

    # 2. Relocate 2 wrong-riverbank An Binh pins from mainland onto Cu lao An Binh centroid
    for eid in WRONG_RIVERBANK_AN_BINH_IDS:
        m = _get_mut(all_rows, updates, eid)
        m["coordinates"] = list(AN_BINH_CENTROID)
        m["attributes"]["coords_approximate"] = True
        m["attributes"]["coords_source"] = "place_centroid"
        stats["coords_riverbank_fixed"] += 1

    # 3. Honestly mark 13 ward-centroid physical pins as coords_approximate=True
    for eid in FALSE_PRECISE_CENTROID_IDS:
        m = _get_mut(all_rows, updates, eid)
        m["attributes"]["coords_approximate"] = True
        if not m["attributes"].get("coords_source"):
            m["attributes"]["coords_source"] = "place_centroid"
        stats["coords_honesty_fixed"] += 1


def _patch_prose_hygiene(
    all_rows: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    stats: dict[str, int],
) -> None:
    for eid, pairs in PROSE_REPLACEMENTS.items():
        if eid not in all_rows:
            continue
        m = _get_mut(all_rows, updates, eid)
        changed = False
        for old, new in pairs:
            if old in m["summary"]:
                m["summary"] = m["summary"].replace(old, new)
                changed = True
            if old in m["description"]:
                m["description"] = m["description"].replace(old, new)
                changed = True
        if changed:
            stats["prose_hygiene_fixed"] += 1


def _prune_far_near_edges(
    conn: sqlite3.Connection,
    coords_map: dict[str, list[float]],
    stats: dict[str, int],
) -> None:
    near_rows = conn.execute("SELECT from_id, to_id FROM relationships WHERE type = 'near'").fetchall()
    removed = 0
    for r in near_rows:
        a, b = r["from_id"], r["to_id"]
        ca, cb = coords_map.get(a), coords_map.get(b)
        if ca and cb and _hav_km(ca, cb) > 50.0:
            conn.execute("DELETE FROM relationships WHERE type = 'near' AND from_id = ? AND to_id = ?", (a, b))
            conn.execute("DELETE FROM relationships WHERE type = 'near' AND from_id = ? AND to_id = ?", (b, a))
            removed += 1
    stats["far_near_pruned"] = removed


def _sync_itinerary_stop(
    stop: dict[str, Any],
    ent: dict[str, Any],
    coords_map: dict[str, list[float]],
    places: dict[str, str],
) -> bool:
    changed = False
    eid = ent["id"]
    c = coords_map.get(eid)
    if c and stop.get("coordinates") != c:
        stop["coordinates"] = c
        changed = True
    pid = ent.get("placeId")
    if pid and "placeName" in stop and stop.get("placeName") != places.get(pid):
        stop["placeName"] = places.get(pid)
        changed = True
    return changed


def _reconcile_near_edges_and_itineraries(
    conn: sqlite3.Connection,
    stats: dict[str, int],
) -> None:
    ents = {
        r["id"]: dict(r)
        for r in conn.execute("SELECT id, name, type, area, placeId, summary, coordinates FROM entities")
    }
    coords_map = {eid: json.loads(e["coordinates"]) for eid, e in ents.items() if e["coordinates"]}
    _prune_far_near_edges(conn, coords_map, stats)

    places = {eid: e["name"] for eid, e in ents.items() if e["type"] == "place"}
    for it in conn.execute("SELECT id, stops FROM itineraries ORDER BY id").fetchall():
        stops = json.loads(it["stops"] or "[]")
        changed = False
        for stop in stops:
            ent = ents.get(stop.get("entityId") or stop.get("id"))
            if ent and _sync_itinerary_stop(stop, ent, coords_map, places):
                changed = True
        if changed:
            conn.execute(
                "UPDATE itineraries SET stops = ? WHERE id = ?",
                (json.dumps(stops, ensure_ascii=False), it["id"]),
            )
            stats["itineraries_reconciled"] += 1


def sync_hashes() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"]["dataJsonSha256"] = hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    cfg["dataHashes"]["dbSha256"] = hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", json.dumps(cfg["dataHashes"], indent=2))


def apply_wave45(dry_run: bool) -> dict[str, Any]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    all_rows = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}

    updates: dict[str, dict[str, Any]] = {}
    stats = {
        "chol_chhnam_thmay_fixed": 0,
        "duplicates_reconciled": 0,
        "contradictions_fixed": 0,
        "event_seasons_fixed": 0,
        "coords_promoted_exact": 0,
        "coords_riverbank_fixed": 0,
        "coords_honesty_fixed": 0,
        "prose_hygiene_fixed": 0,
        "far_near_pruned": 0,
        "itineraries_reconciled": 0,
    }

    _patch_chol_chhnam_thmay(all_rows, updates, stats)
    _patch_duplicates_and_canonical_merge(all_rows, updates, stats)
    _patch_contradictions_and_events(all_rows, updates, stats)
    _patch_coordinates_and_honesty(all_rows, updates, stats)
    _patch_prose_hygiene(all_rows, updates, stats)
    stats["total_entities_changed"] = len(updates)

    if dry_run:
        print("DRY RUN Wave 45 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
        print("Entities to update:", sorted(updates.keys()))
        conn.close()
        return stats

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with conn:
        for eid, upd in updates.items():
            conn.execute(
                """
                UPDATE entities
                SET status = ?, address = ?, coordinates = ?, phone = ?, website = ?,
                    hours = ?, price_range = ?, season = ?, summary = ?, description = ?,
                    attributes = ?, updatedAt = ?
                WHERE id = ?
                """,
                (
                    upd["status"],
                    upd["address"],
                    json.dumps(upd["coordinates"], ensure_ascii=False) if upd["coordinates"] is not None else None,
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

        _reconcile_near_edges_and_itineraries(conn, stats)

        ensure_schema_sqlite(conn)
        for row in conn.execute("SELECT id, type, attributes FROM entities"):
            sync_entity_details(conn, False, row["id"], row["type"], json.loads(row["attributes"] or "{}"))
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")

    conn.close()
    print("APPLIED Wave 45 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Wave 45 factual/duplicate/geocoding/prose precision fixes")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying SQLite")
    parser.add_argument("--apply", action="store_true", help="Apply Wave 45 changes to SQLite")
    parser.add_argument("--sync-hashes", action="store_true", help="Sync dataHashes in config/province.config.json")
    args = parser.parse_args()

    if args.sync_hashes:
        sync_hashes()
        return
    if not args.dry_run and not args.apply:
        parser.error("Specify --dry-run, --apply, or --sync-hashes")
    apply_wave45(dry_run=not args.apply)


if __name__ == "__main__":
    main()
