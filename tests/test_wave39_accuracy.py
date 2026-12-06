"""Regression tests locking Wave 39 multi-source accuracy fixes and 100% SQLite CTI parity."""

from __future__ import annotations

import hashlib
import json
import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT_DIR = ROOT / "agent"
if str(AGENT_DIR) not in sys.path:
    sys.path.insert(0, str(AGENT_DIR))

from entity_details import (  # noqa: E402
    BOOL_COLUMNS,
    DETAIL_TABLES,
    JSONB_COLUMNS,
    KEY_MAP,
    KIND_TABLE,
    UNIVERSAL,
    norm_value,
    split_typed,
)
from entity_schemas import KIND_OF_TYPE  # noqa: E402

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


def test_wave39_verified_ward_and_legacy_area_corrections() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}

    expected_places = {
        "le-hoi-cau-ngu": "xa-dong-hai",
        "lang-nghe-tau-hu-ky-my-hoa": "p-cai-von",
        "cho-cai-von": "p-cai-von",
        "dinh-cai-von": "p-cai-von",
        "dinh-long-duc": "p-tra-vinh",
        "bao-tang-dua-sap-tra-vinh": "xa-tam-ngai",
        "mua-chan": "p-nguyet-hoa",
    }
    for eid, pid in expected_places.items():
        assert ents[eid]["placeId"] == pid, f"{eid} expected placeId={pid}"

    assert ents["xa-tra-con"]["legacyArea"] == "Trà Ôn"
    assert "Xã Đông Hải" in ents["le-hoi-cau-ngu"]["attributes"]["address"]
    assert "Phường Cái Vồn" in ents["lang-nghe-tau-hu-ky-my-hoa"]["attributes"]["address"]
    assert "TX Bình Minh" not in ents["cho-cai-von"]["summary"]
    assert "nay thuộc TP Vĩnh Long" not in ents["dinh-cai-von"]["description"]
    assert "Phường Trà Vinh" in ents["dinh-long-duc"]["attributes"]["address"]
    assert "Xã Tam Ngãi" in ents["bao-tang-dua-sap-tra-vinh"]["attributes"]["address"]

    # SQLite located_in parity for moved entities
    conn = sqlite3.connect(DB_PATH)
    try:
        for eid, pid in expected_places.items():
            row = conn.execute(
                "SELECT 1 FROM relationships WHERE from_id = ? AND to_id = ? AND type = 'located_in'",
                (eid, pid),
            ).fetchone()
            assert row is not None, f"Missing located_in ({eid} -> {pid})"
    finally:
        conn.close()


def test_wave39_cross_river_and_same_venue_gps_accuracy() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}

    # Cù lao Minh moved off Trà Vinh (Xã Long Hòa) back to Mỏ Cày (Bến Tre)
    assert _haversine_km(ents["cu-lao-minh"]["coordinates"], ents["p-mo-cay"]["coordinates"]) < 1.0
    # Chùa Ô Mịch moved off Cầu Ông Chùa (Trà Ôn) back to Xã Cầu Kè
    assert _haversine_km(ents["chua-o-mich-ratanadiparamkoskeo"]["coordinates"], ents["xa-cau-ke"]["coordinates"]) < 1.0
    # Same-venue events match their venues
    assert _haversine_km(ents["le-gio-phan-thanh-gian-tai-van-thanh-mieu"]["coordinates"], ents["van-thanh-mieu"]["coordinates"]) < 0.05
    assert _haversine_km(ents["le-hoi-nguyen-tieu"]["coordinates"], ents["chua-ong"]["coordinates"]) < 0.05
    # Cù lao An Bình entities moved off mainland TP Vĩnh Long back to Xã An Bình
    for eid in ("hoc-nau-an-mien-tay", "cau-ca-miet-vuon", "canh-chua-ca-linh", "chom-chom-an-binh"):
        assert _haversine_km(ents[eid]["coordinates"], ents["xa-an-binh"]["coordinates"]) < 1.0
    assert _haversine_km(ents["chua-quan-am-phuong-8"]["coordinates"], ents["p-tan-hanh"]["coordinates"]) < 1.0
    assert _haversine_km(ents["buoi-da-xanh"]["coordinates"], ents["xa-cho-lach"]["coordinates"]) < 1.0


