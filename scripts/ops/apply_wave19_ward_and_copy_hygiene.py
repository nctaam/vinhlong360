"""Apply Wave 19: post-merger placeIds, address completions, and summary normalization."""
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
SPEC_PATH = REPO_ROOT / "outputs" / "wave19_post_merger_wards_and_copy.json"
MAX_NEAR_KM = 49.5


def _pj(raw: Any, default: Any) -> Any:
    if raw is None or raw == "":
        return default
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return default


def _haversine_km(p1: tuple[float, float], p2: tuple[float, float]) -> float:
    r = 6371.0
    lat1, lng1 = math.radians(p1[0]), math.radians(p1[1])
    lat2, lng2 = math.radians(p2[0]), math.radians(p2[1])
    dlat, dlng = lat2 - lat1, lng2 - lng1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _ensure_update(updates: dict[str, dict[str, Any]], eid: str, now_iso: str) -> dict[str, Any]:
    return updates.setdefault(eid, {"updatedAt": now_iso})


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


def _reassign_one_place(
    eid: str,
    new_pid: str,
    entities: dict[str, dict[str, Any]],
    updates: dict[str, dict[str, Any]],
    now_iso: str,
) -> tuple[float, float] | None:
    assert eid in entities, f"Missing entity: {eid}"
    place = entities.get(new_pid)
    assert place is not None and place["type"] == "place", f"Invalid placeId {new_pid}"
    assert entities[eid].get("area") == place.get("area"), f"Area mismatch: {eid}->{new_pid}"
    upd = _ensure_update(updates, eid, now_iso)
    upd["placeId"] = new_pid
    attrs = dict(_pj(upd.get("attributes") or entities[eid].get("attributes"), {}))
    if not attrs.get("coords_approximate"):
        return None
    pcoords = _pj(place.get("coordinates"), None)
    if not isinstance(pcoords, list) or len(pcoords) != 2:
        return None
    lat, lng = round(float(pcoords[0]), 6), round(float(pcoords[1]), 6)
    upd["coordinates"] = json.dumps([lat, lng])
    attrs["coords_approximate"] = True
    upd["attributes"] = json.dumps(attrs, ensure_ascii=False)
    return (lat, lng)


def _apply_reassignments(
    entities: dict[str, dict[str, Any]],
    reassignments: dict[str, str],
    updates: dict[str, dict[str, Any]],
    now_iso: str,
) -> dict[str, tuple[float, float]]:
    moved: dict[str, tuple[float, float]] = {}
    for eid, new_pid in reassignments.items():
        coord = _reassign_one_place(eid, new_pid, entities, updates, now_iso)
        if coord is not None:
            moved[eid] = coord
    return moved


def _apply_addresses_and_summaries(
    entities: dict[str, dict[str, Any]],
    spec: dict[str, Any],
    updates: dict[str, dict[str, Any]],
    now_iso: str,
) -> tuple[int, int]:
    addr_cnt = 0
    for eid, new_addr in spec.get("address_cleanups", {}).items():
        assert eid in entities, f"Missing address cleanup id: {eid}"
        upd = _ensure_update(updates, eid, now_iso)
        attrs = dict(_pj(upd.get("attributes") or entities[eid].get("attributes"), {}))
        attrs["address"] = new_addr
        upd["address"] = new_addr
        upd["attributes"] = json.dumps(attrs, ensure_ascii=False)
        addr_cnt += 1

    sum_cnt = 0
    for eid, new_sum in spec.get("summary_fixes", {}).items():
        assert eid in entities, f"Missing summary fix id: {eid}"
        _ensure_update(updates, eid, now_iso)["summary"] = new_sum
        sum_cnt += 1
    return addr_cnt, sum_cnt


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


def _is_far_near(u: str, v: str, t: str, coords_map: dict[str, tuple[float, float]]) -> bool:
    if t != "near" or u not in coords_map or v not in coords_map:
        return False
    return _haversine_km(coords_map[u], coords_map[v]) > MAX_NEAR_KM


def _plan_relationships(
    conn: sqlite3.Connection,
    entities: dict[str, dict[str, Any]],
    reassignments: dict[str, str],
    moved: dict[str, tuple[float, float]],
) -> tuple[list[tuple[str, str, str]], int]:
    coords_map = _build_coords_map(entities, moved)
    place_ids = {eid for eid, ent in entities.items() if ent["type"] == "place"}
    edges: set[tuple[str, str, str]] = set()
    pruned_near = 0
    for r in conn.execute("SELECT from_id, to_id, type FROM relationships").fetchall():
        u, v, t = r["from_id"], r["to_id"], r["type"]
        if t == "located_in" and u in reassignments and v in place_ids:
            continue
        if _is_far_near(u, v, t, coords_map):
            pruned_near += 1
            continue
        edges.add((u, v, t))
    for eid, new_pid in reassignments.items():
        edges.add((eid, new_pid, "located_in"))
    rel_list = sorted(edges)
    _assert_connected(set(entities), rel_list)
    return rel_list, pruned_near


def _update_stop(
    st: dict[str, Any],
    reassignments: dict[str, str],
    moved: dict[str, tuple[float, float]],
    place_names: dict[str, str],
) -> tuple[dict[str, Any], bool]:
    out = dict(st)
    sid = out.get("entityId") or out.get("entity_id") or out.get("id")
    changed = False
    if sid in reassignments:
        out["placeId"] = reassignments[sid]
        out["place_name"] = place_names[reassignments[sid]]
        changed = True
    if sid in moved:
        out["coordinates"] = [moved[sid][0], moved[sid][1]]
        changed = True
    return out, changed


def _plan_itineraries(
    conn: sqlite3.Connection,
    entities: dict[str, dict[str, Any]],
    reassignments: dict[str, str],
    moved: dict[str, tuple[float, float]],
) -> list[tuple[str, str]]:
    place_names = {eid: e["name"] for eid, e in entities.items() if e["type"] == "place"}
    updates: list[tuple[str, str]] = []
    for row in conn.execute("SELECT id, stops FROM itineraries").fetchall():
        new_stops: list[dict[str, Any]] = []
        row_changed = False
        for st in _pj(row["stops"], []):
            updated_st, st_changed = _update_stop(st, reassignments, moved, place_names)
            new_stops.append(updated_st)
            row_changed = row_changed or st_changed
        if row_changed:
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

    reassignments: dict[str, str] = spec.get("place_id_reassignments", {})
    updates: dict[str, dict[str, Any]] = {}
    moved = _apply_reassignments(entities, reassignments, updates, now_iso)
    addr_cnt, sum_cnt = _apply_addresses_and_summaries(entities, spec, updates, now_iso)
    rel_list, pruned_near = _plan_relationships(conn, entities, reassignments, moved)
    itin_updates = _plan_itineraries(conn, entities, reassignments, moved)

    print(json.dumps({
        "mode": "apply" if args.apply else "dry-run",
        "entities_updated": len(updates),
        "place_reassignments": len(reassignments),
        "approx_coords_moved": len(moved),
        "address_cleanups": addr_cnt,
        "summary_fixes": sum_cnt,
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
