# -*- coding: utf-8 -*-
"""Wave 43 regression tests: 2026 Ok Om Bok lunar-oracle accuracy, cross-entity
ward/GPS reconciliation (com-dep-tra-vinh, keo-me-mang-cau, le-hoi-ok-om-bok),
impossible 11-digit phone removal (le-ngan-homestay), root province capital
description parity, abolished TT/district attribute hygiene, and Vietnamese
itinerary titles.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "agent") not in sys.path:
    sys.path.insert(0, str(ROOT / "agent"))

import lunar_calendar as lc  # noqa: E402

DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CONFIG_PATH = ROOT / "config" / "province.config.json"
LLMS_FULL_TXT_PATH = ROOT / "web-nuxt" / "public" / "llms-full.txt"
DIRECTORY_JSON_PATH = ROOT / "web-nuxt" / "public" / "data" / "directory-curated.json"


def _load_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}
    rels = [(r["from_id"], r["to_id"], r["type"]) for r in conn.execute("SELECT from_id, to_id, type FROM relationships")]
    itins = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM itineraries")}
    conn.close()
    return entities, rels, itins


def _haversine_km(c1: list[float], c2: list[float]) -> float:
    r = 6371.0
    lat1, lon1 = math.radians(c1[0]), math.radians(c1[1])
    lat2, lon2 = math.radians(c2[0]), math.radians(c2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def test_wave43_event_dates_coords_and_self_contradictions():
    entities, _, _ = _load_db()

    # Ok Om Bok: Rằm 15/10 AL 2026 = 2026-11-23 (not 2026-11-24), coords = Ao Bà Om
    assert str(lc.lunar_to_solar(15, 10, 2026, 0)) == "2026-11-23"
    ok = entities["le-hoi-ok-om-bok"]
    ok_attrs = json.loads(ok["attributes"])
    assert ok_attrs["date_start"] == "2026-11-22"
    assert ok_attrs["date_end"] == "2026-11-23"
    assert ok_attrs["oracle_2026_equivalent"] == "2026-11-23"
    assert ok["coordinates"] == entities["ao-ba-om"]["coordinates"]
    assert "(phường 4)" not in ok_attrs.get("waterway_access", "")
    assert "(phường 8)" not in ok_attrs.get("waterway_access", "")

    # Chôl Chnăm Thmây: description matches 14-16/4 (non-leap year)
    cct = entities["le-chol-chhnam-thmay"]
    assert "13 đến 15 tháng 4" not in cct["description"]
    assert "14 đến 16 tháng 4" in cct["description"]

    # Lễ hội Cầu Ngư: thang aligns with Rằm 2 AL (April 2026)
    cn_attrs = json.loads(entities["le-hoi-cau-ngu"]["attributes"])
    assert "tháng 3–4" in cn_attrs["thang"]

    # Ngày hội Thanh trà: no future typo "trước 06/2026"
    tt = entities["ngay-hoi-thanh-tra"]
    assert "06/2026" not in (tt["address"] or "")
    assert "07/2025" in (tt["address"] or "")


def test_wave43_cross_entity_ward_gps_and_phone_integrity():
    entities, rels, _ = _load_db()

    # com-dep-tra-vinh reconciled to xa-nhi-truong (matching lang-nghe-com-dep-ba-so)
    cd = entities["com-dep-tra-vinh"]
    assert cd["placeId"] == "xa-nhi-truong"
    assert cd["coordinates"] == entities["xa-nhi-truong"]["coordinates"]
    assert "Xã Nhị Trường" in (cd["address"] or "")
    assert "xã Nhị Long" not in (cd["description"] or "")

    # keo-me-mang-cau reconciled to p-mo-cay (matching Tuyết Phụng producer)
    km = entities["keo-me-mang-cau"]
    km_attrs = json.loads(km["attributes"])
    assert km["placeId"] == "p-mo-cay"
    assert "Phường Mỏ Cày" in (km["address"] or "")
    assert "TT Mỏ Cày" not in km_attrs.get("producer", "")
    assert "Phường Mỏ Cày" in km_attrs.get("producer", "")

    # 1:1 located_in parity & symmetric near edges <= 50km
    loc = {(f, t) for f, t, rt in rels if rt == "located_in"}
    assert ("com-dep-tra-vinh", "xa-nhi-truong") in loc
    assert ("com-dep-tra-vinh", "xa-nhi-long") not in loc
    assert ("keo-me-mang-cau", "p-mo-cay") in loc
    assert ("keo-me-mang-cau", "p-phu-khuong") not in loc

    coords = {eid: json.loads(e["coordinates"]) for eid, e in entities.items() if e.get("coordinates")}
    near_pairs = {(f, t) for f, t, rt in rels if rt == "near"}
    assert all((t, f) in near_pairs for f, t in near_pairs)
    assert all(_haversine_km(coords[f], coords[t]) <= 50.0 for f, t in near_pairs if f in coords and t in coords)

    # Zero impossible 11-digit 09x/08x/07x/05x/03x mobile numbers across entire DB
    for eid, e in entities.items():
        ph = (e.get("phone") or "").strip()
        if not ph:
            continue
        for part in re.split(r"[/,;]|(?:\s+-\s+)", ph):
            d = re.sub(r"\D", "", part)
            if d and d[:2] in ("09", "08", "07", "05", "03"):
                assert len(d) == 10, (eid, ph, d)

    ln = entities["le-ngan-homestay"]
    assert ln["phone"] is None
    assert "phone" not in json.loads(ln["attributes"])
    assert "Gia chủ nhiệt tình" not in (ln["hours"] or "")


def test_wave43_root_capital_editorial_hygiene_and_itineraries():
    entities, _, itins = _load_db()

    # vinh-long root capital description matches attributes.capital
    vl = entities["vinh-long"]
    assert "Tỉnh lỵ đặt tại Phường Long Châu." in vl["description"]
    assert "Tỉnh lỵ đặt tại thành phố Vĩnh Long" not in vl["description"]

    # Vinh Sang distance, Cồn Quy anti-slop, TT Long Hồ & Song Phú typo
    assert "16 km" not in entities["khu-du-lich-vinh-sang"]["description"]
    assert "thời gian như chậm lại" not in entities["con-quy"]["summary"]
    assert "Phường Phú Túc" in entities["con-quy"]["summary"]

    nl = entities["lang-nghe-dan-non-la-tt-long-ho"]
    assert "TT Long Hồ" not in nl["name"]
    assert "TT Long Hồ" not in (nl["address"] or "")
    assert json.loads(nl["attributes"])["ward"] == "Phường Long Hồ"

    cdtd = entities["chao-dua-thuan-duyen-tam-binh"]
    assert "Sông Phú" not in cdtd["summary"]
    assert "Song Phú" in cdtd["summary"]

    # Captions & attributes cleaned of abolished thị trấn / huyện lỵ / AI-slop vương quốc
    assert "thị trấn duyên hải" not in json.loads(entities["tep-kho-my-long"]["attributes"])["image_caption"]
    assert "Thị trấn lò gạch" not in json.loads(entities["xa-cai-nhum"]["attributes"])["image_caption"]
    assert "huyện lỵ" not in json.loads(entities["p-tieu-can"]["attributes"])["image_caption"]
    assert "vương quốc" not in json.loads(entities["cu-lao-minh"]["attributes"])["image_caption"].lower()
    assert "TP. Trà Vinh" not in DIRECTORY_JSON_PATH.read_text(encoding="utf-8")

    # Itineraries use natural Vietnamese titles (no English AI slop)
    assert itins["cuoi-tuan-2-ngay"]["title"] == "Nghỉ cuối tuần Vĩnh Long 2 ngày"
    assert itins["wellness-2-ngay"]["title"] == "Thư giãn và tái tạo sức khỏe 2 ngày"
    assert itins["tour-p09"]["title"] == "Hành trình nhiếp ảnh: Gốm đỏ – Ao Bà Om – Ba Động"

    # llms-full.txt & dataHashes synced
    llms_full = LLMS_FULL_TXT_PATH.read_text(encoding="utf-8")
    assert "09111177761" not in llms_full
    assert "Nghỉ cuối tuần Vĩnh Long 2 ngày" in llms_full
    assert "Hành trình nhiếp ảnh: Gốm đỏ – Ao Bà Om – Ba Động" in llms_full
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
