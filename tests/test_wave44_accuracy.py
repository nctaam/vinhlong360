# -*- coding: utf-8 -*-
"""Wave 44 regression tests: wrong-province & fabricated sequential landline removal,
Vietnamese 4-digit area-code phone grouping, official hotline cross-verification
(Bảo tàng Vĩnh Long, CocoHome), event/ward/address self-contradictions & leaked
scraper note cleanup, DB column vs attributes parity, and full itinerary stop
snapshot / areas reconciliation.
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
LLMS_FULL_TXT_PATH = ROOT / "web-nuxt" / "public" / "llms-full.txt"


def _load_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}
    itins = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM itineraries")}
    conn.close()
    return entities, itins


def test_wave44_phone_integrity_and_standard_grouping():
    entities, _ = _load_db()

    removed_ids = (
        "ben-tiep-nhan-vu-khi-con-tau",
        "den-that-phu-vo-mieu",
        "lang-nghe-bo-choi-my-an",
        "chua-shanghamangala-khmer-vung-liem",
        "chua-phat-ngoc-xa-loi",
        "chua-phuoc-hau-ngai-tu",
        "khu-di-tich-cach-mang-cai-ngang",
        "khu-luu-niem-tran-dai-nghia",
        "khu-luu-niem-nguyen-thi-dinh",
        "lang-hoa-kieng-cai-mon-cho-lach",
        "lang-nghe-dan-dat-phuoc-tuy",
        "lang-nghe-thach-dua-hung-phong",
    )
    for eid in removed_ids:
        assert entities[eid]["phone"] is None, eid
        assert "phone" not in json.loads(entities[eid]["attributes"] or "{}"), eid

    # Verified official hotlines & standard 4-digit area-code grouping
    assert entities["bao-tang-vinh-long"]["phone"] == "0270 3823 999"
    assert "0270 3823 999" in entities["bao-tang-vinh-long"]["description"]
    assert "0270.3822.449" not in entities["bao-tang-vinh-long"]["description"]
    assert entities["nha-dua-cocohome"]["phone"] == "0270 3505 356"
    assert entities["nha-dua-cocohome"]["website"] == "https://cocohomevinhlong.vn/"

    # Zero broken 3-digit area-code groupings (027 0..., 027 5..., 029 4...) or dot-separated landlines
    for eid, e in entities.items():
        ph = (e.get("phone") or "").strip()
        if not ph:
            continue
        assert not re.match(r"^02[79]\s", ph), (eid, ph)
        assert "." not in ph, (eid, ph)
        digits = re.sub(r"\D", "", ph)
        # No wrong-province landline on non-event physical entities
        if eid != "le-chol-chhnam-thmay":
            if digits.startswith("0270"):
                assert e["area"] == "vinh-long", (eid, ph, e["area"])
            if digits.startswith("0275"):
                assert e["area"] == "ben-tre", (eid, ph, e["area"])
            if digits.startswith("0294"):
                assert e["area"] == "tra-vinh", (eid, ph, e["area"])


def test_wave44_contradictions_scraper_leaks_and_column_parity():
    entities, _ = _load_db()

    # le-hoi-nguyen-tieu ward parity & season coverage (Feb + Mar)
    nt = entities["le-hoi-nguyen-tieu"]
    assert "Phường Thanh Đức" in nt["description"]
    assert "tại phường Long Châu" not in nt["description"]
    assert json.loads(nt["season"])["months"] == [2, 3]
    assert json.loads(entities["le-hoi-nguyen-tieu-o-tra-cu"]["season"])["months"] == [2, 3]

    # Ward/address contradictions resolved
    assert "Phường Long Hồ" not in entities["mang-cut-binh-hoa-phuoc"]["description"]
    assert "Xã An Bình" in entities["mang-cut-binh-hoa-phuoc"]["description"]
    assert "73 Nguyễn Đình Chiểu, Phường Phú Khương" not in entities["co-so-keo-dua-thanh-long-ben-tre"]["description"]
    assert "Phường Bình Đại" not in entities["khu-du-lich-sinh-thai-anh-ba-khia"]["description"]
    assert "Xã Thạnh Phước" in entities["khu-du-lich-sinh-thai-anh-ba-khia"]["description"]
    assert "thuộc Xã Mỹ An, tỉnh Vĩnh Long" not in entities["lang-nghe-bo-choi-my-an"]["description"]
    assert "thuộc Xã Thạnh Phú, tỉnh Vĩnh Long" in entities["lang-nghe-bo-choi-my-an"]["description"]

    # Leaked scraper failure notes eliminated on rung-duoc-long-khanh
    rd = entities["rung-duoc-long-khanh"]
    rd_attrs = json.loads(rd["attributes"])
    assert "Không tìm được" not in (rd["hours"] or "")
    assert "Không tìm được" not in (rd["description"] or "")
    assert "Không tìm được" not in str(rd_attrs.get("admission", ""))

    # Missing sentence periods & unqualified abolished districts cleaned
    assert "phường An Hội Đây là" not in entities["chua-vien-minh-ben-tre"]["description"]
    assert "Vũng Liêm Đây là" not in entities["di-chi-khao-co-hoc-thanh-moi"]["summary"]
    assert "(trước 7-2025) Đây là" not in entities["dinh-phu-le"]["summary"]
    assert "xã Lương Hòa, Châu Thành, Trà Vinh." not in entities["chua-lo-gach"]["summary"]
    assert "Xã Song Lộc" in entities["chua-lo-gach"]["summary"]
    assert "Nét đặc trưng:" not in entities["lang-nghe-dan-gio-cong-dua-hung-phong"]["description"]


def test_wave44_itinerary_stop_snapshots_and_exports_synced():
    entities, itins = _load_db()
    places = {eid: e["name"] for eid, e in entities.items() if e["type"] == "place"}

    # Zero structural embedded stop snapshot drift across all 32 itineraries
    for iid, it in itins.items():
        stops = json.loads(it["stops"] or "[]")
        areas = json.loads(it["areas"] or "[]")
        assert len(areas) > 0, f"{iid} must not have empty areas"
        for stop in stops:
            sid = stop.get("id")
            e = entities[sid]
            for fld in ("name", "type", "area", "placeId"):
                if fld in stop:
                    assert stop[fld] == e[fld], (iid, sid, fld)
            if "place_name" in stop and e["placeId"] in places:
                assert stop["place_name"] == places[e["placeId"]], (iid, sid)
            if "coordinates" in stop and e["coordinates"]:
                assert stop["coordinates"] == json.loads(e["coordinates"]), (iid, sid)

    # tour-p06 areas populated & wellness-2-ngay English slop cleaned
    assert sorted(json.loads(itins["tour-p06"]["areas"])) == ["ben-tre", "vinh-long"]
    assert "wellness" not in (itins["wellness-2-ngay"]["summary"] or "").lower()

    # Exports & config dataHashes in sync
    llms_full = LLMS_FULL_TXT_PATH.read_text(encoding="utf-8")
    assert "2 ngày wellness" not in llms_full
    assert "0275 3890 115" not in llms_full
    assert "0270 3840 567" not in llms_full
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
