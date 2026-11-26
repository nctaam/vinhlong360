#!/usr/bin/env python3
"""Wave 14: clean snapshot/pair hygiene, enrich verified sources, and upgrade GIS coordinates."""

from __future__ import annotations

import argparse
import json
import math
import sqlite3
from collections import defaultdict, deque
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
SOURCES_PATH = REPO_ROOT / "outputs" / "wave14_sources.json"
GIS_PATH = REPO_ROOT / "outputs" / "wave14_gis.json"
REPORT_PATH = REPO_ROOT / "outputs" / "wave14_enrichment_report.json"

WEAK_DOMAINS: frozenset[str] = frozenset({
    "vinhlong360.vn", "facebook.com", "m.facebook.com", "viettopreview.vn",
    "bluepillow.co.uk", "foody.vn", "mytour.vn", "bazantravel.com", "mia.vn", "ivivu.com",
})
BBOX = (9.2, 10.65, 105.6, 106.95)
MAX_NEAR_KM = 49.5
THIEN_HAU_BAD_URL = "https://travinh.baovinhlong.vn/van-hoa-the-thao/di-tich-kien-truc-nghe-thuat-thien-hau-cung-7126.html"


def _pj(raw: Any, default: Any) -> Any:
    if not raw:
        return default
    if isinstance(raw, type(default)):
        return raw
    try:
        return json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return default


def _domain_of(url: str) -> str:
    return (urlparse(url.strip()).hostname or "").lower().removeprefix("www.")


def _haversine_km(c1: tuple[float, float], c2: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (*c1, *c2))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6371.0 * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _pin_key(lat: float, lng: float) -> tuple[float, float]:
    return (round(lat, 5), round(lng, 5))


def _merge_sources(raw_src: Any, extra: list[dict[str, str]], remove_bad_url: str = "") -> tuple[list[dict[str, str]], bool]:
    items = _pj(raw_src, [])
    merged: list[dict[str, str]] = []
    seen: set[str] = set()
    for src in items + extra:
        if not isinstance(src, dict):
            continue
        url = str(src.get("url") or "").strip()
        norm_u = url.rstrip("/")
        if not url or norm_u == remove_bad_url.rstrip("/") or norm_u in seen:
            continue
        seen.add(norm_u)
        merged.append({"url": url, "title": str(src.get("title") or _domain_of(url))})
    strong = [m for m in merged if _domain_of(m["url"]) not in WEAK_DOMAINS]
    if strong:
        return strong, len(strong) < len(merged)
    return (merged if merged else items), False


def _plan_source_updates(
    entities: dict[str, dict[str, Any]], extra_sources: dict[str, list[dict[str, str]]]
) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    updates: dict[str, dict[str, Any]] = {}
    stats = {"weak_entities_enriched": 0, "redundant_weak_urls_stripped": 0, "pair_fixed": 0}
    for eid, ent in entities.items():
        if ent["type"] == "place":
            continue
        extra = extra_sources.get(eid, [])
        bad_url = THIEN_HAU_BAD_URL if eid == "thien-hau-cung" else ""
        old_src = _pj(ent.get("source"), [])
        new_src, stripped = _merge_sources(old_src, extra, remove_bad_url=bad_url)
        row_upd: dict[str, Any] = {}
        if eid == "thien-hau-cung" and ent["name"] != "Thiên Hậu Cung Vĩnh Long":
            row_upd["name"] = "Thiên Hậu Cung Vĩnh Long"
            stats["pair_fixed"] = 1
        if new_src != old_src:
            row_upd["source"] = json.dumps(new_src, ensure_ascii=False)
            if extra:
                stats["weak_entities_enriched"] += 1
            elif stripped:
                stats["redundant_weak_urls_stripped"] += 1
        if row_upd:
            updates[eid] = row_upd
    return updates, stats


def _collect_existing_precise_pins(entities: dict[str, dict[str, Any]]) -> set[tuple[float, float]]:
    pins: set[tuple[float, float]] = set()
    for ent in entities.values():
        if ent["type"] == "place":
            continue
        attrs = _pj(ent.get("attributes"), {})
        coords = _pj(ent.get("coordinates"), None)
        if not attrs.get("coords_approximate") and isinstance(coords, list) and len(coords) == 2:
            pins.add(_pin_key(float(coords[0]), float(coords[1])))
    return pins


def _plan_gis_updates(
    entities: dict[str, dict[str, Any]], matched_gis: dict[str, dict[str, Any]]
) -> tuple[dict[str, dict[str, Any]], dict[str, tuple[float, float]]]:
    used_pins = _collect_existing_precise_pins(entities)
    gis_updates: dict[str, dict[str, Any]] = {}
    new_coords: dict[str, tuple[float, float]] = {}
    for eid, item in sorted(matched_gis.items()):
        ent = entities.get(eid)
        if not ent or ent["type"] == "place":
            continue
        lat, lng = round(float(item["lat"]), 6), round(float(item["lng"]), 6)
        assert BBOX[0] <= lat <= BBOX[1] and BBOX[2] <= lng <= BBOX[3], f"Out of bbox: {eid}"
        key = _pin_key(lat, lng)
        if key in used_pins:
            continue
        used_pins.add(key)
        attrs = _pj(ent.get("attributes"), {})
        attrs.pop("coords_approximate", None)
        attrs["coords_source"] = item["source"]
        gis_updates[eid] = {
            "coordinates": json.dumps([lat, lng]),
            "attributes": json.dumps(attrs, ensure_ascii=False),
        }
        new_coords[eid] = (lat, lng)
    return gis_updates, new_coords


