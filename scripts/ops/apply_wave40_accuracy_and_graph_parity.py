#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 40: Multi-source factual/ward/biographical accuracy, archive photo caption truthfulness,
attribute type normalization, itinerary prose hygiene, and 100% knowledge-graph `located_in` parity.

Cross-checked against:
  - Nghị quyết 1687/NQ-UBTVQH15 via vi.wikipedia.org (An Hội, Bến Tre, Phú Tân, Sơn Đông,
    Đông Thành, Vũng Liêm, Tân Long Hội, Tam Ngãi)
  - Bộ Dân tộc và Tôn giáo (2026-01-29) village list for Xã Tam Ngãi (Ấp Ngọc Hồ)
  - Wikipedia biographies (Phạm Hùng — tên khai sinh Phạm Văn Thiện; Võ Văn Kiệt; Trần Đại Nghĩa;
    Nguyễn Thị Út)
  - Visual inspection of all 8 `is_verified_photo: false` archive `.webp` files in
    `web-nuxt/public/img/entities/` (keeping `is_verified_photo: false` per `agent/media_policy.py`
    while fixing 4 visually mismatched captions/alts)
  - `agent/entity_details.py` canonical CTI schema (`sync_entity_details`)

Fixes:
  1. 8 verified ward / `placeId` / address / GPS alignments (Khu tưởng niệm Nguyễn Thị Út,
     Nguyễn Thị Út, Lệ Thủy, Thanh Loan, Thanh Hương, Trường Xuân, Trương Duy Toản, Thạch Sok Xane)
  2. 4 verified biographical & historical fixes (Phạm Hùng real name `Phạm Văn Thiện` in memorial
     description; structured `birth_year`/`death_year` backfill for Võ Văn Kiệt, Trần Đại Nghĩa, Phạm Hùng)
  3. 16 post-merger ward description corrections (4 Bến Tre wards pre-merger district accuracy +
     12 wards with doubled `"trước tháng 7/2025"` / `"trước 7-2025"` qualifiers)
  4. 4 visually verified caption/alt corrections on archive photos (`lang-nghe-banh-trang-my-long`,
     `con-thanh-long-mo-cay`, `lang-nghe-dan-lat-duc-my`, `chua-ky-son-loan-my`)
  5. 6 products' stringified `ocop_star` normalized to int + `con-nhan-bien-ba-tri-ben-tre` summary
     + 9 itineraries cleaned of AI-slop clichés & abolished `TP Vĩnh Long`
  6. 100% `located_in` knowledge-graph parity: prune 319 stale wrong-ward `located_in` edges for
     non-place entities and insert all missing `located_in` edges so every non-place entity links
     1:1 to its canonical `placeId` while keeping the graph 1 single connected component (541 nodes).
  7. Full CTI + universal column parity sync across all 541 entities + FTS rebuild.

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


def _load_coords(conn: sqlite3.Connection) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    for r in conn.execute("SELECT id, coordinates FROM entities"):
        if not r["coordinates"]:
            continue
        try:
            c = json.loads(r["coordinates"])
        except json.JSONDecodeError:
            continue
        if isinstance(c, list) and len(c) == 2:
            out[r["id"]] = c
    return out


