#!/usr/bin/env python3
"""Wave 14: Harvest verified GPS coordinates for approximate physical-venue entities."""

from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
OUT_PATH = REPO_ROOT / "outputs" / "wave14_gis.json"

TARGET_TYPES = frozenset({"accommodation", "restaurant", "attraction", "history"})
COARSE_PLACE_TYPES = frozenset({
    "city", "town", "village", "suburb", "quarter", "neighbourhood",
    "hamlet", "municipality", "county", "district", "state", "province", "region",
})
STOPWORDS = frozenset({
    "chua", "dinh", "den", "mieu", "khu", "du", "lich", "sinh", "thai",
    "nha", "hang", "khach", "san", "homestay", "resort", "tinh", "xa",
    "phuong", "vinh", "long", "ben", "tre", "tra", "ap", "khom",
    "huyen", "thi", "tran", "thanh", "pho", "cu", "moi", "va", "co", "tu",
    "bun", "nuoc", "leo", "suong", "banh", "canh", "lau", "chao", "com",
    "ca", "bo", "tom", "cua", "oc", "cho", "bao", "tang", "quan", "tiem",
    "mon", "dac", "san",
})
AREA_NAMES = {"vinh-long": "Vĩnh Long", "ben-tre": "Bến Tre", "tra-vinh": "Trà Vinh"}
BBOX = (9.2, 10.65, 105.6, 106.95)
HEADERS = {"User-Agent": "VinhLong360-GISUpgrade/1.0"}


def _parse_json(raw: Any, default: Any) -> Any:
    if not raw:
        return default
    if isinstance(raw, type(default)):
        return raw
    try:
        return json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return default


def _norm_text(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text.lower().replace("đ", "d").replace("Đ", "d"))
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")


def _core_tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", _norm_text(text)) if len(t) >= 2 and t not in STOPWORDS}


def _clean_entity_name(name: str) -> str:
    return re.sub(r"\s*\([^)]*\)", "", name).strip()


def _haversine_km(c1: tuple[float, float], c2: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (*c1, *c2))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6371.0 * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _in_bbox(lat: float, lng: float) -> bool:
    return BBOX[0] <= lat <= BBOX[1] and BBOX[2] <= lng <= BBOX[3]


def _pin_key(lat: float, lng: float) -> tuple[float, float]:
    return (round(lat, 5), round(lng, 5))


def _fetch_json(url: str, delay: float = 0.0) -> Any:
    if delay > 0:
        time.sleep(delay)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _semantic_score(ent: dict[str, Any], cand_name: str, display: str) -> float:
    ent_toks = _core_tokens(_clean_entity_name(ent["name"]))
    cand_toks = _core_tokens(f"{cand_name} {display}")
    if not ent_toks:
        return 0.0
    overlap = len(ent_toks & cand_toks)
    ratio = overlap / len(ent_toks)
    if ratio >= 0.5 or overlap >= 2:
        return max(ratio, 0.55)
    core_norm = " ".join(sorted(ent_toks))
    if len(core_norm) >= 6 and core_norm in _norm_text(f"{cand_name} {display}"):
        return 0.6
    addr = _norm_text(ent.get("address") or "")
    num_match = re.search(r"\b(\d+[a-z]?)\b", addr)
    if num_match and num_match.group(1) in _norm_text(display) and overlap >= 1:
        return 0.55
    return ratio


def _is_coarse_candidate(source_kind: str, cls: str, typ: str, eid: str) -> bool:
    allow_island = eid.startswith(("con-", "cu-lao-", "bien-"))
    if cls == "boundary":
        return True
    if cls == "place" and typ in COARSE_PLACE_TYPES:
        return True
    return cls == "place" and typ == "island" and not allow_island


def _validate_candidate(
    ent: dict[str, Any],
    cand: dict[str, Any],
    ward_coords: dict[str, tuple[float, float]],
    used_pins: set[tuple[float, float]],
) -> dict[str, Any] | None:
    lat, lng = cand["lat"], cand["lng"]
    if not _in_bbox(lat, lng) or _pin_key(lat, lng) in used_pins:
        return None
    if _is_coarse_candidate(cand["source"], cand.get("cls", ""), cand.get("typ", ""), ent["id"]):
        return None
    score = _semantic_score(ent, cand.get("title", ""), cand.get("display", ""))
    if score < 0.5:
        return None
    wcoord = ward_coords.get(ent.get("placeId") or "")
    dist = _haversine_km((lat, lng), wcoord) if wcoord else 0.0
    max_dist = 25.0 if (ent["id"].startswith(("con-", "cu-lao-", "bien-")) and score >= 0.65) else 15.0
    if wcoord and dist > max_dist:
        return None
    return {
        "lat": round(lat, 6),
        "lng": round(lng, 6),
        "source": cand["source"],
        "osm_type": f"{cand.get('cls', '')}:{cand.get('typ', '')}".strip(":"),
        "display_name": cand.get("display", cand.get("title", ""))[:180],
        "dist_to_ward_km": round(dist, 2),
        "match_score": round(score, 2),
    }


def _query_nominatim(query: str) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode({
        "q": query, "format": "jsonv2", "addressdetails": "1", "countrycodes": "vn", "limit": "5",
    })
    try:
        rows = _fetch_json(f"https://nominatim.openstreetmap.org/search?{params}", delay=1.12)
    except Exception:
        return []
    out: list[dict[str, Any]] = []
    for r in rows if isinstance(rows, list) else []:
        out.append({
            "lat": float(r["lat"]),
            "lng": float(r["lon"]),
            "source": "nominatim",
            "cls": str(r.get("category") or r.get("class") or ""),
            "typ": str(r.get("type") or ""),
            "title": str(r.get("name") or ""),
            "display": str(r.get("display_name") or ""),
        })
    return out