def _plan_itineraries(conn: sqlite3.Connection, new_coords: dict[str, tuple[float, float]]) -> list[tuple[str, str]]:
    updates: list[tuple[str, str]] = []
    for row in conn.execute("SELECT id, stops FROM itineraries").fetchall():
        stops = _pj(row["stops"], [])
        changed = False
        new_stops = []
        for st in stops:
            st_copy = dict(st)
            sid = st_copy.get("entityId") or st_copy.get("entity_id") or st_copy.get("id")
            if sid in new_coords:
                st_copy["coordinates"] = [new_coords[sid][0], new_coords[sid][1]]
                changed = True
            new_stops.append(st_copy)
        if changed:
            updates.append((json.dumps(new_stops, ensure_ascii=False), row["id"]))
    return updates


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


def _plan_relationships(
    conn: sqlite3.Connection, entities: dict[str, dict[str, Any]], new_coords: dict[str, tuple[float, float]]
) -> tuple[list[tuple[str, str, str]], int]:
    coords_map: dict[str, tuple[float, float]] = {}
    for eid, ent in entities.items():
        if eid in new_coords:
            coords_map[eid] = new_coords[eid]
        else:
            c = _pj(ent.get("coordinates"), None)
            if isinstance(c, list) and len(c) == 2:
                coords_map[eid] = (float(c[0]), float(c[1]))
    rows = conn.execute("SELECT from_id, to_id, type FROM relationships").fetchall()
    kept: list[tuple[str, str, str]] = []
    pruned_near = 0
    for r in rows:
        u, v, t = r["from_id"], r["to_id"], r["type"]
        if t == "near" and u in coords_map and v in coords_map and _haversine_km(coords_map[u], coords_map[v]) > MAX_NEAR_KM:
            pruned_near += 1
            continue
        kept.append((u, v, t))
    _assert_connected(set(entities), kept)
    return kept, pruned_near


def _apply_sqlite(
    conn: sqlite3.Connection,
    src_updates: dict[str, dict[str, Any]],
    gis_updates: dict[str, dict[str, Any]],
    itin_updates: list[tuple[str, str]],
    kept_rels: list[tuple[str, str, str]],
    pruned_near: int,
) -> None:
    conn.execute("BEGIN IMMEDIATE")
    conn.execute("DELETE FROM entity_snapshot_generation WHERE entity_id NOT IN (SELECT id FROM entities)")
    for eid, fields in src_updates.items():
        if "name" in fields:
            conn.execute("UPDATE entities SET name = ?, source = ? WHERE id = ?", (fields["name"], fields["source"], eid))
        elif "source" in fields:
            conn.execute("UPDATE entities SET source = ? WHERE id = ?", (fields["source"], eid))
    for eid, fields in gis_updates.items():
        conn.execute("UPDATE entities SET coordinates = ?, attributes = ? WHERE id = ?", (fields["coordinates"], fields["attributes"], eid))
    for stops_json, it_id in itin_updates:
        conn.execute("UPDATE itineraries SET stops = ? WHERE id = ?", (stops_json, it_id))
    if pruned_near:
        conn.execute("DELETE FROM relationships")
        conn.executemany("INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)", kept_rels)
    conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
    conn.commit()
    conn.execute("VACUUM")
    conn.execute("ANALYZE")


def run_wave14(db_path: Path, apply: bool) -> dict[str, Any]:
    extra_sources = json.loads(SOURCES_PATH.read_text(encoding="utf-8")) if SOURCES_PATH.exists() else {}
    matched_gis = json.loads(GIS_PATH.read_text(encoding="utf-8")).get("matched", {}) if GIS_PATH.exists() else {}
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities").fetchall()}
        orphan_snaps = conn.execute(
            "SELECT count(*) FROM entity_snapshot_generation WHERE entity_id NOT IN (SELECT id FROM entities)"
        ).fetchone()[0]
        src_updates, src_stats = _plan_source_updates(entities, extra_sources)
        gis_updates, new_coords = _plan_gis_updates(entities, matched_gis)
        itin_updates = _plan_itineraries(conn, new_coords)
        kept_rels, pruned_near = _plan_relationships(conn, entities, new_coords)
        report = {
            "orphan_snapshots_deleted": orphan_snaps,
            **src_stats,
            "gis_coords_upgraded": len(gis_updates),
            "itineraries_coords_synced": len(itin_updates),
            "far_near_edges_pruned": pruned_near,
            "relationships_after": len(kept_rels),
        }
        if apply:
            _apply_sqlite(conn, src_updates, gis_updates, itin_updates, kept_rels, pruned_near)
            REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return report
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply Wave 14 source enrichment, hygiene fixes, and GIS upgrades.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    stats = run_wave14(args.db, apply=args.apply)
    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"[{mode}] {json.dumps(stats, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
