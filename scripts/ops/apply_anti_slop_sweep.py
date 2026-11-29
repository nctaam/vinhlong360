"""Apply Phase A anti-slop sweep across entities and itineraries, plus universal parity sync."""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = REPO_ROOT / "web" / "data.json"
CFG_PATH = REPO_ROOT / "config" / "province.config.json"
SPEC_PATH = REPO_ROOT / "outputs" / "anti_slop_sweep_20261129.json"

sys.path.insert(0, str(REPO_ROOT / "agent"))
from entity_details import split_typed  # noqa: E402


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _sha256_lower(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def _sync_universal_cols(ent_type: str, attrs: dict[str, Any], row: dict[str, Any]) -> dict[str, Any]:
    uni, _det, _ = split_typed(ent_type, attrs)
    return {key: val for key, val in uni.items() if key in row and row[key] != val}


def _build_entity_patch(row: dict[str, Any], patch: dict[str, Any], now_iso: str) -> dict[str, Any]:
    cols: dict[str, Any] = {}
    for field in ("summary", "description"):
        if field in patch:
            cols[field] = patch[field].strip()

    if "season" in patch:
        season = json.loads(row.get("season") or "{}")
        season.update(patch["season"])
        cols["season"] = json.dumps(season, ensure_ascii=False)

    attrs = json.loads(row.get("attributes") or "{}")
    if "attributes" in patch:
        attrs.update(patch["attributes"])
        cols["attributes"] = json.dumps(attrs, ensure_ascii=False)

    cols.update(_sync_universal_cols(row["type"], attrs, row))
    if cols:
        cols["updatedAt"] = now_iso
        cols["revision"] = int(row.get("revision") or 1) + 1
    return cols


def _collect_entity_updates(
    rows: dict[str, dict[str, Any]],
    entity_patches: dict[str, dict[str, Any]],
    now_iso: str,
) -> tuple[dict[str, dict[str, Any]], list[str], list[str]]:
    updates: dict[str, dict[str, Any]] = {}
    patched_ids: list[str] = []
    parity_fixed: list[str] = []

    for eid, patch in entity_patches.items():
        assert eid in rows, f"Missing entity in DB: {eid}"
        cols = _build_entity_patch(rows[eid], patch, now_iso)
        if cols:
            updates[eid] = cols
            patched_ids.append(eid)

    for eid, row in rows.items():
        if eid in updates:
            continue
        attrs = json.loads(row.get("attributes") or "{}")
        uni_updates = _sync_universal_cols(row["type"], attrs, row)
        if uni_updates:
            uni_updates["updatedAt"] = now_iso
            uni_updates["revision"] = int(row.get("revision") or 1) + 1
            updates[eid] = uni_updates
            parity_fixed.append(eid)

    return updates, patched_ids, parity_fixed


def _collect_itinerary_updates(
    rows: dict[str, dict[str, Any]],
    itin_patches: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    updates: dict[str, dict[str, Any]] = {}
    for iid, patch in itin_patches.items():
        assert iid in rows, f"Missing itinerary in DB: {iid}"
        cols: dict[str, Any] = {}
        for field in ("title", "summary"):
            if field in patch:
                cols[field] = patch[field].strip()
        if "stop_patches" in patch:
            stops = json.loads(rows[iid].get("stops") or "[]")
            for idx_str, spatch in patch["stop_patches"].items():
                idx = int(idx_str)
                stops[idx].update(spatch)
            cols["stops"] = json.dumps(stops, ensure_ascii=False)
        if cols:
            updates[iid] = cols
    return updates


def _write_db(
    conn: sqlite3.Connection,
    entity_updates: dict[str, dict[str, Any]],
    itin_updates: dict[str, dict[str, Any]],
) -> None:
    conn.execute("BEGIN IMMEDIATE")
    for eid, cols in entity_updates.items():
        sets = ", ".join(f"{col} = ?" for col in cols)
        conn.execute(f"UPDATE entities SET {sets} WHERE id = ?", [*cols.values(), eid])
    for iid, cols in itin_updates.items():
        sets = ", ".join(f"{col} = ?" for col in cols)
        conn.execute(f"UPDATE itineraries SET {sets} WHERE id = ?", [*cols.values(), iid])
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
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.sync_hashes:
        print(json.dumps({"hashes_synced": sync_hashes()}, indent=2))
        return 0

    spec = _load_json(SPEC_PATH)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    entity_rows = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities").fetchall()}
    itin_rows = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM itineraries").fetchall()}

    e_updates, patched_ids, parity_fixed = _collect_entity_updates(entity_rows, spec["entities"], now_iso)
    i_updates = _collect_itinerary_updates(itin_rows, spec["itineraries"])
    if args.apply:
        _write_db(conn, e_updates, i_updates)
    conn.close()
    print(json.dumps({
        "mode": "apply" if args.apply else "dry-run",
        "entities_swept": len(patched_ids),
        "parity_only_fixes": parity_fixed,
        "itineraries_swept": len(i_updates),
        "total_entity_rows_updated": len(e_updates),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
