# -*- coding: utf-8 -*-
"""Apply Wave 27 Tier-6 deep enrichment and replacement photo metadata to SQLite."""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "outputs" / "wave27_tier6_deep_enrichment.json"
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CFG_PATH = ROOT / "config" / "province.config.json"

UNIVERSAL_COLS = ("address", "hours", "price_range", "phone", "website")
PHOTO_KEYS = (
    "image_source",
    "image_source_url",
    "image_license",
    "image_author",
    "image_caption",
    "permission_evidence",
    "image_alt",
)
STALE_PHOTO_KEYS = ("permission_evidence", "image_alt", "ai_prompt")
UPDATED_AT = "2026-12-01"


def _merge_photo_attrs(
    attrs: dict[str, Any],
    photo: dict[str, Any] | None,
    caption_only: str | None = None,
) -> dict[str, Any]:
    """Merge verified documentary photo metadata or apply caption-only correction."""
    merged = dict(attrs)
    if not photo:
        if isinstance(caption_only, str) and caption_only.strip():
            merged["image_caption"] = caption_only.strip()
        return merged
    merged["image_type"] = "documentary"
    merged["is_verified_photo"] = True
    for stale_key in STALE_PHOTO_KEYS:
        if stale_key not in photo:
            merged.pop(stale_key, None)
    for key in PHOTO_KEYS:
        val = photo.get(key)
        if isinstance(val, str) and val.strip():
            merged[key] = val.strip()
    return merged


def _sync_universal_cols(
    row: sqlite3.Row, attrs: dict[str, Any]
) -> tuple[dict[str, str | None], dict[str, Any]]:
    """Align universal entity columns with attributes JSON without overwriting values."""
    synced_cols: dict[str, str | None] = {}
    synced_attrs = dict(attrs)
    for col in UNIVERSAL_COLS:
        col_val = row[col] or None
        attr_val = synced_attrs.get(col) or None
        resolved = col_val or attr_val
        synced_cols[col] = resolved
        if resolved is not None:
            synced_attrs[col] = resolved
    return synced_cols, synced_attrs


def _validate_patch(eid: str, patch: dict[str, Any]) -> None:
    """Validate description, summary, and source invariants before touching SQLite."""
    srcs = patch.get("source") or []
    if len(srcs) < 2:
        raise ValueError(f"{eid}: expected >= 2 sources, got {len(srcs)}")
    desc = patch.get("description", "")
    if not (1300 <= len(desc) <= 1750) or "##" not in desc:
        raise ValueError(f"{eid}: invalid essay description (len={len(desc)})")
    summary = patch.get("summary")
    if summary is not None and not str(summary).strip():
        raise ValueError(f"{eid}: empty summary override")


def _build_entity_update(
    conn: sqlite3.Connection, eid: str, patch: dict[str, Any]
) -> dict[str, Any]:
    """Build a single SQLite entity update payload preserving contact columns."""
    _validate_patch(eid, patch)
    row = conn.execute("SELECT * FROM entities WHERE id = ?", (eid,)).fetchone()
    if row is None:
        raise KeyError(f"Entity not found in DB: {eid}")
    attrs = json.loads(row["attributes"] or "{}")
    attrs = _merge_photo_attrs(attrs, patch.get("photo"), patch.get("image_caption"))
    cols, attrs = _sync_universal_cols(row, attrs)
    summary = str(patch["summary"]).strip() if patch.get("summary") else row["summary"]
    return {
        "id": eid,
        "summary": summary,
        "description": patch["description"],
        "source": json.dumps(patch["source"], ensure_ascii=False),
        "attributes": json.dumps(attrs, ensure_ascii=False),
        "cols": cols,
        "updatedAt": UPDATED_AT,
        "has_photo": bool(patch.get("photo")),
    }


def _collect_updates(
    conn: sqlite3.Connection, spec: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[tuple[str, dict[str, str | None], str]]]:
    """Collect Wave 27 entity updates plus any remaining universal parity fixes."""
    updates: list[dict[str, Any]] = []
    touched: set[str] = set()
    for eid, patch in spec.get("entities", {}).items():
        updates.append(_build_entity_update(conn, eid, patch))
        touched.add(eid)

    universal_fixes: list[tuple[str, dict[str, str | None], str]] = []
    for row in conn.execute("SELECT * FROM entities").fetchall():
        if row["id"] in touched:
            continue
        attrs = json.loads(row["attributes"] or "{}")
        cols, synced_attrs = _sync_universal_cols(row, attrs)
        if any((row[c] or None) != cols[c] for c in UNIVERSAL_COLS) or synced_attrs != attrs:
            universal_fixes.append((row["id"], cols, json.dumps(synced_attrs, ensure_ascii=False)))
    return updates, universal_fixes


def _write_db(
    conn: sqlite3.Connection,
    updates: list[dict[str, Any]],
    universal_fixes: list[tuple[str, dict[str, str | None], str]],
) -> None:
    """Persist entity updates, universal parity fixes, and rebuild entities_fts."""
    with conn:
        for item in updates:
            c = item["cols"]
            conn.execute(
                """UPDATE entities
                   SET summary = ?, description = ?, source = ?, attributes = ?, updatedAt = ?,
                       address = ?, hours = ?, price_range = ?, phone = ?, website = ?
                   WHERE id = ?""",
                (
                    item["summary"],
                    item["description"],
                    item["source"],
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
        for eid, c, attrs_json in universal_fixes:
            conn.execute(
                """UPDATE entities
                   SET attributes = ?, address = ?, hours = ?, price_range = ?, phone = ?, website = ?
                   WHERE id = ?""",
                (attrs_json, c["address"], c["hours"], c["price_range"], c["phone"], c["website"], eid),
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
    """CLI entry point for validating, applying, and hash-syncing Wave 27 enrichment."""
    parser = argparse.ArgumentParser(description="Apply Wave 27 Tier-6 enrichment.")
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
        updates, universal_fixes = _collect_updates(conn, spec)
        photo_cnt = sum(1 for u in updates if u["has_photo"])
        print(
            f"Wave 27 plan: {len(updates)} deep essays, {photo_cnt} replacement photos, "
            f"{len(universal_fixes)} universal-col parity fixes."
        )
        if args.dry_run:
            return 0
        _write_db(conn, updates, universal_fixes)
        print("Applied Wave 27 updates and rebuilt entities_fts.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
