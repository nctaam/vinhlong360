"""Unit tests for v10 backend media manifest fail-closed, alt formatting, and homepage diversity."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agent"))

import ai_disclosure  # noqa: E402
import image_descriptor  # noqa: E402
import media_policy  # noqa: E402
import public_api  # noqa: E402


def test_media_policy_uses_manifest_and_fails_closed_in_production(monkeypatch, tmp_path):
    urls = media_policy.existing_entity_image_urls(force_refresh=True)
    assert len(urls) > 500
    assert "/img/entities/lo-gach-mang-thit.webp" in urls

    # Built .output directory takes precedence over stale files in public/img/entities.
    stale_pub = tmp_path / "public_entities"
    out_dir = tmp_path / "output_entities"
    stale_pub.mkdir()
    out_dir.mkdir()
    (stale_pub / "stale-only.webp").write_bytes(b"RIFFdata")
    (out_dir / "served-only.webp").write_bytes(b"RIFFdata")
    monkeypatch.setattr(media_policy, "ENTITY_IMAGES_DIR", stale_pub)
    monkeypatch.setattr(media_policy, "ENTITY_OUTPUT_IMAGES_DIR", out_dir)
    monkeypatch.setattr(media_policy, "ENTITY_IMAGE_MANIFEST_PATH", tmp_path / "missing.json")
    resolved = media_policy.existing_entity_image_urls(force_refresh=True)
    assert resolved == frozenset({"/img/entities/served-only.webp"})

    monkeypatch.setattr(media_policy, "ENTITY_OUTPUT_IMAGES_DIR", Path("nonexistent_output_v10"))
    monkeypatch.setattr(media_policy, "ENTITY_IMAGES_DIR", Path("nonexistent_dir_v10"))
    monkeypatch.setattr(media_policy, "ENTITY_IMAGE_MANIFEST_PATH", Path("nonexistent_manifest_v10.json"))
    media_policy.existing_entity_image_urls(force_refresh=True)

    monkeypatch.setenv("ENVIRONMENT", "production")
    assert media_policy.is_existing_entity_image_url("/img/entities/foo.webp") is False

    monkeypatch.setenv("ENVIRONMENT", "development")
    assert media_policy.is_existing_entity_image_url("/img/entities/foo.webp") is True
    media_policy.existing_entity_image_urls(force_refresh=True)


def test_image_descriptor_single_vs_multiple_alt_text():
    disclosure = ai_disclosure.load_ai_disclosure()
    single = image_descriptor.describe_entity_images(
        {"name": "Cù lao An Bình", "images": ["/img/entities/cu-lao-an-binh.webp"]},
        disclosure=disclosure,
    )
    assert len(single) == 1
    assert single[0].alt == "Ảnh minh họa Cù lao An Bình"

    multi = image_descriptor.describe_entity_images(
        {
            "name": "Cù lao An Bình",
            "images": [
                "/img/entities/cu-lao-an-binh.webp",
                "/img/entities/lo-gach-mang-thit.webp",
            ],
        },
        disclosure=disclosure,
    )
    assert len(multi) == 2
    assert multi[0].alt == "Ảnh minh họa Cù lao An Bình (1)"
    assert multi[1].alt == "Ảnh minh họa Cù lao An Bình (2)"


def test_homepage_cap_by_place_limits_duplicates():
    entities = [
        {"id": "a1", "place_name": "Xã Nhơn Phú"},
        {"id": "a2", "place_name": "Xã Nhơn Phú"},
        {"id": "a3", "place_name": "Xã Nhơn Phú"},
        {"id": "b1", "place_name": "Xã An Bình"},
    ]
    picked = public_api._cap_by_place(entities, max_per_place=2, limit=3)
    assert [e["id"] for e in picked] == ["a1", "a2", "b1"]


def test_select_hero_gallery_prioritizes_curated_scenic_and_excludes_blurry_indoor(monkeypatch):
    monkeypatch.setattr(public_api, "_entity_has_disk_image", lambda entity: bool(entity.get("images")))
    preferred = [
        {"id": slug, "name": slug, "type": "attraction", "images": [f"/img/entities/{slug}.webp"], "_score": 1.0}
        for slug in public_api._HERO_SHOWCASE_PREFERRED_IDS
    ]
    blurry = {
        "id": "khu-luu-niem-tran-dai-nghia",
        "name": "Khu lưu niệm Trần Đại Nghĩa",
        "type": "history",
        "images": ["/img/entities/khu-luu-niem-tran-dai-nghia.webp"],
        "_score": 999.0,
    }
    extra = {
        "id": "lo-gach-mang-thit",
        "name": "Lò gạch Mang Thít",
        "type": "attraction",
        "images": ["/img/entities/lo-gach-mang-thit.webp"],
        "_score": 500.0,
    }
    public = [blurry, extra, *preferred]
    tourism = [blurry, extra, *preferred]
    experiences = [extra]

    gallery = public_api._select_hero_gallery(public, tourism, experiences, limit=6)
    ids = [item["id"] for item in gallery]
    assert len(ids) == 6
    assert len(set(ids)) == 6
    assert "khu-luu-niem-tran-dai-nghia" not in ids
    assert ids == list(public_api._HERO_SHOWCASE_PREFERRED_IDS)

    # Fallback fills cleanly without the excluded blurry indoor photo.
    short_gallery = public_api._select_hero_gallery([blurry, *preferred[:2]], [blurry, *preferred[:2]], [], limit=6)
    short_ids = [item["id"] for item in short_gallery]
    assert "khu-luu-niem-tran-dai-nghia" not in short_ids
    assert short_ids == list(public_api._HERO_SHOWCASE_PREFERRED_IDS[:2])
