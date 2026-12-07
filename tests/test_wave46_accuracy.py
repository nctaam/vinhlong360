#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 46 regression tests: archived duplicate isolation + attribute factual hygiene.

Verifies:
1. Archived duplicate entities (`coco-home`, `chua-kompongnigrodha`) are excluded from
   public APIs (`/api/entities`, `/api/search`, `/seo/jsonld/*`, `/seo/og/*`),
   static FE exports (`entity-index.json`), and LLM corpora (`llms.txt`, `llms-full.txt`).
2. Direct `GET /api/entities/{archived_id}` returns 404 with `canonical_id` hint so Nuxt SSR
   can issue a 301 Permanent Redirect to the canonical entity.
3. Wave 46 attribute-level factual fixes: abolished district lists removed from
   `waterway_access`, wrong-ward & unqualified pre-2025 ward captions fixed, misplaced
   Cồn Phụng tip removed from `dinh-binh-phung`, and archaic "cổ tự" / AI-slop "tuyệt đẹp"
   cleaned from attributes & highlight while preserving proper nouns.
4. SQLite <-> web/data.json <-> config/province.config.json hash parity.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT_DIR = ROOT / "agent"
if str(AGENT_DIR) not in sys.path:
    sys.path.insert(0, str(AGENT_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from database import db as agent_db  # noqa: E402
from entities import api as entities_api  # noqa: E402
import personalization_events  # noqa: E402
import public_api  # noqa: E402
import saved  # noqa: E402
from server import app  # noqa: E402
import seo as agent_seo  # noqa: E402

DB_PATH = ROOT / "agent" / "data" / "vinhlong360.db"
DATA_JSON_PATH = ROOT / "web" / "data.json"
CONFIG_PATH = ROOT / "config" / "province.config.json"
ENTITY_INDEX_PATH = ROOT / "web-nuxt" / "public" / "data" / "entity-index.json"
LLMS_TXT_PATH = ROOT / "web-nuxt" / "public" / "llms.txt"
LLMS_FULL_PATH = ROOT / "web-nuxt" / "public" / "llms-full.txt"


def _load_db_entities() -> dict[str, dict]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        return {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities")}
    finally:
        conn.close()


def test_wave46_archived_duplicates_excluded_from_public_apis_and_exports(monkeypatch) -> None:
    monkeypatch.setattr(agent_db, "db_path", DB_PATH, raising=False)
    monkeypatch.setattr(agent_seo, "_db_snapshot", None, raising=False)
    monkeypatch.setattr(agent_seo, "_db_snapshot_ts", 0.0, raising=False)
    client = TestClient(app)

    # 1. Public list & search APIs exclude archived duplicates
    r_acc = client.get("/api/entities?type=accommodation&limit=100")
    assert r_acc.status_code == 200
    acc_ids = {e["id"] for e in r_acc.json()["entities"]}
    assert "nha-dua-cocohome" in acc_ids
    assert "coco-home" not in acc_ids

    r_att = client.get("/api/entities?type=attraction&limit=100")
    assert r_att.status_code == 200
    att_ids = {e["id"] for e in r_att.json()["entities"]}
    assert "chua-kompongnigrodha" not in att_ids

    r_s1 = client.get("/api/search?q=cocohome")
    assert r_s1.status_code == 200
    s1_ids = {e["id"] for e in r_s1.json().get("results", [])}
    assert "nha-dua-cocohome" in s1_ids
    assert "coco-home" not in s1_ids

    r_s2 = client.get("/api/search?q=kompong")
    assert r_s2.status_code == 200
    s2_ids = {e["id"] for e in r_s2.json().get("results", [])}
    assert "chua-hang-kompong-chray" in s2_ids
    assert "chua-kompongnigrodha" not in s2_ids

    # 2. Direct detail API returns 404 + canonical_id for archived duplicates
    for dup_id, canon_id in (
        ("coco-home", "nha-dua-cocohome"),
        ("chua-kompongnigrodha", "chua-hang-kompong-chray"),
    ):
        rd = client.get(f"/api/entities/{dup_id}")
        assert rd.status_code == 404
        assert rd.json().get("canonical_id") == canon_id

        assert client.get(f"/seo/jsonld/{dup_id}").status_code == 404
        assert client.get(f"/seo/og/{dup_id}").status_code == 404

    # 3. Static FE index & LLM corpora exclude archived duplicates
    idx = json.loads(ENTITY_INDEX_PATH.read_text(encoding="utf-8"))
    idx_ids = {e["id"] for e in idx}
    assert "nha-dua-cocohome" in idx_ids
    assert "chua-hang-kompong-chray" in idx_ids
    assert "coco-home" not in idx_ids
    assert "chua-kompongnigrodha" not in idx_ids

    llms_full = LLMS_FULL_PATH.read_text(encoding="utf-8")
    assert "coco-home" not in llms_full
    assert "chua-kompongnigrodha" not in llms_full
    assert "nha-dua-cocohome" in llms_full
    assert "chua-hang-kompong-chray" in llms_full


def test_wave46_attribute_factual_precision_and_prose_hygiene() -> None:
    ents = _load_db_entities()

    # Abolished district lists removed from waterway_access
    for eid in ("le-hoi-dom-long-neak-ta", "mam-bo-hoc-prohok"):
        wa = json.loads(ents[eid]["attributes"] or "{}").get("waterway_access", "")
        assert "Trà Cú" not in wa
        assert "Châu Thành" not in wa
        assert "Cầu Kè" not in wa

    # Ward alignment & pre-2025 ward qualification in image_caption
    cb_attrs = json.loads(ents["chua-bo-de"]["attributes"] or "{}")
    assert "Phường Cái Vồn" in cb_attrs["image_caption"]
    assert "phường Bình Minh" not in cb_attrs["image_caption"]
    assert "cổ tự" not in (ents["chua-bo-de"]["highlight"] or "").lower()

    com_attrs = json.loads(ents["chua-ong-met-bodonisaraj"]["attributes"] or "{}")
    assert "Phường Trà Vinh (Phường 1 trước 07/2025)" in com_attrs["image_caption"]
    assert "cổ tự" not in com_attrs["image_caption"].lower()
    assert "cổ tự" not in (ents["chua-ong-met-bodonisaraj"]["highlight"] or "").lower()

    kc_attrs = json.loads(ents["khach-san-kim-chi-hoang-gia"]["attributes"] or "{}")
    assert "Phường Phước Hậu (Phường 4 trước 07/2025)" in kc_attrs["image_caption"]

    # Misplaced Cồn Phụng tip removed from inland Đình Bình Phụng
    dbp_attrs = json.loads(ents["dinh-binh-phung"]["attributes"] or "{}")
    joined_tips = " ".join(dbp_attrs.get("responsible_tips") or [])
    assert "Cồn Phụng" not in joined_tips
    assert "Áo phao" not in joined_tips

    # Zero archaic "cổ tự" or AI-slop "tuyệt đẹp" in non-archived attributes/highlight
    for eid in (
        "chua-hoi-tong-ben-tre",
        "banh-u-da-loc",
        "chua-ong-met-bodonisaraj",
        "chua-bo-de",
        "chua-tien-chau-tien-chau-tu",
        "resort-ben-tre-riverside",
        "chua-o-mich-ratanadiparamkoskeo",
    ):
        attrs = json.loads(ents[eid]["attributes"] or "{}")
        prose_attrs = {k: v for k, v in attrs.items() if k not in ("source_citations", "verifiedSource")}
        text = json.dumps(prose_attrs, ensure_ascii=False)
        assert "tuyệt đẹp" not in text.lower(), eid
        # Preserve official proper noun "Hội Tông Cổ Tự"
        cleaned = text.replace("Hội Tông Cổ Tự", "")
        assert "cổ tự" not in cleaned.lower(), eid

    # Hash parity preserved
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    assert cfg["dataHashes"]["dataJsonSha256"] == hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest().lower()
    assert cfg["dataHashes"]["dbSha256"] == hashlib.sha256(DB_PATH.read_bytes()).hexdigest().lower()


def test_wave46_backend_module_archived_guards(monkeypatch) -> None:
    monkeypatch.setattr(agent_db, "db_path", DB_PATH, raising=False)
    assert entities_api._archived_canonical_target("coco-home") == "nha-dua-cocohome"
    assert entities_api._archived_canonical_target("chua-kompongnigrodha") == "chua-hang-kompong-chray"
    assert entities_api._archived_canonical_target("nha-dua-cocohome") is None

    assert personalization_events._is_public_entity({"id": "x", "status": "archived", "verified": True}) is False
    assert personalization_events._is_public_entity({"id": "x", "status": "deleted", "verified": True}) is False
    assert public_api._is_public({"id": "x", "status": "archived", "verified": True}) is False

    import inspect
    assert "'archived'" in inspect.getsource(saved._entity_is_public)
    assert "'archived'" in inspect.getsource(saved._fetch_public_entity_ids)