def test_wave39_spelling_terroir_anchors_and_prose_hygiene() -> None:
    blob = DATA_JSON.read_text(encoding="utf-8")
    assert "Thầy Kay" not in blob
    assert "Cà Hôn" not in blob

    ents = {e["id"]: e for e in _load_data()["entities"]}
    for pid in ("p-vung-liem", "xa-hieu-phung", "xa-quoi-thien"):
        anchors = ents[pid]["attributes"]["terroir_anchors"]
        assert "Làng dệt chiếu Cù lao Dài" in anchors
    for pid in ("p-tieu-can", "p-hung-hoa", "p-tan-hoa", "p-tap-ngai"):
        assert "Chùa Ô Mịch" not in ents[pid]["attributes"]["terroir_anchors"]
    for pid in ("p-cang-long", "xa-an-truong", "xa-binh-phu", "xa-nhi-long", "xa-tan-an"):
        assert "Bánh tét Trà Cuôn Càng Long" not in ents[pid]["attributes"]["terroir_anchors"]
    for pid in ("p-phu-tuc", "p-tien-thuy", "xa-giao-long", "xa-tan-phu"):
        assert "Sầu riêng Cái Mơn" not in ents[pid]["attributes"]["terroir_anchors"]
    for pid in ("p-long-chau", "p-tan-ngai"):
        assert "Khoai lang Bình Tân" not in ents[pid]["attributes"]["terroir_anchors"]

    assert "(TP Trà Vinh (trước 7-2025))" not in ents["canh-dong-dieu-tra-vinh"]["description"]
    assert "(khu vực Bình Minh (trước 7-2025))" not in ents["tau-hu-ky-my-hoa"]["summary"]


def test_wave39_full_sqlite_cti_and_universal_column_parity() -> None:
    """All 541 SQLite entities must have 0 drift between entities.attributes and all 9 CTI tables."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        details = {
            tbl: {r["entity_id"]: dict(r) for r in conn.execute(f"SELECT * FROM {tbl}")}
            for tbl in DETAIL_TABLES
        }
        drifts: list[tuple] = []
        for row in conn.execute("SELECT * FROM entities"):
            e = dict(row)
            attrs = json.loads(e["attributes"] or "{}")
            uni, det, _skipped = split_typed(e["type"], attrs)
            kind = KIND_OF_TYPE.get(e["type"])
            expected_tbl = KIND_TABLE.get(kind or "")

            for col in UNIVERSAL:
                exp = uni.get(col)
                act = e.get(col)
                if norm_value(act) != norm_value(exp):
                    drifts.append((e["id"], "entities", col, exp, act))

            if expected_tbl:
                drow = details[expected_tbl].get(e["id"], {})
                for col, exp in det.items():
                    phys = KEY_MAP.get(col, col)
                    act = drow.get(phys)
                    if phys in JSONB_COLUMNS and isinstance(act, str):
                        act = json.loads(act)
                    elif phys in BOOL_COLUMNS and act is not None:
                        act = bool(act)
                    if norm_value(act) != norm_value(exp):
                        drifts.append((e["id"], expected_tbl, phys, exp, act))
                for phys, act in drow.items():
                    if phys == "entity_id" or act is None:
                        continue
                    rev = [k for k, v in KEY_MAP.items() if v == phys]
                    logical = rev[0] if rev else phys
                    if logical not in det and phys not in det:
                        drifts.append((e["id"], expected_tbl, phys, None, act))

        assert drifts == [], f"SQLite CTI parity drifts found ({len(drifts)}): {drifts[:10]}"

        # Verify Wave 38 event dates are synced in entity_event_details (not stale!)
        ndc = conn.execute(
            "SELECT date_start, date_end, lunar_date FROM entity_event_details WHERE entity_id = ?",
            ("le-gio-nguyen-dinh-chieu",),
        ).fetchone()
        assert dict(ndc) == {"date_start": "2026-07-01", "date_end": "2026-07-03", "lunar_date": None}

        cn = conn.execute(
            "SELECT date_start, date_end, lunar_date FROM entity_event_details WHERE entity_id = ?",
            ("le-hoi-cau-ngu",),
        ).fetchone()
        assert dict(cn) == {"date_start": "2026-04-02", "date_end": "2026-04-03", "lunar_date": "Rằm tháng 2 âm lịch"}
    finally:
        conn.close()

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
