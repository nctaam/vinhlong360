"""Canonical upload-boundary policy; UGC remains disabled by project policy."""

from __future__ import annotations

from collections.abc import Mapping
import json
import os
from pathlib import Path
import re
import time

try:
    from .media_provenance import DOCUMENTARY_IMAGE_TYPES, sourced_photo_evidence
except ImportError:
    from media_provenance import DOCUMENTARY_IMAGE_TYPES, sourced_photo_evidence


ENTITY_AI_SOURCE = ("ai-generated", "entity-editorial", "entity-ai")
ENTITY_PLACEHOLDER_SOURCE = (
    "placeholder",
    "generated-placeholder",
    "entity-placeholder",
)
REVIEW_UGC_SOURCE = ("user-uploaded", "review-ugc", "ugc-photo")
POST_UGC_SOURCE = ("user-uploaded", "post-ugc", "ugc-photo")
ENTITY_RIGHTS_CLEARED_SOURCES = frozenset(
    ("rights-cleared", image_type, "entity-sourced-photo")
    for image_type in DOCUMENTARY_IMAGE_TYPES
)

RENDERABLE_ENTITY_SOURCES = frozenset(
    {ENTITY_AI_SOURCE, ENTITY_PLACEHOLDER_SOURCE} | ENTITY_RIGHTS_CLEARED_SOURCES
)
_UNVERIFIED_AI_IMAGE_TYPES = frozenset({"ai-generated", "generated-placeholder"})

def is_stored_image_class_valid(attributes: object) -> bool:
    if not isinstance(attributes, Mapping):
        return False
    image_type = attributes.get("image_type")
    if image_type in _UNVERIFIED_AI_IMAGE_TYPES:
        return attributes.get("is_verified_photo") is False
    if image_type in DOCUMENTARY_IMAGE_TYPES:
        return sourced_photo_evidence(attributes) is not None
    return True

AI_ONLY_MEDIA_DETAIL = {
    "code": "ai_only_media",
    "message": "Only canonical AI-generated entity media is accepted.",
}

_CANONICAL_LEGACY_ENTITY_IMAGE = re.compile(
    r"/img/entities/[a-z0-9]+(?:-+[a-z0-9]+)*-*\.webp\Z"
)


def is_canonical_legacy_entity_image(value: object) -> bool:
    """Return whether a legacy string is a canonical AI entity image path."""
    return (
        type(value) is str
        and value.startswith("/img/entities/")
        and value.endswith(".webp")
        and bool(_CANONICAL_LEGACY_ENTITY_IMAGE.fullmatch(value))
    )


def descriptor_source(value: object) -> tuple[object, object, object] | None:
    if not isinstance(value, Mapping):
        return None
    return (
        value.get("source_class"),
        value.get("source_kind"),
        value.get("disclosure_key"),
    )


def is_renderable_entity_descriptor(value: object) -> bool:
    """Allow explicit entity media only for canonical AI or placeholder sources."""
    return descriptor_source(value) in RENDERABLE_ENTITY_SOURCES


def entity_images_are_ai_only(values: object) -> bool:
    """Validate non-empty raw entity image collections without rewriting them."""
    return type(values) is list and all(
        is_canonical_legacy_entity_image(value) for value in values
    )


ENTITY_IMAGES_DIR = (
    Path(__file__).resolve().parent.parent / "web-nuxt" / "public" / "img" / "entities"
)
ENTITY_OUTPUT_IMAGES_DIR = (
    Path(__file__).resolve().parent.parent / "web-nuxt" / ".output" / "public" / "img" / "entities"
)
ENTITY_IMAGE_MANIFEST_PATH = (
    Path(__file__).resolve().parent.parent / "config" / "entity-image-manifest.json"
)
_ENTITY_IMAGES_TTL = 300.0
_entity_image_manifest: dict[str, object] = {"urls": frozenset(), "ts": 0.0}


def _load_entity_image_manifest_file() -> frozenset[str]:
    """Load precomputed entity image URLs from config/entity-image-manifest.json."""
    try:
        raw = json.loads(ENTITY_IMAGE_MANIFEST_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return frozenset()
    if not isinstance(raw, list):
        return frozenset()
    return frozenset(
        item for item in raw if isinstance(item, str) and item.startswith("/img/entities/")
    )


def _scan_entity_images_dir(directory: Path = ENTITY_IMAGES_DIR) -> frozenset[str]:
    """Scan an entity image directory for non-empty .webp assets."""
    if not directory.is_dir():
        return frozenset()
    found: list[str] = []
    for entry in directory.iterdir():
        if entry.is_file() and entry.suffix == ".webp":
            try:
                if entry.stat().st_size > 0:
                    found.append(f"/img/entities/{entry.name}")
            except OSError:
                continue
    return frozenset(found)


def existing_entity_image_urls(*, force_refresh: bool = False) -> frozenset[str]:
    """Return cached set of non-empty `/img/entities/*.webp` URLs actually served."""
    now = time.monotonic()
    cached_ts = float(_entity_image_manifest["ts"])
    cached_urls = _entity_image_manifest["urls"]
    if (
        not force_refresh
        and isinstance(cached_urls, frozenset)
        and (now - cached_ts) < _ENTITY_IMAGES_TTL
        and cached_ts > 0.0
    ):
        return cached_urls

    # Served-truth order: built Nitro .output dir -> versioned manifest -> local public dir.
    urls = (
        _scan_entity_images_dir(ENTITY_OUTPUT_IMAGES_DIR)
        or _load_entity_image_manifest_file()
        or _scan_entity_images_dir(ENTITY_IMAGES_DIR)
    )
    _entity_image_manifest["urls"] = urls
    _entity_image_manifest["ts"] = now
    return urls


def is_existing_entity_image_url(url: object) -> bool:
    """Verify whether a candidate image URL is remote HTTPS or exists on disk/manifest."""
    if not isinstance(url, str) or not url:
        return False
    if url.startswith("https://"):
        return True
    if url.startswith("/img/entities/"):
        manifest = existing_entity_image_urls()
        if not manifest:
            # Fail-closed in production when neither disk dir nor manifest is available.
            return os.environ.get("ENVIRONMENT", "").strip().lower() != "production"
        return url in manifest
    return False
