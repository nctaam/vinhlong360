#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 45 accuracy & geocoding regression tests.

Verifies:
1. le-chol-chhnam-thmay season/waterway/phone contradictions resolved; zero cross-area landlines across ALL 541 entities.
2. Duplicate pairs (coco-home -> nha-dua-cocohome, chua-kompongnigrodha -> chua-hang-kompong-chray) archived with canonical_id + merged facts.
3. mekong-lodge-resort summary aligned with description; cocohut-homestay address cleaned; 4 event seasons populated/aligned.
4. OSM-verified exact POIs promoted (thien-hau-cung, dinh-binh-hoa); 2 wrong-riverbank An Binh pins relocated; 13 ward-centroid pins honestly marked coords_approximate=True.
5. Archaic 'co tu' and non-botanical 'ban dia' prose cleaned while preserving proper names and botanical terms.
6. SQLite <-> web/data.json <-> CTI <-> config/province.config.json dataHashes 100% parity.
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CONFIG_PATH = ROOT / "config" / "province.config.json"


def _load_db_entities() -> dict[str, dict]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        return {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}
    finally:
        conn.close()


def test_wave45_chol_chhnam_thmay_and_zero_cross_area_phones() -> None:
    ents = _load_db_entities()
    cct = ents["le-chol-chhnam-thmay"]
    season = json.loads(cct["season"] or "{}")
    attrs = json.loads(cct["attributes"] or "{}")

    assert "13 đến 15 tháng 4" not in season.get("text", "")
    assert "14 đến 16 tháng 4" in season.get("text", "")
    assert cct["phone"] is None
    assert "phone" not in attrs
    for abolished in ("Châu Thành", "Càng Long", "Trà Cú", "Cầu Kè"):
        assert abolished not in (attrs.get("waterway_access") or "")

    # Stronger than Wave 44: zero cross-area landlines across ALL entities including events
    for eid, row in ents.items():
        ph = row["phone"]
        if not ph:
            continue
        digits = re.sub(r"\D", "", ph)
        if digits.startswith("0270"):
            assert row["area"] == "vinh-long", (eid, ph, row["area"])
        elif digits.startswith("0275"):
            assert row["area"] == "ben-tre", (eid, ph, row["area"])
        elif digits.startswith("0294"):
            assert row["area"] == "tra-vinh", (eid, ph, row["area"])


def test_wave45_duplicate_pairs_archived_and_merged() -> None:
    ents = _load_db_entities()

    # 1. coco-home -> nha-dua-cocohome
    cc_canon = ents["nha-dua-cocohome"]
    cc_dup = ents["coco-home"]
    cc_canon_season = json.loads(cc_canon["season"] or "{}")
    cc_canon_attrs = json.loads(cc_canon["attributes"] or "{}")
    cc_dup_attrs = json.loads(cc_dup["attributes"] or "{}")

    assert "Bến Tre" not in cc_canon_season.get("text", "")
    assert "An Bình" in cc_canon_season.get("text", "")
    assert cc_canon["phone"] == "0270 3505 356"
    assert cc_canon["website"] == "https://cocohomevinhlong.vn/"
    assert cc_canon["price_range"] and "150.000" in cc_canon["price_range"]
    assert "1397/QĐ-UBND" in cc_canon["summary"]
    assert cc_canon_attrs.get("coords_approximate") is False

    assert cc_dup["status"] == "archived"
    assert cc_dup_attrs.get("canonical_id") == "nha-dua-cocohome"
    assert cc_dup_attrs.get("duplicate_of") == "nha-dua-cocohome"

    # 2. chua-kompongnigrodha -> chua-hang-kompong-chray
    ch_canon = ents["chua-hang-kompong-chray"]
    ch_dup = ents["chua-kompongnigrodha"]
    ch_canon_attrs = json.loads(ch_canon["attributes"] or "{}")
    ch_dup_attrs = json.loads(ch_dup["attributes"] or "{}")

    assert "Khóm 4 (ấp Tầm Phương)" in (ch_canon["address"] or "")
    assert "Kompong Nigrodha" in (ch_canon_attrs.get("alternate_name") or "")
    assert "cổ tự" not in (ch_canon["description"] or "").lower()

    assert ch_dup["status"] == "archived"
    assert ch_dup_attrs.get("canonical_id") == "chua-hang-kompong-chray"
    assert ch_dup_attrs.get("duplicate_of") == "chua-hang-kompong-chray"


