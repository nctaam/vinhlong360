"""Apply Wave 21: prune 6 commercial entities, remap itinerary stop, clean redirects & orphan images."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sqlite3
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "agent"))

from entity_details import DETAIL_TABLES  # noqa: E402

DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = REPO_ROOT / "web" / "data.json"
CFG_PATH = REPO_ROOT / "config" / "province.config.json"
SPEC_PATH = REPO_ROOT / "outputs" / "wave21_commercial_prune.json"
GT_PATH = REPO_ROOT / "outputs" / "ground-truth-9router-verification-2026-10-21.json"
REDIRECTS_PATH = REPO_ROOT / "web-nuxt" / "data" / "entity-redirects.json"
IMG_DIR = REPO_ROOT / "web-nuxt" / "public" / "img" / "entities"
ARCHIVE_DIR = REPO_ROOT / "scratch" / "archive" / "orphan-entity-images-wave21"


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _sha256_lower(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def _assert_connected(surviving: set[str], rel_rows: list[tuple[str, str, str]]) -> None:
    adj: dict[str, set[str]] = defaultdict(set)
    for src, dst, _ in rel_rows:
        adj[src].add(dst)
        adj[dst].add(src)
    start = next(iter(surviving))
    visited = {start}
    queue = deque([start])
    while queue:
        for nb in adj[queue.popleft()]:
            if nb not in visited:
                visited.add(nb)
                queue.append(nb)
    assert len(visited) == len(surviving), f"Disconnected graph: {len(visited)}/{len(surviving)}"


def _plan_relationships(conn: sqlite3.Connection, surviving: set[str]) -> tuple[list[tuple[str, str, str]], int]:
    rows = conn.execute("SELECT from_id, to_id, type FROM relationships").fetchall()
    kept = [
        (r["from_id"], r["to_id"], r["type"])
        for r in rows
        if r["from_id"] in surviving and r["to_id"] in surviving
    ]
    kept_sorted = sorted(set(kept))
    _assert_connected(surviving, kept_sorted)
    return kept_sorted, len(rows) - len(kept_sorted)


def _plan_itineraries(conn: sqlite3.Connection, remaps: dict[str, dict[str, str]]) -> list[tuple[str, str]]:
    updates: list[tuple[str, str]] = []
    for row in conn.execute("SELECT id, stops FROM itineraries").fetchall():
        stops = json.loads(row["stops"] or "[]")
        changed = False
        new_stops: list[dict[str, Any]] = []
        for stop in stops:
            sid = stop.get("id") or stop.get("entityId") or stop.get("entity_id")
            if sid in remaps:
                cfg = remaps[sid]
                out = dict(stop)
                out["id"] = cfg["target_id"]
                if "entityId" in out:
                    out["entityId"] = cfg["target_id"]
                out["time"] = cfg["time"]
                out["note"] = cfg["note"]
                new_stops.append(out)
                changed = True
            else:
                new_stops.append(stop)
        if changed:
            updates.append((json.dumps(new_stops, ensure_ascii=False), row["id"]))
    return updates


def _sync_ground_truth(pruned_ids: set[str], apply: bool) -> dict[str, int]:
    gt = _load_json(GT_PATH)
    sections = ("verifiedDossiers", "ruralPlaceIdCorrections", "mistypedEntities", "truncatedSummaryFixes", "placeSelfIdFixes")
    counts: dict[str, int] = {}
    for key in sections:
        filtered = [item for item in gt.get(key, []) if item.get("entityId") not in pruned_ids]
        gt[key] = filtered
        counts[key] = len(filtered)
    if apply:
        GT_PATH.write_text(json.dumps(gt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return counts


def _clean_redirects(pruned_ids: set[str], apply: bool) -> tuple[int, int]:
    existing: dict[str, str] = _load_json(REDIRECTS_PATH)
    cleaned = {k: v for k, v in existing.items() if k not in pruned_ids and v not in pruned_ids}
    if apply:
        ordered = dict(sorted(cleaned.items()))
        REDIRECTS_PATH.write_text(json.dumps(ordered, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(existing), len(cleaned)


def _clean_images(pruned_ids: set[str], apply: bool) -> list[str]:
    removed: list[str] = []
    if apply:
        ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    for eid in sorted(pruned_ids):
        img = IMG_DIR / f"{eid}.webp"
        if img.exists():
            removed.append(img.name)
            if apply:
                shutil.copy2(img, ARCHIVE_DIR / img.name)
                img.unlink()
    return removed


def _apply_sqlite(
    conn: sqlite3.Connection,
    pruned_ids: set[str],
    rel_rows: list[tuple[str, str, str]],
    itin_updates: list[tuple[str, str]],
) -> None:
    removed = sorted(pruned_ids)
    ph = ",".join("?" for _ in removed)
    existing_tables = {
        r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    }
    child_tables = (*DETAIL_TABLES, "image_suggestions", "entity_snapshot_generation", "entity_changes")

    conn.execute("BEGIN IMMEDIATE")
    for stops_json, it_id in itin_updates:
        conn.execute("UPDATE itineraries SET stops = ? WHERE id = ?", (stops_json, it_id))
    conn.execute("DELETE FROM relationships")
    conn.executemany("INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)", rel_rows)
    for tbl in child_tables:
        if tbl in existing_tables:
            conn.execute(f"DELETE FROM {tbl} WHERE entity_id IN ({ph})", removed)
    if "reports" in existing_tables:
        conn.execute(f"DELETE FROM reports WHERE target_type = 'entity' AND target_id IN ({ph})", removed)
    conn.execute(f"DELETE FROM entities WHERE id IN ({ph})", removed)
    conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
    conn.commit()
    conn.execute("VACUUM")
    conn.execute("ANALYZE")


def sync_hashes() -> dict[str, str]:
    """Update config/province.config.json dataHashes after DB and web/data.json rebuild."""
    cfg = _load_json(CFG_PATH)
    hashes = {
        "dataJsonSha256": _sha256_lower(DATA_JSON_PATH),
        "dbSha256": _sha256_lower(DB_PATH),
    }
    cfg["dataHashes"] = hashes
    CFG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return hashes


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    grp = parser.add_mutually_exclusive_group(required=True)
    grp.add_argument("--dry-run", action="store_true")
    grp.add_argument("--apply", action="store_true")
    grp.add_argument("--sync-hashes", action="store_true")
    grp.add_argument("--sync-gt", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.sync_hashes:
        print(json.dumps({"hashes_synced": sync_hashes()}, indent=2))
        return 0
    spec = _load_json(SPEC_PATH)
    pruned_ids = {item["id"] for item in spec["removed_entities"]}
    if args.sync_gt:
        print(json.dumps({"gt_synced": _sync_ground_truth(pruned_ids, apply=True)}, indent=2))
        return 0

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    all_ids = {r["id"] for r in conn.execute("SELECT id FROM entities").fetchall()}
    missing = sorted(pruned_ids - all_ids)
    assert not missing, f"Missing target IDs in DB: {missing}"

    surviving = all_ids - pruned_ids
    rel_rows, rels_removed = _plan_relationships(conn, surviving)
    itin_updates = _plan_itineraries(conn, spec["itinerary_remaps"])
    redir_before, redir_after = _clean_redirects(pruned_ids, args.apply)
    removed_imgs = _clean_images(pruned_ids, args.apply)
    gt_counts = _sync_ground_truth(pruned_ids, args.apply)
    if args.apply:
        _apply_sqlite(conn, pruned_ids, rel_rows, itin_updates)
    conn.close()

    print(json.dumps({
        "mode": "apply" if args.apply else "dry-run",
        "entities_before": len(all_ids),
        "entities_after": len(surviving),
        "pruned_count": len(pruned_ids),
        "rels_removed": rels_removed,
        "rels_after": len(rel_rows),
        "itineraries_updated": len(itin_updates),
        "redirects_before_after": [redir_before, redir_after],
        "orphan_images_removed": removed_imgs,
        "gt_counts": gt_counts,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
