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
