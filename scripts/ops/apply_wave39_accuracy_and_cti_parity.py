#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 39: Multi-source ward/GPS/factual accuracy + 100% SQLite CTI detail-table parity.

Cross-checked against:
  - Nghị quyết 1687/NQ-UBTVQH15 via vi.wikipedia.org (Đông Hải, Cái Vồn, Tam Ngãi, Trà Côn, Cù lao Minh)
  - OpenStreetMap Nominatim reverse/forward geocoding & Photon POI search
  - `agent/entity_details.py` canonical CTI schema (`sync_entity_details`)

Fixes:
  1. 8 verified ward/placeId/legacyArea corrections + synced `located_in` edges
  2. 22 verified cross-river / wrong-ward / same-venue coordinate alignments
  3. 30+ entities with verified spelling/factual errors (`Kênh Thầy Kay` -> `Kênh Thầy Cai`,
     misplaced `Dệt chiếu Cà Hôn` / `Chùa Ô Mịch` / `Bánh tét Trà Cuôn` / `Sầu riêng Cái Mơn`
     in `terroir_anchors`, nested `((` regex artifacts, abolished `TX Bình Minh` in summary)
  4. Full dual-write sync (`sync_entity_details`) across ALL 541 entities so all 9 SQLite CTI
     tables and 8 universal columns match `entities.attributes` with 0 drift.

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


def _replace_many(text: str | None, pairs: list[tuple[str, str]]) -> str | None:
    if not isinstance(text, str):
        return text
    out = text
    for old, new in pairs:
        out = out.replace(old, new)
    return out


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
    return out


