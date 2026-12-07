# -*- coding: utf-8 -*-
"""Wave 42 regression tests: synthetic ward phone removal, 2026 lunar-oracle event
accuracy, post-merger attribute hygiene, botanical/province config truth,
llmstxt.org compliance, and backend SEO/GEO/AIO/AEO standards.
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "agent") not in sys.path:
    sys.path.insert(0, str(ROOT / "agent"))

import lunar_calendar as lc  # noqa: E402
import seo  # noqa: E402

DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CONFIG_PATH = ROOT / "config" / "province.config.json"
LLMS_TXT_PATH = ROOT / "web-nuxt" / "public" / "llms.txt"
LLMS_FULL_TXT_PATH = ROOT / "web-nuxt" / "public" / "llms-full.txt"


def _load_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}
    conn.close()
    return entities


def test_zero_formula_fabricated_ward_emergency_phones():
    entities = _load_db()
    synthetic_prefixes = ("0270389", "0275358", "0275359", "0294369")
    for eid, e in entities.items():
        if e["type"] != "place":
            continue
        attrs = json.loads(e["attributes"] or "{}")
        for key in ("police_phone", "health_phone"):
            val = attrs.get(key)
            if isinstance(val, str):
                digits = re.sub(r"\D", "", val)
                assert not digits.startswith(synthetic_prefixes), (eid, key, val)
        ec = attrs.get("emergency_contacts")
        if isinstance(ec, dict):
            for lane in ("police", "medical"):
                if isinstance(ec.get(lane), dict) and ec[lane].get("phone"):
                    digits = re.sub(r"\D", "", str(ec[lane]["phone"]))
                    assert not digits.startswith(synthetic_prefixes), (eid, lane, ec[lane]["phone"])

    llms_full = LLMS_FULL_TXT_PATH.read_text(encoding="utf-8")
    assert "0270 3895" not in llms_full
    assert "0275 3587" not in llms_full
    assert "0294 3693" not in llms_full


def test_2026_lunar_oracle_event_dates_and_chol_chnam_thmay_consistency():
    entities = _load_db()

    # Lễ hội Cúng biển Mỹ Long: 10–12 tháng 5 AL 2026
    my_long = json.loads(entities["le-hoi-cung-bien-my-long"]["attributes"])
    assert str(lc.lunar_to_solar(10, 5, 2026, 0)) == "2026-06-24"
    assert str(lc.lunar_to_solar(12, 5, 2026, 0)) == "2026-06-26"
    assert my_long["date_start"] == "2026-06-24"
    assert my_long["date_end"] == "2026-06-26"

    # Lễ Sêne Đôlta: tháng 8 AL 2026 có 29 ngày (28/8 -> 2026-10-08, 1/9 -> 2026-10-10)
    dolta = json.loads(entities["sen-dolta"]["attributes"])
    assert str(lc.lunar_to_solar(28, 8, 2026, 0)) == "2026-10-08"
    assert str(lc.lunar_to_solar(1, 9, 2026, 0)) == "2026-10-10"
    assert dolta["date_start"] == "2026-10-08"
    assert dolta["date_end"] == "2026-10-10"

    # Lễ Chôl Chnăm Thmây: Khmer solar calendar 14–16/4/2026 (non-leap year)
    cct = entities["le-chol-chhnam-thmay"]
    cct_attrs = json.loads(cct["attributes"])
    assert cct_attrs["date_start"] == "2026-04-14"
    assert cct_attrs["date_end"] == "2026-04-16"
    assert "lịch âm" not in cct_attrs.get("seasonal_note", "").lower()
    assert "13–15/4" not in (cct["summary"] or "")


def test_post_merger_attribute_hygiene_and_contradiction_fixes():
    entities = _load_db()

    # Root province capital & botanical consistency
    vl_attrs = json.loads(entities["vinh-long"]["attributes"])
    assert vl_attrs["capital"] == "Phường Long Châu"

    goi = entities["cay-goi-nuoc-di-san-ben-tre"]
    goi_attrs = json.loads(goi["attributes"])
    assert "Aglaia aquatica" in goi_attrs["species"]
    assert "Aglaia aquatica" in (goi["description"] or "")
    assert "Thông số đo đạc thực địa" not in (goi["description"] or "")

    # Zero unqualified abolished city/district names in active entity attributes
    abolished_re = re.compile(
        r"\b(TP\.?\s*(Vĩnh Long|Bến Tre|Trà Vinh)|thành phố\s*(Vĩnh Long|Bến Tre|Trà Vinh)|"
        r"TX\.?\s*(Bình Minh|Duyên Hải)|thị xã\s*(Bình Minh|Duyên Hải)|"
        r"huyện\s+(Long Hồ|Mang Thít|Vũng Liêm|Tam Bình|Trà Ôn|Bình Tân|Châu Thành|Chợ Lách|"
        r"Mỏ Cày|Giồng Trôm|Bình Đại|Ba Tri|Thạnh Phú|Càng Long|Cầu Kè|Tiểu Cần|Cầu Ngang|Trà Cú|Duyên Hải))\b",
        re.I,
    )
    skip_keys = {
        "former_district",
        "merged_from",
        "administrative_history",
        "source_citations",
        "image_source",
        "image_license",
        "image_author",
    }
    for eid, e in entities.items():
        attrs = json.loads(e["attributes"] or "{}")
        for k, v in attrs.items():
            if k in skip_keys:
                continue
            blob = json.dumps(v, ensure_ascii=False)
            for m in abolished_re.finditer(blob):
                ctx = blob[max(0, m.start() - 25):min(len(blob), m.end() + 35)]
                assert re.search(
                    r"(cũ|trước|nay là|nguyên|lịch sử|hợp nhất|sáp nhập|tiền thân|năm 1|năm 20[012][0-4])",
                    ctx,
                    re.I,
                ), (eid, k, m.group(0), ctx)


def test_province_config_spatial_box_seasonal_truth_and_hash_parity():
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    lat_min, lng_min, lat_max, lng_max = [float(x) for x in cfg["bounds"]["spatialBox"].split()]
    entities = _load_db()
    for eid, e in entities.items():
        if eid == "ben-xe-mien-tay-hcm":
            continue
        coords = json.loads(e["coordinates"])
        assert lat_min <= coords[0] <= lat_max, (eid, coords[0], lat_min, lat_max)
        assert lng_min <= coords[1] <= lng_max, (eid, coords[1], lng_min, lng_max)

    # May & July must not contradict Mekong floating season (Sep-Nov)
    assert "Mùa nước nổi" not in json.dumps(cfg["ai"]["seasonalEvents"]["5"], ensure_ascii=False)
    assert "Mùa nước nổi" not in json.dumps(cfg["ai"]["seasonalEvents"]["7"], ensure_ascii=False)
    assert "thành phố" not in json.dumps(cfg["seo"]["faqs"]["stay"], ensure_ascii=False)

    # Hash parity
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()


def test_llms_txt_and_backend_seo_geo_aio_aeo_standards():
    llms_txt = LLMS_TXT_PATH.read_text(encoding="utf-8")
    assert "[llms-full.txt](https://vinhlong360.vn/llms-full.txt)" in llms_txt
    assert "[Ẩm thực địa phương](https://vinhlong360.vn/am-thuc)" in llms_txt
    assert "[sitemap-index.xml](https://vinhlong360.vn/sitemap-index.xml)" in llms_txt
    assert "## Chính Sách Trích Dẫn, Kiểm Chứng & Hiệu Đính (GEO/AIO)" in llms_txt
    assert "((Vĩnh Long))" not in llms_txt

    # Backend seo.py standards
    data = json.loads(DATA_JSON_PATH.read_text(encoding="utf-8"))
    am_thuc_ld = seo.build_collection_jsonld("am-thuc", data)
    assert am_thuc_ld is not None
    assert am_thuc_ld["@type"] == "ItemList"
    assert am_thuc_ld["url"].endswith("/am-thuc")
    assert am_thuc_ld["numberOfItems"] >= 20

    site_ld = seo.site_jsonld()
    org = site_ld[1]
    assert org["logo"]["@type"] == "ImageObject"
    assert org["logo"]["url"].endswith("/icons/icon-512.png")
    assert org["publishingPrinciples"].endswith("/gioi-thieu#ban-bien-tap")
    assert org["correctionsPolicy"].endswith("/yeu-cau/sua-thong-tin")

    robots_txt = seo.robots()
    for bot in ("OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot", "Perplexity-User", "Applebot-Extended", "Bingbot"):
        assert f"User-agent: {bot}" in robots_txt

    # RFC 9309: named User-agent groups must still disallow sensitive endpoints
    from urllib.robotparser import RobotFileParser
    rp = RobotFileParser()
    rp.parse(robots_txt.splitlines())
    for bot in ("*", "Googlebot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot"):
        assert rp.can_fetch(bot, "https://vinhlong360.vn/am-thuc") is True, bot
        assert rp.can_fetch(bot, "https://vinhlong360.vn/admin") is False, bot
        assert rp.can_fetch(bot, "https://vinhlong360.vn/api/entities") is False, bot
        assert rp.can_fetch(bot, "https://vinhlong360.vn/seo/jsonld/site") is False, bot

    # Schema.org strict validity on history / person / dish entities
    by_id = {str(e["id"]): e for e in data["entities"]}
    history_ld = seo.build_entity_jsonld(by_id["chua-ong"], by_id)
    assert history_ld["@type"] == "LandmarksOrHistoricalBuildings"
    assert "@context" not in history_ld["breadcrumb"]

    person_ld = seo.build_entity_jsonld(by_id["thach-oai"], by_id)
    assert person_ld["@type"] == "Person"
    for forbidden in ("geo", "hasMap", "openingHours", "address"):
        assert forbidden not in person_ld, forbidden
    assert person_ld.get("homeLocation", {}).get("@type") == "Place"

    dish_ld = seo.build_entity_jsonld(by_id["bun-nuoc-leo-tra-vinh"], by_id)
    assert dish_ld["@type"] == "Recipe"
    for forbidden in ("geo", "hasMap", "openingHours", "address", "telephone"):
        assert forbidden not in dish_ld, forbidden
