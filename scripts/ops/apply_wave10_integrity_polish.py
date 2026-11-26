#!/usr/bin/env python3
"""Wave 10 grounded DB integrity polish: resolve conflicts, edge errors, orphans, and timestamp inversions."""

from __future__ import annotations

import argparse
import json
import math
import sqlite3
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
MAX_NEAR_KM = 50.0


def _load_coords(raw: Any) -> tuple[float, float] | None:
    val = json.loads(raw) if isinstance(raw, str) and raw.strip() else raw
    if isinstance(val, list) and len(val) == 2:
        if isinstance(val[0], (int, float)) and isinstance(val[1], (int, float)):
            return float(val[0]), float(val[1])
    if isinstance(val, dict):
        lat, lng = val.get("lat"), val.get("lng")
        if lat is not None and lng is not None:
            return float(lat), float(lng)
    return None


def _haversine_km(c1: tuple[float, float], c2: tuple[float, float]) -> float:
    p1, p2 = math.radians(c1[0]), math.radians(c2[0])
    dp = math.radians(c2[0] - c1[0])
    dl = math.radians(c2[1] - c1[1])
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * 6371.0 * math.asin(math.sqrt(x))


def _insert_edge_if_missing(conn: sqlite3.Connection, from_id: str, to_id: str, rel_type: str, apply: bool) -> int:
    exists = conn.execute(
        "SELECT 1 FROM relationships WHERE from_id = ? AND to_id = ? AND type = ? LIMIT 1",
        (from_id, to_id, rel_type),
    ).fetchone()
    if exists:
        return 0
    if apply:
        conn.execute(
            "INSERT INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)",
            (from_id, to_id, rel_type),
        )
    return 1


def _fix_area_place_conflicts(conn: sqlite3.Connection, apply: bool) -> int:
    rows = conn.execute(
        """
        SELECT e.id, p.area AS place_area
        FROM entities e
        JOIN entities p ON e.placeId = p.id
        WHERE e.type != 'place'
          AND e.area IS NOT NULL AND e.area != ''
          AND p.area IS NOT NULL AND p.area != ''
          AND e.area != p.area
        """
    ).fetchall()
    if apply and rows:
        for row in rows:
            conn.execute("UPDATE entities SET area = ? WHERE id = ?", (row["place_area"], row["id"]))
    return len(rows)


def _fix_produced_in_targets(conn: sqlite3.Connection, apply: bool) -> tuple[int, int]:
    rows = conn.execute(
        """
        SELECT r.from_id, r.to_id
        FROM relationships r
        JOIN entities t ON r.to_id = t.id
        WHERE r.type = 'produced_in' AND t.type NOT IN ('place', 'craft_village')
        """
    ).fetchall()
    converted = 0
    for row in rows:
        converted += _insert_edge_if_missing(conn, row["from_id"], row["to_id"], "related_to", apply)
    if apply and rows:
        conn.execute(
            """
            DELETE FROM relationships
            WHERE type = 'produced_in'
              AND to_id IN (SELECT id FROM entities WHERE type NOT IN ('place', 'craft_village'))
            """
        )
    return len(rows), converted


def _collect_itinerary_refs(conn: sqlite3.Connection) -> set[str]:
    refs: set[str] = set()
    for row in conn.execute("SELECT stops FROM itineraries").fetchall():
        stops = json.loads(row["stops"] or "[]") if row["stops"] else []
        for st in stops:
            if not isinstance(st, dict):
                continue
            sid = st.get("entity_id") or st.get("entityId") or st.get("id")
            if sid:
                refs.add(str(sid))
    return refs


def _node_is_orphan(conn: sqlite3.Connection, eid: str, itin_refs: set[str]) -> bool:
    if eid in itin_refs:
        return False
    has_rel = conn.execute(
        "SELECT 1 FROM relationships WHERE from_id = ? OR to_id = ? LIMIT 1",
        (eid, eid),
    ).fetchone()
    return has_rel is None


def _load_entity_coords_map(conn: sqlite3.Connection) -> dict[str, tuple[str, str | None, tuple[float, float] | None]]:
    out: dict[str, tuple[str, str | None, tuple[float, float] | None]] = {}
    for row in conn.execute("SELECT id, type, placeId, coordinates FROM entities").fetchall():
        out[row["id"]] = (row["type"], row["placeId"], _load_coords(row["coordinates"]))
    return out


def _find_far_near_rows(
    conn: sqlite3.Connection,
    ents: dict[str, tuple[str, str | None, tuple[float, float] | None]],
) -> list[tuple[int, str, str]]:
    to_delete: list[tuple[int, str, str]] = []
    for row in conn.execute("SELECT rowid, from_id, to_id FROM relationships WHERE type = 'near'").fetchall():
        s_info, t_info = ents.get(row["from_id"]), ents.get(row["to_id"])
        if s_info is None or t_info is None:
            continue
        c1, c2 = s_info[2], t_info[2]
        if c1 is not None and c2 is not None and _haversine_km(c1, c2) > MAX_NEAR_KM:
            to_delete.append((row["rowid"], row["from_id"], row["to_id"]))
    return to_delete


def _relink_orphaned_endpoints(
    conn: sqlite3.Connection,
    ents: dict[str, tuple[str, str | None, tuple[float, float] | None]],
    touched: set[str],
) -> int:
    itin_refs = _collect_itinerary_refs(conn)
    relinked = 0
    for eid in sorted(touched):
        etype, place_id, _ = ents.get(eid, ("", None, None))
        if etype == "place" or not place_id or place_id not in ents:
            continue
        if _node_is_orphan(conn, eid, itin_refs):
            relinked += _insert_edge_if_missing(conn, eid, place_id, "located_in", True)
    return relinked