def _build_patches(places_coords: dict[str, list[float]]) -> dict[str, dict[str, Any]]:
    patches: dict[str, dict[str, Any]] = {}

    def patch(eid: str) -> dict[str, Any]:
        return patches.setdefault(eid, {})

    def set_attr(eid: str, **kwargs: Any) -> None:
        patch(eid).setdefault("attrs", {}).update(kwargs)

    def add_text_replace(eid: str, field: str, old: str, new: str) -> None:
        patch(eid).setdefault("text_replaces", []).append((field, old, new))

    # ── Group A: Verified ward / placeId / legacyArea fixes ────────────────────────
    # 1. Lễ hội Cầu Ngư (Ấp Động Cao): Xã Đông Hải (giữ nguyên NQ 1687), NOT Phường Duyên Hải / Xã Ngũ Lạc
    patch("le-hoi-cau-ngu")["placeId"] = "xa-dong-hai"
    patch("le-hoi-cau-ngu")["coordinates"] = places_coords["xa-dong-hai"]
    set_attr(
        "le-hoi-cau-ngu",
        address="Ấp Động Cao, Xã Đông Hải, tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )
    add_text_replace(
        "le-hoi-cau-ngu",
        "description",
        "ven biển Ba Động – ấp Động Cao, phường Duyên Hải, tỉnh Vĩnh Long",
        "ven biển vùng Duyên Hải – ấp Động Cao, Xã Đông Hải, tỉnh Vĩnh Long",
    )

    # 2. Làng nghề tàu hũ ky Mỹ Hòa: Ấp Mỹ Khánh 1 (xã Mỹ Hòa cũ -> Phường Cái Vồn, NOT Phường Bình Minh)
    patch("lang-nghe-tau-hu-ky-my-hoa")["placeId"] = "p-cai-von"
    set_attr("lang-nghe-tau-hu-ky-my-hoa", address="Ấp Mỹ Khánh 1, Phường Cái Vồn, tỉnh Vĩnh Long")
    add_text_replace(
        "lang-nghe-tau-hu-ky-my-hoa",
        "description",
        "Ấp Mỹ Khánh 1, Phường Bình Minh",
        "Ấp Mỹ Khánh 1, Phường Cái Vồn",
    )

    # 3. Chợ Cái Vồn: Nominatim & Wikipedia confirm Phường Cái Vồn (desc already stated Phường Cái Vồn)
    patch("cho-cai-von")["placeId"] = "p-cai-von"
    set_attr("cho-cai-von", address="Khu vực Cái Vồn, Phường Cái Vồn, tỉnh Vĩnh Long")
    add_text_replace(
        "cho-cai-von",
        "summary",
        "thuộc phường Cái Vồn, TX Bình Minh, Vĩnh Long",
        "thuộc Phường Cái Vồn, tỉnh Vĩnh Long",
    )

    # 4. Đình Thần Mỹ Thuận (Đình Cái Vồn): Phường Cái Vồn + fix garbled "(trước thuộc TX Bình Minh, nay thuộc TP Vĩnh Long (trước 7-2025))"
    patch("dinh-cai-von")["placeId"] = "p-cai-von"
    set_attr("dinh-cai-von", address="Khóm 1, Phường Cái Vồn, tỉnh Vĩnh Long")
    add_text_replace(
        "dinh-cai-von",
        "description",
        "phường Cái Vồn (trước thuộc TX Bình Minh, nay thuộc TP Vĩnh Long (trước 7-2025))",
        "Phường Cái Vồn, tỉnh Vĩnh Long (thuộc TX Bình Minh trước 7-2025)",
    )

    # 5. Đình Long Đức (08 Phạm Hồng Thái, Phường 3 cũ): Nominatim exact POI in Phường Trà Vinh, NOT Phường Long Đức
    patch("dinh-long-duc")["placeId"] = "p-tra-vinh"
    set_attr(
        "dinh-long-duc",
        address="08 Phạm Hồng Thái, Phường Trà Vinh (Phường 3 cũ), tỉnh Vĩnh Long",
    )

    # 6. Bảo tàng dừa sáp Trà Vinh (Vicosap, xã Thạnh Phú cũ): Google Maps coords reverse-geocode to Xã Tam Ngãi
    patch("bao-tang-dua-sap-tra-vinh")["placeId"] = "xa-tam-ngai"
    set_attr(
        "bao-tang-dua-sap-tra-vinh",
        address="Bảo tàng dừa sáp Trà Vinh (Vicosap), Xã Tam Ngãi (xã Thạnh Phú, Cầu Kè trước 7-2025), tỉnh Vĩnh Long",
    )
    add_text_replace(
        "bao-tang-dua-sap-tra-vinh",
        "description",
        "nằm tại xã Cầu Kè, tỉnh Vĩnh Long (vùng Cầu Kè cũ)",
        "nằm tại Xã Tam Ngãi, tỉnh Vĩnh Long (xã Thạnh Phú, vùng Cầu Kè cũ trước 7-2025)",
    )

    # 7. Múa Chằn: Wave 38 updated address to Ao Bà Om (Phường Nguyệt Hóa) but left placeId/coords at p-tra-vinh
    patch("mua-chan")["placeId"] = "p-nguyet-hoa"
    patch("mua-chan")["coordinates"] = places_coords["p-nguyet-hoa"]
    set_attr("mua-chan", coords_approximate=True, coords_source="place_centroid")

    # 8. Xã Trà Côn: merged 3 full Trà Ôn communes (Nhơn Bình, Trà Côn, Tân Mỹ) + sliver of Tam Bình -> legacyArea = Trà Ôn
    patch("xa-tra-con")["legacyArea"] = "Trà Ôn"

    # ── Group B: Verified cross-river / wrong-ward / same-venue coordinate fixes ──
    # 9. Cù lao Minh: old coords [9.8913, 106.4860] were in Xã Long Hòa, Trà Vinh (24.4 km across Cổ Chiên River)
    patch("cu-lao-minh")["coordinates"] = places_coords["p-mo-cay"]
    set_attr("cu-lao-minh", coords_approximate=True, coords_source="place_centroid")

    # 10. Chùa Ô Mịch: old coords [9.9240, 106.0122] were Cầu Ông Chùa in Xã Trà Ôn (10.3 km away)
    patch("chua-o-mich-ratanadiparamkoskeo")["coordinates"] = places_coords["xa-cau-ke"]
    set_attr("chua-o-mich-ratanadiparamkoskeo", coords_approximate=True, coords_source="place_centroid")

    # 11. Same-venue events pinned away from their exact venue coordinates
    patch("le-gio-phan-thanh-gian-tai-van-thanh-mieu")["coordinates"] = [10.242892, 105.98461]
    set_attr("le-gio-phan-thanh-gian-tai-van-thanh-mieu", coords_approximate=True, coords_source="venue_match")

    patch("le-hoi-nguyen-tieu")["coordinates"] = [10.255913, 105.976589]
    set_attr("le-hoi-nguyen-tieu", coords_approximate=True, coords_source="venue_match")

    # 12. Entities pinned to another ward's generic center coordinates (cross-river / 3–8 km off)
    wrong_center_entities = [
        ("buoi-da-xanh", "xa-cho-lach"),
        ("chua-quan-am-phuong-8", "p-tan-hanh"),
        ("chua-long-khanh", "p-thanh-duc"),
        ("chuot-dong-nuong", "p-thanh-duc"),
        ("ga-hap-ruou", "p-thanh-duc"),
        ("nghia-trung-mieu", "p-phuoc-hau"),
        ("lang-nghe-dan-non-la-tt-long-ho", "p-long-ho"),
        ("lang-mai-vang-phuoc-dinh", "p-long-ho"),
        ("hoc-nau-an-mien-tay", "xa-an-binh"),
        ("cau-ca-miet-vuon", "xa-an-binh"),
        ("canh-chua-ca-linh", "xa-an-binh"),
        ("nha-vuon-tu-hien", "xa-an-binh"),
        ("mam-chung-chuoi-dap", "xa-an-binh"),
        ("chom-chom-an-binh", "xa-an-binh"),
        ("mot-ngay-lam-nong-dan", "xa-an-binh"),
        ("vuon-trai-cay-6-tan", "xa-an-binh"),
        ("canh-dong-dieu-tra-vinh", "p-long-duc"),
        ("hoan-my-homestay", "p-long-duc"),
        ("duong-dua", "p-phu-tan"),
    ]
    for eid, target_pid in wrong_center_entities:
        patch(eid)["coordinates"] = places_coords[target_pid]
        set_attr(eid, coords_approximate=True, coords_source="place_centroid")

    # ── Group C: Verified spelling, terroir_anchors & nested-paren prose hygiene ──
    # 13. Nested double-parenthetical regex artifacts
    add_text_replace(
        "canh-dong-dieu-tra-vinh",
        "description",
        "Long Đức (TP Trà Vinh (trước 7-2025))",
        "Long Đức (TP Trà Vinh trước 7-2025)",
    )
    add_text_replace(
        "ca-lang-ho-nhung-giam",
        "description",
        "P.1, TP Vĩnh Long (trước 7-2025))",
        "P.1, TP Vĩnh Long trước 7-2025)",
    )
    add_text_replace(
        "tau-hu-ky-my-hoa",
        "summary",
        "(khu vực Bình Minh (trước 7-2025))",
        "(khu vực Bình Minh trước 7-2025)",
    )

    # 14. Fix "Kênh Thầy Kay" -> "Kênh Thầy Cai" across all 10 affected entities
    for eid in (
        "xa-binh-phuoc",
        "xa-cai-nhum",
        "xa-nhon-phu",
        "xa-tan-long-hoi",
        "vung-cam-sanh-tra-on",
        "lang-nghe-gom-do-mang-thit",
        "somo-farm-cuu-long",
        "lo-gach-mang-thit",
        "vung-di-san-duong-dai-mang-thit-vuong-quoc-lo-gach",
        "festival-gach-gom-do-kinh-te-xanh-tinh-vinh-long-vinh-long",
    ):
        patch(eid)["deep_replace"] = [
            ("Kênh Thầy Kay", "Kênh Thầy Cai"),
            ("kênh Thầy Kay", "kênh Thầy Cai"),
            ("kinh Thầy Kay", "kênh Thầy Cai"),
        ]

    # 15. Fix misplaced Trà Cú craft "Dệt chiếu Cà Hôn" on 7 Vũng Liêm wards -> "Làng dệt chiếu Cù lao Dài"
    for eid in (
        "p-vung-liem",
        "xa-hieu-phung",
        "xa-hieu-thanh",
        "xa-quoi-an",
        "xa-quoi-thien",
        "xa-trung-hiep",
        "xa-trung-ngai",
    ):
        patch(eid).setdefault("deep_replace", []).append(("Dệt chiếu Cà Hôn", "Làng dệt chiếu Cù lao Dài"))

    # 16. Fix spelling "Cà Hôn" -> "Cà Hom" in captions
    for eid in ("xa-an-truong", "xa-ham-giang"):
        patch(eid).setdefault("deep_replace", []).append(("Cà Hôn", "Cà Hom"))

    # 17. Fix factually misplaced terroir_anchors on Tiểu Cần, Càng Long, Châu Thành (BT), TP Vĩnh Long wards
    for eid in ("p-tieu-can", "p-hung-hoa", "p-tan-hoa", "p-tap-ngai"):
        patch(eid).setdefault("deep_replace", []).append(("Chùa Ô Mịch", "Mật hoa dừa Tiểu Cần (OCOP 5 sao)"))

    for eid in ("p-cang-long", "xa-an-truong", "xa-binh-phu", "xa-nhi-long", "xa-tan-an"):
        patch(eid).setdefault("deep_replace", []).append(("Bánh tét Trà Cuôn Càng Long", "Du lịch sinh thái Cồn Hô"))

    for eid in ("p-phu-tuc", "p-tien-thuy", "xa-giao-long", "xa-tan-phu"):
        patch(eid).setdefault("deep_replace", []).append(("Sầu riêng Cái Mơn", "Trái cây miệt vườn Tân Phú"))

    for eid in ("p-long-chau", "p-tan-ngai"):
        patch(eid).setdefault("deep_replace", []).append(("Khoai lang Bình Tân", "Kẹo thèo lèo & Bánh tét ba màu"))

    return patches


def _deep_replace_obj(obj: Any, pairs: list[tuple[str, str]]) -> Any:
    if isinstance(obj, str):
        return _replace_many(obj, pairs)
    if isinstance(obj, list):
        return [_deep_replace_obj(x, pairs) for x in obj]
    if isinstance(obj, dict):
        return {k: _deep_replace_obj(v, pairs) for k, v in obj.items()}
    return obj


def _apply_to_row(row: sqlite3.Row, spec: dict[str, Any], now_iso: str) -> dict[str, Any]:
    attrs = json.loads(row["attributes"] or "{}")
    summary = spec.get("summary", row["summary"])
    description = spec.get("description", row["description"])

    deep_pairs = spec.get("deep_replace", [])
    if deep_pairs:
        summary = _replace_many(summary, deep_pairs)
        description = _replace_many(description, deep_pairs)
        attrs = _deep_replace_obj(attrs, deep_pairs)

    for field, old, new in spec.get("text_replaces", []):
        if field == "summary":
            summary = _replace_many(summary, [(old, new)])
        elif field == "description":
            description = _replace_many(description, [(old, new)])
        elif field.startswith("attr:") and isinstance(attrs.get(field[5:]), str):
            ak = field[5:]
            attrs[ak] = _replace_many(attrs[ak], [(old, new)])

    for k, v in spec.get("attrs", {}).items():
        if v is None:
            attrs.pop(k, None)
        else:
            attrs[k] = v

    coordinates = json.dumps(spec["coordinates"], ensure_ascii=False) if "coordinates" in spec else row["coordinates"]
    season = json.dumps(spec["season"], ensure_ascii=False) if "season" in spec else row["season"]
    return {
        "id": row["id"],
        "type": row["type"],
        "summary": summary,
        "description": description,
        "placeId": spec.get("placeId", row["placeId"]),
        "old_placeId": row["placeId"],
        "area": spec.get("area", row["area"]),
        "legacyArea": spec.get("legacyArea", row["legacyArea"]),
        "coordinates": coordinates,
        "season": season,
        "attrs_dict": attrs,
        "attributes": json.dumps(attrs, ensure_ascii=False),
        "updatedAt": now_iso,
    }


def _rebuild_fts(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'entities_fts'").fetchone():
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")


def _write_updates_and_sync_all_cti(conn: sqlite3.Connection, updates: list[dict[str, Any]]) -> int:
    ensure_schema_sqlite(conn)
    for u in updates:
        conn.execute(
            """UPDATE entities SET
                summary = ?, description = ?, placeId = ?, area = ?, legacyArea = ?,
                coordinates = ?, season = ?, attributes = ?, updatedAt = ?
            WHERE id = ?""",
            (
                u["summary"], u["description"], u["placeId"], u["area"], u["legacyArea"],
                u["coordinates"], u["season"], u["attributes"], u["updatedAt"],
                u["id"],
            ),
        )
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

    # Clean "Thầy Kay" -> "Thầy Cai" in itineraries table as well
    for r in conn.execute("SELECT id, title, summary, stops FROM itineraries").fetchall():
        title = _replace_many(r["title"], [("Thầy Kay", "Thầy Cai")])
        summary = _replace_many(r["summary"], [("Thầy Kay", "Thầy Cai")])
        stops = _replace_many(r["stops"], [("Thầy Kay", "Thầy Cai")])
        if (title, summary, stops) != (r["title"], r["summary"], r["stops"]):
            conn.execute(
                "UPDATE itineraries SET title = ?, summary = ?, stops = ? WHERE id = ?",
                (title, summary, stops, r["id"]),
            )

    # Full CTI + universal column parity sync across ALL entities (eliminates all Wave 38 & historical drift)
    all_rows = conn.execute("SELECT id, type, attributes FROM entities").fetchall()
    for r in all_rows:
        attrs = json.loads(r["attributes"] or "{}")
        sync_entity_details(conn, False, r["id"], r["type"], attrs)

    _rebuild_fts(conn)
    conn.commit()
    return len(all_rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply Wave 39 accuracy fixes + full SQLite CTI parity sync.")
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

        print(f"Wave 39 plan: {len(updates)} entities to patch + full CTI detail-table sync across all 541 entities.")
        if args.dry_run or not args.apply:
            for u in updates:
                print(
                    f"  [DRY-RUN] {u['id']}: placeId={u['old_placeId']}->{u['placeId']} "
                    f"legacy={u['legacyArea']} coords={u['coordinates']}"
                )
            return 0

        synced = _write_updates_and_sync_all_cti(conn, updates)
        print(f"Applied Wave 39 patches to {len(updates)} entities, synced CTI/universal columns for {synced} entities, rebuilt FTS.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
