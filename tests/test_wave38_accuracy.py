"""Regression tests locking Wave 38 multi-source factual accuracy, GPS/ward alignment, events & graph hygiene."""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_JSON = ROOT / "web" / "data.json"
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
CONFIG_PATH = ROOT / "config" / "province.config.json"


def _load_data() -> dict:
    return json.loads(DATA_JSON.read_text(encoding="utf-8"))


def _haversine_km(c1: list[float], c2: list[float]) -> float:
    r = 6371.0
    lat1, lon1 = math.radians(c1[0]), math.radians(c1[1])
    lat2, lon2 = math.radians(c2[0]), math.radians(c2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def test_wave38_verified_place_ids_and_cross_river_gps_fixes() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}

    expected_places = {
        "lang-banh-trang-giay-tuong-loc": "p-tam-binh",
        "nha-tho-chanh-toa-vinh-long": "p-long-chau",
        "thien-hau-cung": "p-long-chau",
        "mieu-cong-than": "p-thanh-duc",
        "le-thi-thuy-an-homestay": "xa-an-binh",
        "lang-van-hoa-du-lich-khmer-tra-vinh": "p-nguyet-hoa",
        "khu-du-lich-lang-be": "p-phu-tuc",
        "le-hoi-nguyen-tieu": "p-thanh-duc",
    }
    for eid, pid in expected_places.items():
        assert ents[eid]["placeId"] == pid, f"{eid} expected placeId={pid}"

    # Cross-river GPS leaks fixed: le-thi-thuy-an-homestay (was Cái Bè, Đồng Tháp) and con-tien (was Mỹ Tho, Đồng Tháp)
    assert ents["le-thi-thuy-an-homestay"]["coordinates"][0] < 10.31
    assert ents["con-tien"]["coordinates"][0] < 10.31
    assert _haversine_km(ents["xa-tan-phu"]["coordinates"], [10.289380, 106.182782]) < 1.0
    assert _haversine_km(ents["lang-banh-trang-giay-tuong-loc"]["coordinates"], ents["p-tam-binh"]["coordinates"]) < 5.0
    assert "Phường Long Châu" in ents["nha-tho-chanh-toa-vinh-long"]["attributes"]["address"]
    assert "14 Tháng 9" in ents["mieu-cong-than"]["attributes"]["address"]
    assert ents["mieu-cong-than"]["summary"].startswith("Ở sau")
    assert "sông Hàm Luông" in ents["con-tien"]["attributes"]["image_caption"]


def test_wave38_nq1687_legacy_area_accuracy() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}
    assert ents["xa-luc-si-thanh"]["legacyArea"] == "Trà Ôn"
    assert ents["xa-hoa-binh"]["legacyArea"] == "Trà Ôn"
    assert ents["xa-hoa-minh"]["legacyArea"] == "Châu Thành"
    assert ents["xa-long-hoa"]["legacyArea"] == "Châu Thành"


def test_wave38_live_event_dates_and_facts_aligned() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}

    ndc = ents["le-gio-nguyen-dinh-chieu"]
    assert ndc["attributes"]["date_start"] == "2026-07-01"
    assert ndc["attributes"]["date_end"] == "2026-07-03"
    assert "lunar_date" not in ndc["attributes"]
    assert ndc["season"]["months"] == [7]
    assert "thuộc xã Ba Tri" not in ndc["description"]

    ptg = ents["le-gio-phan-thanh-gian-tai-van-thanh-mieu"]
    assert ptg["attributes"]["date_start"] == "2026-08-16"
    assert ptg["attributes"]["date_end"] == "2026-08-17"

    vtm = ents["le-hoi-van-thanh-mieu"]
    assert vtm["attributes"]["date_start"] == "2026-03-24"
    assert vtm["attributes"]["date_end"] == "2026-03-25"
    assert "Xuân Đinh" in vtm["attributes"]["lunar_date"]

    cn = ents["le-hoi-cau-ngu"]
    assert re.match(r"^\d{4}-\d{2}-\d{2}$", cn["attributes"]["date_start"])
    assert cn["attributes"]["date_start"] == "2026-04-02"

    tt = ents["ngay-hoi-thanh-tra"]
    assert tt["attributes"]["date_start"] == "2026-04-15"
    assert 4 in tt["season"]["months"]

    ok = ents["le-hoi-ok-om-bok"]
    assert "đua ghe ngo trên Ao Bà Om" not in ok["summary"]
    assert "sông Long Bình" in ok["summary"]


def test_wave38_zero_far_near_relationships_and_zero_content_integrity_violations() -> None:
    data = _load_data()
    coords = {e["id"]: e["coordinates"] for e in data["entities"] if e.get("coordinates")}
    far = [
        (r["from"], r["to"], _haversine_km(coords[r["from"]], coords[r["to"]]))
        for r in data["relationships"]
        if r["type"] == "near" and r["from"] in coords and r["to"] in coords
        and _haversine_km(coords[r["from"]], coords[r["to"]]) > 50.0
    ]
    assert far == []

    # Content integrity violations must be 0
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import audit_content_integrity as aci  # type: ignore[import-not-found]
    findings = aci.audit(data["entities"])
    total = sum(len(v) for v in findings.values())
    assert total == 0, f"Unexpected content integrity findings: {findings}"


def test_wave38_punctuation_prose_and_hash_parity() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}
    assert ";," not in ents["banh-tet-ba-nhan"]["attributes"]["address"]
    assert "Nay Đây là" not in ents["co-so-keo-dua-thanh-long-ben-tre"]["description"]
    assert "xã An Thủy dùng hơn 2.500 tấn" not in ents["tom-kho-binh-dai"]["summary"]
    assert ents["tom-kho-binh-dai"]["attributes"]["ocop_star"] == 4
    assert ents["buoi-da-xanh"]["attributes"]["ocop_star"] == 4
    assert "phường Trà Vinh" not in ents["chua-samrong-ek"]["description"]
    assert "Phường Nguyệt Hóa" in ents["chua-samrong-ek"]["summary"]

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()

    # SQLite located_in parity for moved entities
    conn = sqlite3.connect(DB_PATH)
    try:
        for eid, pid in [
            ("lang-banh-trang-giay-tuong-loc", "p-tam-binh"),
            ("nha-tho-chanh-toa-vinh-long", "p-long-chau"),
            ("thien-hau-cung", "p-long-chau"),
            ("mieu-cong-than", "p-thanh-duc"),
            ("le-thi-thuy-an-homestay", "xa-an-binh"),
            ("khu-du-lich-lang-be", "p-phu-tuc"),
        ]:
            row = conn.execute(
                "SELECT 1 FROM relationships WHERE from_id = ? AND to_id = ? AND type = 'located_in'",
                (eid, pid),
            ).fetchone()
            assert row is not None, f"Missing located_in ({eid} -> {pid})"
    finally:
        conn.close()
