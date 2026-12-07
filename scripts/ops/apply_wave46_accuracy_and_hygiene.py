#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 46 factual precision, ward alignment & attribute-level anti-AI-slop hygiene.

Fixes remaining defects missed by Wave 45:
1. Abolished district lists in attributes.waterway_access (`le-hoi-dom-long-neak-ta`,
   `mam-bo-hoc-prohok`).
2. Wrong-ward & unqualified pre-07/2025 ward references in image_caption:
   - `chua-bo-de`: "phường Bình Minh" -> "Phường Cái Vồn" (matches placeId `p-cai-von`).
   - `chua-ong-met-bodonisaraj`: "cổ tự Ông Mẹt, Phường 1." -> "chùa Ông Mẹt, Phường Trà Vinh (Phường 1 trước 07/2025)."
   - `khach-san-kim-chi-hoang-gia`: "phường 4" -> "Phường Phước Hậu (Phường 4 trước 07/2025)".
3. Misplaced Cồn Phụng / boat-safety responsible_tips on inland communal house `dinh-binh-phung`.
4. Remaining archaic "cổ tự", AI-slop "tuyệt đẹp", and non-botanical "bản địa" inside
   entity `attributes` and top-level `highlight` column (preserving official proper name
   "Hội Tông Cổ Tự" and botanical/genetic terms).
5. Rebuilds SQLite CTI detail tables + FTS5 and syncs dataHashes in `config/province.config.json`.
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

_WATERWAY_FIXES: dict[str, str] = {
    "le-hoi-dom-long-neak-ta": (
        "Xuồng ba lá hoặc đò máy rẽ vào các con rạch nhỏ dẫn tới các phum sóc Khmer "
        "thuộc các xã vùng Trà Vinh (tỉnh Vĩnh Long)."
    ),
    "mam-bo-hoc-prohok": (
        "Các cơ sở chế biến mắm truyền thống tại các xã, phường vùng Trà Vinh "
        "và ven biển Duyên Hải (tỉnh Vĩnh Long)."
    ),
}

_CAPTION_REPLACEMENTS: dict[str, list[tuple[str, str]]] = {
    "chua-bo-de": [
        ("Cổ tự Bồ Đề", "Chùa Bồ Đề"),
        ("phường Bình Minh", "Phường Cái Vồn"),
    ],
    "chua-ong-met-bodonisaraj": [
        ("tại cổ tự Ông Mẹt, Phường 1.", "tại chùa Ông Mẹt, Phường Trà Vinh (Phường 1 trước 07/2025)."),
    ],
    "khach-san-kim-chi-hoang-gia": [
        ("đường Phạm Thái Bường, phường 4,", "đường Phạm Thái Bường, Phường Phước Hậu (Phường 4 trước 07/2025),"),
    ],
    "chua-tien-chau-tien-chau-tu": [
        ("Ngôi cổ tự Tiên Châu", "Ngôi chùa cổ Tiên Châu"),
    ],
}

_HIGHLIGHT_FIXES: dict[str, str] = {
    "chua-ong-met-bodonisaraj": (
        "Chùa Khmer lâu đời nhất Trà Vinh, một trong ba đại tự cùng chùa Âng và chùa Hang, "
        "trụ sở Phật giáo Khmer hệ Mahanikay."
    ),
    "chua-bo-de": (
        "Chùa cổ giữa thế kỷ XIX ở xã Mỹ Hòa cũ, nơi thành lập Chi bộ Đảng đầu tiên của xã năm 1936 "
        "và xếp hạng Di tích cấp tỉnh theo QĐ 970/QĐ-UBT (17/4/2003)."
    ),
    "chua-o-mich-ratanadiparamkoskeo": (
        "Chùa Khmer thế kỷ XVI tại ấp Ô Mịch, xã Cầu Kè, căn cứ cách mạng và trung tâm sinh hoạt "
        "văn hóa cộng đồng Khmer."
    ),
}

_DINH_BINH_PHUNG_TIPS: list[str] = [
    "Trang phục và ứng xử: Mặc trang phục gọn gàng, lịch sự; giữ trật tự khi vào khu vực thờ tự và dâng hương.",
    "Bảo tồn di tích: Không tự ý tác động lên hiện vật, bia đá, câu đối cổ; giữ vệ sinh chung trong khuôn viên đình.",
]

_FIELD_TEXT_SUBS: dict[str, list[tuple[str, str, str]]] = {
    "chua-hoi-tong-ben-tre": [
        ("key_facts", "Ngôi cổ tự Phật giáo Bắc tông", "Ngôi chùa cổ Phật giáo Bắc tông"),
    ],
    "chua-tien-chau-tien-chau-tu": [
        ("key_facts", "Ngôi cổ tự lâu năm trên cù lao An Bình", "Ngôi chùa cổ trên cù lao An Bình"),
    ],
    "banh-u-da-loc": [
        ("culinary_secrets", "màu xanh cẩm thạch tuyệt đẹp.", "màu xanh cẩm thạch trong mướt."),
    ],
    "resort-ben-tre-riverside": [
        ("key_facts", "Hồ bơi vô cực tràn bờ tuyệt đẹp nhìn thẳng", "Hồ bơi tràn bờ nhìn thẳng"),
    ],
    "dong-muoi-bao-thanh": [
        ("travel_tips", "hướng dẫn bản địa", "người hướng dẫn địa phương"),
    ],
    "con-chim": [
        ("admission", "hướng dẫn viên bản địa", "hướng dẫn viên địa phương"),
    ],
    "maison-du-pays-de-ben-tre": [
        ("cultural_notes", "kiến trúc sinh thái bản địa", "kiến trúc sinh thái địa phương"),
    ],
    "vung-di-san-duong-dai-mang-thit-vuong-quoc-lo-gach": [
        ("cultural_notes", "đời sống cư dân bản địa.", "đời sống cư dân địa phương."),
    ],
}

