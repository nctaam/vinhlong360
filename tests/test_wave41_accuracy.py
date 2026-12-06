# -*- coding: utf-8 -*-
"""Wave 41 regression tests: ward live-count truthfulness, ward/attribute parity,
leaked remediation cleanup, itinerary geographic/factual accuracy, and symmetric `near` graph.
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CONFIG_PATH = ROOT / "config" / "province.config.json"


def _load_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}
    rels = [tuple(r) for r in conn.execute("SELECT from_id, to_id, type FROM relationships")]
    itins = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM itineraries")}
    conn.close()
    return entities, rels, itins


def test_ward_descriptions_reconciled_with_live_db_and_deduplicated():
    entities, _, _ = _load_db()
    child_counts = Counter(
        e["placeId"] for e in entities.values() if e["type"] != "place"
    )
    dup_phrases = (
        "khu vực trung tâm đồng bằng sông Tiền – sông Hậu",
        "khu vực cù lao xứ dừa hạ lưu sông Tiền và sông Hàm Luông",
        "khu vực ven sông Cổ Chiên – sông Hậu và dải giồng cát duyên hải",
    )

    for eid, e in entities.items():
        if e["type"] != "place" or eid == "vinh-long":
            continue
        desc = e["description"] or ""
        summary = e["summary"] or ""
        assert "Dữ liệu thực địa hiện ghi nhận" not in desc, eid
        assert "hồ sơ thực địa" not in desc, eid
        m = re.search(r"Danh mục hiện ghi nhận (\d+) địa điểm và sản vật trên địa bàn", desc)
        if m:
            assert int(m.group(1)) == child_counts[eid], (eid, int(m.group(1)), child_counts[eid])
        else:
            if "Danh mục đang tiếp tục bổ sung" in desc:
                assert child_counts[eid] == 0, (eid, child_counts[eid])
        p1 = desc.split("\n\n")[1] if len(desc.split("\n\n")) > 1 else ""
        for phrase in dup_phrases:
            assert p1.count(phrase) < 2, (eid, phrase)
        assert not re.search(r"\(trước 7-2025\)\s+trước", summary, re.I), (eid, summary)


def test_verified_entity_ward_and_attribute_parity():
    entities, _, _ = _load_db()
    ward_names = {eid: e["name"] for eid, e in entities.items() if e["type"] == "place"}

    # tran-quang-quon (Làng Thiềng Đức = Phường 5 cũ -> Phường Thanh Đức)
    tqq = entities["tran-quang-quon"]
    tqq_attrs = json.loads(tqq["attributes"])
    assert tqq["placeId"] == "p-thanh-duc"
    assert "Phường Thanh Đức" in tqq_attrs["address"]

    # maison-du-pays-de-ben-tre aligned to Xã Tân Hào
    maison = entities["maison-du-pays-de-ben-tre"]
    maison_attrs = json.loads(maison["attributes"])
    assert maison["placeId"] == "xa-tan-hao"
    assert "Xã Tân Hào" in maison["summary"]
    assert maison_attrs["ward"] == "Tân Hào"

    # Zero stale attributes.ward mismatches against canonical placeId
    for eid, e in entities.items():
        if e["type"] == "place":
            continue
        attrs = json.loads(e["attributes"] or "{}")
        w = attrs.get("ward")
        if w:
            pname = ward_names.get(e["placeId"], "")
            core = pname.replace("Phường ", "").replace("Xã ", "").strip().lower()
            w_core = str(w).replace("Phường ", "").replace("Xã ", "").strip().lower()
            assert core and (w_core == core or core in w_core or w_core in core), (eid, e["placeId"], w)


def test_no_leaked_internal_remediation_tokens_and_ocop_stars_structured():
    entities, _, _ = _load_db()
    for eid, e in entities.items():
        raw = e["attributes"] or ""
        assert "remediation" not in raw.lower(), eid
        assert "corporate_portfolio_separated" not in raw, eid
        assert "Mark as expired" not in raw, eid

    for eid, expected_star in (
        ("cha-hoa-nam-thuy", 4),
        ("lang-nghe-tieu-thu-cong-nghiep-tre-ham-giang-co-so-tri-canh", 4),
        ("tinh-dau-dua", 4),
        ("banh-trang-tra-vi", 3),
        ("cua-com-duyen-hai", 3),
    ):
        attrs = json.loads(entities[eid]["attributes"])
        assert attrs.get("ocop_star") == expected_star
        assert isinstance(attrs.get("ocop_star"), int)

    assert "Vương quốc măng cụt" not in (entities["cu-lao-tan-quy"]["description"] or "")
    assert '"Vương quốc lò gạch"' not in (entities["song-mang-thit-vinh-long"]["summary"] or "")


def test_itineraries_geographic_and_factual_consistency():
    entities, _, itins = _load_db()
    single_area_itins = (
        ("food-tour-vinh-long-1-ngay", "vinh-long"),
        ("food-tour-ben-tre-1-ngay", "ben-tre"),
        ("dap-xe-1-ngay", "vinh-long"),
        ("tour-p01", "ben-tre"),
        ("tour-p03", "tra-vinh"),
        ("tour-p10", "ben-tre"),
        ("tour-p12", "vinh-long"),
        ("wellness-2-ngay", "vinh-long"),
    )
    for iid, expected_area in single_area_itins:
        it = itins[iid]
        assert it["area"] == expected_area, iid
        assert json.loads(it["areas"]) == [expected_area], iid
        stops = json.loads(it["stops"])
        assert len(stops) >= 3, iid
        for s in stops:
            ent = entities[s["id"]]
            assert ent["area"] == expected_area, (iid, s["id"], ent["area"])

    # tour-p01 actually visits Cồn Phụng; tour-p03 visits Khmer Museum; tour-p10 visits Chùa Viên Minh
    assert "con-phung-con-ong-dao-dua" in [s["id"] for s in json.loads(itins["tour-p01"]["stops"])]
    assert "bao-tang-van-hoa-dan-toc-khmer" in [s["id"] for s in json.loads(itins["tour-p03"]["stops"])]
    assert "chua-vien-minh-ben-tre" in [s["id"] for s in json.loads(itins["tour-p10"]["stops"])]

    # tour-p09 cleaned of sông Thầy Cai, ma mị, and hoàng hôn tươi sáng
    p09 = itins["tour-p09"]
    assert json.loads(p09["areas"]) == ["vinh-long", "tra-vinh"]
    assert "kênh Thầy Cai" in p09["summary"]
    assert "ma mị" not in p09["summary"]
    assert "hoàng hôn tươi sáng" not in p09["summary"]

    # ba-lo-budget-3-ngay Day 1 stays in Vinh Long (no 70km detour to Tra Vinh for breakfast)
    balo_stops = [s["id"] for s in json.loads(itins["ba-lo-budget-3-ngay"]["stops"])]
    assert balo_stops[1] == "bun-mam-vinh-long"


def test_graph_located_in_parity_and_symmetric_near_edges():
    entities, rels, _ = _load_db()
    ward_ids = {eid for eid, e in entities.items() if e["type"] == "place"}

    # 1:1 located_in parity
    loc_by_src: dict[str, list[str]] = {}
    for f, t, rt in rels:
        if rt == "located_in":
            loc_by_src.setdefault(f, []).append(t)
    for eid, e in entities.items():
        if e["type"] == "place":
            continue
        pid = e["placeId"]
        if pid in ward_ids:
            assert loc_by_src.get(eid) == [pid], (eid, pid, loc_by_src.get(eid))

    # 100% symmetric near edges & >= 3200 total relationships
    near_pairs = {(f, t) for f, t, rt in rels if rt == "near"}
    one_way = [(f, t) for (f, t) in near_pairs if (t, f) not in near_pairs]
    assert len(one_way) == 0
    assert len(rels) >= 3200

    # Hash parity with province.config.json
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()
