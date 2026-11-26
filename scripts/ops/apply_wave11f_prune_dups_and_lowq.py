#!/usr/bin/env python3
"""Wave 11F: prune 34 verified duplicate and unnamed/low-quality entities with 301 redirects."""

from __future__ import annotations

import argparse
import json
import math
import sqlite3
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "agent"))

from entity_details import DETAIL_TABLES, sync_entity_details  # noqa: E402

DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
GT_PATH = REPO_ROOT / "outputs" / "ground-truth-9router-verification-2026-10-21.json"
REDIRECTS_PATH = REPO_ROOT / "web-nuxt" / "data" / "entity-redirects.json"
CONTEXTUAL_PATH = REPO_ROOT / "agent" / "data" / "contextual_texts.json"
HIERARCHICAL_RELS = frozenset({"located_in", "contains", "part_of"})

GROUP_A_DUPLICATES: dict[str, str] = {
    "lang-nghe-do-go-tre-ham-giang": "lang-nghe-tieu-thu-cong-nghiep-tre-ham-giang-co-so-tri-canh",
    "lang-hoa-kieng-va-cay-giong-cho-lach": "lang-hoa-kieng-cai-mon-cho-lach",
    "cua-bien-thanh-phu": "cua-bien-ben-tre",
    "ngheu-thanh-hai": "ngheu-ben-tre",
    "dua-sap-cang-long": "dua-sap-cau-ke",
    "banh-tet-tu-quy-hai-ly": "banh-tet-tra-cuon",
    "tranh-dua-cocohand": "xuong-thu-cong-cocohand-vuon-dua-huu-co",
    "homestay-lang-be": "khu-du-lich-lang-be",
    "homestay-cu-lao-may": "du-lich-sinh-thai-cu-lao-may-nam-khanh",
    "mieu-ba-chua-xu-tra-vinh": "mieu-ba-chua-xu-tan-quy",
    "tom-cang-xanh-lot-an-thanh": "tom-cang-xanh-ben-tre",
    "tom-kho-cham-mam-chua-ngot-duyen-hai": "tom-duyen-hai",
    "ngay-hoi-trai-cay": "ngay-hoi-thanh-tra",
    "vuon-xoai-tu-quy-thanh-son": "xoai-tu-quy",
}

GROUP_B_LOW_QUALITY: dict[str, str] = {
    "homestay-cu-lao-dai": "cu-lao-dai",
    "duyen-hai-homestay": "bien-ba-dong",
    "homestay-khmer-tra-vinh": "chua-ang",
    "bun-nuoc-leo-tra-vinh-tai-vinh-long": "bun-nuoc-leo-tra-vinh",
    "quan-bun-nuoc-leo-cho-tra-vinh-tra-vinh": "bun-nuoc-leo-tra-vinh",
    "quan-hai-san-duyen-hai-cho-duyen-hai-tra-vinh": "bien-ba-dong",
    "quan-hai-san-my-long-bai-bien-my-long-tra-vinh": "bien-ba-dong",
    "quan-bun-rieu-cua-cho-cu-tra-vinh-tra-vinh": "cho-tra-vinh-cho-trung-tam-tra-vinh",
    "chao-am-cho-chau-thanh-tra-vinh": "chao-am-tra-vinh",
    "tiem-banh-che-gan-chua-ang-angkor-borei-tra-vinh": "chua-ang",
    "ca-phe-xua-tra-vinh": "ao-ba-om",
    "ca-phe-vuon-dua-tra-vinh": "ao-ba-om",
    "di-ghe-tam-ban": "cheo-xuong-rach-an-binh",
    "nau-ruou-dua": "ruou-dua-ben-tre",
    "tour-dem-miet-vuon-vinh-long": "cu-lao-an-binh",
    "chua-quang-minh-phu-phung": "vuon-trai-cay-cai-mon",
    "bai-tam-con-phu-binh": "cu-lao-an-binh",
    "vuon-buoi-xanh-vietgap-tu-o": "buoi-nam-roi-binh-minh",
    "son-hao---hai-san": "nha-hang-phuong-thuy",
    "du-lich-sinh-thai-cong-dong-thanh-phong-ben-tre": "rung-ngap-man-thanh-phong",
}

