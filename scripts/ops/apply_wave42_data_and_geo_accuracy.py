#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 42: Systemic removal of synthetic ward emergency phones, 2026 lunar-oracle
event accuracy, post-merger two-tier administrative hygiene across entity attributes
& descriptions, botanical/ferry self-contradiction fixes, and CTI/FTS5/hash parity.

Fixes:
  1. Remove 124 formula-fabricated synthetic ward `police_phone` / `health_phone`
     and synthetic `emergency_contacts.police`/`medical` entries derived from
     `admin_code` (prevents publishing unverified/fake emergency numbers on ward
     pages and in `llms-full.txt`).
  2. Reconcile 2026 event dates against the Vietnamese lunar calendar oracle
     (`agent/lunar_calendar.py`):
     - `le-hoi-cung-bien-my-long`: 10-12/5 AL 2026 -> `2026-06-24`..`2026-06-26`.
     - `sen-dolta`: month 8 AL 2026 has 29 days -> 28/8-1/9 AL = `2026-10-08`..`2026-10-10`.
     - `le-chol-chhnam-thmay`: resolve internal 13-15 vs 13-16 and lunar-vs-solar
       contradictions -> 14-16/4/2026 (non-leap year; Khmer solar calendar).
  3. Fix entity self-contradictions & root province metadata:
     - `vinh-long`: `attributes.capital` `"TP Vĩnh Long"` -> `"Phường Long Châu"`.
     - `cay-goi-nuoc-di-san-ben-tre`: align `attributes.species` to `"Aglaia aquatica Pierre (Meliaceae)"`
       matching its VACNE-cited description, and clean AI-slop phrase.
     - `cu-lao-an-binh`: align ferry duration (~5-10 phút from Bến phà An Bình, Phường Long Châu)
       and remove abolished `TP Vĩnh Long`.
     - `den-tho-chu-tich-ho-chi-minh-long-duc`: align 5 km distance across summary & travel_tip.
  4. Clean all remaining unqualified pre-merger city/district mentions (`TP Vĩnh Long`,
     `TP Bến Tre`, `TP Trà Vinh`, `TX Bình Minh`, `TX Duyên Hải`, `huyện ...`) across
     entity attributes (`where_to_eat`, `key_facts`, `travel_tips`, `distance_from_city`,
     `image_caption`, `waterway_access`, `brand`, `origin`, `craft_areas`) and 4 descriptions,
     plus remaining AI-slop tokens (`thực địa`, `phù sa` in captions).
  5. Sync SQLite CTI (`entity_details`) + rebuild `entities_fts` + hash sync.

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


def _is_synthetic_ward_phone(phone: Any, admin_code: str) -> bool:
    if not isinstance(phone, str) or not phone.strip():
        return False
    digits = re.sub(r"\D", "", phone)
    if not admin_code or len(admin_code) < 3:
        return False
    # Pattern generated as <area_code> <35|36|38><last3 or last3+100>
    if digits.endswith(admin_code[-2:]) and digits.startswith(("0270389", "0275358", "0275359", "0294369")):
        return True
    return False


