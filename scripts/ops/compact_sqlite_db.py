#!/usr/bin/env python3
"""Compact SQLite DB by archiving historical audit/clear logs to gzipped JSON before VACUUM."""

from __future__ import annotations

import argparse
import gzip
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
ARCHIVE_DIR = REPO_ROOT / "scratch" / "archive"
KEEP_AUDIT_ROWS = 100


def _table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name = ?",
        (table_name,),
    ).fetchone()
    return row is not None


def _export_table_rows(conn: sqlite3.Connection, table_name: str) -> list[dict[str, Any]]:
    if not _table_exists(conn, table_name):
        return []
    return [dict(r) for r in conn.execute(f'SELECT * FROM "{table_name}"').fetchall()]


def _write_archive(archive_path: Path, payload: dict[str, Any]) -> int:
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    raw_bytes = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
    with gzip.open(archive_path, "wb", compresslevel=6) as fh:
        fh.write(raw_bytes)
    size = archive_path.stat().st_size
    if size <= 0:
        raise RuntimeError(f"Empty archive generated at {archive_path}")
    return size


def _prune_audit_tables(conn: sqlite3.Connection) -> tuple[int, int]:
    pruned_audit = 0
    if _table_exists(conn, "entity_mutation_audit"):
        cur = conn.execute(
            """
            DELETE FROM entity_mutation_audit
            WHERE rowid NOT IN (
                SELECT rowid FROM entity_mutation_audit ORDER BY rowid DESC LIMIT ?
            )
            """,
            (KEEP_AUDIT_ROWS,),
        )
        pruned_audit = cur.rowcount or 0
    pruned_clear = 0
    if _table_exists(conn, "browser_clear_instructions"):
        cur = conn.execute("DELETE FROM browser_clear_instructions")
        pruned_clear = cur.rowcount or 0
    return pruned_audit, pruned_clear


def compact_database(db_path: Path, apply: bool) -> dict[str, Any]:
    before_mb = round(db_path.stat().st_size / 1_048_576, 2)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        audit_rows = _export_table_rows(conn, "entity_mutation_audit")
        clear_rows = _export_table_rows(conn, "browser_clear_instructions")
        counts = {
            "entities": conn.execute("SELECT COUNT(*) FROM entities").fetchone()[0],
            "relationships": conn.execute("SELECT COUNT(*) FROM relationships").fetchone()[0],
            "itineraries": conn.execute("SELECT COUNT(*) FROM itineraries").fetchone()[0],
        }
        if not apply:
            return {
                "before_mb": before_mb,
                "audit_rows": len(audit_rows),
                "clear_rows": len(clear_rows),
                "counts": counts,
            }
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        archive_path = ARCHIVE_DIR / f"sqlite_audit_archive_{stamp}.json.gz"
        archive_bytes = _write_archive(
            archive_path,
            {"exported_at": stamp, "entity_mutation_audit": audit_rows, "browser_clear_instructions": clear_rows},
        )
        pruned_audit, pruned_clear = _prune_audit_tables(conn)
        conn.commit()
        conn.execute("PRAGMA optimize")
        conn.execute("VACUUM")
        conn.execute("ANALYZE")
    finally:
        conn.close()

    after_mb = round(db_path.stat().st_size / 1_048_576, 2)
    return {
        "before_mb": before_mb,
        "after_mb": after_mb,
        "archive_path": str(archive_path.relative_to(REPO_ROOT)),
        "archive_bytes": archive_bytes,
        "pruned_audit": pruned_audit,
        "pruned_clear": pruned_clear,
        "counts": counts,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Archive SQLite audit tables and VACUUM DB.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--apply", action="store_true", help="Archive and compact SQLite DB")
    args = parser.parse_args()
    stats = compact_database(args.db, apply=args.apply)
    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"[{mode}] {json.dumps(stats, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