def _fix_far_near_edges(conn: sqlite3.Connection, apply: bool) -> tuple[int, int]:
    ents = _load_entity_coords_map(conn)
    to_delete = _find_far_near_rows(conn, ents)
    if not (apply and to_delete):
        return len(to_delete), 0
    conn.executemany("DELETE FROM relationships WHERE rowid = ?", [(r[0],) for r in to_delete])
    touched = {eid for _, s, t in to_delete for eid in (s, t)}
    return len(to_delete), _relink_orphaned_endpoints(conn, ents, touched)


def _fix_orphan_gateway(conn: sqlite3.Connection, apply: bool) -> int:
    gw = conn.execute("SELECT id FROM entities WHERE id = 'ben-xe-mien-tay-hcm'").fetchone()
    hub = conn.execute("SELECT id FROM entities WHERE id = 'p-long-chau'").fetchone()
    if not gw or not hub:
        return 0
    itin_refs = _collect_itinerary_refs(conn)
    if not _node_is_orphan(conn, "ben-xe-mien-tay-hcm", itin_refs):
        return 0
    return _insert_edge_if_missing(conn, "ben-xe-mien-tay-hcm", "p-long-chau", "related_to", apply)


def _fix_timestamp_inversions(conn: sqlite3.Connection, apply: bool) -> int:
    cur = conn.execute(
        """
        SELECT COUNT(*) FROM entities
        WHERE updatedAt IS NOT NULL AND created_at IS NOT NULL
          AND updatedAt != '' AND created_at != '' AND updatedAt < created_at
        """
    )
    count = int(cur.fetchone()[0])
    if apply and count:
        conn.execute(
            """
            UPDATE entities
            SET created_at = updatedAt
            WHERE updatedAt IS NOT NULL AND created_at IS NOT NULL
              AND updatedAt != '' AND created_at != '' AND updatedAt < created_at
            """
        )
    return count


def _parse_json_list(raw: Any) -> list[str]:
    if not (isinstance(raw, str) and raw.strip()):
        return []
    val = json.loads(raw)
    return [str(x) for x in val if x] if isinstance(val, list) else []


def _stop_effective_area(stop: Any, area_map: dict[str, str], place_map: dict[str, str]) -> str:
    if not isinstance(stop, dict):
        return ""
    raw_id = stop.get("entity_id")
    if not raw_id:
        raw_id = stop.get("entityId")
    if not raw_id:
        raw_id = stop.get("id")
    eid = str(raw_id or "")
    eff = area_map.get(eid, "")
    return eff if eff else area_map.get(place_map.get(eid, ""), "")


def _merged_itinerary_areas(
    it: sqlite3.Row, area_map: dict[str, str], place_map: dict[str, str]
) -> list[str] | None:
    declared = _parse_json_list(it["areas"])
    area = it["area"]
    if area and area != "lien-vung" and area not in declared:
        declared.append(str(area))
    if area == "lien-vung" and not declared:
        return None
    merged = list(declared)
    for st in json.loads(it["stops"] or "[]"):
        eff = _stop_effective_area(st, area_map, place_map)
        if eff and eff not in merged:
            merged.append(eff)
    return merged if merged != declared else None


def _fix_itinerary_areas(conn: sqlite3.Connection, apply: bool) -> int:
    ent_rows = conn.execute("SELECT id, area, placeId FROM entities").fetchall()
    area_map = {r["id"]: (r["area"] or "") for r in ent_rows}
    place_map = {r["id"]: (r["placeId"] or "") for r in ent_rows}
    updated = 0
    for it in conn.execute("SELECT id, area, areas, stops FROM itineraries").fetchall():
        merged = _merged_itinerary_areas(it, area_map, place_map)
        if merged is None:
            continue
        updated += 1
        if apply:
            conn.execute("UPDATE itineraries SET areas = ? WHERE id = ?", (json.dumps(merged), it["id"]))
    return updated


def run_wave10(db_path: Path, apply: bool) -> dict[str, int]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        conflicts = _fix_area_place_conflicts(conn, apply)
        prod_deleted, prod_retyped = _fix_produced_in_targets(conn, apply)
        far_deleted, near_relinked = _fix_far_near_edges(conn, apply)
        gateway_linked = _fix_orphan_gateway(conn, apply)
        ts_fixed = _fix_timestamp_inversions(conn, apply)
        itin_fixed = _fix_itinerary_areas(conn, apply)
        if apply:
            has_fts = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='entities_fts'"
            ).fetchone()
            if has_fts:
                conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
            conn.commit()
    finally:
        conn.close()
    return {
        "area_place_conflicts": conflicts,
        "produced_in_deleted": prod_deleted,
        "produced_in_retyped_related_to": prod_retyped,
        "far_near_deleted": far_deleted,
        "near_relinked": near_relinked,
        "gateway_linked": gateway_linked,
        "timestamp_inversions_fixed": ts_fixed,
        "itinerary_areas_fixed": itin_fixed,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Wave 10 grounded DB integrity polish.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--apply", action="store_true", help="Write changes to SQLite DB")
    args = parser.parse_args()
    stats = run_wave10(args.db, apply=args.apply)
    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"[{mode}] stats={json.dumps(stats, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
