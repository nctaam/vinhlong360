"""Apply Wave 18: weak-source upgrades, post-merger ward/address fixes, and GIS upgrades."""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
SPEC_PATH = REPO_ROOT / "outputs" / "wave18_sources_wards_and_addresses.json"
MAX_NEAR_KM = 49.5
BBOX = (9.45, 10.45, 105.65, 106.85)


def _pj(raw: Any, default: Any) -> Any:
    if raw is None or raw == "":
        return default
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return default


def _domain(url: str) -> str:
    if "://" not in url:
        return ""
    return url.split("://", 1)[1].split("/", 1)[0].lower().removeprefix("www.")


def _haversine_km(p1: tuple[float, float], p2: tuple[float, float]) -> float:
    r = 6371.0
    lat1, lng1 = math.radians(p1[0]), math.radians(p1[1])
    lat2, lng2 = math.radians(p2[0]), math.radians(p2[1])
    dlat, dlng = lat2 - lat1, lng2 - lng1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _merge_sources(old_raw: Any, add_sources: list[dict[str, Any]], weak: set[str]) -> list[dict[str, Any]]:
    kept: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in [*(_pj(old_raw, [])), *add_sources]:
        if not isinstance(item, dict):
            continue
        url = str(item.get("url") or "").strip()
        if _domain(url) in weak:
            continue
        key = url.rstrip("/").lower() if url else f"t:{str(item.get('title') or '').strip().lower()}"
        if key != "t:" and key not in seen:
            seen.add(key)
            kept.append(item)
    return kept


def _pin_key(lat: float, lng: float) -> tuple[float, float]:
    return (round(float(lat), 5), round(float(lng), 5))


def _assert_connected(node_ids: set[str], edges: list[tuple[str, str, str]]) -> None:
    adj: dict[str, set[str]] = defaultdict(set)
    for u, v, _ in edges:
        adj[u].add(v)
        adj[v].add(u)
    start = next(iter(node_ids))
    visited = {start}
    q = deque([start])
    while q:
        for nb in adj[q.popleft()]:
            if nb not in visited:
                visited.add(nb)
                q.append(nb)
    assert len(visited) == len(node_ids), f"Disconnected graph: {len(visited)}/{len(node_ids)}"


def _ensure_update(updates: dict[str, dict[str, Any]], eid: str, now_iso: str) -> dict[str, Any]:
    return updates.setdefault(eid, {"updatedAt": now_iso})


def _apply_source_updates(
    entities: dict[str, dict[str, Any]],
    spec: dict[str, Any],
    updates: dict[str, dict[str, Any]],
    now_iso: str,
) -> int:
    weak = set(spec.get("weak_domains_strip", []))
    count = 0
    for item in spec.get("source_upgrades", []):
        eid = item["id"]
        assert eid in entities, f"Missing source upgrade id: {eid}"
        merged = _merge_sources(entities[eid].get("source"), item["add_sources"], weak)
        assert merged, f"Empty merged sources for {eid}"
        _ensure_update(updates, eid, now_iso)["source"] = json.dumps(merged, ensure_ascii=False)
        count += 1
    return count


def _apply_place_and_address_updates(
    entities: dict[str, dict[str, Any]],
    spec: dict[str, Any],
    updates: dict[str, dict[str, Any]],
    now_iso: str,
) -> tuple[dict[str, str], int, int]:
    reassignments: dict[str, str] = spec.get("place_id_reassignments", {})
    for eid, new_pid in reassignments.items():
        assert eid in entities, f"Missing entity: {eid}"
        place = entities.get(new_pid)
        assert place is not None and place["type"] == "place", f"Invalid placeId {new_pid}"
        assert entities[eid].get("area") == place.get("area"), f"Area mismatch on {eid}->{new_pid}"
        _ensure_update(updates, eid, now_iso)["placeId"] = new_pid

    addr_count = 0
    for eid, new_addr in spec.get("address_cleanups", {}).items():
        assert eid in entities, f"Missing address cleanup id: {eid}"
        upd = _ensure_update(updates, eid, now_iso)
        attrs = dict(_pj(upd.get("attributes") or entities[eid].get("attributes"), {}))
        attrs["address"] = new_addr
        upd["address"] = new_addr
        upd["attributes"] = json.dumps(attrs, ensure_ascii=False)
        addr_count += 1

    sum_count = 0
    for pid, new_sum in spec.get("place_summary_fixes", {}).items():
        assert pid in entities and entities[pid]["type"] == "place", f"Invalid place {pid}"
        _ensure_update(updates, pid, now_iso)["summary"] = new_sum
        sum_count += 1
    return reassignments, addr_count, sum_count


