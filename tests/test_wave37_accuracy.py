"""Regression tests locking Wave 37 multi-source factual, taxonomy & spatial accuracy."""

from __future__ import annotations

import json
import math
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_JSON = ROOT / "web" / "data.json"
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"


def _load_entities() -> dict[str, dict]:
    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    return {e["id"]: e for e in data["entities"]}


def _haversine_km(c1: list[float], c2: list[float]) -> float:
    r = 6371.0
    lat1, lon1 = math.radians(c1[0]), math.radians(c1[1])
    lat2, lon2 = math.radians(c2[0]), math.radians(c2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def test_nq1687_merger_hallucinations_and_typos_eliminated() -> None:
    ents = _load_entities()
    full_blob = DATA_JSON.read_text(encoding="utf-8")
    assert not re.search(r"(?i)(?:xã|địa bàn|hai xã)\s+yên\s+tĩnh", full_blob)
    assert "xã Yên tĩnh" not in (ROOT / "web-nuxt" / "public" / "data" / "entity-index.json").read_text(encoding="utf-8")
    assert "xã Yên tĩnh" not in (ROOT / "web-nuxt" / "public" / "llms-full.txt").read_text(encoding="utf-8")
    assert "xã Thanh Bình" in ents["xa-quoi-thien"]["attributes"]["merged_from"]
    assert "xã Yên tĩnh" not in ents["khu-mo-than-nhan-thoai-ngoc-hau"]["attributes"]["address"]

    assert "xã Thanh Tân" in ents["p-ben-tre"]["attributes"]["merged_from"]
    assert "xã Thạnh Tân" not in ents["p-ben-tre"]["attributes"]["merged_from"]

    assert "xã Tân Thanh" in ents["xa-hung-nhuong"]["attributes"]["merged_from"]
    assert "xã Tân Thành" not in ents["xa-hung-nhuong"]["attributes"]["merged_from"]

    assert "xã Tân Thanh Tây" in ents["xa-nhuan-phu-tan"]["attributes"]["merged_from"]
    assert "xã Tân Thành Tây" not in ents["xa-nhuan-phu-tan"]["attributes"]["merged_from"]

    # Normalized SQLite table entity_adminplace_details must match entities.attributes.merged_from
    conn = sqlite3.connect(DB_PATH)
    try:
        drifts = []
        for eid, attr_raw, det_mf in conn.execute(
            "SELECT e.id, e.attributes, d.merged_from FROM entities e "
            "JOIN entity_adminplace_details d ON e.id = d.entity_id"
        ):
            e_mf = json.loads(attr_raw or "{}").get("merged_from")
            d_mf = json.loads(det_mf) if det_mf else None
            if e_mf != d_mf:
                drifts.append((eid, e_mf, d_mf))
        assert drifts == []
    finally:
        conn.close()


def test_all_124_communes_and_wards_have_legacy_area() -> None:
    ents = _load_entities()
    missing = [
        e["id"]
        for e in ents.values()
        if e.get("type") == "place" and e.get("level") != "tinh" and not e.get("legacyArea")
    ]
    assert missing == []


def test_corrected_place_ids_and_sub_categories() -> None:
    ents = _load_entities()
    expected_places = {
        "ao-ba-om": "p-nguyet-hoa",
        "chua-ang": "p-nguyet-hoa",
        "bien-ba-dong": "p-truong-long-hoa",
        "lang-nghe-det-chieu-ca-hom-ben-ba": "xa-ham-giang",
        "nha-dua-cocohome": "xa-an-binh",
        "sau-rieng-ri6": "xa-an-binh",
        "pham-hung": "p-long-ho",
        "vo-van-kiet": "p-vung-liem",
        "tran-dai-nghia": "p-tam-binh",
        "nguyen-dinh-chieu": "p-ba-tri",
        "nguyen-thi-dinh": "xa-luong-hoa",
        "con-ho": "xa-nhi-long",
        "cha-hoa-nam-thuy": "p-tra-vinh",
        "le-hoi-dom-long-neak-ta": "p-tra-vinh",
        "ngay-hoi-thanh-tra": "p-dong-thanh",
        "banh-u-da-loc": "xa-chau-thanh",
        "ruou-phu-le": "xa-tan-xuan",
        "buoi-nam-roi-binh-minh": "p-cai-von",
    }
    for eid, pid in expected_places.items():
        assert ents[eid]["placeId"] == pid, f"{eid} expected placeId={pid}"

    expected_subcats = {
        "buoi-nam-roi-binh-minh": "fruit",
        "xoai-cat-num-vung-liem": "fruit",
        "cay-giong-hoa-kieng-cho-lach": "ornamental-plant",
        "bo-to-ba-tri---cac-mon-bo": "restaurant",
        "cang-thi-ba-vat-di-chi-khao-co": "archaeological-site",
        "mo-va-khu-luu-niem-vo-truong-toan": "memorial",
        "mo-nha-tho-nhieu-tam": "memorial",
        "ao-ba-om": "lake",
        "bao-tang-dua-sap-tra-vinh": "museum",
        "bao-tang-van-hoa-dan-toc-khmer": "museum",
        "nha-co-cai-cuong": "heritage-house",
        "bien-ba-dong": "beach",
        "canh-dong-dien-gio-ngoai-khoi-ba-dong": "wind-farm",
        "lo-gach-mang-thit": "craft-workshop",
        "san-chim-vam-ho": "eco-tourism",
    }
    for eid, sc in expected_subcats.items():
        assert ents[eid]["attributes"]["sub_category"] == sc, f"{eid} expected sub_category={sc}"

    # No unhyphenated 'ecotourism', no broken address punctuation, no leaked meta-audit prose
    assert not any((e.get("attributes") or {}).get("sub_category") == "ecotourism" for e in ents.values())
    for e in ents.values():
        addr = (e.get("attributes") or {}).get("address") or ""
        assert not re.match(r"^\s*[-–—,]", addr), f"Broken leading punct in address of {e['id']}: {addr}"
        assert "tại, " not in addr, f"Broken comma in address of {e['id']}: {addr}"
        desc = e.get("description") or ""
        assert "Bản ghi này từng được tổng hợp" not in desc, f"Meta-audit leak in {e['id']}"
        assert "dữ liệu cũ từng ghi nhầm" not in desc, f"Meta-audit leak in {e['id']}"


def test_spatial_distance_to_assigned_place_within_bounds() -> None:
    ents = _load_entities()
    places = {
        e["id"]: e
        for e in ents.values()
        if e.get("type") == "place" and e.get("level") != "tinh"
    }
    # cu-lao-minh spans ~80 km across Ben Tre; all other entities must sit within 12 km of their placeId centroid.
    allowed_wide_regions = {"cu-lao-minh"}
    outliers = []
    wrong_centroids = []
    for e in ents.values():
        if e.get("type") == "place" or e["id"] in allowed_wide_regions:
            continue
        pid = e.get("placeId", "")
        p = places.get(pid)
        c1, c2 = e.get("coordinates"), p.get("coordinates") if p else None
        if isinstance(c1, list) and len(c1) == 2 and isinstance(c2, list) and len(c2) == 2:
            dist = _haversine_km(c1, c2)
            if dist > 12.0:
                outliers.append((e["id"], round(dist, 1), pid))
            if dist > 2.0:
                for opid, op in places.items():
                    if opid != pid and _haversine_km(c1, op["coordinates"]) < 0.05:
                        wrong_centroids.append((e["id"], pid, opid))
    assert outliers == []
    assert wrong_centroids == []