MERGE_MAP: dict[str, str] = {**GROUP_A_DUPLICATES, **GROUP_B_LOW_QUALITY}


def _parse_json(raw: Any, default: Any) -> Any:
    if not raw:
        return default
    if isinstance(raw, type(default)):
        return raw
    try:
        return json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return default


def _coords_of(row: dict[str, Any]) -> tuple[float, float] | None:
    coords = _parse_json(row.get("coordinates"), None)
    if isinstance(coords, dict) and coords.get("lat") is not None and coords.get("lng") is not None:
        return float(coords["lat"]), float(coords["lng"])
    if isinstance(coords, list) and len(coords) == 2:
        return float(coords[0]), float(coords[1])
    return None


def _haversine_km(c1: tuple[float, float], c2: tuple[float, float]) -> float:
    p1, p2 = math.radians(c1[0]), math.radians(c2[0])
    dp, dl = math.radians(c2[0] - c1[0]), math.radians(c2[1] - c1[1])
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 12742.0 * math.asin(math.sqrt(a))


def _load_gt_locked() -> set[str]:
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
    locked: set[str] = set()
    for sec in ("verifiedDossiers", "ruralPlaceIdCorrections", "mistypedEntities", "truncatedSummaryFixes", "placeSelfIdFixes"):
        for item in gt.get(sec, []):
            if item.get("entityId"):
                locked.add(item["entityId"])
    return locked


def _validate_mapping_pairs(entities: dict[str, dict[str, Any]]) -> None:
    assert len(MERGE_MAP) == 34, f"Expected 34 entries, got {len(MERGE_MAP)}"
    for src, dst in MERGE_MAP.items():
        assert src in entities, f"Missing source entity: {src}"
        assert dst in entities, f"Missing target entity: {dst}"
        assert src != dst and dst not in MERGE_MAP, f"Invalid/chained mapping: {src} -> {dst}"
        assert entities[src]["type"] != "place" and entities[dst]["type"] != "place", f"Place involved: {src}->{dst}"


def _validate_ward_and_gt(entities: dict[str, dict[str, Any]]) -> None:
    gt_overlap = set(MERGE_MAP) & _load_gt_locked()
    assert not gt_overlap, f"Overlaps R10.12 ground-truth IDs: {sorted(gt_overlap)}"
    surviving = set(entities) - set(MERGE_MAP)
    wards_before = {e["placeId"] for e in entities.values() if e["type"] != "place" and e.get("placeId")}
    wards_after = {entities[eid]["placeId"] for eid in surviving if entities[eid]["type"] != "place" and entities[eid].get("placeId")}
    assert not (wards_before - wards_after), f"Lost ward coverage: {sorted(wards_before - wards_after)}"


def _validate_itinerary_refs(conn: sqlite3.Connection) -> None:
    for it in conn.execute("SELECT id, stops FROM itineraries").fetchall():
        stop_ids = {st.get(k) for st in _parse_json(it["stops"], []) for k in ("entityId", "entity_id", "id")}
        bad = stop_ids & set(MERGE_MAP)
        assert not bad, f"Itinerary {it['id']} references pruned stops: {sorted(bad)}"


def _validate_invariants(conn: sqlite3.Connection, entities: dict[str, dict[str, Any]]) -> None:
    _validate_mapping_pairs(entities)
    _validate_ward_and_gt(entities)
    _validate_itinerary_refs(conn)