def _collect_precise_pins(entities: dict[str, dict[str, Any]], skip_ids: set[str]) -> set[tuple[float, float]]:
    pins: set[tuple[float, float]] = set()
    for eid, ent in entities.items():
        if eid in skip_ids or ent["type"] == "place":
            continue
        attrs = _pj(ent.get("attributes"), {})
        coords = _pj(ent.get("coordinates"), None)
        if not attrs.get("coords_approximate") and isinstance(coords, list) and len(coords) == 2:
            pins.add(_pin_key(coords[0], coords[1]))
    return pins


def _apply_one_gis_move(
    eid: str,
    cfg: dict[str, Any],
    entities: dict[str, dict[str, Any]],
    precise_pins: set[tuple[float, float]],
    updates: dict[str, dict[str, Any]],
    now_iso: str,
) -> tuple[float, float]:
    assert eid in entities, f"Missing GIS entity: {eid}"
    lat, lng = round(float(cfg["lat"]), 6), round(float(cfg["lng"]), 6)
    assert BBOX[0] <= lat <= BBOX[1], f"Lat out of bbox: {eid}"
    assert BBOX[2] <= lng <= BBOX[3], f"Lng out of bbox: {eid}"
    pk = _pin_key(lat, lng)
    assert pk not in precise_pins, f"Precise pin collision on {eid} at {pk}"
    precise_pins.add(pk)
    upd = _ensure_update(updates, eid, now_iso)
    attrs = dict(_pj(upd.get("attributes") or entities[eid].get("attributes"), {}))
    attrs.pop("coords_approximate", None)
    attrs["coords_source"] = cfg["source"]
    upd["coordinates"] = json.dumps([lat, lng])
    upd["attributes"] = json.dumps(attrs, ensure_ascii=False)
    return (lat, lng)


def _apply_gis_updates(
    entities: dict[str, dict[str, Any]],
    spec: dict[str, Any],
    updates: dict[str, dict[str, Any]],
    now_iso: str,
) -> dict[str, tuple[float, float]]:
    gis_specs: dict[str, dict[str, Any]] = spec.get("gis_upgrades", {})
    precise_pins = _collect_precise_pins(entities, set(gis_specs))
    return {
        eid: _apply_one_gis_move(eid, cfg, entities, precise_pins, updates, now_iso)
        for eid, cfg in gis_specs.items()
    }


def _build_coords_map(
    entities: dict[str, dict[str, Any]], moved: dict[str, tuple[float, float]]
) -> dict[str, tuple[float, float]]:
    coords_map = dict(moved)
    for eid, ent in entities.items():
        if eid in coords_map:
            continue
        coords = _pj(ent.get("coordinates"), None)
        if isinstance(coords, list) and len(coords) == 2 and coords[0] is not None:
            coords_map[eid] = (float(coords[0]), float(coords[1]))
    return coords_map


def _is_far_near_edge(u: str, v: str, t: str, coords_map: dict[str, tuple[float, float]]) -> bool:
    if t != "near" or u not in coords_map or v not in coords_map:
        return False
    return _haversine_km(coords_map[u], coords_map[v]) > MAX_NEAR_KM


