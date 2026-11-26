#!/usr/bin/env python3
"""Wave 11B DB-first plain-Vietnamese rewrite: strip clichés, flowery filler, and AI template phrases."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
GT_PATH = REPO_ROOT / "outputs" / "ground-truth-9router-verification-2026-10-21.json"

# Ordered phrase rules: more specific phrases precede generic single tokens.
_ORDERED_SUBS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"dư vị hài hòa ấm nồng khó quên", re.I), "hương vị hài hòa, dễ nhớ"),
    (re.compile(r"vị đặc trưng khó quên", re.I), "vị chua ngọt đặc trưng"),
    (re.compile(r"cảnh tượng khó quên", re.I), "cảnh tượng đặc trưng"),
    (re.compile(r"trải nghiệm khó quên", re.I), "trải nghiệm thực tế"),
    (re.compile(r"khó quên", re.I), "đáng chú ý"),
    (re.compile(r"cổng hang độc đáo", re.I), "cổng hình hang đặc trưng"),
    (re.compile(r"xứ dừa độc đáo", re.I), "xứ dừa đặc trưng"),
    (re.compile(r"độc đáo rực rỡ", re.I), "nổi bật"),
    (re.compile(r"nét độc đáo riêng biệt", re.I), "nét riêng"),
    (re.compile(r"nét độc đáo", re.I), "nét riêng"),
    (re.compile(r"kiến trúc Đạo Dừa độc đáo", re.I), "kiến trúc Đạo Dừa"),
    (re.compile(r"gốm đỏ độc đáo", re.I), "gốm đỏ đặc trưng"),
    (re.compile(r"\bđộc đáo\b", re.I), "đặc trưng"),
    (re.compile(r"hình thành (?:bản|nên )?tinh hoa", re.I), "tạo nên nét riêng"),
    (re.compile(r"hội tụ tinh hoa hoa kiểng", re.I), "tập trung nhiều giống hoa kiểng"),
    (re.compile(r"tinh hoa làng nghề đất Vĩnh", re.I), "các làng nghề truyền thống của tỉnh Vĩnh Long"),
    (re.compile(r"tinh hoa ẩm thực chay Nam Bộ", re.I), "nét riêng của ẩm thực chay Nam Bộ"),
    (re.compile(r"\btinh hoa\b", re.I), "giá trị tiêu biểu"),
    (re.compile(r"\bkiệt tác kiến trúc\b", re.I), "công trình kiến trúc tiêu biểu"),
    (re.compile(r"\bkiệt tác\b", re.I), "công trình tiêu biểu"),
    (re.compile(r"\bbản giao hưởng\b", re.I), "sự kết hợp"),
    (re.compile(r"\b(?:viên ngọc quý|viên ngọc|ngọc quý)\b", re.I), "điểm nổi bật"),
    (re.compile(r"\btrứ danh\b", re.I), "quen thuộc"),
    (re.compile(r"\bnức tiếng\b", re.I), "được nhiều người biết đến"),
    (re.compile(r"\bnức danh\b", re.I), "được nhiều người biết đến"),
    (re.compile(r"\bvang danh\b", re.I), "được biết đến rộng rãi"),
    (re.compile(r"\blàm say lòng\b", re.I), "thu hút"),
    (re.compile(r"\bmê hoặc\b", re.I), "thu hút"),
    (re.compile(r"\bhút hồn\b", re.I), "thu hút"),
    (re.compile(r"\bmãn nhãn\b", re.I), "ấn tượng"),
    (re.compile(r"\bđánh thức vị giác\b", re.I), "tăng hương vị"),
    (re.compile(r"\bquyến rũ bao thế hệ người dân Vĩnh Long\b", re.I), "quen thuộc với nhiều thế hệ người dân Vĩnh Long"),
    (re.compile(r"\bthanh quyến rũ\b", re.I), "thanh dịu"),
    (re.compile(r"\bbéo quyến rũ\b", re.I), "béo nhẹ"),
    (re.compile(r"\bcay thơm quyến rũ\b", re.I), "cay thơm"),
    (re.compile(r"\bquyến rũ\b", re.I), "dễ chịu"),
    (re.compile(r"\bthơ mộng và rực rỡ sắc màu\b", re.I), "rộng rãi và nhiều màu sắc"),
    (re.compile(r"\bthơ mộng\b", re.I), "yên tĩnh"),
    (re.compile(r"\bhuyền bí\b", re.I), "trang nghiêm"),
    (re.compile(r"\bhuyền ảo\b", re.I), "tĩnh lặng"),
    (re.compile(r"\blãng mạn\b", re.I), "yên tĩnh"),
    (re.compile(r"\blắng đọng giấc ngủ đêm\b", re.I), "nghỉ đêm"),
    (re.compile(r"\blắng đọng\b", re.I), "êm ả"),
    (re.compile(r"\bmang hơi thở miền quê\b", re.I), "gắn với đời sống nông thôn"),
    (re.compile(r"\bnghe hơi thở của biển\b", re.I), "cảm nhận nhịp sống vùng biển"),
    (re.compile(r"\btheo hơi thở mỹ thuật đương đại\b", re.I), "theo xu hướng mỹ thuật hiện đại"),
    (re.compile(r"\bhơi thở\b", re.I), "dấu ấn"),
    (re.compile(r"\bẩn mình giữa\b", re.I), "ở giữa"),
    (re.compile(r"\bẩn mình trong\b", re.I), "ở trong"),
    (re.compile(r"\bẩn mình\b", re.I), "ở"),
    (re.compile(r"\btọa lạc tại\b", re.I), "đặt tại"),
    (re.compile(r"\btọa lạc ở\b", re.I), "đặt ở"),
    (re.compile(r"\btọa lạc trong\b", re.I), "đặt trong"),
    (re.compile(r"\btọa lạc\b", re.I), "có địa chỉ"),
    (re.compile(r"\bNơi đây\b"), "Tại đây"),
    (re.compile(r"\bnơi đây\b"), "tại đây"),
    (re.compile(r"\bdu khách gần xa\b", re.I), "người dân và du khách"),
    (re.compile(r"\bhấp dẫn bậc nhất hành tinh\b", re.I), "được nhiều người yêu thích"),
    (re.compile(r"\bhấp dẫn\b", re.I), "thu hút"),
    (re.compile(r"\btuyệt vời\b", re.I), "tiêu biểu"),
    (re.compile(r"\btuyệt tác\b", re.I), "công trình tiêu biểu"),
    (re.compile(r"\bđiền dã\b", re.I), "thực địa"),
    (re.compile(r"\bchứng thư\b", re.I), "giấy xác nhận"),
    (re.compile(r"\bphong thổ\b", re.I), "địa phương"),
    (re.compile(r"\bđáng nhớ\b", re.I), "rõ nét"),
    (re.compile(r"\bLà một trong những điểm đến nổi bật\b", re.I), "Đây là một địa điểm tiêu biểu"),
    (re.compile(r"\bLà một trong những\b", re.I), "Đây là một trong các"),
    (re.compile(r"\bthu hút đông đảo du khách\b", re.I), "đón nhiều lượt khách ghé thăm"),
)


def _rewrite_plain_vietnamese(text: str) -> str:
    if not text:
        return text
    out = text
    for pattern, repl in _ORDERED_SUBS:
        out = pattern.sub(repl, out)
    # Collapse duplicate adjacent descriptor words created by substitution
    out = re.sub(r"\bđặc trưng\s+đặc trưng\b", "đặc trưng", out, flags=re.I)
    out = re.sub(r"\bnổi tiếng\s+nổi tiếng\b", "nổi tiếng", out, flags=re.I)
    out = re.sub(r"\s{2,}", " ", out)
    return out.strip()


_SKIP_ATTR_KEY_RE = re.compile(
    r"^(id|type|placeid|area|slug|legacyarea|status|verified|parentid|confidence|"
    r"level|createdat|updatedat|verifiedat|created_at)$"
    r"|source|url|coord|province|image|link|website|^legacy_",
    re.I,
)


def _load_locked_summary_ids() -> set[str]:
    if not GT_PATH.exists():
        return set()
    data = json.loads(GT_PATH.read_text(encoding="utf-8"))
    return {str(x["entityId"]) for x in data.get("truncatedSummaryFixes", []) if x.get("entityId")}


def _rewrite_attr_value(val: Any) -> tuple[Any, bool]:
    if isinstance(val, str):
        updated = _rewrite_plain_vietnamese(val)
        return updated, updated != val
    if isinstance(val, list):
        changed = False
        out: list[Any] = []
        for item in val:
            nxt, item_changed = _rewrite_attr_value(item)
            out.append(nxt)
            changed = changed or item_changed
        return out, changed
    if isinstance(val, dict):
        changed = False
        out_dict: dict[str, Any] = {}
        for k, v in val.items():
            if _SKIP_ATTR_KEY_RE.search(k):
                out_dict[k] = v
                continue
            nxt, item_changed = _rewrite_attr_value(v)
            out_dict[k] = nxt
            changed = changed or item_changed
        return out_dict, changed
    return val, False


def _rewrite_single_entity(
    conn: sqlite3.Connection,
    row: sqlite3.Row,
    locked: set[str],
    stats: dict[str, int],
    apply: bool,
) -> None:
    old_sum = row["summary"] or ""
    old_desc = row["description"] or ""
    new_sum = old_sum if row["id"] in locked else _rewrite_plain_vietnamese(old_sum)
    new_desc = _rewrite_plain_vietnamese(old_desc)
    attrs = json.loads(row["attributes"] or "{}")
    new_attrs, attrs_changed = _rewrite_attr_value(attrs)
    sum_changed = new_sum != old_sum
    desc_changed = new_desc != old_desc
    if sum_changed:
        stats["summary_updated"] += 1
    if desc_changed:
        stats["description_updated"] += 1
    if attrs_changed:
        stats["attributes_updated"] += 1
    if apply and (sum_changed or desc_changed or attrs_changed):
        conn.execute(
            "UPDATE entities SET summary = ?, description = ?, attributes = ? WHERE id = ?",
            (new_sum, new_desc, json.dumps(new_attrs, ensure_ascii=False), row["id"]),
        )


def _rewrite_entities(conn: sqlite3.Connection, apply: bool) -> dict[str, int]:
    locked = _load_locked_summary_ids()
    stats = {"summary_updated": 0, "description_updated": 0, "attributes_updated": 0}
    for row in conn.execute("SELECT id, summary, description, attributes FROM entities").fetchall():
        _rewrite_single_entity(conn, row, locked, stats, apply)
    return stats


def _rewrite_stop_note(stop: Any) -> bool:
    if not isinstance(stop, dict) or not isinstance(stop.get("note"), str):
        return False
    updated = _rewrite_plain_vietnamese(stop["note"])
    if updated == stop["note"]:
        return False
    stop["note"] = updated
    return True


def _rewrite_itineraries(conn: sqlite3.Connection, apply: bool) -> int:
    fixed = 0
    for row in conn.execute("SELECT id, summary, stops FROM itineraries").fetchall():
        old_sum = row["summary"] or ""
        new_sum = _rewrite_plain_vietnamese(old_sum)
        stops = json.loads(row["stops"] or "[]")
        stop_changed = any(_rewrite_stop_note(st) for st in stops)
        if not (new_sum != old_sum or stop_changed):
            continue
        fixed += 1
        if apply:
            conn.execute(
                "UPDATE itineraries SET summary = ?, stops = ? WHERE id = ?",
                (new_sum, json.dumps(stops, ensure_ascii=False), row["id"]),
            )
    return fixed


def run_wave11b(db_path: Path, apply: bool) -> dict[str, int]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        ent_stats = _rewrite_entities(conn, apply)
        itin_fixed = _rewrite_itineraries(conn, apply)
        if apply:
            has_fts = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='entities_fts'"
            ).fetchone()
            if has_fts:
                conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
            conn.commit()
    finally:
        conn.close()
    return {**ent_stats, "itineraries_updated": itin_fixed}


def main() -> int:
    parser = argparse.ArgumentParser(description="Wave 11B plain-Vietnamese DB rewrite.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--apply", action="store_true", help="Write changes to SQLite DB")
    args = parser.parse_args()
    stats = run_wave11b(args.db, apply=args.apply)
    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"[{mode}] stats={json.dumps(stats, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
