#!/usr/bin/env python3
"""Wave 9 grounded data polish: fill missing areas, clarify 2-tier summaries, and enrich thin descriptions."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "agent"))

from index_policy import _descriptive_word_count  # noqa: E402
from province_config import load_province_config  # noqa: E402

_ADMIN_OLD_PAT = re.compile(
    r"\b(?:huyện|thị xã|thành phố|tp\.?)\s+"
    r"(?:Mỏ Cày Bắc|Mỏ Cày Nam|Mỏ Cày|Bình Minh|Bình Đại|Châu Thành|Chợ Lách|"
    r"Giồng Trôm|Thạnh Phú|Càng Long|Cầu Kè|Cầu Ngang|Duyên Hải|Tiểu Cần|"
    r"Trà Cú|Long Hồ|Mang Thít|Tam Bình|Trà Ôn|Vũng Liêm|Ba Tri|Vĩnh Long|Bến Tre|Trà Vinh)\b",
    re.IGNORECASE,
)
_QUALIFIER_PAT = re.compile(r"^\s*[,;:\-–]?\s*\((?:cũ|trước\s*7[-/]2025)", re.IGNORECASE)
_BANNED_PROSE_PAT = re.compile(
    r"tỉnh\s+bến\s+tre|tỉnh\s+trà\s+vinh|miền\s+tây|tất\s+cả\s+được\s+xác\s+minh",
    re.IGNORECASE,
)
_OUT_OF_PROVINCE_PAT: re.Pattern[str] | None = None

_SCALAR_FACT_KEYS: tuple[tuple[str | None, tuple[str, ...]], ...] = (
    (None, ("highlight",)),
    (None, ("cultural_notes",)),
    ("Kiến trúc", ("architecture",)),
    ("Lịch sử", ("history_note",)),
    ("Nét đặc trưng", ("specialty",)),
    ("Cách chế biến", ("culinary_secrets", "cooking_method")),
    ("Nguyên liệu", ("ingredients",)),
    ("Thưởng thức", ("serving_suggestion",)),
    ("Thời điểm đẹp", ("season_note", "best_time")),
    ("Địa chỉ", ("address",)),
    ("Đường thủy", ("waterway_access",)),
    ("Giờ mở cửa", ("hours",)),
    ("Chi phí", ("admission", "price_range")),
    ("Kinh nghiệm", ("travel_tip",)),
)


def _out_of_province_regex() -> re.Pattern[str]:
    global _OUT_OF_PROVINCE_PAT
    if _OUT_OF_PROVINCE_PAT is None:
        cfg = load_province_config()
        pats = [re.escape(p) for p in cfg.out_of_province_patterns if p]
        _OUT_OF_PROVINCE_PAT = re.compile("|".join(pats), re.IGNORECASE) if pats else re.compile(r"(?!)")
    return _OUT_OF_PROVINCE_PAT


def _frame_legacy_admin(summary: str) -> str:
    if not summary:
        return summary
    parts: list[str] = []
    last = 0
    for match in _ADMIN_OLD_PAT.finditer(summary):
        parts.append(summary[last : match.end()])
        tail = summary[match.end() : match.end() + 24]
        if not _QUALIFIER_PAT.match(tail):
            parts.append(" (trước 7-2025)")
        last = match.end()
    parts.append(summary[last:])
    return "".join(parts)


def _is_clean_snippet(text: str) -> bool:
    s = text.strip()
    if len(s) < 6 or _BANNED_PROSE_PAT.search(s):
        return False
    return _out_of_province_regex().search(s) is None


def _normalize_sentence(label: str | None, value: str) -> str:
    raw = re.sub(r"\s+", " ", value.strip()).rstrip(".")
    framed = _frame_legacy_admin(raw)
    return f"{label}: {framed}." if label else f"{framed}."


def _first_attr_text(attrs: dict[str, Any], keys: tuple[str, ...]) -> str | None:
    for key in keys:
        val = attrs.get(key)
        if isinstance(val, str) and val.strip():
            return val
    return None


def _iter_raw_candidates(attrs: dict[str, Any]) -> list[tuple[str | None, str]]:
    candidates: list[tuple[str | None, str]] = []
    for label, keys in _SCALAR_FACT_KEYS:
        val = _first_attr_text(attrs, keys)
        if val is not None:
            candidates.append((label, val))
    for list_key in ("key_facts", "travel_tips"):
        seq = attrs.get(list_key)
        if isinstance(seq, list):
            candidates.extend((None, item) for item in seq if isinstance(item, str) and item.strip())
    return candidates


def _collect_attribute_sentences(attrs: dict[str, Any], existing_fold: str) -> list[str]:
    out: list[str] = []
    seen_prefixes: set[str] = set()
    for label, raw in _iter_raw_candidates(attrs):
        cleaned = re.sub(r"\s+", " ", raw.strip())
        probe = cleaned[:32].casefold()
        if not _is_clean_snippet(cleaned) or probe in existing_fold or probe in seen_prefixes:
            continue
        seen_prefixes.add(probe)
        out.append(_normalize_sentence(label, cleaned))
    return out


def _enrich_description(summary: str, description: str, attrs: dict[str, Any]) -> str | None:
    before_wc = _descriptive_word_count({"summary": summary, "description": description})
    if before_wc >= 130:
        return None
    sentences = _collect_attribute_sentences(attrs, f"{summary} {description}".casefold())
    if not sentences:
        return None

    base = (description.strip() or summary.strip()).rstrip()
    if base and base[-1] not in ".!?":
        base += "."
    added: list[str] = []
    candidate = base
    for sentence in sentences:
        added.append(sentence)
        candidate = f"{base} {' '.join(added)}".strip()
        if _descriptive_word_count({"summary": summary, "description": candidate}) >= 135:
            break

    after_wc = _descriptive_word_count({"summary": summary, "description": candidate})
    if after_wc < 130 and after_wc - before_wc < 12:
        return None
    return candidate


def _infer_missing_area(area: Any, place_id: Any, place_area: dict[str, str]) -> str | None:
    if str(area or "").strip() or place_id == "gateway-hcm":
        return None
    return place_area.get(place_id)


def _plan_row(row: tuple[Any, ...], place_area: dict[str, str], stats: dict[str, int]) -> tuple[str, dict[str, Any]]:
    eid, _etype, _name, summary, description, place_id, area, raw_attrs = row
    stats["total_content"] += 1
    sum_text = summary or ""
    desc_text = description or ""
    attrs = json.loads(raw_attrs or "{}")
    if _descriptive_word_count({"summary": sum_text, "description": desc_text}) < 130:
        stats["before_lt130"] += 1

    patch: dict[str, Any] = {}
    inferred_area = _infer_missing_area(area, place_id, place_area)
    if inferred_area:
        patch["area"] = inferred_area
        stats["areas_filled"] += 1

    new_summary = _frame_legacy_admin(sum_text)
    if new_summary != sum_text:
        patch["summary"] = new_summary
        stats["summaries_framed"] += 1
        sum_text = new_summary

    enriched_desc = _enrich_description(sum_text, desc_text, attrs)
    if enriched_desc:
        patch["description"] = enriched_desc
        stats["descriptions_enriched"] += 1
        desc_text = enriched_desc

    if _descriptive_word_count({"summary": sum_text, "description": desc_text}) < 130:
        stats["after_lt130"] += 1
    return eid, patch


def build_plan(conn: sqlite3.Connection) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    rows = conn.execute(
        "SELECT id, type, name, summary, description, placeId, area, attributes FROM entities ORDER BY id"
    ).fetchall()
    place_area = {r[0]: r[6] for r in rows if r[1] == "place" and r[6]}
    updates: dict[str, dict[str, Any]] = {}
    stats = {
        "total_content": 0,
        "before_lt130": 0,
        "after_lt130": 0,
        "areas_filled": 0,
        "summaries_framed": 0,
        "descriptions_enriched": 0,
    }
    for row in rows:
        if row[1] == "place":
            continue
        eid, patch = _plan_row(row, place_area, stats)
        if patch:
            updates[eid] = patch
    return updates, stats


def apply_sqlite(conn: sqlite3.Connection, updates: dict[str, dict[str, Any]]) -> None:
    cur = conn.cursor()
    cur.execute("BEGIN IMMEDIATE")
    for eid, patch in updates.items():
        cols = [f"{col} = ?" for col in patch]
        cur.execute(f"UPDATE entities SET {', '.join(cols)} WHERE id = ?", [*patch.values(), eid])
    cur.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
    conn.commit()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sqlite", type=Path, default=REPO_ROOT / "agent" / "data" / "vinhlong360.db")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)

    conn = sqlite3.connect(args.sqlite)
    try:
        updates, stats = build_plan(conn)
        if args.apply and updates:
            apply_sqlite(conn, updates)
        else:
            conn.rollback()
        tag = "APPLIED" if args.apply else "DRY-RUN"
        print(f"[{tag}] updates={len(updates)} stats={json.dumps(stats, ensure_ascii=False)}")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
