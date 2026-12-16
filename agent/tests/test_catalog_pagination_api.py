"""Tests for server-side category pagination, fields=card, OCOP, facets, and SQL filters."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import entities.api as entities_api
import public_api
from api_schemas import EntityListResponse
from search_contract import SearchFilters, _db_filters
from database import (
    Database,
    _append_months_filter,
    _append_sub_category_filter,
    _entity_order_clause,
)
from entities.api import _build_card_teaser


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(public_api.router)
    return TestClient(app)


@pytest.fixture
def seeded_db(tmp_path, monkeypatch):
    inst = Database(db_path=str(tmp_path / "catalog_pag.db"))
    inst._use_pg = False
    inst._dsn = None
    inst.initialize()

    monkeypatch.setattr(entities_api, "db", inst)
    import database as db_mod
    monkeypatch.setattr(db_mod, "db", inst)

    place = {
        "id": "phuong-1-vl",
        "name": "Phường 1",
        "type": "place",
        "area": "vinh-long",
        "level": "phuong",
        "parentId": "vinh-long",
    }
    inst.upsert_entity(place)

    sample_entities = [
        {
            "id": f"attr-{i}",
            "name": f"Điểm tham quan {i:02d}",
            "type": "attraction",
            "area": "vinh-long",
            "placeId": "phuong-1-vl",
            "summary": "Điểm tham quan văn hóa sông nước.",
            "description": "Khu di tích lịch sử mở cửa mỗi ngày.",
            "season": {"months": [8, 9, 10] if i % 3 == 0 else [1, 2, 3]},
            "coordinates": [10.25, 105.97],
            "attributes": {
                "sub_category": "pagoda" if i % 2 == 0 else "eco-tourism",
                "hours": "07:00 - 17:00",
                "highlight": f"Điểm nổi bật {i}",
            },
            "source": {"title": "Sở VHTTDL"},
        }
        for i in range(1, 8)
    ] + [
        {
            "id": "stay-homestay-1",
            "name": "Homestay Cù Lao",
            "type": "accommodation",
            "area": "vinh-long",
            "placeId": "phuong-1-vl",
            "summary": "Homestay nhà vườn miệt sông.",
            "coordinates": [10.26, 105.98],
            "attributes": {"sub_category": "homestay", "star_rating": 4, "hours": "24/24"},
            "source": {"title": "Khảo sát"},
        },
        {
            "id": "stay-resort-1",
            "name": "Resort Sông Tiền",
            "type": "accommodation",
            "area": "vinh-long",
            "placeId": "phuong-1-vl",
            "summary": "Khu nghỉ dưỡng ven sông.",
            "coordinates": [10.27, 105.99],
            "attributes": {"sub_category": "resort", "star_rating": 5},
            "source": {"title": "Khảo sát"},
        },
        {
            "id": "prod-ocop-4",
            "name": "Bưởi Năm Roi Bình Minh",
            "type": "product",
            "sub_category": "fruit",
            "area": "vinh-long",
            "placeId": "phuong-1-vl",
            "summary": "Đặc sản trái cây đạt chuẩn OCOP 4 sao.",
            "description": "Sản phẩm được công nhận đạt OCOP 4 sao cấp tỉnh.",
            "season": {"months": [8, 9, 10, 11, 12]},
            "coordinates": [10.07, 105.82],
            "attributes": {"ocop": "OCOP 4 sao", "ocop_star": 4, "origin": "Bình Minh"},
            "source": {"title": "UBND Tỉnh"},
        },
        {
            "id": "prod-ocop-proposed",
            "name": "Khoai lang đề xuất 5 sao",
            "type": "product",
            "sub_category": "tuber",
            "area": "vinh-long",
            "placeId": "phuong-1-vl",
            "summary": "Khoai lang Bình Tân đang được đề xuất nâng hạng.",
            "description": "Sản phẩm hiện đạt OCOP 4 sao và được đề xuất công nhận 5 sao.",
            "coordinates": [10.12, 105.78],
            "attributes": {"ocop": "OCOP 4 sao", "ocop_star": 5},
            "source": {"title": "UBND Tỉnh"},
        },
        {
            "id": "rest-1",
            "name": "Quán Bún Nước Lèo Chợ Cũ",
            "type": "restaurant",
            "sub_category": "pho_bun",
            "area": "tra-vinh",
            "placeId": "phuong-1-vl",
            "summary": "Quán ăn truyền thống buổi sáng.",
            "coordinates": [9.93, 106.34],
            "attributes": {"hours": "06:00 - 11:00", "price_range": "35.000đ"},
            "source": {"title": "Địa phương"},
        },
        {
            "id": "dish-1",
            "name": "Lẩu mắm mùa nước nổi",
            "type": "dish",
            "sub_category": "hotpot-grill",
            "area": "ben-tre",
            "placeId": "phuong-1-vl",
            "summary": "Món ăn đặc trưng mùa nước nổi.",
            "season": {"months": [9, 10, 11]},
            "coordinates": [10.24, 106.37],
            "attributes": {"famous_for": "Cá linh và bông điên điển mùa nước nổi"},
            "source": {"title": "Địa phương"},
        },
        {
            "id": "chua-popular",
            "name": "Chùa Âng Cổ",
            "type": "history",
            "sub_category": "pagoda",
            "area": "tra-vinh",
            "placeId": "phuong-1-vl",
            "summary": "Ngôi chùa Khmer cổ kính.",
            "coordinates": [9.92, 106.31],
            "attributes": {"heritage_level": "Quốc gia"},
            "source": {"title": "Sở VHTTDL"},
        },
    ]

    for ent in sample_entities:
        inst.upsert_entity(ent)

    with inst._conn() as conn:
        conn.execute("UPDATE entities SET sub_category = ? WHERE id = ?", ("homestay", "stay-homestay-1"))
        conn.execute(
            "INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)",
            ("chua-popular", "phuong-1-vl", "located_in"),
        )
        conn.execute(
            "INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)",
            ("attr-1", "chua-popular", "near"),
        )
    return inst


def test_fields_card_returns_compact_shape_without_heavy_description(seeded_db):
    client = _client()
    resp = client.get("/api/entities?fields=card&limit=12&offset=0&include_facets=1")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["entities"]) == 12
    assert data["total"] == 14
    assert data["facets"] is not None
    assert data["facets"]["total"] == 14
    assert data["facets"]["by_type"]["attraction"] == 7
    assert data["facets"]["by_type_sub_category"]["attraction"]["pagoda"] == 3

    item = data["entities"][0]
    assert "description" not in item
    assert "source" not in item
    assert "quality" not in item
    assert "card_teaser" in item
    assert "ocop_certified" in item
    assert "ocop_stars" in item
    assert "ocop_label" in item
    assert len(item["image_descriptors"]) <= 2
    attrs = item["card_attrs"]
    for dup_key in ("id", "type", "name", "summary", "placeId", "coordinates"):
        assert dup_key not in attrs


def test_fields_minimal_remains_backward_compatible(seeded_db):
    client = _client()
    resp = client.get("/api/entities?fields=minimal&limit=3")
    assert resp.status_code == 200
    data = resp.json()
    assert data["facets"] is None
    assert len(data["entities"]) == 3
    item = data["entities"][0]
    assert "id" in item and "name" in item
    assert "card_teaser" not in item


def test_sub_category_multi_filter_and_facets_endpoint(seeded_db):
    client = _client()
    resp = client.get("/api/entities?type=accommodation&sub_category=homestay,resort&fields=card&limit=24")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    for item in data["entities"]:
        assert item["sub_category"] in ("homestay", "resort")

    facets = client.get("/api/entities/facets?type=accommodation")
    assert facets.status_code == 200
    fdata = facets.json()
    assert fdata["by_type"].get("accommodation", 0) == 2


def test_season_flood_and_popular_sort(seeded_db):
    client = _client()
    resp_flood = client.get("/api/entities?season=flood&fields=card&limit=24")
    assert resp_flood.status_code == 200
    flood_data = resp_flood.json()
    assert flood_data["total"] >= 3
    for item in flood_data["entities"]:
        months = (item.get("season") or {}).get("months") or []
        assert any(m in (8, 9, 10, 11) for m in months)

    resp_pop = client.get("/api/entities?sort=popular&fields=card&limit=12")
    assert resp_pop.status_code == 200
    pop_ids = [e["id"] for e in resp_pop.json()["entities"]]
    assert "chua-popular" in pop_ids[:2]

    resp_q_name = client.get("/api/entities?q=Điểm&sort=name&fields=card&limit=12")
    assert resp_q_name.status_code == 200
    names = [e["name"] for e in resp_q_name.json()["entities"]]
    assert len(names) >= 5
    assert names == sorted(names, key=lambda s: s.casefold())


def test_ocop_only_and_min_star_honor_claude_1_7_rules(seeded_db):
    client = _client()
    resp_ocop = client.get("/api/entities?type=product&ocop_only=true&fields=card&limit=100")
    assert resp_ocop.status_code == 200
    items = resp_ocop.json()["entities"]
    assert len(items) == 2
    assert all(item["ocop_certified"] is True for item in items)

    # prod-ocop-proposed claims 5 sao as proposal only -> ocop_tier must NOT pass >= 5!
    resp_5 = client.get("/api/entities?type=product&ocop_min_star=5&fields=card&limit=100")
    assert resp_5.status_code == 200
    assert resp_5.json()["total"] == 0

    resp_4 = client.get("/api/entities?type=product&ocop_min_star=4&fields=card&limit=100")
    assert resp_4.status_code == 200
    assert resp_4.json()["total"] == 1
    assert resp_4.json()["entities"][0]["id"] == "prod-ocop-4"

    # OCOP facets include honest by_ocop_star counts respecting CLAUDE 1.7
    resp_facets = client.get("/api/entities?type=product&ocop_only=true&include_facets=1&fields=card&limit=12")
    assert resp_facets.status_code == 200
    ocop_facets = resp_facets.json()["facets"]
    assert ocop_facets["total"] == 2
    assert ocop_facets["by_ocop_star"] == {"5": 0, "4": 1, "3": 1}

    # facet_types keeps all hub category counts even when a single type is selected
    resp_ft = client.get("/api/entities?type=attraction&facet_types=attraction,accommodation&include_facets=1&fields=card")
    assert resp_ft.status_code == 200
    assert resp_ft.json()["facets"]["by_type"]["attraction"] == 7
    assert resp_ft.json()["facets"]["by_type"]["accommodation"] == 2

    # Accommodations with hotel star_rating=4/5 must NEVER leak as OCOP
    resp_stay = client.get("/api/entities?type=accommodation&ocop_only=true&fields=card&limit=50")
    assert resp_stay.status_code == 200
    assert resp_stay.json()["total"] == 0


def test_card_teaser_strips_markdown_and_leading_name():
    entity = {
        "id": "e1",
        "name": "Lò gốm Mang Thít",
        "type": "craft_village",
        "place_name": "Xã Mỹ Phước",
        "description": "## Giới thiệu\n---\nLò gốm Mang Thít — **Làng nghề** ven sông Cổ Chiên [xem](https://vinhlong360.vn).",
        "attributes": {},
    }
    teaser = _build_card_teaser(entity)
    assert "##" not in teaser
    assert "**" not in teaser
    assert "https://" not in teaser
    assert teaser.startswith("Xã Mỹ Phước — ")


def test_postgres_sql_builders_generate_valid_clauses(seeded_db):
    conds_sc: list[str] = []
    params_sc: list = []
    _append_sub_category_filter(conds_sc, params_sc, "%s", True, ["pagoda", "temple"])
    assert len(conds_sc) == 1
    assert "attributes->>'sub_category'" in conds_sc[0]
    assert "IN (%s, %s)" in conds_sc[0]
    assert params_sc == ["pagoda", "temple"]

    conds_m: list[str] = []
    params_m: list = []
    _append_months_filter(conds_m, params_m, "%s", True, [8, 9, 10, 11])
    assert len(conds_m) == 1
    assert "jsonb_array_elements_text" in conds_m[0]
    assert params_m == [8, 9, 10, 11]

    join_pg, order_pg = _entity_order_clause("popular", True)
    assert join_pg == ""
    assert "FROM relationships r" in order_pg

    facets = seeded_db.count_entity_facets(public_only=True)
    assert facets["total"] == 14


def test_schema_and_search_filters_contract():
    resp = EntityListResponse(total=2, entities=[], offset=0, limit=12)
    assert resp.facets is None
    with_facets = EntityListResponse(total=2, entities=[], offset=0, limit=12, facets={"total": 2})
    assert with_facets.facets == {"total": 2}

    filters = SearchFilters(
        entity_type="attraction",
        sub_categories=("pagoda", "temple"),
        months=(8, 9, 10, 11),
    )
    db_kwargs = _db_filters(filters)
    assert db_kwargs["sub_categories"] == ["pagoda", "temple"]
    assert db_kwargs["months"] == [8, 9, 10, 11]
