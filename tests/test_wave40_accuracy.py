"""Regression tests locking Wave 40 multi-source accuracy, archive photo caption truthfulness,
attribute type hygiene, itinerary prose hygiene, and 100% `located_in` graph parity.
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_JSON = ROOT / "web" / "data.json"
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
CONFIG_PATH = ROOT / "config" / "province.config.json"


def _load_data() -> dict:
    return json.loads(DATA_JSON.read_text(encoding="utf-8"))


def test_wave40_verified_ward_and_biographical_accuracy() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}

    expected_places = {
        "khu-tuong-niem-nguyen-thi-ut-ut-tich": "xa-tam-ngai",
        "nguyen-thi-ut": "xa-tam-ngai",
        "le-thuy": "p-dong-thanh",
        "thanh-loan": "p-vung-liem",
        "thanh-huong": "p-vung-liem",
        "truong-xuan": "p-tra-on",
        "truong-duy-toan": "xa-tan-long-hoi",
        "thach-sok-xane": "p-nguyet-hoa",
    }
    for eid, pid in expected_places.items():
        assert ents[eid]["placeId"] == pid, f"{eid} expected placeId={pid}"

    assert "Xã Tam Ngãi" in ents["khu-tuong-niem-nguyen-thi-ut-ut-tich"]["attributes"]["address"]
    assert "Phường Đông Thành" in ents["le-thuy"]["attributes"]["address"]
    assert "Phường Vũng Liêm" in ents["thanh-loan"]["attributes"]["address"]
    assert "Phường Vũng Liêm" in ents["thanh-huong"]["attributes"]["address"]

    # Phạm Hùng birth name is Phạm Văn Thiện, NOT Nguyễn Văn Thiện
    pham_hung_memorial = ents["khu-tuong-niem-co-chu-tich-hdbt-pham-hung"]["description"]
    assert "Nguyễn Văn Thiện" not in pham_hung_memorial
    assert "Phạm Văn Thiện" in pham_hung_memorial

    # Structured birth_year / death_year backfill
    assert ents["vo-van-kiet"]["attributes"]["birth_year"] == 1922
    assert ents["vo-van-kiet"]["attributes"]["death_year"] == 2008
    assert ents["tran-dai-nghia"]["attributes"]["birth_year"] == 1913
    assert ents["tran-dai-nghia"]["attributes"]["death_year"] == 1997
    assert ents["pham-hung"]["attributes"]["birth_year"] == 1912
    assert ents["pham-hung"]["attributes"]["death_year"] == 1988


def test_wave40_post_merger_ward_descriptions_and_no_doubled_temporal_qualifiers() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}

    # Bến Tre wards pre-merger district accuracy per NQ 1687/NQ-UBTVQH15
    assert "xã Sơn Phú (thuộc Giồng Trôm cũ)" in ents["p-an-hoi"]["description"]
    assert "xã Thanh Tân (thuộc Mỏ Cày Bắc cũ)" in ents["p-ben-tre"]["description"]
    assert "xã Hữu Định và xã Phước Thạnh (thuộc Châu Thành, Bến Tre cũ)" in ents["p-phu-tan"]["description"]
    assert "xã Tam Phước (thuộc Châu Thành, Bến Tre cũ)" in ents["p-son-dong"]["description"]

    # No ward has doubled "trước tháng 7/2025) trước tháng 7/2025" stutter
    doubled_re = re.compile(r"(trước\s+(?:tháng\s+)?0?7[-/]2025)[^.]{0,35}\1", re.I)
    for e in ents.values():
        if e["type"] != "place":
            continue
        for fld in ("summary", "description"):
            val = e.get(fld) or ""
            assert not doubled_re.search(val), f"Doubled temporal qualifier in {e['id']}.{fld}"


def test_wave40_archive_photo_captions_and_integer_ocop_stars() -> None:
    ents = {e["id"]: e for e in _load_data()["entities"]}

    # Archive photos remain honestly marked is_verified_photo=False while captions match image content
    assert ents["lang-nghe-banh-trang-my-long"]["attributes"]["is_verified_photo"] is False
    assert "khuôn vải hấp hơi" in ents["lang-nghe-banh-trang-my-long"]["attributes"]["image_caption"]
    assert "Vỉ tre phơi" not in ents["lang-nghe-banh-trang-my-long"]["attributes"]["image_caption"]

    assert ents["con-thanh-long-mo-cay"]["attributes"]["is_verified_photo"] is False
    assert "cầu Cổ Chiên" in ents["con-thanh-long-mo-cay"]["attributes"]["image_caption"]
    assert "phù sa" not in ents["con-thanh-long-mo-cay"]["attributes"]["image_caption"]

    assert ents["lang-nghe-dan-lat-duc-my"]["attributes"]["is_verified_photo"] is False
    assert "trưng bày" in ents["lang-nghe-dan-lat-duc-my"]["attributes"]["image_caption"]

    assert ents["chua-ky-son-loan-my"]["attributes"]["is_verified_photo"] is False
    assert "ghe Ngo" in ents["chua-ky-son-loan-my"]["attributes"]["image_caption"]
    assert "Mái tam cấp" not in ents["chua-ky-son-loan-my"]["attributes"]["image_caption"]

    # Every product with ocop_star stores a valid integer 3..5 (no stringified "3"/"4")
    for e in ents.values():
        ocop = e.get("attributes", {}).get("ocop_star")
        if ocop is not None:
            assert isinstance(ocop, int) and ocop in (3, 4, 5), f"{e['id']} invalid ocop_star={ocop!r}"


def test_wave40_itinerary_hygiene_and_strict_1_to_1_located_in_parity() -> None:
    data = _load_data()
    for it in data["itineraries"]:
        blob = f"{it.get('title', '')} {it.get('summary', '')} {json.dumps(it.get('stops', []), ensure_ascii=False)}"
        assert "phù sa" not in blob.lower(), f"Itinerary {it['id']} still contains 'phù sa'"
        assert "vương quốc" not in blob.lower(), f"Itinerary {it['id']} still contains 'vương quốc'"
        assert "TP Vĩnh Long" not in blob, f"Itinerary {it['id']} still contains 'TP Vĩnh Long'"

    # 1:1 located_in parity in SQLite for every non-place in-province entity
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("SELECT id, type, placeId FROM entities").fetchall()
        by_id = {r["id"]: r for r in rows}
        loc_by_from: dict[str, list[str]] = {}
        for rel in conn.execute("SELECT from_id, to_id FROM relationships WHERE type = 'located_in'"):
            loc_by_from.setdefault(rel["from_id"], []).append(rel["to_id"])

        for r in rows:
            if r["type"] == "place":
                continue
            pid = r["placeId"]
            if pid and pid in by_id:
                assert loc_by_from.get(r["id"]) == [pid], (
                    f"{r['id']} located_in={loc_by_from.get(r['id'])} != [{pid}]"
                )
    finally:
        conn.close()

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
