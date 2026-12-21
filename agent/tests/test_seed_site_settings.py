"""Kiểm tra cấu hình mặc định trong agent/seed_site_settings.py cho bản v8."""

import seed_site_settings


def test_seed_site_settings_v8_footer_and_navigation_defaults():
    defaults = seed_site_settings.DEFAULTS

    footer_columns = defaults["footer.columns"]["value"]
    assert [col["title"] for col in footer_columns] == [
        "Khám phá",
        "Bản đồ và tiện ích",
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

    assert defaults["homepage.search_placeholder"]["value"] == "Tìm địa điểm, món ngon, OCOP…"
    assert "124 xã, phường" in defaults["homepage.hero_subtitle"]["value"]


def test_sync_v15_settings_upserts_canonical_keys(monkeypatch):
    import sys
    import types

    calls: list[tuple[str, object, str]] = []
    fake_site_settings = types.ModuleType("site_settings")
    fake_site_settings.upsert = lambda key, val, actor="": calls.append((key, val, actor))
    monkeypatch.setitem(sys.modules, "site_settings", fake_site_settings)

    updated = seed_site_settings.sync_v15_settings()
    assert updated == len(seed_site_settings.V15_SYNC_KEYS)
    assert [key for key, _, _ in calls] == list(seed_site_settings.V15_SYNC_KEYS)
    assert all(actor == "seed_v15" for _, _, actor in calls)
    by_key = {key: val for key, val, _ in calls}
    assert by_key["branding.site_name"] == "Vĩnh Long 360"
    assert "Vĩnh Long 360" in str(by_key["seo.default_title"])