EntityState = dict[str, tuple[dict[str, Any], str | None]]


def _ensure_state(all_rows: dict[str, dict[str, Any]], updates: EntityState, eid: str) -> tuple[dict[str, Any], str | None]:
    if eid not in updates:
        row = all_rows[eid]
        updates[eid] = (json.loads(row["attributes"] or "{}"), row["highlight"])
    return updates[eid]


def _patch_waterway_and_captions(all_rows: dict[str, dict[str, Any]], updates: EntityState, stats: dict[str, int]) -> None:
    for eid, new_val in _WATERWAY_FIXES.items():
        if eid in all_rows:
            attrs, hl = _ensure_state(all_rows, updates, eid)
            if attrs.get("waterway_access") != new_val:
                attrs["waterway_access"] = new_val
                updates[eid] = (attrs, hl)
                stats["waterway_cleaned"] += 1

    for eid, pairs in _CAPTION_REPLACEMENTS.items():
        if eid not in all_rows:
            continue
        attrs, hl = _ensure_state(all_rows, updates, eid)
        cap = attrs.get("image_caption")
        if not isinstance(cap, str):
            continue
        new_cap = cap
        for old, new in pairs:
            new_cap = new_cap.replace(old, new)
        if new_cap != cap:
            attrs["image_caption"] = new_cap
            updates[eid] = (attrs, hl)
            stats["ward_caption_fixed"] += 1


def _patch_tips_and_highlights(all_rows: dict[str, dict[str, Any]], updates: EntityState, stats: dict[str, int]) -> None:
    if "dinh-binh-phung" in all_rows:
        attrs, hl = _ensure_state(all_rows, updates, "dinh-binh-phung")
        if attrs.get("responsible_tips") != _DINH_BINH_PHUNG_TIPS:
            attrs["responsible_tips"] = list(_DINH_BINH_PHUNG_TIPS)
            updates["dinh-binh-phung"] = (attrs, hl)
            stats["misplaced_tips_fixed"] += 1

    for eid, new_hl in _HIGHLIGHT_FIXES.items():
        if eid not in all_rows:
            continue
        attrs, hl = _ensure_state(all_rows, updates, eid)
        if attrs.get("highlight") != new_hl or hl != new_hl:
            attrs["highlight"] = new_hl
            updates[eid] = (attrs, new_hl)
            stats["attr_prose_cleaned"] += 1


def _replace_in_attr(attrs: dict[str, Any], key: str, old: str, new: str) -> bool:
    val = attrs.get(key)
    if isinstance(val, str) and old in val:
        attrs[key] = val.replace(old, new)
        return True
    if isinstance(val, list):
        new_list = [x.replace(old, new) if isinstance(x, str) else x for x in val]
        if new_list != val:
            attrs[key] = new_list
            return True
    return False


def _patch_attr_text_subs(all_rows: dict[str, dict[str, Any]], updates: EntityState, stats: dict[str, int]) -> None:
    for eid, rules in _FIELD_TEXT_SUBS.items():
        if eid not in all_rows:
            continue
        attrs, hl = _ensure_state(all_rows, updates, eid)
        if any(_replace_in_attr(attrs, key, old, new) for key, old, new in rules):
            updates[eid] = (attrs, hl)
            stats["attr_prose_cleaned"] += 1


def _apply_attr_patches(all_rows: dict[str, dict[str, Any]]) -> tuple[EntityState, dict[str, int]]:
    updates: EntityState = {}
    stats = {
        "waterway_cleaned": 0,
        "ward_caption_fixed": 0,
        "misplaced_tips_fixed": 0,
        "attr_prose_cleaned": 0,
    }
    _patch_waterway_and_captions(all_rows, updates, stats)
    _patch_tips_and_highlights(all_rows, updates, stats)
    _patch_attr_text_subs(all_rows, updates, stats)

    final_updates: EntityState = {
        eid: (attrs, hl)
        for eid, (attrs, hl) in updates.items()
        if attrs != json.loads(all_rows[eid]["attributes"] or "{}") or hl != all_rows[eid]["highlight"]
    }
    return final_updates, stats


def sync_hashes() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"]["dataJsonSha256"] = hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    cfg["dataHashes"]["dbSha256"] = hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", json.dumps(cfg["dataHashes"], indent=2))


def apply_wave46(dry_run: bool) -> dict[str, Any]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    all_rows = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}

    updates, stats = _apply_attr_patches(all_rows)
    stats["total_entities_changed"] = len(updates)

    if dry_run:
        print("DRY RUN Wave 46 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
        print("Entities to update:", sorted(updates.keys()))
        conn.close()
        return stats

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with conn:
        for eid, (attrs, hl) in updates.items():
            conn.execute(
                "UPDATE entities SET attributes = ?, highlight = ?, updatedAt = ? WHERE id = ?",
                (json.dumps(attrs, ensure_ascii=False), hl, now_iso, eid),
            )
        ensure_schema_sqlite(conn)
        for row in conn.execute("SELECT id, type, attributes FROM entities"):
            sync_entity_details(conn, False, row["id"], row["type"], json.loads(row["attributes"] or "{}"))
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")

    conn.close()
    print("APPLIED Wave 46 stats:", json.dumps(stats, ensure_ascii=False, indent=2))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Wave 46 factual & attribute-level prose hygiene fixes")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--sync-hashes", action="store_true")
    args = parser.parse_args()
    if args.sync_hashes:
        sync_hashes()
        return
    if not args.dry_run and not args.apply:
        parser.error("Specify --dry-run, --apply, or --sync-hashes")
    apply_wave46(dry_run=not args.apply)


if __name__ == "__main__":
    main()
