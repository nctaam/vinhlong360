#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 33 Commit 2: Apply Tier-6 anti-slop & plain-VN sweep across DB and province config."""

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
SPEC_PATH = ROOT / "outputs" / "wave33_tier6_antislop.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def sync_hashes() -> None:
    """Recompute SHA-256 hashes in province.config.json after export."""
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cfg["dataHashes"] = {
        "dataJsonSha256": _sha256(DATA_JSON_PATH),
        "dbSha256": _sha256(DB_PATH),
    }
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Synced dataHashes:", cfg["dataHashes"])


def _collect_updates(conn: sqlite3.Connection, spec: dict) -> tuple[list[dict], list[dict]]:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ent_updates = []
    for eid, patch in sorted(spec.get("entities", {}).items()):
        row = conn.execute(
            "SELECT id, summary, description, highlight, season, attributes FROM entities WHERE id = ?",
            (eid,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Missing entity id: {eid}")
        attrs_raw = (
            json.dumps(patch["attributes"], ensure_ascii=False)
            if "attributes" in patch
            else row["attributes"]
        )
        season_raw = (
            json.dumps(patch["season"], ensure_ascii=False)
            if "season" in patch
            else row["season"]
        )
        ent_updates.append({
            "id": eid,
            "summary": patch.get("summary", row["summary"]),
            "description": patch.get("description", row["description"]),
            "highlight": patch.get("highlight", row["highlight"]),
            "season": season_raw,
            "attributes": attrs_raw,
            "updatedAt": now_iso,
        })

    itin_updates = []
    for itid, patch in sorted(spec.get("itineraries", {}).items()):
        row = conn.execute(
            "SELECT id, title, summary, stops FROM itineraries WHERE id = ?",
            (itid,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Missing itinerary id: {itid}")
        stops_raw = (
            json.dumps(patch["stops"], ensure_ascii=False)
            if "stops" in patch
            else row["stops"]
        )
        itin_updates.append({
            "id": itid,
            "title": patch.get("title", row["title"]),
            "summary": patch.get("summary", row["summary"]),
            "stops": stops_raw,
        })
    return ent_updates, itin_updates


def _write_db(conn: sqlite3.Connection, ent_updates: list[dict], itin_updates: list[dict]) -> None:
    for u in ent_updates:
        conn.execute(
            "UPDATE entities SET summary = ?, description = ?, highlight = ?, season = ?, attributes = ?, updatedAt = ? "
            "WHERE id = ?",
            (
                u["summary"],
                u["description"],
                u["highlight"],
                u["season"],
                u["attributes"],
                u["updatedAt"],
                u["id"],
            ),
        )
    for it in itin_updates:
        conn.execute(
            "UPDATE itineraries SET title = ?, summary = ?, stops = ? WHERE id = ?",
            (it["title"], it["summary"], it["stops"], it["id"]),
        )
    has_fts = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'entities_fts'"
    ).fetchone()
    if has_fts:
        conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
    conn.commit()


def _apply_config_patches(spec: dict) -> int:
    aeo_patches = spec.get("config_aeo_digest", [])
    lead_desc = spec.get("config_showcase_lead_desc")
    if not aeo_patches and not lead_desc:
        return 0
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    changed = 0
    if lead_desc:
        lead = cfg.get("home", {}).get("curatedShowcase", {}).get("lead", {})
        if isinstance(lead, dict) and lead.get("desc") != lead_desc:
            lead["desc"] = lead_desc
            changed += 1
    digest = cfg.get("seo", {}).get("areaAeoDigest", {})
    for item in aeo_patches:
        area_key = item["area"]
        idx = item["index"]
        field = item["field"]
        entries = digest.get(area_key, {}).get("entries", [])
        if 0 <= idx < len(entries) and entries[idx].get(field) != item["value"]:
            entries[idx][field] = item["value"]
            changed += 1
    if changed:
        CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return changed


def main() -> int:
    """CLI entrypoint for Wave 33 Commit 2 Tier-6 anti-slop sweep."""
    parser = argparse.ArgumentParser(description="Apply Wave 33 Tier-6 anti-slop sweep.")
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
        ent_updates, itin_updates = _collect_updates(conn, spec)
        print(
            f"Wave 33 Commit 2 plan: {len(ent_updates)} entities, "
            f"{len(itin_updates)} itineraries, {len(spec.get('config_aeo_digest', [])) + (1 if spec.get('config_showcase_lead_desc') else 0)} config patches."
        )
        if args.dry_run or not args.apply:
            return 0
        _write_db(conn, ent_updates, itin_updates)
        cfg_changed = _apply_config_patches(spec)
        print(f"Applied Wave 33 Commit 2 updates (config patches={cfg_changed}) and rebuilt entities_fts.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
