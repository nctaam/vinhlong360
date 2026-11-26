#!/usr/bin/env python3
"""Wave 11A DB-first dedup, outdated admin framing, coordinate-cluster flags, and grounded thin enrichment."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"

_OLD_PROV_EXACT_RE = re.compile(
    r"cấp tỉnh\s+tỉnh\s+(?:Bến Tre|Trà Vinh)(?:\s*\((?:cũ|trước\s*7[-/]2025)\))?",
    re.IGNORECASE,
)
_TYPO_CHO_LACH_RE = re.compile(
    r"huyện\s+Chợ Lách\s*\+\s*H,\s*tỉnh\s+Bến Tre",
    re.IGNORECASE,
)
_OLD_PROV_QUAL_RE = re.compile(
    r"\btỉnh\s+(Bến Tre|Trà Vinh)\s*\((?:cũ|trước\s*7[-/]2025)\)",
    re.IGNORECASE,
)
_OLD_PROV_BARE_RE = re.compile(r"\btỉnh\s+(Bến Tre|Trà Vinh)\b", re.IGNORECASE)
_OLD_PROV_CAP_RE = re.compile(r"\bTỉnh\s+(Bến Tre|Trà Vinh)\b")
_ADMIN_OLD_RE = re.compile(
    r"\b(?:huyện|thị xã|thành phố|tp\.?)\s+"
    r"(?:Mỏ Cày Bắc|Mỏ Cày Nam|Mỏ Cày|Bình Minh|Bình Đại|Châu Thành|Chợ Lách|"
    r"Giồng Trôm|Thạnh Phú|Càng Long|Cầu Kè|Cầu Ngang|Duyên Hải|Tiểu Cần|"
    r"Trà Cú|Long Hồ|Mang Thít|Tam Bình|Trà Ôn|Vũng Liêm|Ba Tri|Vĩnh Long|Bến Tre|Trà Vinh)\b",
    re.IGNORECASE,
)
_QUAL_TAIL_RE = re.compile(r"^\s*(?:[,;:\-–]?\s*\(?(?:cũ|trước\s*7[-/]2025)|,\s*khu vực)", re.IGNORECASE)
_DUP_QUAL_RE = re.compile(r"\(trước 7-2025\)\s*\(trước 7-2025\)", re.IGNORECASE)

_FACT_FIELDS: tuple[tuple[str, str], ...] = (
    ("address", "Địa chỉ"),
    ("hours", "Giờ mở cửa"),
    ("best_time", "Thời điểm phù hợp"),
    ("duration", "Thời lượng tham khảo"),
    ("admission", "Vé vào cổng"),
    ("price_range", "Mức giá tham khảo"),
    ("specialty", "Đặc điểm chính"),
    ("role", "Vai trò lịch sử"),
    ("phone", "Điện thoại liên hệ"),
)


def _clean_old_province_text(text: str) -> str:
    if not text:
        return text
    out = _OLD_PROV_EXACT_RE.sub("cấp tỉnh (giai đoạn trước 7-2025)", text)
    out = _TYPO_CHO_LACH_RE.sub("huyện Chợ Lách (trước 7-2025), khu vực Bến Tre", out)
    out = _OLD_PROV_QUAL_RE.sub(r"khu vực \1 (trước 7-2025)", out)
    out = _OLD_PROV_CAP_RE.sub(r"Khu vực \1 (trước 7-2025)", out)
    out = _OLD_PROV_BARE_RE.sub(r"khu vực \1 (trước 7-2025)", out)
    out = _DUP_QUAL_RE.sub("(trước 7-2025)", out)
    return re.sub(r"\bkhu vực\s+khu vực\b", "khu vực", out, flags=re.IGNORECASE)


def _frame_legacy_districts(text: str) -> str:
    if not text:
        return text
    parts: list[str] = []
    last = 0
    for match in _ADMIN_OLD_RE.finditer(text):
        parts.append(text[last : match.end()])
        tail = text[match.end() : match.end() + 28]
        if not _QUAL_TAIL_RE.match(tail):
            parts.append(" (trước 7-2025)")
        last = match.end()
    parts.append(text[last:])
    return _DUP_QUAL_RE.sub("(trước 7-2025)", "".join(parts))


def _normalize_admin_text(text: str) -> str:
    return _frame_legacy_districts(_clean_old_province_text(text))


def _dedup_stops_list(stops: list[Any]) -> tuple[list[Any], bool]:
    seen: set[str] = set()
    new_stops: list[Any] = []
    changed = False
    for st in stops:
        sid = _stop_key(st)
        if sid and sid in seen:
            changed = True
            continue
        if sid:
            seen.add(sid)
        if _normalize_stop_note(st):
            changed = True
        new_stops.append(st)
    return new_stops, changed


def _dedup_itinerary_stops(conn: sqlite3.Connection, apply: bool) -> int:
    fixed = 0
    for row in conn.execute("SELECT id, summary, stops FROM itineraries").fetchall():
        new_stops, stops_changed = _dedup_stops_list(json.loads(row["stops"] or "[]"))
        old_sum = row["summary"] or ""
        new_sum = _normalize_admin_text(old_sum)
        if not (stops_changed or new_sum != old_sum):
            continue
        fixed += 1
        if apply:
            conn.execute(
                "UPDATE itineraries SET summary = ?, stops = ? WHERE id = ?",
                (new_sum, json.dumps(new_stops, ensure_ascii=False), row["id"]),
            )
    return fixed


def _stop_key(stop: Any) -> str:
    if not isinstance(stop, dict):
        return ""
    val = stop.get("entity_id") or stop.get("entityId") or stop.get("id")
    return str(val or "")


def _normalize_stop_note(stop: Any) -> bool:
    if not isinstance(stop, dict) or not isinstance(stop.get("note"), str):
        return False
    updated = _normalize_admin_text(stop["note"])
    if updated == stop["note"]:
        return False
    stop["note"] = updated
    return True


def _mark_ward_centroid_coords_approx(conn: sqlite3.Connection, apply: bool) -> int:
    place_coords = {
        r["id"]: r["coordinates"]
        for r in conn.execute("SELECT id, coordinates FROM entities WHERE type = 'place'").fetchall()
        if r["coordinates"]
    }
    marked = 0
    rows = conn.execute(
        "SELECT id, placeId, coordinates, attributes FROM entities WHERE type != 'place'"
    ).fetchall()
    for row in rows:
        p_coords = place_coords.get(row["placeId"])
        if not row["coordinates"] or p_coords != row["coordinates"]:
            continue
        attrs = json.loads(row["attributes"] or "{}")
        if attrs.get("coords_approximate"):
            continue
        marked += 1
        if apply:
            attrs["coords_approximate"] = True
            conn.execute(
                "UPDATE entities SET attributes = ? WHERE id = ?",
                (json.dumps(attrs, ensure_ascii=False), row["id"]),
            )
    return marked


def _clean_fact_value(raw: Any) -> str:
    if not isinstance(raw, str):
        return ""
    cleaned = re.sub(r"\s+", " ", raw.strip()).rstrip(".")
    return _normalize_admin_text(cleaned)


def _gather_fact_sentences(
    row: sqlite3.Row, attrs: dict[str, Any], place_names: dict[str, str], existing_fold: str
) -> list[str]:
    sentences: list[str] = []
    for key, label in _FACT_FIELDS:
        val = _clean_fact_value(attrs.get(key) or row[key] if key in row.keys() else attrs.get(key))
        if len(val) < 3 or val[:24].casefold() in existing_fold:
            continue
        sentences.append(f"{label}: {val}.")
        existing_fold += " " + val[:24].casefold()
    place_name = place_names.get(row["placeId"] or "", "")
    if place_name and place_name.casefold() not in existing_fold:
        sentences.append(f"Thuộc địa bàn {place_name}, tỉnh Vĩnh Long.")
    return sentences


def _enrich_thin_description(
    row: sqlite3.Row, desc_text: str, sum_text: str, place_names: dict[str, str]
) -> str | None:
    if len(desc_text.split()) >= 50:
        return None
    attrs = json.loads(row["attributes"] or "{}")
    candidates = _gather_fact_sentences(row, attrs, place_names, f"{sum_text} {desc_text}".casefold())
    if not candidates:
        return None
    base = desc_text.strip()
    if base and base[-1] not in ".!?":
        base += "."
    added: list[str] = []
    merged = base
    for sentence in candidates:
        added.append(sentence)
        merged = f"{base} {' '.join(added)}".strip()
        if len(merged.split()) >= 60:
            break
    return merged if merged != desc_text else None


def _process_entities(conn: sqlite3.Connection, apply: bool) -> dict[str, int]:
    place_names = {
        r["id"]: r["name"]
        for r in conn.execute("SELECT id, name FROM entities WHERE type = 'place'").fetchall()
    }
    stats = {"summary_updated": 0, "description_updated": 0, "thin_enriched": 0}
    rows = conn.execute(
        """
        SELECT id, type, name, placeId, summary, description, attributes,
               address, phone, website, hours, price_range, best_time
        FROM entities
        """
    ).fetchall()
    for row in rows:
        old_sum = row["summary"] or ""
        old_desc = row["description"] or ""
        new_sum = _normalize_admin_text(old_sum)
        new_desc = _normalize_admin_text(old_desc)
        if row["type"] != "place":
            enriched = _enrich_thin_description(row, new_desc, new_sum, place_names)
            if enriched is not None:
                new_desc = enriched
                stats["thin_enriched"] += 1
        _persist_entity_text(conn, row["id"], old_sum, new_sum, old_desc, new_desc, stats, apply)
    return stats


def _persist_entity_text(
    conn: sqlite3.Connection,
    eid: str,
    old_sum: str,
    new_sum: str,
    old_desc: str,
    new_desc: str,
    stats: dict[str, int],
    apply: bool,
) -> None:
    sum_changed = new_sum != old_sum
    desc_changed = new_desc != old_desc
    if sum_changed:
        stats["summary_updated"] += 1
    if desc_changed:
        stats["description_updated"] += 1
    if apply and (sum_changed or desc_changed):
        conn.execute(
            "UPDATE entities SET summary = ?, description = ? WHERE id = ?",
            (new_sum, new_desc, eid),
        )


def run_wave11a(db_path: Path, apply: bool) -> dict[str, int]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        itin_fixed = _dedup_itinerary_stops(conn, apply)
        coords_marked = _mark_ward_centroid_coords_approx(conn, apply)
        ent_stats = _process_entities(conn, apply)
        if apply:
            has_fts = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='entities_fts'"
            ).fetchone()
            if has_fts:
                conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
            conn.commit()
    finally:
        conn.close()
    return {
        "itineraries_fixed": itin_fixed,
        "coords_approximate_marked": coords_marked,
        **ent_stats,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Wave 11A DB dedup, freshness, and grounded enrichment.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--apply", action="store_true", help="Write changes to SQLite DB")
    args = parser.parse_args()
    stats = run_wave11a(args.db, apply=args.apply)
    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"[{mode}] stats={json.dumps(stats, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
