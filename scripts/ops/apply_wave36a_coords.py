#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 36A: Update verified GPS coordinates and coords_approximate=false for physical venues."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CONFIG_PATH = ROOT / "config" / "province.config.json"
SPEC_PATH = ROOT / "outputs" / "wave36a_coords.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def sync_hashes() -> None:
    """Recompute SHA-256 hashes of data.json and SQLite DB in province.config.json."""
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"] = {
        "dataJsonSha256": _sha256(DATA_JSON_PATH),
        "dbSha256": _sha256(DB_PATH),
    }
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", cfg["dataHashes"])


def _update_located_in(conn: sqlite3.Connection, eid: str, new_place_id: str) -> None:
    if not new_place_id:
        return
    conn.execute("DELETE FROM relationships WHERE from_id = ? AND type = 'located_in'", (eid,))
    conn.execute(
        "INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, 'located_in')",
        (eid, new_place_id),
    )


def _rebuild_fts(conn: sqlite3.Connection) -> None:
    has_fts = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'entities_fts'"
    ).fetchone()
    if has_fts:
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")


def main() -> int:
    """CLI entrypoint for Wave 36A verified coordinate updates."""
    parser = argparse.ArgumentParser(description="Apply Wave 36A verified GPS coordinate updates.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--sync-hashes", action="store_true")
    args = parser.parse_args()

    if args.sync_hashes:
        sync_hashes()
        return 0

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        updates = []
        for eid, item in sorted(spec["entities"].items()):
            row = conn.execute(
                "SELECT id, coordinates, attributes, placeId, address FROM entities WHERE id = ?",
                (eid,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Missing entity id in DB: {eid}")
            attrs = json.loads(row["attributes"] or "{}")
            attrs.update(item.get("attrs_patch", {}))
            updates.append({
                "id": eid,
                "coordinates": json.dumps(item["coordinates"], ensure_ascii=False),
                "attributes": json.dumps(attrs, ensure_ascii=False),
                "placeId": item.get("placeId", row["placeId"]),
                "old_placeId": row["placeId"],
                "address": item.get("address", row["address"]),
                "updatedAt": now_iso,
            })

        moved = [f"{u['id']}: {u['old_placeId']} -> {u['placeId']}" for u in updates if u["placeId"] != u["old_placeId"]]
        print(f"Wave 36A plan: {len(updates)} physical venues ready ({len(moved)} placeId fixes).")
        for line in moved:
            print("  MOVE", line)
        if args.dry_run or not args.apply:
            return 0

        for u in updates:
            conn.execute(
                "UPDATE entities SET coordinates = ?, attributes = ?, placeId = ?, address = ?, updatedAt = ? WHERE id = ?",
                (u["coordinates"], u["attributes"], u["placeId"], u["address"], u["updatedAt"], u["id"]),
            )
            if u["placeId"] != u["old_placeId"]:
                _update_located_in(conn, u["id"], u["placeId"])
        _rebuild_fts(conn)
        conn.commit()
        print("Applied Wave 36A coordinate updates and rebuilt entities_fts.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