def _clean_text_admin_units(text: str) -> str:
    """Replace unqualified abolished city/district names with post-07/2025 equivalents."""
    out = text
    replacements = [
        # Specific post-merger addresses verified against 124-ward NQ 1687/NQ-UBTVQH15
        ("Số 1 Phan Bội Châu, P.1, TP Vĩnh Long", "Số 1 Phan Bội Châu, Phường Long Châu, tỉnh Vĩnh Long"),
        ("số 49, Đường 2/9, P.1, TP Vĩnh Long", "số 49 Đường 2/9, Phường Long Châu, tỉnh Vĩnh Long"),
        ("297 Đường 14/9, P.5, TP Vĩnh Long", "297 Đường 14/9, Phường Thanh Đức, tỉnh Vĩnh Long"),
        ("42-44 Phạm Thái Bường, P3, TP Trà Vinh", "42–44 Phạm Thái Bường, Phường Trà Vinh, tỉnh Vĩnh Long"),
        ("44 Phạm Thái Bường, TP. Trà Vinh", "44 Phạm Thái Bường, Phường Trà Vinh, tỉnh Vĩnh Long"),
        ("xã Mỹ Hòa, TX Bình Minh, Vĩnh Long", "Phường Cái Vồn, tỉnh Vĩnh Long (xã Mỹ Hòa, TX. Bình Minh trước 7-2025)"),
        ("Chợ Châu Thành, thành phố Trà Vinh, tỉnh Vĩnh Long", "Chợ Châu Thành (Xã Châu Thành) và Phường Trà Vinh, tỉnh Vĩnh Long"),
        ("Chợ TP. Trà Vinh", "Chợ Trà Vinh (Phường Trà Vinh)"),
        ("chợ TP. Trà Vinh", "chợ Trà Vinh (Phường Trà Vinh)"),
        ("quán ven đường TP Trà Vinh", "quán ven đường Phường Trà Vinh"),
        ("Phường Long Châu thành phố Vĩnh Long", "Phường Long Châu, tỉnh Vĩnh Long"),
        ("Phường Phước Hậu thành phố Vĩnh Long", "Phường Phước Hậu, tỉnh Vĩnh Long"),
        ("cơ sở tín ngưỡng người Hoa tiêu biểu tại thành phố Vĩnh Long", "cơ sở tín ngưỡng người Hoa tiêu biểu tại Phường Long Châu, tỉnh Vĩnh Long"),
        ("cuộn đỏ phù sa chảy qua trung tâm TP Vĩnh Long", "chảy qua Phường Long Châu, tỉnh Vĩnh Long"),
        ("ven kênh rạch phù sa tại Phường Phước Hậu", "ven kênh rạch tại Phường Phước Hậu"),
        ("Bến đò An Bình (TP. Vĩnh Long)", "Bến phà An Bình (Phường Long Châu, tỉnh Vĩnh Long)"),
        ("từ trung tâm TP Vĩnh Long sang chỉ mất 5 phút", "từ Phường Long Châu, Vĩnh Long sang mất khoảng 5–10 phút"),
        ("Phà An Bình từ TP Vĩnh Long, ~15 phút", "Phà An Bình từ Phường Long Châu, ~5–10 phút"),
        ("phà từ TP Vĩnh Long ~5 phút", "phà từ Phường Long Châu ~5–10 phút"),
        ("cửa ngõ thành phố Vĩnh Long", "cửa ngõ Phường Tân Ngãi, tỉnh Vĩnh Long"),
        ("cách trung tâm TP. Vĩnh Long khoảng 40km", "cách trung tâm Phường Long Châu khoảng 40 km"),
        ("thuộc địa bàn TP. Vĩnh Long, vùng Long Hồ và vùng Mang Thít", "thuộc vùng Long Châu, Long Hồ và Mang Thít (tỉnh Vĩnh Long)"),
        ("các nhà hàng đặc sản TP Vĩnh Long", "các nhà hàng đặc sản khu vực Phường Long Châu, Vĩnh Long"),
        ("các quán ăn dân dã TP Vĩnh Long", "các quán ăn dân dã khu vực Phường Long Châu, Vĩnh Long"),
        ("Long Hồ, Mang Thít, Tam Bình, TP Vĩnh Long", "vùng Long Hồ, Mang Thít, Tam Bình và Long Châu (tỉnh Vĩnh Long)"),
        ("Châu Thành, Giồng Trôm, Chợ Lách, Mỏ Cày Bắc và TP. Bến Tre", "vùng Châu Thành, Giồng Trôm, Chợ Lách, Mỏ Cày Bắc và Phường Bến Tre"),
        ("Từ trung tâm thành phố Bến Tre đến Ba Tri mất khoảng 1,5–2 giờ đi xe; nên kết hợp tham quan làng nghề hoặc các điểm văn hóa trong huyện.",
         "Từ Phường Bến Tre đến khu vực Ba Tri mất khoảng 1,5–2 giờ đi xe; nên kết hợp tham quan làng nghề hoặc các điểm văn hóa lân cận."),
        ("Từ TP Trà Vinh đi khoảng 60 km về hướng đông nam", "Từ Phường Trà Vinh đi khoảng 60 km về hướng đông nam"),
        ("Cách TP Trà Vinh ~40 km về phía nam", "Cách Phường Trà Vinh ~40 km về phía nam"),
        ("3 km từ TP Trà Vinh", "3 km từ Phường Trà Vinh"),
        ("70 km từ TP Bến Tre, 156 km từ TP HCM", "70 km từ Phường Bến Tre, 156 km từ TP.HCM"),
        ("Hơn 30 km từ TP Vĩnh Long", "Hơn 30 km từ Phường Long Châu"),
        ("Hơn 10 km từ TP Bến Tre", "Hơn 10 km từ Phường Bến Tre"),
        ("~30 km từ TP Bến Tre", "~30 km từ Phường Bến Tre"),
        ("~80 km phía đông TP Bến Tre", "~80 km phía đông Phường Bến Tre"),
        ("~70 km từ TP Trà Vinh, 8 km từ TX Duyên Hải", "~70 km từ Phường Trà Vinh, 8 km từ Phường Duyên Hải"),
        ("Địa điểm cách trung tâm thành phố Trà Vinh chỉ 4km", "Địa điểm cách Phường Trà Vinh khoảng 5 km"),
        ("Quýt đường huyện Càng Long đạt VietGAP", "Quýt đường vùng Càng Long (cũ) đạt VietGAP"),
    ]
    for old, new in replacements:
        out = out.replace(old, new)
    return out