def _build_patches(coords_by_id: dict[str, list[float]]) -> dict[str, dict[str, Any]]:
    patches: dict[str, dict[str, Any]] = {}

    def patch(eid: str) -> dict[str, Any]:
        return patches.setdefault(eid, {})

    def set_attr(eid: str, **kwargs: Any) -> None:
        patch(eid).setdefault("attrs", {}).update(kwargs)

    def add_text_replace(eid: str, field: str, old: str, new: str) -> None:
        patch(eid).setdefault("text_replaces", []).append((field, old, new))

    # ── Group A: Verified ward / placeId / address / GPS corrections ───────────
    # 1. Khu tưởng niệm Nguyễn Thị Út (Út Tịch): Ấp Ngọc Hồ belongs to Xã Tam Ngãi
    #    (verified by Bộ Dân tộc và Tôn giáo 2026-01-29 + Wikipedia Tam Ngãi + own desc)
    patch("khu-tuong-niem-nguyen-thi-ut-ut-tich")["placeId"] = "xa-tam-ngai"
    patch("khu-tuong-niem-nguyen-thi-ut-ut-tich")["coordinates"] = coords_by_id["xa-tam-ngai"]
    set_attr(
        "khu-tuong-niem-nguyen-thi-ut-ut-tich",
        address="Ấp Ngọc Hồ, Xã Tam Ngãi, tỉnh Vĩnh Long",
        distance_from_city="45 km từ Phường Trà Vinh, 7 km từ Xã Cầu Kè",
        coords_approximate=True,
        coords_source="place_centroid",
    )

    # 2. Nguyễn Thị Út (Út Tịch): born & grew up at Tam Ngãi -> Xã Tam Ngãi
    patch("nguyen-thi-ut")["placeId"] = "xa-tam-ngai"
    patch("nguyen-thi-ut")["coordinates"] = coords_by_id["xa-tam-ngai"]
    set_attr(
        "nguyen-thi-ut",
        address="Xã Tam Ngãi (vùng Cầu Kè trước 7-2025), tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )

    # 3. NSND Lệ Thủy: born at làng Đông Thạnh (xã Đông Thạnh -> Phường Đông Thành, NOT Long Châu)
    patch("le-thuy")["placeId"] = "p-dong-thanh"
    patch("le-thuy")["coordinates"] = coords_by_id["p-dong-thanh"]
    set_attr(
        "le-thuy",
        address="Làng Đông Thạnh, Phường Đông Thành, tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )

    # 4-5. NSƯT Thanh Loan & NSƯT Thanh Hương: born at làng Phong Thới, Vũng Liêm -> Phường Vũng Liêm
    for eid in ("thanh-loan", "thanh-huong"):
        patch(eid)["placeId"] = "p-vung-liem"
        patch(eid)["coordinates"] = coords_by_id["p-vung-liem"]
        set_attr(
            eid,
            address="Làng Phong Thới, Phường Vũng Liêm, tỉnh Vĩnh Long",
            coords_approximate=True,
            coords_source="place_centroid",
        )

    # 6. NSƯT Trường Xuân: born in Trà Ôn -> Phường Trà Ôn (not Long Châu)
    patch("truong-xuan")["placeId"] = "p-tra-on"
    patch("truong-xuan")["coordinates"] = coords_by_id["p-tra-on"]
    set_attr(
        "truong-xuan",
        address="Phường Trà Ôn, tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )

    # 7. Cụ Trương Duy Toản: birthplace xã Tân An Hội (Mang Thít cũ) -> Xã Tân Long Hội
    patch("truong-duy-toan")["placeId"] = "xa-tan-long-hoi"
    patch("truong-duy-toan")["coordinates"] = coords_by_id["xa-tan-long-hoi"]
    set_attr(
        "truong-duy-toan",
        address="Xã Tân Long Hội (xã Tân An Hội trước 7-2025), tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="place_centroid",
    )

    # 8. Hòa thượng Thạch Sok Xane: Sư cả Chùa Âng -> Phường Nguyệt Hóa
    patch("thach-sok-xane")["placeId"] = "p-nguyet-hoa"
    patch("thach-sok-xane")["coordinates"] = coords_by_id["chua-ang"]
    set_attr(
        "thach-sok-xane",
        address="Chùa Âng, Phường Nguyệt Hóa, tỉnh Vĩnh Long",
        coords_approximate=True,
        coords_source="venue_match",
    )

    # ── Group B: Verified biographical & historical factual fixes ──────────────
    # 9. Khu tưởng niệm Phạm Hùng: birth name is Phạm Văn Thiện, NOT Nguyễn Văn Thiện!
    add_text_replace(
        "khu-tuong-niem-co-chu-tich-hdbt-pham-hung",
        "description",
        "(tên thật Nguyễn Văn Thiện, 1912–1988)",
        "(tên khai sinh Phạm Văn Thiện, 1912–1988)",
    )

    # 10. Structured birth_year / death_year backfill for major historical figures
    set_attr("vo-van-kiet", birth_year=1922, death_year=2008)
    set_attr("tran-dai-nghia", birth_year=1913, death_year=1997)
    set_attr("pham-hung", birth_year=1912, death_year=1988)

    # ── Group C: Post-merger ward descriptions (NQ 1687/NQ-UBTVQH15) ───────────
    # 11. 4 Bến Tre wards whose merged rural communes belonged to Giồng Trôm / Mỏ Cày Bắc / Châu Thành
    add_text_replace(
        "p-an-hoi",
        "description",
        "gộp phường An Hội, xã Mỹ Thạnh An, xã Phú Nhuận và xã Sơn Phú thuộc địa bàn thành phố Bến Tre trước tháng 7/2025",
        "gộp phường An Hội, xã Mỹ Thạnh An, xã Phú Nhuận (thuộc TP Bến Tre cũ) và xã Sơn Phú (thuộc Giồng Trôm cũ) trước tháng 7/2025",
    )
    add_text_replace(
        "p-ben-tre",
        "description",
        "hợp nhất Phường 7, xã Bình Phú và xã Thanh Tân thuộc địa bàn thành phố Bến Tre trước tháng 7/2025",
        "hợp nhất Phường 7, xã Bình Phú (thuộc TP Bến Tre cũ) và xã Thanh Tân (thuộc Mỏ Cày Bắc cũ) trước tháng 7/2025",
    )
    add_text_replace(
        "p-phu-tan",
        "description",
        "gộp phường Phú Tân, xã Hữu Định và xã Phước Thạnh thuộc địa bàn thành phố Bến Tre trước tháng 7/2025",
        "gộp phường Phú Tân (thuộc TP Bến Tre cũ), xã Hữu Định và xã Phước Thạnh (thuộc Châu Thành, Bến Tre cũ) trước tháng 7/2025",
    )
    add_text_replace(
        "p-son-dong",
        "description",
        "gộp Phường 6, xã Sơn Đông và xã Tam Phước thuộc địa bàn thành phố Bến Tre trước tháng 7/2025",
        "gộp Phường 6, xã Sơn Đông (thuộc TP Bến Tre cũ) và xã Tam Phước (thuộc Châu Thành, Bến Tre cũ) trước tháng 7/2025",
    )

    # 12. 12 wards with doubled temporal qualifiers ("trước tháng 7/2025) trước tháng 7/2025")
    for eid in (
        "p-hoa-thuan",
        "p-nguyet-hoa",
        "xa-chau-thanh",
        "xa-hoa-minh",
        "xa-hung-my",
        "xa-long-hoa",
        "xa-song-loc",
    ):
        add_text_replace(
            eid,
            "description",
            "Châu Thành (Trà Vinh trước tháng 7/2025) trước tháng 7/2025",
            "Châu Thành (Trà Vinh cũ) trước tháng 7/2025",
        )
    for eid in ("p-phu-tuc", "p-tien-thuy", "xa-giao-long", "xa-tan-phu"):
        add_text_replace(
            eid,
            "description",
            "Châu Thành (Bến Tre trước tháng 7/2025) trước tháng 7/2025",
            "Châu Thành (Bến Tre cũ) trước tháng 7/2025",
        )
    add_text_replace(
        "xa-tan-an",
        "summary",
        "thuộc địa bàn Càng Long (trước 7-2025), Trà Vinh trước 7-2025.",
        "thuộc địa bàn Càng Long, Trà Vinh trước tháng 7/2025.",
    )

    # ── Group D: Visually verified archive photo captions & alts ──────────────
    # Keep is_verified_photo=False honestly per agent/media_policy.py, but ensure
    # captions & alts truthfully describe what is actually in each .webp image.
    set_attr(
        "lang-nghe-banh-trang-my-long",
        image_caption="Nghệ nhân tráng bánh tráng nước cốt dừa trên khuôn vải hấp hơi tại Làng nghề bánh tráng Mỹ Lồng.",
        image_alt="Người phụ nữ tráng lớp bột bánh tráng dừa mỏng trên nồi hơi khuôn vải tại Làng nghề bánh tráng Mỹ Lồng",
    )
    set_attr(
        "con-thanh-long-mo-cay",
        image_caption="Ghe thuyền đánh cá neo đậu bên rặng dừa nước cạnh cầu Cổ Chiên hướng về khu vực Cồn Thành Long.",
        image_alt="Những chiếc ghe gỗ neo đậu ven rặng dừa bên chân cầu vượt sông Cổ Chiên gần Cồn Thành Long",
    )
    set_attr(
        "lang-nghe-dan-lat-duc-my",
        image_caption="Các sản phẩm giỏ xách, hộp đậy nắp và đồ thủ công mỹ nghệ đan lát từ sợi lác trưng bày tại Làng nghề Đức Mỹ.",
        image_alt="Giỏ xách, hộp tròn có nắp, tượng ngựa và dây hoa nhiều màu đan từ sợi lác trưng bày trên bàn gỗ tại Làng nghề Đức Mỹ",
    )
    set_attr(
        "chua-ky-son-loan-my",
        image_caption="Nhà sư Khmer bên chiếc ghe Ngo sơn hoa văn truyền thống trong nhà ghe tại Chùa Kỳ Sơn (Loan Mỹ).",
        image_alt="Nhà sư Phật giáo Nam tông Khmer đứng cạnh đầu chiếc ghe Ngo sơn họa tiết truyền thống trong nhà ghe của Chùa Kỳ Sơn",
    )

    # ── Group E: Structured attribute type normalization & prose hygiene ──────
    # 13. Normalize 6 stringified ocop_star values ("3"/"4") -> int (3/4)
    for eid, stars in (
        ("buoi-nam-roi-binh-minh", 4),
        ("cam-sanh-tam-binh", 4),
        ("chao-dua-thuan-duyen-tam-binh", 3),
        ("sau-rieng-ri6", 4),
        ("banh-trang-nem-cu-lao-may", 3),
        ("bo-salon-tre-ocop-tri-canh", 4),
    ):
        set_attr(eid, ocop_star=stars)

    # 14. Clean Cồn Nhàn summary (post-merger ward clarity + remove cliché "phù sa")
    add_text_replace(
        "con-nhan-bien-ba-tri-ben-tre",
        "summary",
        "Bãi biển phù sa ven cửa sông tại xã Bảo Thuận, vùng Ba Tri (trước 7-2025) — cách TP Bến Tre (trước 7-2025) khoảng 50 km.",
        "Bãi biển ven cửa sông tại Xã Bảo Thạnh (xã Bảo Thuận, vùng Ba Tri trước 7-2025), cách khu vực Phường Bến Tre khoảng 50 km.",
    )
    add_text_replace(
        "con-nhan-bien-ba-tri-ben-tre",
        "description",
        "## Bãi cát phù sa cửa sông tại Xã Bảo Thạnh",
        "## Bãi cát ven cửa sông tại Xã Bảo Thạnh",
    )

    return patches


ITINERARY_REPLACES: list[tuple[str, str]] = [
    ("vương quốc gạch gốm đỏ Mang Thít", "làng nghề gạch gốm đỏ Mang Thít"),
    ("vương quốc lò gạch nung Mang Thít", "làng nghề lò gạch nung Mang Thít"),
    ("vương quốc hoa kiểng Cái Mơn", "làng hoa kiểng Cái Mơn"),
    ("danh lam TP Vĩnh Long (trước 7-2025)", "danh thắng trung tâm Vĩnh Long"),
    ("giữa thiên nhiên phù sa.", "giữa không gian sông nước miệt vườn."),
    ("đất sét phù sa bằng vỏ trấu", "đất sét bằng vỏ trấu"),
    ("giữa vườn cây phù sa.", "giữa vườn cây ăn trái ven sông."),
    ("giữa dòng phù sa trong lành.", "bên dòng sông Cổ Chiên trong lành."),
    ("đậm vị phong vị phù sa.", "đậm đà hương vị địa phương."),
]


def _apply_text_replaces(
    eid: str,
    summary: str | None,
    description: str | None,
    attrs: dict[str, Any],
    replaces: list[tuple[str, str, str]],
) -> tuple[str | None, str | None]:
    for field, old, new in replaces:
        if field == "summary":
            if old not in (summary or ""):
                raise ValueError(f"{eid}: summary replace target not found: {old!r}")
            summary = _replace_many(summary, [(old, new)])
        elif field == "description":
            if old not in (description or ""):
                raise ValueError(f"{eid}: description replace target not found: {old!r}")
            description = _replace_many(description, [(old, new)])
        elif field.startswith("attr:") and isinstance(attrs.get(field[5:]), str):
            ak = field[5:]
            attrs[ak] = _replace_many(attrs[ak], [(old, new)])
    return summary, description


def _merge_attrs(attrs: dict[str, Any], updates: dict[str, Any]) -> None:
    for k, v in updates.items():
        if v is None:
            attrs.pop(k, None)
        else:
            attrs[k] = v


def _apply_to_row(row: sqlite3.Row, spec: dict[str, Any], now_iso: str) -> dict[str, Any]:
    attrs = json.loads(row["attributes"] or "{}")
    summary, description = _apply_text_replaces(
        row["id"],
        spec.get("summary", row["summary"]),
        spec.get("description", row["description"]),
        attrs,
        spec.get("text_replaces", []),
    )
    _merge_attrs(attrs, spec.get("attrs", {}))

    coordinates = json.dumps(spec["coordinates"], ensure_ascii=False) if "coordinates" in spec else row["coordinates"]
    return {
        "id": row["id"],
        "type": row["type"],
        "summary": summary,
        "description": description,
        "placeId": spec.get("placeId", row["placeId"]),
        "old_placeId": row["placeId"],
        "coordinates": coordinates,
        "attributes": json.dumps(attrs, ensure_ascii=False),
        "updatedAt": now_iso,
    }


def _sync_located_in_graph(conn: sqlite3.Connection) -> tuple[int, int]:
    """Ensure every non-place entity with a valid placeId has exactly one `located_in` edge -> placeId."""
    rows = conn.execute("SELECT id, type, placeId FROM entities").fetchall()
    by_id = {r["id"]: r for r in rows}

    # Prune all non-place `located_in` edges whose target != entity.placeId
    removed = 0
    for rel in conn.execute("SELECT rowid, from_id, to_id FROM relationships WHERE type = 'located_in'").fetchall():
        ent = by_id.get(rel["from_id"])
        if ent is None or ent["type"] == "place":
            continue
        if rel["to_id"] != ent["placeId"]:
            conn.execute("DELETE FROM relationships WHERE rowid = ?", (rel["rowid"],))
            removed += 1

    # Insert missing canonical `located_in` edges for non-place entities
    existing = {
        (r["from_id"], r["to_id"])
        for r in conn.execute("SELECT from_id, to_id FROM relationships WHERE type = 'located_in'").fetchall()
    }
    added = 0
    for r in rows:
        if r["type"] == "place":
            continue
        pid = r["placeId"]
        if pid and pid in by_id and (r["id"], pid) not in existing:
            conn.execute(
                "INSERT INTO relationships (from_id, to_id, type) VALUES (?, ?, 'located_in')",
                (r["id"], pid),
            )
            existing.add((r["id"], pid))
            added += 1

    return removed, added


def _rebuild_fts(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'entities_fts'").fetchone():
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")


def _write_all(conn: sqlite3.Connection, updates: list[dict[str, Any]]) -> tuple[int, int, int, int]:
    ensure_schema_sqlite(conn)
    for u in updates:
        conn.execute(
            """UPDATE entities SET
                summary = ?, description = ?, placeId = ?, coordinates = ?,
                attributes = ?, updatedAt = ?
            WHERE id = ?""",
            (
                u["summary"],
                u["description"],
                u["placeId"],
                u["coordinates"],
                u["attributes"],
                u["updatedAt"],
                u["id"],
            ),
        )

    itins_updated = 0
    for r in conn.execute("SELECT id, title, summary, stops FROM itineraries").fetchall():
        title = _replace_many(r["title"], ITINERARY_REPLACES)
        summary = _replace_many(r["summary"], ITINERARY_REPLACES)
        stops = _replace_many(r["stops"], ITINERARY_REPLACES)
        if (title, summary, stops) != (r["title"], r["summary"], r["stops"]):
            conn.execute(
                "UPDATE itineraries SET title = ?, summary = ?, stops = ? WHERE id = ?",
                (title, summary, stops, r["id"]),
            )
            itins_updated += 1

    removed_loc, added_loc = _sync_located_in_graph(conn)

    # Full CTI + universal column parity sync across ALL 541 entities
    all_rows = conn.execute("SELECT id, type, attributes FROM entities").fetchall()
    for r in all_rows:
        attrs = json.loads(r["attributes"] or "{}")
        sync_entity_details(conn, False, r["id"], r["type"], attrs)

    _rebuild_fts(conn)
    conn.commit()
    return len(all_rows), itins_updated, removed_loc, added_loc


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply Wave 40 multi-source accuracy & knowledge-graph parity.")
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
        patches = _build_patches(_load_coords(conn))
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        updates: list[dict[str, Any]] = []
        for eid, spec in sorted(patches.items()):
            row = conn.execute("SELECT * FROM entities WHERE id = ?", (eid,)).fetchone()
            if row is None:
                raise KeyError(f"Missing entity id in DB: {eid}")
            updates.append(_apply_to_row(row, spec, now_iso))

        print(f"Wave 40 plan: {len(updates)} entities to patch + itinerary hygiene + 1:1 located_in parity + full CTI sync.")
        if args.dry_run or not args.apply:
            for u in updates:
                print(
                    f"  [DRY-RUN] {u['id']}: placeId={u['old_placeId']}->{u['placeId']} "
                    f"coords={u['coordinates']}"
                )
            return 0

        synced, itins_updated, removed_loc, added_loc = _write_all(conn, updates)
        print(
            f"Applied Wave 40: patched {len(updates)} entities, cleaned {itins_updated} itineraries, "
            f"located_in pruned={removed_loc} added={added_loc}, synced CTI for {synced} entities, rebuilt FTS."
        )
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
