"""Apply Wave 17 curation: source upgrades, Mang Thit boundary notes, 2 dup merges, 11 new entities."""
from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
import sys
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "agent"))

from entity_details import DETAIL_TABLES, JSONB_COLUMNS, KIND_TABLE, split_typed  # noqa: E402
from entity_schemas import KIND_OF_TYPE  # noqa: E402

DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
SPEC_PATH = REPO_ROOT / "outputs" / "wave17_sources_and_new_entities.json"
REDIRECTS_PATH = REPO_ROOT / "web-nuxt" / "data" / "entity-redirects.json"
CONTEXTUAL_PATH = REPO_ROOT / "web-nuxt" / "data" / "contextual-texts.json"
ENTITY_IMG_DIR = REPO_ROOT / "web-nuxt" / "public" / "img" / "entities"
ORPHAN_ARCHIVE_DIR = REPO_ROOT / "scratch" / "archive" / "orphan-entity-images-wave17"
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


def _extract_domain(url: str) -> str:
    if "://" not in url:
        return ""
    return url.split("://", 1)[1].split("/", 1)[0].lower().removeprefix("www.")


def _pin_key(lat: float, lng: float) -> tuple[float, float]:
    return (round(float(lat), 5), round(float(lng), 5))


def _norm_source_key(item: dict[str, Any]) -> str:
    url = str(item.get("url") or "").strip()
    if url:
        return url.rstrip("/").lower()
    return f"title:{str(item.get('title') or '').strip().lower()}"