def _patch_value_recursive(value: Any) -> Any:
    if isinstance(value, str):
        return _clean_text_admin_units(value)
    if isinstance(value, list):
        return [_patch_value_recursive(v) for v in value]
    if isinstance(value, dict):
        return {k: _patch_value_recursive(v) for k, v in value.items()}
    return value


SKIP_ATTR_KEYS = frozenset({
    "former_district",
    "merged_from",
    "administrative_history",
    "source_citations",
    "image_source",
    "image_license",
    "image_author",
})

DESC_ADMIN_REPLACEMENTS: dict[str, tuple[str, str]] = {
    "p-hoa-thuan": ("gộp Phường 5 (TP Trà Vinh) và xã Hòa Thuận", "gộp Phường 5 (TP. Trà Vinh cũ) và xã Hòa Thuận"),
    "p-thanh-duc": ("gộp Phường 5 (TP Vĩnh Long) và xã Thanh Đức", "gộp Phường 5 (TP. Vĩnh Long cũ) và xã Thanh Đức"),
    "chua-ong": ("thuộc phường 5, TP Vĩnh Long)", "thuộc phường 5, TP. Vĩnh Long cũ)"),
    "den-tho-chu-tich-ho-chi-minh-long-duc": ("xã Long Đức, TP Trà Vinh)", "xã Long Đức, TP. Trà Vinh cũ)"),
    "lang-nghe-dan-non-la-an-hiep": ("## Ghi nhận thực địa và phạm vi tư liệu công khai", "## Ghi nhận và phạm vi tư liệu công khai"),
}


def _strip_synthetic_ward_phones(row: dict[str, Any], attrs: dict[str, Any]) -> bool:
    if row["type"] != "place" or row["id"] == "vinh-long":
        return False
    admin_code = str(attrs.get("admin_code") or "")
    removed = False
    for key in ("police_phone", "health_phone"):
        if _is_synthetic_ward_phone(attrs.get(key), admin_code):
            attrs.pop(key, None)
            removed = True
    ec = attrs.get("emergency_contacts")
    if isinstance(ec, dict):
        for lane in ("police", "medical"):
            entry = ec.get(lane)
            if isinstance(entry, dict) and _is_synthetic_ward_phone(entry.get("phone"), admin_code):
                ec.pop(lane, None)
                removed = True
        if not ec or list(ec.keys()) == ["tourism_helpline"]:
            attrs.pop("emergency_contacts", None)
    return removed


def _patch_event_entity(eid: str, attrs: dict[str, Any], summary: str) -> tuple[str, bool]:
    if eid == "le-hoi-cung-bien-my-long":
        attrs["date_start"] = "2026-06-24"
        attrs["date_end"] = "2026-06-26"
        attrs["lunar_date"] = "10–12 tháng 5 âm lịch"
        return summary, True
    if eid == "sen-dolta":
        attrs["date_start"] = "2026-10-08"
        attrs["date_end"] = "2026-10-10"
        attrs["lunar_date"] = "28 tháng 8 – 1 tháng 9 âm lịch (tháng 8 thiếu 29 ngày; mùng 1/9 AL rơi vào 10/10/2026)"
        return summary, True
    if eid == "le-chol-chhnam-thmay":
        attrs["date_start"] = "2026-04-14"
        attrs["date_end"] = "2026-04-16"
        attrs["best_time"] = "14–16 tháng 4 dương lịch (13–16/4 vào năm nhuận)"
        attrs["lunar_date"] = "14–16 tháng 4 dương lịch (năm không nhuận; theo lịch cổ truyền Khmer)"
        attrs["hours"] = "Diễn ra trong 3 ngày (14–16 tháng 4 dương lịch vào năm không nhuận; 13–16/4 vào năm nhuận)"
        attrs["peak_event"] = "Lễ Chôl Chnăm Thmây (Tết Khmer) 14–16/4 dương lịch, rước đại lịch và nghi thức tắm Phật"
        attrs["seasonal_note"] = "Đã kết thúc mùa lễ hội 2026 — Đón chờ mùa hội 2027 theo lịch cổ truyền Khmer (giữa tháng 4 dương lịch)."
        summary = summary.replace("13–15/4", "14–16/4 (13–16/4 vào năm nhuận)")
        if isinstance(attrs.get("cultural_notes"), str):
            attrs["cultural_notes"] = attrs["cultural_notes"].replace(
                "trong 3 ngày cố định từ 13 đến 16 tháng 4 dương lịch",
                "trong 3 ngày từ 14 đến 16 tháng 4 dương lịch (4 ngày từ 13 đến 16/4 vào năm nhuận)",
            )
        return summary, True
    return summary, False


