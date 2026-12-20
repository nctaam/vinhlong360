"""Unit tests for canonical public entity media projection in agent/entity_read.py."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agent"))

import entity_read  # noqa: E402
import media_policy  # noqa: E402


def test_gallery_editorial_images_filters_nonexistent_local_urls(monkeypatch, tmp_path):
    pub_dir = tmp_path / "public_entities"
    pub_dir.mkdir()
    (pub_dir / "lo-gach-mang-thit.webp").write_bytes(b"RIFFdata")

    monkeypatch.setattr(media_policy, "ENTITY_OUTPUT_IMAGES_DIR", tmp_path / "missing_out")
    monkeypatch.setattr(media_policy, "ENTITY_IMAGE_MANIFEST_PATH", tmp_path / "missing.json")
    monkeypatch.setattr(media_policy, "ENTITY_IMAGES_DIR", pub_dir)
    media_policy.existing_entity_image_urls(force_refresh=True)

    entity = {
        "id": "lo-gach-mang-thit",
        "name": "Lò gạch Mang Thít",
        "images": [
            "/img/entities/khong-ton-tai-v11.webp",
            "/img/entities/lo-gach-mang-thit.webp",
        ],
    }

    gallery = entity_read._gallery_editorial_images(entity)
    assert [item["url"] for item in gallery] == ["/img/entities/lo-gach-mang-thit.webp"]

    projected = entity_read._project_public_entity_media(entity)
    assert [item["url"] for item in projected["image_descriptors"]] == [
        "/img/entities/lo-gach-mang-thit.webp"
    ]

    missing_only = {
        "id": "missing-only",
        "name": "Địa điểm thiếu ảnh",
        "images": ["/img/entities/khong-ton-tai-v11.webp"],
    }
    assert entity_read._gallery_editorial_images(missing_only) == []
    assert entity_read._project_public_entity_media(missing_only)["image_descriptors"] == []
    assert entity_read._public_entity_has_media(missing_only) is False

    media_policy.existing_entity_image_urls(force_refresh=True)


def test_project_public_entity_media_preserves_existing_manifest_and_https_urls(monkeypatch):
    # Ensure default served manifest is loaded (not monkeypatched to missing dirs).
    urls = media_policy.existing_entity_image_urls(force_refresh=True)
    assert "/img/entities/lo-gach-mang-thit.webp" in urls

    entity = {
        "id": "lo-gach-mang-thit",
        "name": "Lò gạch Mang Thít",
        "images": [
            "/img/entities/lo-gach-mang-thit.webp",
            "https://example.com/lo-gach.webp",
            "/img/entities/khong-ton-tai-v11.webp",
        ],
    }

    projected = entity_read._project_public_entity_media(entity)
    projected_urls = [item["url"] for item in projected["image_descriptors"]]
    assert "/img/entities/lo-gach-mang-thit.webp" in projected_urls
    assert "/img/entities/khong-ton-tai-v11.webp" not in projected_urls