def _merge_sources(
    old_raw: Any,
    add_sources: list[dict[str, Any]],
    weak_domains: set[str],
    extra_from_dup: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    kept: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    for item in [*(_pj(old_raw, [])), *(extra_from_dup or []), *add_sources]:
        if not isinstance(item, dict):
            continue
        url = str(item.get("url") or "").strip()
        if _extract_domain(url) in weak_domains:
            continue
        if not url and not str(item.get("title") or "").strip():
            continue
        key = _norm_source_key(item)
        if key not in seen_urls:
            seen_urls.add(key)
            kept.append(item)
    return kept


def _assert_connected(node_ids: set[str], edges: set[tuple[str, str, str]]) -> None:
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


def _repoint_existing_edges(
    conn: sqlite3.Connection,
    surviving_ids: set[str],
    dup_map: dict[str, str],
    entities_by_id: dict[str, dict[str, Any]],
) -> tuple[set[tuple[str, str, str]], int, int]:
    edges: set[tuple[str, str, str]] = set()
    repointed = 0
    dropped = 0
    canon_set = set(dup_map.values())

    for row in conn.execute("SELECT from_id, to_id, type FROM relationships").fetchall():
        u = dup_map.get(row["from_id"], row["from_id"])
        v = dup_map.get(row["to_id"], row["to_id"])
        rel_type = row["type"]
        if u != row["from_id"] or v != row["to_id"]:
            repointed += 1
        if u == v or u not in surviving_ids or v not in surviving_ids:
            dropped += 1
            continue
        canon_place = entities_by_id[u].get("placeId") if u in canon_set else None
        if rel_type == "located_in" and canon_place and v != canon_place:
            continue
        edges.add((u, v, rel_type))
    return edges, repointed, dropped


def _plan_relationships(
    conn: sqlite3.Connection,
    surviving_ids: set[str],
    dup_map: dict[str, str],
    new_entities: list[dict[str, Any]],
    entities_by_id: dict[str, dict[str, Any]],
) -> tuple[list[tuple[str, str, str]], dict[str, int]]:
    edges, repointed, dropped = _repoint_existing_edges(conn, surviving_ids, dup_map, entities_by_id)
    added = 0
    for ent in new_entities:
        eid = ent["id"]
        for rel in ent.get("extra_relationships", []):
            target = rel["to_id"]
            assert target in surviving_ids, f"Invalid relationship target {target} for {eid}"
            triple = (eid, target, rel["type"])
            if triple not in edges:
                edges.add(triple)
                added += 1
    _assert_connected(surviving_ids, edges)
    return sorted(edges), {"repointed": repointed, "dropped_loops": dropped, "added_edges": added}


def _collect_used_pins(entities: dict[str, dict[str, Any]], dup_map: dict[str, str]) -> set[tuple[float, float]]:
    pins: set[tuple[float, float]] = set()
    for eid, ent in entities.items():
        if eid in dup_map:
            continue
        coords = _pj(ent.get("coordinates"), None)
        if isinstance(coords, list) and len(coords) == 2 and coords[0] is not None and coords[1] is not None:
            pins.add(_pin_key(coords[0], coords[1]))
    return pins


def _plan_entity_updates(
    entities: dict[str, dict[str, Any]], spec: dict[str, Any], weak_domains: set[str], now_iso: str
) -> dict[str, dict[str, Any]]:
    updates: dict[str, dict[str, Any]] = {}
    for item in spec["source_upgrades"]:
        eid = item["id"]
        merged = _merge_sources(entities[eid].get("source"), item["add_sources"], weak_domains)
        assert merged, f"No sources left for {eid}"
        updates[eid] = {"source": json.dumps(merged, ensure_ascii=False), "updatedAt": now_iso}

    for item in spec["mang_thit_clarifications"]:
        eid = item["id"]
        merged = _merge_sources(entities[eid].get("source"), item["add_sources"], weak_domains)
        updates[eid] = {
            "summary": item["summary"],
            "description": item["description"],
            "source": json.dumps(merged, ensure_ascii=False),
            "updatedAt": now_iso,
        }

    for merge in spec["duplicate_merges"]:
        _apply_dup_merge_to_canonical(entities, merge, weak_domains, now_iso, updates)
    return updates


def _apply_dup_merge_to_canonical(
    entities: dict[str, dict[str, Any]],
    merge: dict[str, Any],
    weak_domains: set[str],
    now_iso: str,
    updates: dict[str, dict[str, Any]],
) -> None:
    dup_ent, canon_ent = entities[merge["duplicate_id"]], entities[merge["canonical_id"]]
    merged = _merge_sources(canon_ent.get("source"), [], weak_domains, extra_from_dup=_pj(dup_ent.get("source"), []))
    canon_attrs = dict(_pj(canon_ent.get("attributes"), {}))
    alt_names = list(canon_attrs.get("alternate_names") or [])
    if merge["alternate_name"] not in alt_names:
        alt_names.append(merge["alternate_name"])
    canon_attrs["alternate_names"] = alt_names
    updates.setdefault(merge["canonical_id"], {}).update({
        "source": json.dumps(merged, ensure_ascii=False),
        "attributes": json.dumps(canon_attrs, ensure_ascii=False),
        "updatedAt": now_iso,
    })


def _build_new_row(ent: dict[str, Any], uni: dict[str, Any], lat: float, lng: float, now_iso: str) -> dict[str, Any]:
    return {
        "id": ent["id"], "type": ent["type"], "name": ent["name"],
        "summary": ent["summary"], "description": ent["description"],
        "placeId": ent["placeId"], "confidence": ent["confidence"],
        "season": json.dumps(ent["season"], ensure_ascii=False),
        "attributes": json.dumps(ent["attributes"], ensure_ascii=False),
        "source": json.dumps(ent["source"], ensure_ascii=False),
        "images": json.dumps(ent["images"], ensure_ascii=False),
        "coordinates": json.dumps([round(lat, 6), round(lng, 6)]),
        "area": ent["area"], "level": None, "parentId": None, "legacyArea": ent.get("legacyArea"),
        "updatedAt": now_iso, "created_at": now_iso, "status": None, "verified": ent.get("verified", 1),
        "address": uni.get("address", ent.get("address")), "phone": None, "website": None,
        "hours": uni.get("hours"), "price_range": None, "sub_category": uni.get("sub_category"),
        "best_time": uni.get("best_time"), "highlight": uni.get("highlight"), "revision": 1,
    }


def _validate_new_entity_inputs(
    ent: dict[str, Any],
    entities: dict[str, dict[str, Any]],
    used_pins: set[tuple[float, float]],
) -> tuple[float, float]:
    eid = ent["id"]
    assert eid not in entities, f"Entity already exists: {eid}"
    place = entities.get(ent["placeId"])
    assert place is not None and place["type"] == "place", f"Invalid placeId for {eid}"
    lat, lng = float(ent["coordinates"][0]), float(ent["coordinates"][1])
    assert BBOX[0] <= lat <= BBOX[1], f"Lat out of bbox: {eid}"
    assert BBOX[2] <= lng <= BBOX[3], f"Lng out of bbox: {eid}"
    pk = _pin_key(lat, lng)
    assert pk not in used_pins, f"Coordinate collision for {eid} at {pk}"
    used_pins.add(pk)
    img_file = ENTITY_IMG_DIR / f"{eid}.webp"
    assert img_file.exists(), f"Missing WebP: {img_file}"
    assert img_file.stat().st_size > 0, f"Empty WebP: {img_file}"
    return lat, lng


def _prepare_one_new_entity(
    ent: dict[str, Any],
    entities: dict[str, dict[str, Any]],
    used_pins: set[tuple[float, float]],
    now_iso: str,
) -> tuple[dict[str, Any], tuple[str, str, dict[str, Any]] | None]:
    eid = ent["id"]
    lat, lng = _validate_new_entity_inputs(ent, entities, used_pins)
    uni, det, skipped = split_typed(ent["type"], ent.get("attributes") or {})
    assert not skipped, f"Uncoercible typed attrs on {eid}: {skipped}"
    cti_table = KIND_TABLE.get(KIND_OF_TYPE.get(ent["type"]) or "")
    cti_entry = (eid, cti_table, det) if (cti_table and det) else None
    return _build_new_row(ent, uni, lat, lng, now_iso), cti_entry


def _plan_new_entities(
    entities: dict[str, dict[str, Any]],
    new_entities: list[dict[str, Any]],
    used_pins: set[tuple[float, float]],
    now_iso: str,
) -> tuple[list[dict[str, Any]], list[tuple[str, str, dict[str, Any]]]]:
    new_rows: list[dict[str, Any]] = []
    cti_inserts: list[tuple[str, str, dict[str, Any]]] = []
    for ent in new_entities:
        row, cti_entry = _prepare_one_new_entity(ent, entities, used_pins, now_iso)
        new_rows.append(row)
        if cti_entry:
            cti_inserts.append(cti_entry)
    return new_rows, cti_inserts


def _plan_redirects(dup_map: dict[str, str]) -> dict[str, str]:
    existing: dict[str, str] = json.loads(REDIRECTS_PATH.read_text(encoding="utf-8"))
    updated = {k: dup_map.get(v, v) for k, v in existing.items()}
    for dup_id, canon_id in dup_map.items():
        assert dup_id not in updated or updated[dup_id] == canon_id, f"Redirect conflict on {dup_id}"
        updated[dup_id] = canon_id
    return dict(sorted(updated.items()))


def _delete_duplicates_sqlite(conn: sqlite3.Connection, dup_map: dict[str, str]) -> None:
    dup_list = sorted(dup_map)
    ph_dup = ",".join("?" for _ in dup_list)
    existing_tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    for tbl in (*DETAIL_TABLES, "image_suggestions", "entity_snapshot_generation", "entity_changes"):
        if tbl in existing_tables:
            conn.execute(f"DELETE FROM {tbl} WHERE entity_id IN ({ph_dup})", dup_list)
    if "reports" in existing_tables:
        conn.execute(f"DELETE FROM reports WHERE target_type = 'entity' AND target_id IN ({ph_dup})", dup_list)
    conn.execute(f"DELETE FROM entities WHERE id IN ({ph_dup})", dup_list)


def _write_sqlite(
    conn: sqlite3.Connection,
    entity_updates: dict[str, dict[str, Any]],
    new_rows: list[dict[str, Any]],
    cti_inserts: list[tuple[str, str, dict[str, Any]]],
    rel_rows: list[tuple[str, str, str]],
    dup_map: dict[str, str],
) -> None:
    conn.execute("BEGIN IMMEDIATE")
    for eid, cols in entity_updates.items():
        sets = ", ".join(f"{k} = ?" for k in cols)
        conn.execute(f"UPDATE entities SET {sets} WHERE id = ?", [*cols.values(), eid])
    for row in new_rows:
        cols = list(row.keys())
        ph = ",".join("?" for _ in cols)
        conn.execute(f"INSERT INTO entities ({','.join(cols)}) VALUES ({ph})", list(row.values()))
    for eid, tbl, det in cti_inserts:
        cols = list(det.keys())
        vals = [json.dumps(v, ensure_ascii=False) if c in JSONB_COLUMNS else v for c, v in det.items()]
        ph = ",".join("?" for _ in cols)
        conn.execute(f"INSERT INTO {tbl} (entity_id, {','.join(cols)}) VALUES (?, {ph})", [eid, *vals])

    conn.execute("DELETE FROM relationships")
    conn.executemany("INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)", rel_rows)
    _delete_duplicates_sqlite(conn, dup_map)
    conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
    conn.commit()
    conn.execute("VACUUM")
    conn.execute("ANALYZE")


def _update_side_files(
    new_redirects: dict[str, str], dup_map: dict[str, str], dup_imgs: list[Path], ctx_removed: int
) -> None:
    redir_text = json.dumps(new_redirects, ensure_ascii=False, indent=2) + "\n"
    if not REDIRECTS_PATH.exists() or REDIRECTS_PATH.read_text(encoding="utf-8") != redir_text:
        REDIRECTS_PATH.write_text(redir_text, encoding="utf-8")
    if ctx_removed and CONTEXTUAL_PATH.exists():
        ctx_data = json.loads(CONTEXTUAL_PATH.read_text(encoding="utf-8"))
        for dup_id in dup_map:
            ctx_data.get("texts", {}).pop(dup_id, None)
        ctx_data["count"] = len(ctx_data.get("texts", {}))
        CONTEXTUAL_PATH.write_text(json.dumps(ctx_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if dup_imgs:
        ORPHAN_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
        for path in dup_imgs:
            shutil.copy2(path, ORPHAN_ARCHIVE_DIR / path.name)
            path.unlink()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true")
    group.add_argument("--apply", action="store_true")
    return parser.parse_args()


def _count_contextual_hits(dup_map: dict[str, str]) -> int:
    if not CONTEXTUAL_PATH.exists():
        return 0
    texts = json.loads(CONTEXTUAL_PATH.read_text(encoding="utf-8")).get("texts") or {}
    return sum(1 for dup_id in dup_map if dup_id in texts)


def _load_dup_map(spec: dict[str, Any], entities: dict[str, dict[str, Any]]) -> dict[str, str]:
    dup_map = {m["duplicate_id"]: m["canonical_id"] for m in spec["duplicate_merges"]}
    for dup_id, canon_id in dup_map.items():
        assert dup_id in entities and canon_id in entities, f"Missing duplicate/canonical id: {dup_id}->{canon_id}"
    return dup_map


def main() -> int:
    args = _parse_args()
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities").fetchall()}
    dup_map = _load_dup_map(spec, entities)

    entity_updates = _plan_entity_updates(entities, spec, set(spec.get("weak_domains_strip", [])), now_iso)
    new_rows, cti_inserts = _plan_new_entities(entities, spec["new_entities"], _collect_used_pins(entities, dup_map), now_iso)
    surviving_ids = (set(entities) - set(dup_map)) | {r["id"] for r in new_rows}
    rel_rows, rel_stats = _plan_relationships(conn, surviving_ids, dup_map, spec["new_entities"], entities)
    new_redirects = _plan_redirects(dup_map)
    dup_imgs = [ENTITY_IMG_DIR / f"{d}.webp" for d in dup_map if (ENTITY_IMG_DIR / f"{d}.webp").exists()]

    print(json.dumps({
        "mode": "apply" if args.apply else "dry-run",
        "entities_before": len(entities), "entities_after": len(surviving_ids),
        "new_entities": [r["id"] for r in new_rows], "cti_inserts": len(cti_inserts),
        "rel_stats": rel_stats, "relationships_total": len(rel_rows),
        "redirects_total": len(new_redirects), "dup_images_to_archive": [p.name for p in dup_imgs],
    }, ensure_ascii=False, indent=2))

    if args.apply:
        _write_sqlite(conn, entity_updates, new_rows, cti_inserts, rel_rows, dup_map)
        _update_side_files(new_redirects, dup_map, dup_imgs, _count_contextual_hits(dup_map))
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
