#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 36B: Enrich 120 post-7/2025 place profiles and sync official sources/citations across all 125 places."""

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
SPEC_PATH = ROOT / "outputs" / "wave36b_places.json"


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


def _collect_updates(conn: sqlite3.Connection, entities_spec: dict) -> list[dict]:
    updates = []
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for eid, spec in sorted(entities_spec.items()):
        row = conn.execute(
            "SELECT id, description, source, attributes FROM entities WHERE id = ? AND type = 'place'",
            (eid,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Missing place id in DB: {eid}")
        attrs = json.loads(row["attributes"] or "{}")
        attrs.update(spec.get("attrs_patch", {}))
        updates.append({
            "id": eid,
            "description": spec.get("description", row["description"]),
            "source": json.dumps(spec["source"], ensure_ascii=False),
            "attributes": json.dumps(attrs, ensure_ascii=False),
            "updatedAt": now_iso,
        })
    return updates


def _rebuild_fts(conn: sqlite3.Connection) -> None:
    has_fts = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'entities_fts'"
    ).fetchone()
    if has_fts:
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")


def _write_db(conn: sqlite3.Connection, updates: list[dict]) -> None:
    for u in updates:
        conn.execute(
            "UPDATE entities SET description = ?, source = ?, attributes = ?, updatedAt = ? WHERE id = ?",
            (u["description"], u["source"], u["attributes"], u["updatedAt"], u["id"]),
        )
    _rebuild_fts(conn)
    conn.commit()


def main() -> int:
    """CLI entrypoint for Wave 36B place enrichment updates and hash sync."""
    parser = argparse.ArgumentParser(description="Apply Wave 36B place enrichment & citation updates.")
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
    try:
        updates = _collect_updates(conn, spec["entities"])
        print(f"Wave 36B plan: {len(updates)} place entities ready.")
        if args.dry_run or not args.apply:
            return 0
        _write_db(conn, updates)
        print("Applied Wave 36B place updates and rebuilt entities_fts.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
