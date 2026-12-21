from __future__ import annotations

from province_config import load_province_config
import seo


def test_entity_jsonld_accepts_list_coordinates() -> None:
    cfg = load_province_config()
    secondary_area = cfg.areas[-1]
    by_id = {
        "xa-test": {"id": "xa-test", "type": "place", "name": "Xa Test", "area": secondary_area.slug},
        "diem-test": {
            "id": "diem-test",
            "type": "attraction",
            "name": "Diem Test",
            "summary": "Diem tham quan van hoa.",
            "placeId": "xa-test",
            "coordinates": [secondary_area.lat, secondary_area.lon],
            "source": {"title": "Verified", "url": "https://example.com/diem-test"},
        },
    }

    ld = seo.build_entity_jsonld(by_id["diem-test"], by_id)

    assert ld["@type"] == "TouristAttraction"
    assert ld["geo"] == {"@type": "GeoCoordinates", "latitude": secondary_area.lat, "longitude": secondary_area.lon}
    assert ld["address"]["addressRegion"] == secondary_area.name
    assert ld["citation"]["url"] == "https://example.com/diem-test"


def test_itinerary_jsonld_keeps_fixed_detail_url_contract() -> None:
    cfg = load_province_config()
    itinerary_ld = seo.build_itinerary_jsonld(
        {"id": "hanh-trinh-a", "title": "Hanh trinh A", "stops": []}, {}
    )
    assert itinerary_ld["url"] == f"{cfg.site_url}/lich-trinh/hanh-trinh-a"


def test_entity_jsonld_omits_hidden_faq_and_filters_missing_images(monkeypatch) -> None:
    cfg = load_province_config()
    entity = {
        "id": "lo-gach-mang-thit",
        "type": "attraction",
        "name": "Lò gạch Mang Thít",
        "summary": "Di sản gạch gốm ven sông.",
        "images": [
            "/img/entities/khong-ton-tai-v13.webp",
            "/img/entities/lo-gach-mang-thit.webp",
        ],
        "attributes": {
            "travel_tip": "Nên đi buổi sáng.",
            "best_time": "Mùa khô.",
        },
        "verified": True,
    }
    monkeypatch.setattr(seo, "_load_seo_data", lambda: {"entities": [entity], "relationships": []})
    result = seo.entity_jsonld("lo-gach-mang-thit")
    assert "@graph" not in result
    assert result.get("@type") != "FAQPage"
    images = result.get("image")
    image_urls = [images] if isinstance(images, str) else [
        item.get("url") if isinstance(item, dict) else str(item) for item in (images or [])
    ]
    assert not any("khong-ton-tai-v13.webp" in u for u in image_urls)
    assert any(u == f"{cfg.site_url}/img/entities/lo-gach-mang-thit.webp" for u in image_urls)


def test_product_jsonld_excludes_place_fields_and_keeps_ocop_metadata() -> None:
    by_id = {
        "xa-binh-minh": {"id": "xa-binh-minh", "type": "place", "name": "Phường Bình Minh", "area": "vinh-long"},
    }
    entity = {
        "id": "buoi-nam-roi-v15",
        "type": "product",
        "name": "Bưởi Năm Roi Bình Minh",
        "summary": "Trái cây đặc sản đạt chuẩn OCOP.",
        "placeId": "xa-binh-minh",
        "coordinates": [10.07, 105.82],
        "attributes": {
            "address": "Bình Minh, Vĩnh Long",
            "phone": "02703888999",
            "opening_hours": "07:00-17:00",
            "ocop_stars": 5,
            "category": "Trái cây đặc sản",
        },
    }
    ld = seo.build_entity_jsonld(entity, by_id)
    assert ld["@type"] == "Product"
    for forbidden_place_key in ("address", "geo", "hasMap", "openingHours", "telephone"):
        assert forbidden_place_key not in ld, f"Product must not carry Place property {forbidden_place_key}"
    assert "award" in ld
    assert ld["category"] == "Sản phẩm OCOP"


def test_recipe_jsonld_emits_ingredients_and_instructions_without_place_fields() -> None:
    entity = {
        "id": "bun-nuoc-leo-v15",
        "type": "dish",
        "name": "Bún nước lèo Trà Vinh",
        "summary": "Món bún đặc trưng vị mắm bò hóc và ngải bún.",
        "coordinates": [9.93, 106.34],
        "attributes": {
            "address": "Trung tâm Trà Vinh",
            "phone": "02943888999",
            "specialty": "Ẩm thực Nam Bộ",
            "ingredients": "Bún tươi, mắm bò hóc, cá lóc, ngải bún, sả",
            "how_to_eat": "Ăn nóng kèm rau sống, bắp chuối bào và chanh ớt.",
        },
    }
    ld = seo.build_entity_jsonld(entity, {})
    assert ld["@type"] == "Recipe"
    assert ld["recipeIngredient"] == ["Bún tươi", "mắm bò hóc", "cá lóc", "ngải bún", "sả"]
    assert ld["recipeInstructions"] == "Ăn nóng kèm rau sống, bắp chuối bào và chanh ớt."
    for forbidden_place_key in ("address", "geo", "hasMap", "openingHours", "telephone"):
        assert forbidden_place_key not in ld