def _build_attr_updates(entities: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    updates: dict[str, dict[str, Any]] = {}
    for src, dst in GROUP_A_DUPLICATES.items():
        s_row, d_row = entities[src], entities[dst]
        s_attrs = _parse_json(s_row.get("attributes"), {})
        d_attrs = dict(_parse_json(d_row.get("attributes"), {}))
        col_patch: dict[str, Any] = {}
        changed = False
        for field in ("phone", "website", "hours"):
            s_val = s_row.get(field) or s_attrs.get(field)
            if s_val and not d_row.get(field) and not d_attrs.get(field):
                col_patch[field] = s_val
                d_attrs[field] = s_val
                changed = True
        if src == "tranh-dua-cocohand":
            for key in ("ocop", "ocop_star", "ocop_certified"):
                if s_attrs.get(key) is not None and d_attrs.get(key) is None:
                    d_attrs[key] = s_attrs[key]
                    changed = True
        if changed:
            updates[dst] = {"cols": col_patch, "attrs": d_attrs, "type": d_row["type"]}
    return updates


def _can_remap_edge(
    nu: str, nv: str, rel_type: str, entities: dict[str, dict[str, Any]], deg: dict[str, int]
) -> bool:
    if rel_type == "located_in":
        return entities[nu].get("placeId") == nv
    if rel_type == "produced_in":
        return (
            entities[nu]["type"] in {"product", "dish"}
            and entities[nv]["type"] in {"craft_village", "place"}
            and entities[nu].get("area") == entities[nv].get("area")
        )
    if rel_type == "near":
        cu, cv = _coords_of(entities[nu]), _coords_of(entities[nv])
        if not (cu and cv and _haversine_km(cu, cv) <= 45.0):
            return False
    if rel_type not in HIERARCHICAL_RELS and (deg[nu] >= 115 or deg[nv] >= 115):
        return False
    return True


def _record_edge(kept: set[tuple[str, str, str]], deg: dict[str, int], u: str, v: str, rel_type: str) -> None:
    kept.add((u, v, rel_type))
    if rel_type not in HIERARCHICAL_RELS:
        deg[u] += 1
        deg[v] += 1


def _collect_surviving_edges(
    rels: list[tuple[str, str, str]], surviving: set[str]
) -> tuple[set[tuple[str, str, str]], dict[str, int]]:
    kept: set[tuple[str, str, str]] = set()
    deg: dict[str, int] = defaultdict(int)
    for u, v, t in rels:
        if u in surviving and v in surviving:
            _record_edge(kept, deg, u, v, t)
    return kept, deg


def _remap_touched_edges(
    rels: list[tuple[str, str, str]],
    surviving: set[str],
    entities: dict[str, dict[str, Any]],
    kept: set[tuple[str, str, str]],
    deg: dict[str, int],
) -> None:
    for u, v, t in rels:
        if u in surviving and v in surviving:
            continue
        nu, nv = MERGE_MAP.get(u, u), MERGE_MAP.get(v, v)
        valid_endpoints = nu != nv and nu in surviving and nv in surviving and (nu, nv, t) not in kept
        if valid_endpoints and _can_remap_edge(nu, nv, t, entities, deg):
            _record_edge(kept, deg, nu, nv, t)


def _safe_remap_relationships(conn: sqlite3.Connection, entities: dict[str, dict[str, Any]]) -> list[tuple[str, str, str]]:
    rels = [(r["from_id"], r["to_id"], r["type"]) for r in conn.execute("SELECT from_id, to_id, type FROM relationships")]
    surviving = set(entities) - set(MERGE_MAP)
    kept, deg = _collect_surviving_edges(rels, surviving)
    _remap_touched_edges(rels, surviving, entities, kept, deg)
    _assert_connected(surviving, kept)
    return sorted(kept)


def _assert_connected(surviving: set[str], edges: set[tuple[str, str, str]]) -> None:
    assert len(edges) >= 6800, f"Too few surviving relationships: {len(edges)}"
    adj: dict[str, set[str]] = defaultdict(set)
    for u, v, _ in edges:
        adj[u].add(v)
        adj[v].add(u)
    start = next(iter(surviving))
    visited = {start}
    q = deque([start])
    while q:
        for nb in adj[q.popleft()]:
            if nb not in visited:
                visited.add(nb)
                q.append(nb)
    assert len(visited) == len(surviving), f"Disconnected graph: {len(visited)}/{len(surviving)}"


def _plan_redirects(surviving: set[str]) -> dict[str, str]:
    existing = json.loads(REDIRECTS_PATH.read_text(encoding="utf-8"))
    out = {k: nv for k, v in existing.items() if (nv := MERGE_MAP.get(v, v)) != k}
    out.update(MERGE_MAP)
    for src, dst in out.items():
        assert dst in surviving and src not in surviving and dst not in out, f"Bad redirect {src} -> {dst}"
    return dict(sorted(out.items()))


def _clean_contextual_texts(apply: bool) -> int:
    data = json.loads(CONTEXTUAL_PATH.read_text(encoding="utf-8"))
    texts = data.get("texts") or {}
    removed = [k for k in MERGE_MAP if k in texts]
    if apply and removed:
        for k in removed:
            texts.pop(k, None)
        data["count"] = len(texts)
        CONTEXTUAL_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(removed)


def _apply_sqlite(
    conn: sqlite3.Connection,
    updates: dict[str, dict[str, Any]],
    remapped_rels: list[tuple[str, str, str]],
) -> None:
    removed = sorted(MERGE_MAP)
    placeholders = ",".join("?" for _ in removed)
    conn.execute("BEGIN IMMEDIATE")
    for eid, patch in updates.items():
        sets = ["attributes = ?"] + [f'"{col}" = ?' for col in patch["cols"]]
        vals = [json.dumps(patch["attrs"], ensure_ascii=False), *patch["cols"].values(), eid]
        conn.execute(f"UPDATE entities SET {', '.join(sets)} WHERE id = ?", vals)
        sync_entity_details(conn, False, eid, patch["type"], patch["attrs"])
    conn.execute("DELETE FROM relationships")
    conn.executemany("INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)", remapped_rels)
    for tbl in (*DETAIL_TABLES, "image_suggestions", "entity_snapshot_generation", "entity_changes"):
        conn.execute(f"DELETE FROM {tbl} WHERE entity_id IN ({placeholders})", removed)
    conn.execute(f"DELETE FROM reports WHERE target_type = 'entity' AND target_id IN ({placeholders})", removed)
    conn.execute(f"DELETE FROM entities WHERE id IN ({placeholders})", removed)
    conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
    conn.commit()
    conn.execute("VACUUM")
    conn.execute("ANALYZE")


def run_wave11f(db_path: Path, apply: bool) -> dict[str, Any]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities").fetchall()}
        _validate_invariants(conn, entities)
        surviving = set(entities) - set(MERGE_MAP)
        updates = _build_attr_updates(entities)
        remapped_rels = _safe_remap_relationships(conn, entities)
        redirects = _plan_redirects(surviving)
        ctx_removed = _clean_contextual_texts(apply)
        if apply:
            _apply_sqlite(conn, updates, remapped_rels)
            REDIRECTS_PATH.write_text(json.dumps(redirects, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return {
            "entities_before": len(entities),
            "entities_after": len(surviving),
            "removed": len(MERGE_MAP),
            "attr_backfilled": sorted(updates),
            "relationships_after": len(remapped_rels),
            "redirects_after": len(redirects),
            "contextual_removed": ctx_removed,
        }
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Wave 11F: prune 34 duplicate and low-quality entities.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--apply", action="store_true", help="Persist changes to SQLite, redirects, and contextual cache.")
    args = parser.parse_args()
    stats = run_wave11f(args.db, apply=args.apply)
    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"[{mode}] {json.dumps(stats, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