def _plan_relationships(
    conn: sqlite3.Connection,
    entities: dict[str, dict[str, Any]],
    reassignments: dict[str, str],
    moved: dict[str, tuple[float, float]],
) -> tuple[list[tuple[str, str, str]], int, int]:
    coords_map = _build_coords_map(entities, moved)
    place_ids = {eid for eid, ent in entities.items() if ent["type"] == "place"}
    edges: set[tuple[str, str, str]] = set()
    pruned_near = 0
    for r in conn.execute("SELECT from_id, to_id, type FROM relationships").fetchall():
        u, v, t = r["from_id"], r["to_id"], r["type"]
        if t == "located_in" and u in reassignments and v in place_ids:
            continue
        if _is_far_near_edge(u, v, t, coords_map):
            pruned_near += 1
            continue
        edges.add((u, v, t))

    for eid, new_pid in reassignments.items():
        edges.add((eid, new_pid, "located_in"))
    rel_list = sorted(edges)
    _assert_connected(set(entities), rel_list)
    return rel_list, len(reassignments), pruned_near


def _plan_itineraries(
    conn: sqlite3.Connection,
    entities: dict[str, dict[str, Any]],
    reassignments: dict[str, str],
    moved: dict[str, tuple[float, float]],
) -> list[tuple[str, str]]:
    place_names = {eid: e["name"] for eid, e in entities.items() if e["type"] == "place"}
    updates: list[tuple[str, str]] = []
    for row in conn.execute("SELECT id, stops FROM itineraries").fetchall():
        stops = _pj(row["stops"], [])
        changed = False
        new_stops = []
        for st in stops:
            st_copy = dict(st)
            sid = st_copy.get("entityId") or st_copy.get("entity_id") or st_copy.get("id")
            if sid in reassignments:
                st_copy["placeId"] = reassignments[sid]
                st_copy["place_name"] = place_names[reassignments[sid]]
                changed = True
            if sid in moved:
                st_copy["coordinates"] = [moved[sid][0], moved[sid][1]]
                changed = True
            new_stops.append(st_copy)
        if changed:
            updates.append((json.dumps(new_stops, ensure_ascii=False), row["id"]))
    return updates


def _write_sqlite(
    conn: sqlite3.Connection,
    updates: dict[str, dict[str, Any]],
    rel_list: list[tuple[str, str, str]],
    itin_updates: list[tuple[str, str]],
) -> None:
    conn.execute("BEGIN IMMEDIATE")
    for eid, cols in updates.items():
        sets = ", ".join(f"{k} = ?" for k in cols)
        conn.execute(f"UPDATE entities SET {sets} WHERE id = ?", [*cols.values(), eid])
    conn.execute("DELETE FROM relationships")
    conn.executemany("INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)", rel_list)
    for stops_json, it_id in itin_updates:
        conn.execute("UPDATE itineraries SET stops = ? WHERE id = ?", (stops_json, it_id))
    conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
    conn.commit()
    conn.execute("VACUUM")
    conn.execute("ANALYZE")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    grp = parser.add_mutually_exclusive_group(required=True)
    grp.add_argument("--dry-run", action="store_true")
    grp.add_argument("--apply", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities").fetchall()}

    updates: dict[str, dict[str, Any]] = {}
    src_cnt = _apply_source_updates(entities, spec, updates, now_iso)
    reassignments, addr_cnt, sum_cnt = _apply_place_and_address_updates(entities, spec, updates, now_iso)
    moved = _apply_gis_updates(entities, spec, updates, now_iso)
    rel_list, loc_updated, pruned_near = _plan_relationships(conn, entities, reassignments, moved)
    itin_updates = _plan_itineraries(conn, entities, reassignments, moved)

    print(json.dumps({
        "mode": "apply" if args.apply else "dry-run",
        "entities_updated": len(updates),
        "source_upgrades": src_cnt,
        "place_reassignments": loc_updated,
        "address_cleanups": addr_cnt,
        "place_summary_fixes": sum_cnt,
        "gis_upgrades": len(moved),
        "near_pruned": pruned_near,
        "itineraries_updated": len(itin_updates),
        "relationships_total": len(rel_list),
    }, ensure_ascii=False, indent=2))

    if args.apply:
        _write_sqlite(conn, updates, rel_list, itin_updates)
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
