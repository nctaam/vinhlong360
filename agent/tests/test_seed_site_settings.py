"""Kiểm tra cấu hình mặc định trong agent/seed_site_settings.py cho bản v8."""

import seed_site_settings


def test_seed_site_settings_v8_footer_and_navigation_defaults():
    defaults = seed_site_settings.DEFAULTS

    footer_columns = defaults["footer.columns"]["value"]
    assert [col["title"] for col in footer_columns] == [
        "Khám phá",
        "Bản đồ và Tiện ích",
        "Hỗ trợ",
    ]
    for col in footer_columns:
        assert "&" not in col["title"]
        for link in col["links"]:
            assert "&" not in link["label"]
            assert link["to"] != "/admin"

    legal_links = defaults["footer.legal_links"]["value"]
    assert [link["to"] for link in legal_links] == [
        "/chinh-sach-bao-mat",
        "/dieu-khoan-su-dung",
    ]

    nav_children = defaults["navigation.nav_groups"]["value"][0]["children"]
    nav_labels = {item["to"]: item["label"] for item in nav_children}
    assert nav_labels["/dia-diem"] == "Địa điểm"
    assert nav_labels["/du-lich"] == "Du lịch"

    assert defaults["homepage.search_placeholder"]["value"] == "Tìm điểm đến, món ăn, xã, phường…"
    assert defaults["homepage.hero_subtitle"]["value"].startswith("Thông tin 124 xã, phường:")