def _query_photon(query: str) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode({
        "q": query, "bbox": f"{BBOX[2]},{BBOX[0]},{BBOX[3]},{BBOX[1]}", "limit": "5",
    })
    try:
        data = _fetch_json(f"https://photon.komoot.io/api/?{params}", delay=0.2)
    except Exception:
        return []
    out: list[dict[str, Any]] = []
    for feat in data.get("features", []) if isinstance(data, dict) else []:
        coords = (feat.get("geometry") or {}).get("coordinates") or []
        props = feat.get("properties") or {}
        if len(coords) != 2:
            continue
        disp = ", ".join(str(props.get(k)) for k in ("name", "street", "city", "county", "state") if props.get(k))
        out.append({
            "lat": float(coords[1]),
            "lng": float(coords[0]),
            "source": "photon",
            "cls": str(props.get("osm_key") or ""),
            "typ": str(props.get("osm_value") or ""),
            "title": str(props.get("name") or ""),
            "display": disp,
        })
    return out


def _query_wikipedia(query: str) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrsearch": query,
        "gsrlimit": "3", "prop": "coordinates", "format": "json",
    })
    try:
        data = _fetch_json(f"https://vi.wikipedia.org/w/api.php?{params}", delay=0.15)
    except Exception:
        return []
    pages = (data.get("query") or {}).get("pages") or {}
    out: list[dict[str, Any]] = []
    for page in pages.values():
        for coord in page.get("coordinates") or []:
            out.append({
                "lat": float(coord["lat"]),
                "lng": float(coord["lon"]),
                "source": "vi.wikipedia.org",
                "cls": "wikipedia",
                "typ": "article",
                "title": str(page.get("title") or ""),
                "display": str(page.get("title") or ""),
            })
    return out


def _harvest_one(
    ent: dict[str, Any],
    ward_coords: dict[str, tuple[float, float]],
    used_pins: set[tuple[float, float]],
    limit_nom_only: bool = False,
) -> dict[str, Any] | None:
    clean_name = _clean_entity_name(ent["name"])
    area_vi = AREA_NAMES.get(ent.get("area") or "", "Vĩnh Long")
    queries = [f"{clean_name}, {area_vi}"]
    for cand in _query_nominatim(queries[0]):
        hit = _validate_candidate(ent, cand, ward_coords, used_pins)
        if hit:
            return hit
    if limit_nom_only:
        return None
    for q in (f"{clean_name} {area_vi}", clean_name):
        for cand in _query_photon(q):
            hit = _validate_candidate(ent, cand, ward_coords, used_pins)
            if hit:
                return hit
    for cand in _query_wikipedia(f"{clean_name} {area_vi}"):
        hit = _validate_candidate(ent, cand, ward_coords, used_pins)
        if hit:
            return hit
    return None


def _load_db_context(db_path: Path) -> tuple[list[dict[str, Any]], dict[str, tuple[float, float]], set[tuple[float, float]]]:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = [dict(r) for r in conn.execute("SELECT * FROM entities ORDER BY id").fetchall()]
    finally:
        conn.close()
    ward_coords: dict[str, tuple[float, float]] = {}
    used_pins: set[tuple[float, float]] = set()
    targets: list[dict[str, Any]] = []
    for r in rows:
        coords = _parse_json(r.get("coordinates"), None)
        attrs = _parse_json(r.get("attributes"), {})
        if r["type"] == "place" and isinstance(coords, list) and len(coords) == 2:
            ward_coords[r["id"]] = (float(coords[0]), float(coords[1]))
        elif r["type"] != "place":
            if not attrs.get("coords_approximate") and isinstance(coords, list) and len(coords) == 2:
                used_pins.add(_pin_key(float(coords[0]), float(coords[1])))
            elif r["type"] in TARGET_TYPES and attrs.get("coords_approximate"):
                targets.append(r)
    return targets, ward_coords, used_pins


def run_harvest(db_path: Path, out_path: Path, limit: int = 0) -> dict[str, Any]:
    targets, ward_coords, used_pins = _load_db_context(db_path)
    if limit > 0:
        targets = targets[:limit]
    matched: dict[str, dict[str, Any]] = {}
    unmatched: list[dict[str, str]] = []
    for idx, ent in enumerate(targets, 1):
        hit = _harvest_one(ent, ward_coords, used_pins)
        if hit:
            matched[ent["id"]] = hit
            used_pins.add(_pin_key(hit["lat"], hit["lng"]))
        else:
            unmatched.append({"id": ent["id"], "name": ent["name"], "type": ent["type"], "area": ent.get("area") or ""})
        if idx % 20 == 0 or idx == len(targets):
            print(f"[gis] {idx}/{len(targets)} matched={len(matched)} unmatched={len(unmatched)}", flush=True)
    payload = {"total_targets": len(targets), "matched_count": len(matched), "unmatched_count": len(unmatched), "matched": matched, "unmatched": unmatched}
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Harvest verified GIS coordinates for Wave 14 targets.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--out", type=Path, default=OUT_PATH)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    res = run_harvest(args.db, args.out, limit=args.limit)
    print(json.dumps({"matched_count": res["matched_count"], "unmatched_count": res["unmatched_count"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
