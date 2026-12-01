# -*- coding: utf-8 -*-
"""Apply Wave 27A global plain-Vietnamese, OLD_ADMIN, and deep-source cleanup."""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "outputs" / "wave27a_global_cleanup.json"
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CFG_PATH = ROOT / "config" / "province.config.json"

UNIVERSAL_COLS = ("address", "hours", "price_range", "phone", "website")
ITIN_PATCH_COLS = ("title", "summary", "stops")
UPDATED_AT = "2026-12-01"


def _sync_universal_cols(
    row: sqlite3.Row, patch: dict[str, Any], attrs: dict[str, Any]
) -> tuple[dict[str, str | None], dict[str, Any]]:
    """Align universal entity columns with attributes JSON preferring explicit patches."""
    synced_cols: dict[str, str | None] = {}
    synced_attrs = dict(attrs)
    for col in UNIVERSAL_COLS:
        if col in patch:
            resolved = patch[col] or None
        else:
            col_val = row[col] or None
            attr_val = synced_attrs.get(col) or None
            resolved = col_val or attr_val
        synced_cols[col] = resolved
        if resolved is not None:
            synced_attrs[col] = resolved
        elif col in patch:
            synced_attrs.pop(col, None)
    return synced_cols, synced_attrs


def _build_entity_update(
    conn: sqlite3.Connection, eid: str, patch: dict[str, Any]
) -> dict[str, Any]:
    """Build a single SQLite entity update payload for Wave 27A cleanup."""
    row = conn.execute("SELECT * FROM entities WHERE id = ?", (eid,)).fetchone()
    if row is None:
        raise KeyError(f"Entity not found in DB: {eid}")
    raw_attrs = patch.get("attributes")
    attrs = dict(raw_attrs) if isinstance(raw_attrs, dict) else json.loads(row["attributes"] or "{}")
    cols, attrs = _sync_universal_cols(row, patch, attrs)
    src_val = patch.get("source")
    source_json = json.dumps(src_val, ensure_ascii=False) if src_val is not None else row["source"]
    season_val = patch.get("season")
    season_json = json.dumps(season_val, ensure_ascii=False) if season_val is not None else row["season"]
    return {
        "id": eid,
        "summary": patch.get("summary", row["summary"]),
        "description": patch.get("description", row["description"]),
        "source": source_json,
        "season": season_json,
        "attributes": json.dumps(attrs, ensure_ascii=False),
        "cols": cols,
        "updatedAt": UPDATED_AT,
    }


def _collect_updates(
    conn: sqlite3.Connection, spec: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[tuple[str, dict[str, str]]]]:
    """Collect entity and itinerary updates from Wave 27A spec."""
    ent_updates = [
        _build_entity_update(conn, eid, patch)
        for eid, patch in spec.get("entities", {}).items()
    ]
    itin_updates: list[tuple[str, dict[str, str]]] = []
    for iid, ipatch in spec.get("itineraries", {}).items():
        fields = {k: v for k, v in ipatch.items() if k in ITIN_PATCH_COLS and isinstance(v, str)}
        if fields:
            itin_updates.append((iid, fields))
    return ent_updates, itin_updates


def _write_db(
    conn: sqlite3.Connection,
    ent_updates: list[dict[str, Any]],
    itin_updates: list[tuple[str, dict[str, str]]],
) -> None:
    """Persist entity and itinerary cleanups to SQLite and rebuild entities_fts."""
    with conn:
        for item in ent_updates:
            c = item["cols"]
            conn.execute(
                """UPDATE entities
                   SET summary = ?, description = ?, source = ?, season = ?, attributes = ?, updatedAt = ?,
                       address = ?, hours = ?, price_range = ?, phone = ?, website = ?
                   WHERE id = ?""",
                (
                    item["summary"],
                    item["description"],
                    item["source"],
                    item["season"],
                    item["attributes"],
                    item["updatedAt"],
                    c["address"],
                    c["hours"],
                    c["price_range"],
                    c["phone"],
                    c["website"],
                    item["id"],
                ),
            )
        for iid, fields in itin_updates:
            row = conn.execute("SELECT title, summary, stops FROM itineraries WHERE id = ?", (iid,)).fetchone()
            if row is None:
                raise KeyError(f"Itinerary not found in DB: {iid}")
            conn.execute(
                "UPDATE itineraries SET title = ?, summary = ?, stops = ? WHERE id = ?",
                (
                    fields.get("title", row["title"]),
                    fields.get("summary", row["summary"]),
                    fields.get("stops", row["stops"]),
                    iid,
                ),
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
    """CLI entry point for validating, applying, and hash-syncing Wave 27A cleanup."""
    parser = argparse.ArgumentParser(description="Apply Wave 27A global cleanup.")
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
        print(f"Wave 27A plan: {len(ent_updates)} entities, {len(itin_updates)} itineraries.")
        if args.dry_run:
            return 0
        _write_db(conn, ent_updates, itin_updates)
        print("Applied Wave 27A cleanup and rebuilt entities_fts.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
