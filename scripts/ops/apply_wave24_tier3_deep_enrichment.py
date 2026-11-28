"""Apply Wave 24: 20 Tier-3 deep essays/sources, 9 replacement photo metadata updates, and universal parity sync."""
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
SPEC_PATH = REPO_ROOT / "outputs" / "wave24_tier3_deep_enrichment.json"

sys.path.insert(0, str(REPO_ROOT / "agent"))
from entity_details import split_typed  # noqa: E402


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _sha256_lower(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def _merge_photo_attrs(attrs: dict[str, Any], photo: dict[str, Any] | None) -> dict[str, Any]:
    out = dict(attrs)
    if not photo:
        return out
    out.pop("ai_prompt", None)
    out.pop("ai_model", None)
    out["image_type"] = "documentary"
    out["is_verified_photo"] = True
    for key in (
        "image_source",
        "image_source_url",
        "image_license",
        "image_author",
        "image_caption",
        "permission_evidence",
    ):
        if key in photo:
            out[key] = photo[key]
    if photo.get("permission_evidence"):
        out["license_scope"] = photo["image_license"]
    return out


def _sync_universal_cols(ent_type: str, attrs: dict[str, Any], row: dict[str, Any]) -> dict[str, Any]:
    uni, _det, _ = split_typed(ent_type, attrs)
    return {key: val for key, val in uni.items() if key in row and row[key] != val}


def _build_entity_update(row: dict[str, Any], patch: dict[str, Any], now_iso: str) -> dict[str, Any]:
    desc = patch["description"].strip()
    assert 1300 <= len(desc) <= 1750, f"{row['id']} description length out of range: {len(desc)}"
    assert len(patch["source"]) >= 2, f"{row['id']} needs >=2 sources"

    old_attrs = json.loads(row.get("attributes") or "{}")
    new_attrs = _merge_photo_attrs(old_attrs, patch.get("photo"))
    uni_updates = _sync_universal_cols(row["type"], new_attrs, row)

    update_cols: dict[str, Any] = {
        "description": desc,
        "source": json.dumps(patch["source"], ensure_ascii=False),
        "updatedAt": now_iso,
        "revision": int(row.get("revision") or 1) + 1,
    }
    if new_attrs != old_attrs:
        update_cols["attributes"] = json.dumps(new_attrs, ensure_ascii=False)
    update_cols.update(uni_updates)
    return update_cols


def _collect_updates(
    rows: dict[str, dict[str, Any]],
    entities_spec: dict[str, dict[str, Any]],
    now_iso: str,
) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]], list[str]]:
    updates: dict[str, dict[str, Any]] = {}
    summary: list[dict[str, Any]] = []
    parity_fixed: list[str] = []

    for eid, patch in entities_spec.items():
        assert eid in rows, f"Missing entity in DB: {eid}"
        cols = _build_entity_update(rows[eid], patch, now_iso)
        updates[eid] = cols
        summary.append({
            "id": eid,
            "old_desc_len": len(rows[eid].get("description") or ""),
            "new_desc_len": len(cols["description"]),
            "new_sources": len(patch["source"]),
            "photo_replaced": "photo" in patch,
        })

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

    return updates, summary, parity_fixed


def _write_db(conn: sqlite3.Connection, updates: dict[str, dict[str, Any]]) -> None:
    conn.execute("BEGIN IMMEDIATE")
    for eid, cols in updates.items():
        sets = ", ".join(f"{col} = ?" for col in cols)
        conn.execute(f"UPDATE entities SET {sets} WHERE id = ?", [*cols.values(), eid])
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
    rows = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities").fetchall()}

    updates, summary, parity_fixed = _collect_updates(rows, spec["entities"], now_iso)
    if args.apply:
        _write_db(conn, updates)
    conn.close()
    print(json.dumps({
        "mode": "apply" if args.apply else "dry-run",
        "entities_enriched": len(summary),
        "parity_only_fixes": parity_fixed,
        "total_db_rows_updated": len(updates),
        "items": summary,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
