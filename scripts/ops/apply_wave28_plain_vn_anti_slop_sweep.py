# -*- coding: utf-8 -*-
"""Apply Wave 28 plain-Vietnamese anti-AI-slop sweep to entities and itineraries in SQLite."""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "outputs" / "wave28_plain_vn_anti_slop_sweep.json"
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CFG_PATH = ROOT / "config" / "province.config.json"

UPDATED_AT = "2026-12-02"


def _build_entity_update(
    conn: sqlite3.Connection, eid: str, patch: dict[str, Any]
) -> dict[str, Any]:
    """Build SQLite entity update payload preserving existing columns and structure."""
    row = conn.execute("SELECT * FROM entities WHERE id = ?", (eid,)).fetchone()
    if row is None:
        raise KeyError(f"Entity not found in DB: {eid}")
    raw_attrs = patch.get("attributes")
    attrs = dict(raw_attrs) if isinstance(raw_attrs, dict) else json.loads(row["attributes"] or "{}")
    if isinstance(patch.get("image_caption"), str) and patch["image_caption"].strip():
        attrs["image_caption"] = patch["image_caption"].strip()
    hours = attrs.get("hours") if isinstance(attrs.get("hours"), str) else row["hours"]
    season_val = patch.get("season")
    season_json = json.dumps(season_val, ensure_ascii=False) if season_val is not None else row["season"]
    return {
        "id": eid,
        "summary": patch.get("summary", row["summary"]),
        "description": patch.get("description", row["description"]),
        "attributes": json.dumps(attrs, ensure_ascii=False),
        "season": season_json,
        "hours": hours,
        "updatedAt": UPDATED_AT,
    }


def _collect_updates(
    conn: sqlite3.Connection, spec: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Collect validated entity and itinerary updates from Wave 28 spec."""
    ent_updates = [
        _build_entity_update(conn, eid, patch)
        for eid, patch in spec.get("entities", {}).items()
    ]
    itin_updates: list[dict[str, Any]] = []
    for iid, ipatch in spec.get("itineraries", {}).items():
        row = conn.execute("SELECT * FROM itineraries WHERE id = ?", (iid,)).fetchone()
        if row is None:
            raise KeyError(f"Itinerary not found in DB: {iid}")
        stops_val = ipatch.get("stops")
        stops_json = json.dumps(stops_val, ensure_ascii=False) if stops_val is not None else row["stops"]
        itin_updates.append({
            "id": iid,
            "title": ipatch.get("title", row["title"]),
            "summary": ipatch.get("summary", row["summary"]),
            "stops": stops_json,
        })
    return ent_updates, itin_updates


def _write_db(
    conn: sqlite3.Connection,
    ent_updates: list[dict[str, Any]],
    itin_updates: list[dict[str, Any]],
) -> None:
    """Persist entity and itinerary plain-VN updates and rebuild entities_fts."""
    with conn:
        for item in ent_updates:
            conn.execute(
                """UPDATE entities
                   SET summary = ?, description = ?, attributes = ?, season = ?, hours = ?, updatedAt = ?
                   WHERE id = ?""",
                (
                    item["summary"],
                    item["description"],
                    item["attributes"],
                    item["season"],
                    item["hours"],
                    item["updatedAt"],
                    item["id"],
                ),
            )
        for it in itin_updates:
            conn.execute(
                "UPDATE itineraries SET title = ?, summary = ?, stops = ? WHERE id = ?",
                (it["title"], it["summary"], it["stops"], it["id"]),
            )
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")


def sync_hashes() -> None:
    """Update config/province.config.json dataHashes from current web/data.json and DB."""
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"] = {
        "dataJsonSha256": hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest(),
        "dbSha256": hashlib.sha256(DB_PATH.read_bytes()).hexdigest(),
    }
    CFG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced config/province.config.json dataHashes:", cfg["dataHashes"])


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for validating, applying, and hash-syncing Wave 28 sweep."""
    parser = argparse.ArgumentParser(description="Apply Wave 28 plain-VN anti-slop sweep.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Validate and preview changes.")
    mode.add_argument("--apply", action="store_true", help="Write changes to SQLite DB.")
    mode.add_argument("--sync-hashes", action="store_true", help="Sync dataHashes in province.config.json.")
    args = parser.parse_args(argv)

    if args.sync_hashes:
        sync_hashes()
        return 0

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        ent_updates, itin_updates = _collect_updates(conn, spec)
        print(f"Wave 28 plan: {len(ent_updates)} entities, {len(itin_updates)} itineraries.")
        if args.dry_run:
            return 0
        _write_db(conn, ent_updates, itin_updates)
        print("Applied Wave 28 plain-VN sweep and rebuilt entities_fts.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