def _patch_contradictions(eid: str, attrs: dict[str, Any], desc: str) -> tuple[str, bool]:
    if eid == "vinh-long" and attrs.get("capital") == "TP Vĩnh Long":
        attrs["capital"] = "Phường Long Châu"
        return desc, True
    if eid == "cay-goi-nuoc-di-san-ben-tre":
        attrs["species"] = "Aglaia aquatica Pierre (Meliaceae)"
        return desc.replace("Thông số đo đạc thực địa ghi nhận", "Thông số đo đạc tại chỗ ghi nhận"), True
    return desc, False


def _clean_entity_attrs(attrs: dict[str, Any]) -> bool:
    cleaned = False
    for k in list(attrs.keys()):
        if k in SKIP_ATTR_KEYS:
            continue
        new_v = _patch_value_recursive(attrs[k])
        if new_v != attrs[k]:
            attrs[k] = new_v
            cleaned = True
    return cleaned


def _patch_single_entity(row: dict[str, Any], stats: dict[str, int]) -> dict[str, Any] | None:
    eid = row["id"]
    attrs = json.loads(row["attributes"] or "{}")
    orig_attrs = json.dumps(attrs, ensure_ascii=False, sort_keys=True)
    summary = row["summary"] or ""
    desc = row["description"] or ""
    orig_summary, orig_desc = summary, desc

    stats["wards_synthetic_phones_removed"] += int(_strip_synthetic_ward_phones(row, attrs))
    summary, event_fixed = _patch_event_entity(eid, attrs, summary)
    stats["events_lunar_fixed"] += int(event_fixed)
    desc, contra_fixed = _patch_contradictions(eid, attrs, desc)
    stats["contradictions_fixed"] += int(contra_fixed)
    if eid in DESC_ADMIN_REPLACEMENTS:
        old_s, new_s = DESC_ADMIN_REPLACEMENTS[eid]
        desc = desc.replace(old_s, new_s)
    stats["attrs_admin_cleaned"] += int(_clean_entity_attrs(attrs))
    stats["descriptions_cleaned"] += int(desc != orig_desc)
    changed = (
        json.dumps(attrs, ensure_ascii=False, sort_keys=True) != orig_attrs
        or summary != orig_summary
        or desc != orig_desc
    )
    return {"summary": summary, "description": desc, "attributes": attrs} if changed else None


def _patch_entities(all_rows: list[dict[str, Any]]) -> dict[str, Any]:
    updates: dict[str, dict[str, Any]] = {}
    stats = {
        "wards_synthetic_phones_removed": 0,
        "events_lunar_fixed": 0,
        "attrs_admin_cleaned": 0,
        "descriptions_cleaned": 0,
        "contradictions_fixed": 0,
    }
    for row in all_rows:
        upd = _patch_single_entity(row, stats)
        if upd is not None:
            updates[row["id"]] = upd
    return {"updates": updates, "stats": stats}


def sync_hashes() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"]["dataJsonSha256"] = hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    cfg["dataHashes"]["dbSha256"] = hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", json.dumps(cfg["dataHashes"], indent=2))


def apply_wave42(dry_run: bool) -> dict[str, Any]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    all_rows = [dict(r) for r in conn.execute("SELECT * FROM entities")]

    plan = _patch_entities(all_rows)
    updates: dict[str, dict[str, Any]] = plan["updates"]
    stats: dict[str, int] = plan["stats"]
    stats["total_entities_changed"] = len(updates)

    if dry_run:
        print("DRY RUN Wave 42 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
        conn.close()
        return stats

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with conn:
        for eid, upd in updates.items():
            conn.execute(
                "UPDATE entities SET summary = ?, description = ?, attributes = ?, updatedAt = ? WHERE id = ?",
                (
                    upd["summary"],
                    upd["description"],
                    json.dumps(upd["attributes"], ensure_ascii=False),
                    now_iso,
                    eid,
                ),
            )
        ensure_schema_sqlite(conn)
        for row in conn.execute("SELECT id, type, attributes FROM entities"):
            sync_entity_details(conn, False, row["id"], row["type"], json.loads(row["attributes"] or "{}"))
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")

    conn.close()
    print("APPLIED Wave 42 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Wave 42 data accuracy & GEO hygiene script")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying SQLite")
    parser.add_argument("--apply", action="store_true", help="Apply Wave 42 changes to SQLite")
    parser.add_argument("--sync-hashes", action="store_true", help="Sync dataHashes in config/province.config.json")
    args = parser.parse_args()

    if args.sync_hashes:
        sync_hashes()
        return
    if not args.dry_run and not args.apply:
        parser.error("Specify --dry-run, --apply, or --sync-hashes")
    apply_wave42(dry_run=not args.apply)


if __name__ == "__main__":
    main()
