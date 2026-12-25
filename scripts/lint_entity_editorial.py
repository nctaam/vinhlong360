# -*- coding: utf-8 -*-
"""Editorial quality linter (ED-01..ED-20) for VinhLong360 entities.

Read-only tool supporting:
  - `--overlay <path.json>`: merge overlay entries onto `vinhlong360.db` in memory and lint them.
  - `--all`: scan all active non-place entities in `vinhlong360.db` (add `--include-places` for all).
  - `--ids id1,id2`: lint specific entity IDs from DB.
  - `--format text|json`: output concise text report or structured JSON.

Never writes to SQLite or `web/data.json`.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sqlite3
import sys
from typing import Any
from urllib.parse import urlparse


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"

EM_DASH = "\u2014"
EN_DASH = "\u2013"

_WORD_RE = re.compile(r"\b[\wÀ-ỹ]+\b", re.UNICODE)
_EN_DASH_WORDS_RE = re.compile(r"(?<=[A-Za-zÀ-ỹ])\s*\u2013\s*(?=[A-Za-zÀ-ỹ])")
_AMP_VI_RE = re.compile(r"(?<=[A-Za-zÀ-ỹ])\s*&\s*(?=[A-Za-zÀ-ỹ])")
_AMP_ALLOW_RE = re.compile(r"\b(?:F&B|B&B|R&D|H&M|AT&T|Q&A|M&A|P&G)\b")
_HEADING_RE = re.compile(r"^(#{2,3})\s+(.+)$")
_H2_RE = re.compile(r"^##\s+(.+)$")
_RAW_MD_RE = re.compile(r"(\*\*[^*]+\*\*|^[-*+]\s+|^---$|\[[^\]]+\]\(https?://)", re.M)
_SIDEBAR_META_RE = re.compile(r"(?:Địa chỉ|Giờ mở cửa|Liên hệ|Giá vé|Thời điểm đẹp)\s*:", re.I)
_DUP_WORD_RE = re.compile(r"\b([A-Za-zÀ-ỹ]{2,})\s+\1\b", re.I)
_STUCK_UNIT_RE = re.compile(r"\b\d+(?:[.,]\d+)?(?:ha|km|mm|cm|m2|m²|kg)\b")
_ELLIPSIS_ASCII_RE = re.compile(r"\.\.\.")
_OCOP_TEXT_RE = re.compile(r"\bOCOP\s+([1-5])\s+sao\b", re.I)
_PRE_MERGER_RE = re.compile(
    r"(?:"
    r"tỉnh[ \t]+(?:Bến Tre|Trà Vinh)|"
    r"(?:TP\.|thành phố)[ \t]*(?:Bến Tre|Trà Vinh|Vĩnh Long)|"
    r"(?:TX\.|thị xã)[ \t]*(?:Bình Minh|Duyên Hải)|"
    r"huyện[ \t]+[A-ZÀ-Ỹ][a-zà-ỹ]+(?:[ \t]+[A-ZÀ-Ỹ][a-zà-ỹ]+){0,2}"
    r")"
)
_HISTORICAL_CTX_RE = re.compile(
    r"(?:"
    r"trước|cũ|giai đoạn|Nghị quyết\s*1687|NQ\s*1687|hợp nhất|sáp nhập|"
    r"năm\s+(?:1\d{3}|20[01]\d|202[0-4])|\b(?:19\d{2}|20[01]\d|202[0-4])\b"
    r")",
    re.I,
)
_WARD_MENTION_RE = re.compile(
    r"\b(xã|phường)[ \t]+([A-ZÀ-Ỹ][a-zà-ỹ]+(?:[ \t]+[A-ZÀ-Ỹ][a-zà-ỹ]+){0,3})"
)
_FOUNDING_YEAR_RE = re.compile(
    r"(?:khai sơn|khởi dựng|xây dựng|thành lập|dựng)\s+"
    r"(?:lại\s+)?(?:vào\s+)?(?:năm\s+)?"
    r"(?:\d{3,4}\s+Phật lịch\s*\(tức\s+năm\s+)?(\d{3,4})\b(?!\s*Phật lịch)",
    re.I,
)
_FACT_SIGNAL_RE = re.compile(r"\d|[A-ZÀ-Ỹ][a-zà-ỹ]+\s+[A-ZÀ-Ỹ][a-zà-ỹ]+")

_EMPTY_HEADINGS = frozenset({
    "tổng quan", "giới thiệu", "lưu ý", "ghi chú", "thông tin chung", "kết luận",
})

HARD_BAN_PHRASES: tuple[str, ...] = (
    "nhất vô nhị",
    "độc nhất vô nhị",
    "độc đáo bậc nhất",
    "có một không hai",
    "trải nghiệm khó quên",
    "không thể bỏ qua",
    "hứa hẹn mang đến",
    "hành trình khám phá",
    "điểm đến lý tưởng",
    "đậm đà bản sắc",
    "mang đậm dấu ấn",
    "nơi lưu giữ linh hồn",
    "hòa mình vào thiên nhiên",
    "thả hồn",
    "bức tranh thủy mặc",
    "trứ danh",
    "tuyệt tác",
    "viên ngọc ẩn",
    "được dữ liệu địa bàn ghi nhận",
)

_SOFT_BAN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("không chỉ...mà còn", re.compile(r"không chỉ.{1,80}mà còn", re.I | re.S)),
    ("cực kỳ", re.compile(r"\bcực kỳ\b", re.I)),
    ("vô cùng đặc sắc", re.compile(r"\bvô cùng đặc sắc\b", re.I)),
    ("rất tuyệt vời", re.compile(r"\brất tuyệt vời\b", re.I)),
    ("bên cạnh giá trị...kể trên", re.compile(r"bên cạnh giá trị.{1,40}kể trên", re.I)),
)

_REDUPLICATIVE_ALLOW = frozenset({
    "xanh", "xa", "nhè", "nhẹ", "nho", "nhỏ", "đo", "đỏ", "mờ", "chầm",
    "dần", "từ", "sát", "lớp", "tầng", "đời", "người", "nhà", "ngày",
    "đêm", "năm", "lâu", "mỗi", "nơi", "vùng", "hàng", "khắp", "cao",
    "sâu", "lớn", "vàng", "trắng", "đen", "khẽ", "lặng", "đều", "mãi",
    "luôn", "từng", "tròn", "chậm", "gần", "càng", "chút", "đầy", "vừa",
    "chôm", "chuồn", "cào", "ba", "bìm", "le", "cu", "rì", "ào", "lấp",
})

_SOCIAL_GENERIC_DOMAINS = frozenset({
    "facebook.com", "fb.com", "tiktok.com", "youtube.com", "youtu.be",
    "instagram.com", "zalo.me", "pinterest.com", "twitter.com", "x.com",
    "blogspot.com", "wordpress.com", "medium.com",
})

_SECOND_LEVEL_TLDS = frozenset({"com", "org", "gov", "edu", "net", "ac", "info"})

_DESC_LENGTH_RANGES: dict[str, tuple[int, int]] = {
    "heritage": (380, 700),
    "attraction": (380, 700),
    "history": (380, 700),
    "nature": (380, 700),
    "experience": (380, 700),
    "craft_village": (320, 560),
    "product": (320, 560),
    "drink": (320, 560),
    "dish": (240, 450),
    "restaurant": (240, 450),
    "cafe": (240, 450),
    "accommodation": (240, 450),
    "event": (240, 450),
}

_EXTRA_SECTION_KEYS = (
    "cultural_notes",
    "culinary_secrets",
    "stay_experience",
    "note_for_tourists",
    "transit_guidance",
    "waterway_access",
)

_SEVERITY_PENALTY = {"HARD": 20, "ERROR": 8, "WARN": 3}


def _issue(code: str, severity: str, field: str, detail: str) -> dict[str, str]:
    return {"code": code, "severity": severity, "field": field, "detail": detail}


def _word_tokens(text: str) -> list[str]:
    return _WORD_RE.findall(text or "")


def _word_count(text: str) -> int:
    return len(_word_tokens(text))


def _norm_lower(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _split_blocks(description: str) -> list[str]:
    if not description:
        return []
    return [b.strip() for b in re.split(r"\n\s*\n", description) if b.strip()]


def _get_tips_list(attrs: dict[str, Any]) -> list[str]:
    for key in ("travel_tips", "kbyg_tips"):
        val = attrs.get(key)
        if isinstance(val, list):
            return [str(x).strip() for x in val if str(x).strip()]
    return []


def _get_key_facts(attrs: dict[str, Any]) -> list[str]:
    val = attrs.get("key_facts")
    if not isinstance(val, list):
        return []
    return [str(x).strip() for x in val if str(x).strip()]


def _get_citations(entity: dict[str, Any]) -> list[dict[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    raw = attrs.get("source_citations")
    if not isinstance(raw, list) or not raw:
        raw = entity.get("source")
    if not isinstance(raw, list):
        return []
    items: list[dict[str, str]] = []
    for entry in raw:
        if isinstance(entry, dict):
            items.append({
                "title": str(entry.get("title") or "").strip(),
                "url": str(entry.get("url") or "").strip(),
            })
        elif isinstance(entry, str) and entry.strip():
            items.append({"title": "", "url": entry.strip()})
    return items


def _editorial_text_fields(entity: dict[str, Any]) -> list[tuple[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    fields: list[tuple[str, str]] = [
        ("summary", str(entity.get("summary") or "")),
        ("description", str(entity.get("description") or "")),
    ]
    for idx, fact in enumerate(_get_key_facts(attrs)):
        fields.append((f"key_facts[{idx}]", fact))
    for idx, tip in enumerate(_get_tips_list(attrs)):
        fields.append((f"travel_tips[{idx}]", tip))
    for idx, cit in enumerate(_get_citations(entity)):
        fields.append((f"source_citations[{idx}].title", cit.get("title") or ""))
    return fields


def _prose_fields(entity: dict[str, Any]) -> list[tuple[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    fields: list[tuple[str, str]] = [
        ("summary", str(entity.get("summary") or "")),
        ("description", str(entity.get("description") or "")),
    ]
    for idx, fact in enumerate(_get_key_facts(attrs)):
        fields.append((f"key_facts[{idx}]", fact))
    for idx, tip in enumerate(_get_tips_list(attrs)):
        fields.append((f"travel_tips[{idx}]", tip))
    return fields


def _check_ed01(entity: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for field, text in _editorial_text_fields(entity):
        count = text.count(EM_DASH)
        if count:
            issues.append(_issue("ED-01", "HARD", field, f"Chứa {count} dấu gạch dài '—' (U+2014)"))
    return issues


def _check_ed02(entity: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for field, text in _editorial_text_fields(entity):
        matches = _EN_DASH_WORDS_RE.findall(text)
        if matches:
            issues.append(_issue("ED-02", "HARD", field, f"Dùng dấu '–' (U+2013) nối chữ ({len(matches)} lần)"))
    return issues


def _check_ed03(entity: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for field, text in _editorial_text_fields(entity):
        cleaned = _AMP_ALLOW_RE.sub("", text)
        matches = _AMP_VI_RE.findall(cleaned)
        if matches:
            issues.append(_issue("ED-03", "HARD", field, f"Chứa ký tự '&' giữa chữ tiếng Việt ({len(matches)} lần)"))
    return issues


def _check_ed04(entity: dict[str, Any]) -> list[dict[str, str]]:
    desc = str(entity.get("description") or "")
    if not desc:
        return []
    broken: list[str] = []
    for block in _split_blocks(desc):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) > 1 and any(_HEADING_RE.match(ln) for ln in lines):
            heading = next(ln for ln in lines if _HEADING_RE.match(ln))
            broken.append(heading[:48])
    if broken:
        return [_issue("ED-04", "HARD", "description", f"Tiêu đề ##/### thiếu dòng trống trước/sau: {broken[0]}")]
    return []


def _first_body_paragraph(description: str) -> str:
    for block in _split_blocks(description):
        if not _HEADING_RE.match(block):
            return block
    return ""


def _first_sentence(text: str) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text.strip(), maxsplit=1)
    return parts[0] if parts else ""


def _check_ed05(entity: dict[str, Any]) -> list[dict[str, str]]:
    summary = str(entity.get("summary") or "").strip()
    first_para = _first_body_paragraph(str(entity.get("description") or ""))
    if not summary or not first_para:
        return []
    norm_sum = _norm_lower(summary)
    norm_para = _norm_lower(first_para)
    norm_sent = _norm_lower(_first_sentence(first_para))
    if norm_para.startswith(norm_sum) or norm_sum == norm_sent:
        return [_issue("ED-05", "HARD", "description", "Đoạn mở đầu description lặp nguyên văn summary")]
    sum_tokens = set(_word_tokens(norm_sum))
    sent_tokens = set(_word_tokens(norm_sent))
    if sum_tokens and (len(sum_tokens & sent_tokens) / len(sum_tokens)) > 0.70:
        return [_issue("ED-05", "HARD", "description", "Câu đầu description trùng >70% từ vựng của summary")]
    return []


def _check_ed06(entity: dict[str, Any]) -> list[dict[str, str]]:
    wc = _word_count(str(entity.get("summary") or ""))
    if wc < 15 or wc > 100:
        return [_issue("ED-06", "ERROR", "summary", f"Độ dài summary {wc} từ ngoài ngưỡng cho phép (chuẩn 25–65 từ)")]
    if wc < 25 or wc > 65:
        return [_issue("ED-06", "WARN", "summary", f"Độ dài summary {wc} từ lệch dải khuyến nghị 25–65 từ")]
    return []


def _body_word_count(description: str) -> int:
    blocks = [b for b in _split_blocks(description) if not _HEADING_RE.match(b)]
    return _word_count(" ".join(blocks))


def _check_ed07(entity: dict[str, Any]) -> list[dict[str, str]]:
    etype = str(entity.get("type") or "").strip().lower()
    low, high = _DESC_LENGTH_RANGES.get(etype, (180, 550))
    wc = _body_word_count(str(entity.get("description") or ""))
    if wc < low:
        return [_issue("ED-07", "ERROR", "description", f"Thân bài mỏng ({wc} từ < {low} từ cho loại '{etype or 'other'}')")]
    if wc > high:
        return [_issue("ED-07", "WARN", "description", f"Thân bài dài ({wc} từ > {high} từ cho loại '{etype or 'other'}')")]
    return []


def _check_ed08(entity: dict[str, Any]) -> list[dict[str, str]]:
    h2_count = sum(1 for b in _split_blocks(str(entity.get("description") or "")) if _H2_RE.match(b))
    if h2_count < 2:
        return [_issue("ED-08", "ERROR", "description", f"Chỉ có {h2_count} tiêu đề '##' hợp lệ (yêu cầu >= 2)")]
    return []


def _check_ed09(entity: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for block in _split_blocks(str(entity.get("description") or "")):
        m = _HEADING_RE.match(block)
        if m:
            title = _norm_lower(m.group(2))
            if title in _EMPTY_HEADINGS:
                issues.append(_issue("ED-09", "WARN", "description", f"Tiêu đề mục rỗng nội dung: '{m.group(2)}'"))
        elif _RAW_MD_RE.search(block):
            issues.append(_issue("ED-09", "WARN", "description", "Đoạn văn chứa Markdown thô (**, -, --- hoặc link) không render trong <p>"))
            break
    return issues


def _check_ed10(entity: dict[str, Any]) -> list[dict[str, str]]:
    desc = str(entity.get("description") or "")
    if _SIDEBAR_META_RE.search(desc):
        return [_issue("ED-10", "ERROR", "description", "Thân bài chèn metadata lặp sidebar (Địa chỉ:/Giờ mở cửa:/Giá vé:/Thời điểm đẹp:)")]
    return []


def _check_ed11(entity: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for field, text in _prose_fields(entity):
        lower = text.lower()
        hits = [p for p in HARD_BAN_PHRASES if p in lower]
        if hits:
            issues.append(_issue("ED-11", "HARD", field, f"Chứa cụm AI slop cấm cứng: {', '.join(hits[:3])}"))
    return issues


def _check_ed12(entity: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for field in ("summary", "description"):
        text = str(entity.get(field) or "")
        hits = [label for label, pat in _SOFT_BAN_PATTERNS if pat.search(text)]
        if "?" in text:
            hits.append("câu hỏi tu từ (?)")
        if hits:
            issues.append(_issue("ED-12", "WARN", field, f"Chứa AI tell mềm: {', '.join(hits[:3])}"))
    return issues


def _find_duplicate_words(text: str) -> list[str]:
    return [m.group(0) for m in _DUP_WORD_RE.finditer(text) if m.group(1).lower() not in _REDUPLICATIVE_ALLOW]


def _check_ed13(entity: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for field, text in _prose_fields(entity):
        dups = _find_duplicate_words(text)
        if dups:
            issues.append(_issue("ED-13", "ERROR", field, f"Lặp từ liên tiếp: '{dups[0]}'"))
        stuck = _STUCK_UNIT_RE.findall(text)
        if stuck:
            issues.append(_issue("ED-13", "ERROR", field, f"Đơn vị viết dính số: '{stuck[0]}'"))
        if _ELLIPSIS_ASCII_RE.search(text):
            issues.append(_issue("ED-13", "ERROR", field, "Dùng dấu '...' thay cho '…' hoặc dấu chấm chuẩn"))
    return issues


def _check_ed14(entity: dict[str, Any]) -> list[dict[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    ocop_star = attrs.get("ocop_star")
    if ocop_star in (None, ""):
        return []
    star_str = str(ocop_star).strip()
    issues: list[dict[str, str]] = []
    for field, text in _prose_fields(entity):
        mismatches = [m.group(1) for m in _OCOP_TEXT_RE.finditer(text) if m.group(1) != star_str]
        if mismatches:
            issues.append(_issue("ED-14", "HARD", field, f"Lệch hạng OCOP: attributes.ocop_star={star_str} nhưng text ghi OCOP {mismatches[0]} sao"))
    return issues


def _strip_ward_prefix(name: str) -> str:
    return re.sub(r"^(?:xã|phường)\s+", "", name.strip(), flags=re.I).strip().lower()


def _extract_current_wards(text: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for m in _WARD_MENTION_RE.finditer(text):
        start = max(0, m.start() - 100)
        end = min(len(text), m.end() + 100)
        if _HISTORICAL_CTX_RE.search(text[start:end]):
            continue
        kind = m.group(1).lower()
        core = _norm_lower(m.group(2))
        found.append((kind, core))
    return found


def _has_kind_conflict(mentions: list[tuple[str, str]]) -> str | None:
    by_core: dict[str, set[str]] = {}
    for kind, core in mentions:
        by_core.setdefault(core, set()).add(kind)
    for core, kinds in by_core.items():
        if len(kinds) > 1:
            return core
    return None


def _check_ed15_against_place(
    place_id: str,
    expected_name: str,
    address: str,
    addr_wards: list[tuple[str, str]],
    desc_wards: list[tuple[str, str]],
) -> list[dict[str, str]]:
    expected_core = _strip_ward_prefix(expected_name)
    if addr_wards and not any(core == expected_core for _, core in addr_wards):
        return [_issue("ED-15", "HARD", "address", f"Địa chỉ '{address}' không khớp placeId={place_id} ({expected_name})")]
    allowed_cores = {expected_core} | {core for _, core in addr_wards}
    bad_desc = [f"{k} {c}" for k, c in desc_wards if c not in allowed_cores]
    if bad_desc:
        return [_issue("ED-15", "HARD", "description", f"Lệch xã/phường: placeId={place_id} ({expected_name}) nhưng thân bài ghi '{bad_desc[0]}'")]
    return []


def _check_ed15(entity: dict[str, Any], places_map: dict[str, str]) -> list[dict[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    address = str(attrs.get("address") or entity.get("address") or "")
    addr_wards = _extract_current_wards(address)
    desc_wards = _extract_current_wards(str(entity.get("description") or ""))
    conflict_core = _has_kind_conflict(addr_wards + desc_wards)
    if conflict_core:
        return [_issue("ED-15", "HARD", "description", f"Tự mâu thuẫn loại ĐVHC (Xã vs Phường) cho '{conflict_core}'")]
    place_id = str(entity.get("placeId") or "").strip()
    expected_name = places_map.get(place_id)
    if not expected_name or place_id == "tinh-vinh-long":
        return []
    return _check_ed15_against_place(place_id, expected_name, address, addr_wards, desc_wards)


def _check_ed16(entity: dict[str, Any]) -> list[dict[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    targets: list[tuple[str, str]] = [
        ("summary", str(entity.get("summary") or "")),
        ("description", str(entity.get("description") or "")),
        ("address", str(attrs.get("address") or entity.get("address") or "")),
    ]
    for idx, fact in enumerate(_get_key_facts(attrs)):
        targets.append((f"key_facts[{idx}]", fact))
    issues: list[dict[str, str]] = []
    for field, text in targets:
        for m in _PRE_MERGER_RE.finditer(text):
            win = text[max(0, m.start() - 100):min(len(text), m.end() + 100)]
            if not _HISTORICAL_CTX_RE.search(win):
                issues.append(_issue("ED-16", "HARD", field, f"Địa danh tiền sáp nhập '{m.group(0)}' thiếu ngữ cảnh lịch sử trong ±100 ký tự"))
                break
    return issues


def _extract_founding_years(text: str) -> set[str]:
    return {m.group(1) for m in _FOUNDING_YEAR_RE.finditer(text) if int(m.group(1)) <= 2030}


def _check_ed17(entity: dict[str, Any]) -> list[dict[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    if attrs.get("source_conflicts"):
        return []
    desc_years = _extract_founding_years(str(entity.get("description") or ""))
    fact_years = _extract_founding_years(" ".join(_get_key_facts(attrs)))
    if desc_years and fact_years and desc_years.isdisjoint(fact_years):
        return [_issue("ED-17", "ERROR", "key_facts", f"Mâu thuẫn năm khởi lập: description={sorted(desc_years)} vs key_facts={sorted(fact_years)}")]
    return []


def _root_domain(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    for prefix in ("www.", "m.", "amp."):
        if host.startswith(prefix):
            host = host[len(prefix):]
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 3 and parts[-2] in _SECOND_LEVEL_TLDS:
        return ".".join(parts[-3:])
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return host


def _check_ed18(entity: dict[str, Any]) -> list[dict[str, str]]:
    citations = _get_citations(entity)
    valid_domains: set[str] = set()
    valid_count = 0
    bad_reasons: list[str] = []
    for idx, cit in enumerate(citations):
        url = cit.get("url") or ""
        title = cit.get("title") or ""
        domain = _root_domain(url)
        if not url.startswith("https://") or not domain:
            bad_reasons.append(f"nguồn[{idx}] URL không hợp lệ")
        elif domain in _SOCIAL_GENERIC_DOMAINS:
            bad_reasons.append(f"nguồn[{idx}] domain mạng xã hội/blog ({domain})")
        elif not title:
            bad_reasons.append(f"nguồn[{idx}] thiếu title")
        else:
            valid_count += 1
            valid_domains.add(domain)
    if bad_reasons:
        return [_issue("ED-18", "HARD", "source_citations", "; ".join(bad_reasons[:3]))]
    if valid_count < 3 or len(valid_domains) < 2:
        return [_issue("ED-18", "HARD", "source_citations", f"Cần >= 3 nguồn https hợp lệ từ >= 2 domain độc lập (hiện có {valid_count} nguồn / {len(valid_domains)} domain)")]
    return []


def _check_ed19(entity: dict[str, Any]) -> list[dict[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    issues: list[dict[str, str]] = []
    facts = _get_key_facts(attrs)
    tips = _get_tips_list(attrs)
    if len(facts) < 3:
        issues.append(_issue("ED-19", "ERROR", "attributes.key_facts", f"Chỉ có {len(facts)} mục key_facts (yêu cầu >= 3)"))
    else:
        informative = sum(1 for f in facts if _FACT_SIGNAL_RE.search(f))
        if informative < max(2, int(len(facts) * 0.6)):
            issues.append(_issue("ED-19", "ERROR", "attributes.key_facts", "key_facts thiếu số liệu/năm/tên riêng cụ thể"))
    if len(tips) < 3:
        issues.append(_issue("ED-19", "ERROR", "attributes.travel_tips", f"Chỉ có {len(tips)} mục travel_tips/kbyg_tips (yêu cầu >= 3)"))
    if attrs.get("tip"):
        issues.append(_issue("ED-19", "ERROR", "attributes.tip", "Tồn tại khóa mồ côi attributes.tip (FE không đọc)"))
    return issues


def _ngrams4(text: str) -> set[tuple[str, ...]]:
    toks = _word_tokens(_norm_lower(text))
    if len(toks) < 4:
        return set()
    return {tuple(toks[i:i + 4]) for i in range(len(toks) - 3)}


def _check_ed20(entity: dict[str, Any]) -> list[dict[str, str]]:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    desc_grams = _ngrams4(str(entity.get("description") or ""))
    if not desc_grams:
        return []
    issues: list[dict[str, str]] = []
    for key in _EXTRA_SECTION_KEYS:
        val = attrs.get(key)
        if not isinstance(val, str) or not val.strip():
            continue
        sec_grams = _ngrams4(val)
        if not sec_grams:
            continue
        overlap = len(desc_grams & sec_grams) / min(len(desc_grams), len(sec_grams))
        if overlap >= 0.30:
            issues.append(_issue("ED-20", "WARN", f"attributes.{key}", f"Chồng lấn nội dung nặng với description ({overlap:.0%})"))
    return issues


def _score_issues(issues: list[dict[str, str]], min_score: int) -> tuple[int, str, bool, list[str]]:
    seen_codes: dict[str, str] = {}
    for item in issues:
        code = item["code"]
        sev = item["severity"]
        prev = seen_codes.get(code)
        if prev is None or _SEVERITY_PENALTY[sev] > _SEVERITY_PENALTY[prev]:
            seen_codes[code] = sev
    penalty = sum(_SEVERITY_PENALTY[sev] for sev in seen_codes.values())
    score = max(0, min(100, 100 - penalty))
    hard_failed = sorted(code for code, sev in seen_codes.items() if sev == "HARD")
    passed = (len(hard_failed) == 0) and (score >= min_score)
    if hard_failed or score < 65:
        grade = "FAIL"
    elif score >= 90:
        grade = "GOLD"
    elif score >= min_score:
        grade = "PASS"
    else:
        grade = "REVISE"
    return score, grade, passed, hard_failed


def lint_entity(
    entity: dict[str, Any],
    places_map: dict[str, str] | None = None,
    *,
    min_score: int = 85,
) -> dict[str, Any]:
    places = places_map or {}
    issues: list[dict[str, str]] = []
    checkers = (
        _check_ed01, _check_ed02, _check_ed03, _check_ed04, _check_ed05,
        _check_ed06, _check_ed07, _check_ed08, _check_ed09, _check_ed10,
        _check_ed11, _check_ed12, _check_ed13, _check_ed14,
    )
    for fn in checkers:
        issues.extend(fn(entity))
    issues.extend(_check_ed15(entity, places))
    for fn in (_check_ed16, _check_ed17, _check_ed18, _check_ed19, _check_ed20):
        issues.extend(fn(entity))
    score, grade, passed, hard_failed = _score_issues(issues, min_score)
    return {
        "entity_id": str(entity.get("id") or ""),
        "type": str(entity.get("type") or ""),
        "word_count": {
            "summary": _word_count(str(entity.get("summary") or "")),
            "description": _body_word_count(str(entity.get("description") or "")),
        },
        "score": score,
        "grade": grade,
        "passed": passed,
        "hard_gates_failed": hard_failed,
        "issues": issues,
    }


def _parse_json_field(raw: Any, fallback: Any) -> Any:
    if isinstance(raw, (dict, list)):
        return raw
    if not isinstance(raw, str) or not raw.strip():
        return fallback
    try:
        return json.loads(raw)
    except ValueError:
        return fallback


def _open_readonly_db(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{db_path.resolve()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_entity(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    d["attributes"] = _parse_json_field(d.get("attributes"), {})
    d["source"] = _parse_json_field(d.get("source"), [])
    return d


def load_places_map(db_path: Path) -> dict[str, str]:
    if not db_path.exists():
        return {}
    conn = _open_readonly_db(db_path)
    try:
        rows = conn.execute("SELECT id, name FROM entities WHERE type='place'").fetchall()
        return {str(r["id"]): str(r["name"]) for r in rows}
    finally:
        conn.close()


def load_db_entities(
    db_path: Path,
    *,
    ids: list[str] | None = None,
    include_places: bool = False,
) -> dict[str, dict[str, Any]]:
    conn = _open_readonly_db(db_path)
    try:
        if ids:
            placeholders = ",".join("?" for _ in ids)
            rows = conn.execute(f"SELECT * FROM entities WHERE id IN ({placeholders})", ids).fetchall()
        elif include_places:
            rows = conn.execute("SELECT * FROM entities WHERE status IS NULL OR status NOT IN ('archived', 'deleted', 'provisional')").fetchall()
        else:
            rows = conn.execute("SELECT * FROM entities WHERE type != 'place' AND (status IS NULL OR status NOT IN ('archived', 'deleted', 'provisional'))").fetchall()
        return {str(r["id"]): _row_to_entity(r) for r in rows}
    finally:
        conn.close()


def merge_entity_overlay(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for key in ("summary", "description", "source", "placeId", "type", "name"):
        if key in patch and patch[key] is not None:
            out[key] = patch[key]
    merged_attrs = dict(out.get("attributes") if isinstance(out.get("attributes"), dict) else {})
    patch_attrs = patch.get("attributes")
    if isinstance(patch_attrs, dict):
        merged_attrs.update(patch_attrs)
        if patch_attrs.get("address"):
            out["address"] = patch_attrs["address"]
    out["attributes"] = merged_attrs
    return out


def lint_overlay_file(
    overlay_path: Path,
    db_path: Path = DEFAULT_DB_PATH,
    *,
    min_score: int = 85,
) -> list[dict[str, Any]]:
    payload = json.loads(overlay_path.read_text(encoding="utf-8"))
    entries = payload.get("entities") if isinstance(payload, dict) else None
    if not isinstance(entries, dict):
        raise ValueError("Overlay JSON phải có trường 'entities' dạng object")
    ids = list(entries.keys())
    places_map = load_places_map(db_path)
    base_map = load_db_entities(db_path, ids=ids) if db_path.exists() else {}
    results: list[dict[str, Any]] = []
    for eid, patch in entries.items():
        if not isinstance(patch, dict):
            continue
        base = base_map.get(eid, {"id": eid, "type": patch.get("type") or "", "attributes": {}})
        merged = merge_entity_overlay(base, patch)
        merged["id"] = eid
        results.append(lint_entity(merged, places_map, min_score=min_score))
    return results


def _build_summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    grades = Counter(r["grade"] for r in results)
    top_codes = Counter(iss["code"] for r in results for iss in r["issues"]).most_common(10)
    avg_score = round(sum(r["score"] for r in results) / total, 1) if total else 0.0
    return {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "avg_score": avg_score,
        "grades": dict(grades),
        "top_issues": [{"code": c, "count": n} for c, n in top_codes],
    }


def _format_text(results: list[dict[str, Any]], summary: dict[str, Any]) -> str:
    lines: list[str] = []
    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        lines.append(
            f"[{status}] {r['entity_id']} ({r['type']}) score={r['score']} grade={r['grade']} "
            f"words={r['word_count']['summary']}/{r['word_count']['description']} hard={len(r['hard_gates_failed'])}"
        )
        for iss in r["issues"]:
            lines.append(f"  {r['entity_id']}:{iss['field']} - [{iss['code']}|{iss['severity']}] {iss['detail']}")
    lines.append(
        f"SUMMARY: {summary['passed']}/{summary['total']} PASS | avg={summary['avg_score']} | grades={summary['grades']}"
    )
    if summary["top_issues"]:
        top = ", ".join(f"{x['code']}:{x['count']}" for x in summary["top_issues"][:6])
        lines.append(f"TOP_ISSUES: {top}")
    return "\n".join(lines)


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Lint editorial quality (ED-01..ED-20) for VinhLong360 entities.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="Path to read-only SQLite DB")
    parser.add_argument("--overlay", type=Path, default=None, help="Path to editorial overlay JSON")
    parser.add_argument("--all", action="store_true", help="Scan all active non-place entities in DB")
    parser.add_argument("--include-places", action="store_true", help="Include place entities when using --all")
    parser.add_argument("--ids", type=str, default=None, help="Comma-separated entity IDs to lint from DB")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument("--min-score", type=int, default=85, help="Minimum passing score (default: 85)")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    if not args.overlay and not args.all and not args.ids:
        print("Cần truyền ít nhất một trong: --overlay <path.json>, --all, hoặc --ids id1,id2", file=sys.stderr)
        return 2
    try:
        if args.overlay:
            results = lint_overlay_file(args.overlay, args.db, min_score=args.min_score)
        else:
            places_map = load_places_map(args.db)
            id_list = [x.strip() for x in args.ids.split(",") if x.strip()] if args.ids else None
            entities = load_db_entities(args.db, ids=id_list, include_places=args.include_places)
            results = [lint_entity(e, places_map, min_score=args.min_score) for e in entities.values()]
    except (OSError, ValueError, sqlite3.Error) as exc:
        print(f"Lỗi đầu vào: {exc}", file=sys.stderr)
        return 2
    summary = _build_summary(results)
    if args.format == "json":
        print(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2))
    else:
        print(_format_text(results, summary))
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
