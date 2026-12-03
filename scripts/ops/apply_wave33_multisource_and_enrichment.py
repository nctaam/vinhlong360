#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 33 Commit 1: Multi-source verification, weak/Wiki-host cleanup & attraction/nature/experience enrichment."""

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
SPEC_PATH = ROOT / "outputs" / "wave33_multisource_and_enrichment.json"
UNIVERSAL_COLS = ("address", "hours", "price_range", "phone", "website", "highlight")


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


def _merge_attributes(raw_attrs: str | None, spec: dict) -> dict:
    attrs = json.loads(raw_attrs or "{}")
    for key in spec.get("attrs_remove", []):
        attrs.pop(key, None)
    attrs.update(spec.get("attrs_patch", {}))
    return attrs


def _sync_universal_values(row: sqlite3.Row, spec: dict, attrs: dict) -> dict:
    out: dict[str, object | None] = {}
    removed = set(spec.get("attrs_remove", []))
    for col in UNIVERSAL_COLS:
        if col in spec:
            out[col] = spec[col]
        elif col in attrs:
            out[col] = attrs[col]
        elif col in removed:
            out[col] = None
        else:
            out[col] = row[col]
    return out


def _collect_updates(conn: sqlite3.Connection, entities_spec: dict) -> list[dict]:
    updates = []
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for eid, spec in sorted(entities_spec.items()):
        row = conn.execute(
            "SELECT id, name, summary, description, source, placeId, area, coordinates, "
            "attributes, address, hours, price_range, phone, website, highlight "
            "FROM entities WHERE id = ?",
            (eid,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Missing entity id in DB: {eid}")
        attrs = _merge_attributes(row["attributes"], spec)
        uvals = _sync_universal_values(row, spec, attrs)
        coords_raw = (
            json.dumps(spec["coordinates"], ensure_ascii=False)
            if "coordinates" in spec
            else row["coordinates"]
        )
        source_val = (
            json.dumps(spec["source"], ensure_ascii=False)
            if "source" in spec
            else row["source"]
        )
        new_place_id = spec.get("placeId", row["placeId"])
        new_area = spec.get("area", row["area"])
        if ("placeId" in spec or new_place_id != row["placeId"]) and "area" not in spec:
            place_row = conn.execute("SELECT area FROM entities WHERE id = ?", (new_place_id,)).fetchone()
            if place_row and place_row["area"]:
                new_area = place_row["area"]
        updates.append({
            "id": eid,
            "name": spec.get("name", row["name"]),
            "summary": spec.get("summary", row["summary"]),
            "description": spec.get("description", row["description"]),
            "source": source_val,
            "attributes": json.dumps(attrs, ensure_ascii=False),
            "placeId": new_place_id,
            "old_placeId": row["placeId"],
            "area": new_area,
            "coordinates": coords_raw,
            "updatedAt": now_iso,
            **uvals,
        })
    return updates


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


def _write_db(conn: sqlite3.Connection, updates: list[dict]) -> None:
    for u in updates:
        conn.execute(
            "UPDATE entities SET name = ?, summary = ?, description = ?, source = ?, attributes = ?, "
            "placeId = ?, area = ?, coordinates = ?, updatedAt = ?, "
            "address = ?, hours = ?, price_range = ?, phone = ?, website = ?, highlight = ? "
            "WHERE id = ?",
            (
                u["name"],
                u["summary"],
                u["description"],
                u["source"],
                u["attributes"],
                u["placeId"],
                u["area"],
                u["coordinates"],
                u["updatedAt"],
                u["address"],
                u["hours"],
                u["price_range"],
                u["phone"],
                u["website"],
                u["highlight"],
                u["id"],
            ),
        )
        if u["placeId"] != u["old_placeId"]:
            _update_located_in(conn, u["id"], u["placeId"])
    _rebuild_fts(conn)
    conn.commit()


def main() -> int:
    """CLI entrypoint for Wave 33 Commit 1 updates and hash sync."""
    parser = argparse.ArgumentParser(description="Apply Wave 33 Commit 1 multi-source & enrichment updates.")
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
        moved = [
            f"{u['id']}: {u['old_placeId']} -> {u['placeId']}"
            for u in updates
            if u["placeId"] != u["old_placeId"]
        ]
        print(f"Wave 33 Commit 1 plan: {len(updates)} entities ready ({len(moved)} placeId corrections).")
        for line in moved:
            print("  MOVE", line)
        if args.dry_run or not args.apply:
            return 0
        _write_db(conn, updates)
        print("Applied Wave 33 Commit 1 updates and rebuilt entities_fts.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