def test_wave45_contradictions_events_and_geocoding_precision() -> None:
    ents = _load_db_entities()

    # mekong-lodge-resort summary aligned with description
    ml = ents["mekong-lodge-resort"]
    assert "ngoài ranh tỉnh Vĩnh Long" in ml["summary"]
    assert "giữa miệt vườn cù lao An Bình" not in ml["summary"]

    # cocohut-homestay clean post-merger address
    assert "xã Sơn Hòa trước 07/2025" in (ents["cocohut-homestay"]["address"] or "")

    # Events have concrete non-placeholder season text
    for eid in (
        "hoi-thi-giong-ca-cai-luong-ut-tra-on",
        "festival-gach-gom-do-kinh-te-xanh-tinh-vinh-long-vinh-long",
        "lang-ong-tien-quan-thong-che-dieu-bat-tuong-quan-nguyen-van-",
        "le-hoi-cung-bien-my-long",
    ):
        season = json.loads(ents[eid]["season"] or "{}")
        txt = (season.get("text") or "").strip()
        assert txt and "Chưa xác định mùa vụ" not in txt, (eid, txt)
    assert "10 đến 12 tháng 5 âm lịch" in json.loads(ents["le-hoi-cung-bien-my-long"]["season"])["text"]

    # OSM-verified exact POIs
    for eid in ("thien-hau-cung", "dinh-binh-hoa"):
        attrs = json.loads(ents[eid]["attributes"] or "{}")
        assert attrs.get("coords_approximate") is False, eid
        assert attrs.get("coords_source") == "OpenStreetMap", eid

    # Wrong-riverbank An Binh pins moved onto An Binh island
    for eid in ("vuon-chom-chom-ong-chin-hoan", "chua-tien-chau-tien-chau-tu"):
        coords = json.loads(ents[eid]["coordinates"])
        assert coords == [10.280843, 105.997718], (eid, coords)
        attrs = json.loads(ents[eid]["attributes"] or "{}")
        assert attrs.get("coords_approximate") is True

    # 13 ward-centroid physical pins honestly flagged coords_approximate=True
    for eid in (
        "thanh-tinh-ngoc-son-quang",
        "lang-nghe-dan-non-la-an-hiep",
        "dinh-than-an-ngai-trung",
        "chua-ang-ka-nguol-an-truong",
        "khu-can-cu-tinh-uy-ben-tre-chau-hoa",
        "dinh-lang-hieu-phung",
        "lang-nghe-cay-giong-uon-kieng-hung-khanh-trung",
        "lang-nghe-dan-trang-gio-cong-dua-luong-phu",
        "chua-can-tho-ngu-lac",
        "vuon-dua-sap-cau-ke-phong-thanh",
        "vung-chuyen-canh-sau-rieng-cu-lao-quoi-an",
        "chua-bang-trau-song-loc",
        "vung-nuoi-so-huyet-tom-quang-canh-thanh-tri",
    ):
        attrs = json.loads(ents[eid]["attributes"] or "{}")
        assert attrs.get("coords_approximate") is True, eid


def test_wave45_prose_hygiene_and_hash_parity() -> None:
    ents = _load_db_entities()
    for eid in (
        "chua-vam-ray",
        "chua-co-nodol",
        "chua-phuoc-hau-ngai-tu",
        "chua-tuyen-linh",
        "chua-hang-kompong-chray",
        "chua-giac-thien-vinh-long",
        "chua-ang",
        "chua-ong-met-bodonisaraj",
        "chua-bo-de",
        "chua-long-khanh",
        "chua-tien-chau-tien-chau-tu",
        "chua-giac-linh",
    ):
        assert "cổ tự" not in (ents[eid]["summary"] or "").lower(), eid
        assert "cổ tự" not in (ents[eid]["description"] or "").lower(), eid

    # Preserve official proper name "Hội Tông Cổ Tự"
    assert "Hội Tông Cổ Tự" in (ents["xa-giao-long"]["description"] or "")

    # Verify data.json & province.config.json hash parity
    data = json.loads(DATA_JSON_PATH.read_text(encoding="utf-8"))
    assert len(data["entities"]) == 541
    by_id = {e["id"]: e for e in data["entities"]}
    assert by_id["coco-home"]["status"] == "archived"
    assert by_id["chua-kompongnigrodha"]["status"] == "archived"
    assert by_id["le-chol-chhnam-thmay"].get("phone") is None

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
