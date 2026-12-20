"""Strict image normalization and disclosure-backed entity descriptors."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import ipaddress
import re

if __package__:
    from .ai_disclosure import LoadedAiDisclosure
    from .media_policy import (
        ENTITY_AI_SOURCE,
        ENTITY_PLACEHOLDER_SOURCE,
        descriptor_source,
        is_canonical_legacy_entity_image,
        is_renderable_entity_descriptor,
    )
else:
    from ai_disclosure import LoadedAiDisclosure
    from media_policy import (
        ENTITY_AI_SOURCE,
        ENTITY_PLACEHOLDER_SOURCE,
        descriptor_source,
        is_canonical_legacy_entity_image,
        is_renderable_entity_descriptor,
    )


@dataclass(frozen=True)
class ImageDescriptor:
    url: str | None
    alt: str
    source_class: str
    source_kind: str
    disclosure_key: str
    short_label: str | None
    full_disclosure: str
    credit: str | None
    width: int | None
    height: int | None
    source_url: str | None = None


_DNS_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\Z")
_PUNYCODE_PAYLOAD = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,57}[A-Za-z0-9])?\Z")
_PORT_DIGITS = re.compile(r"[0-9]{1,5}\Z")
_UNSAFE_URL_CHARS = re.compile(r"[\x00-\x20\x7f\\#]")
_MISSING = object()
_IMAGE_DESCRIPTOR_KEYS = frozenset(
    {
        "alt",
        "credit",
        "source_url",
        "disclosure_key",
        "full_disclosure",
        "height",
        "short_label",
        "source_class",
        "source_kind",
        "url",
        "width",
    }
)


def _valid_port(port: str) -> bool:
    if not _PORT_DIGITS.fullmatch(port):
        return False
    return 1 <= int(port) <= 65535


def _valid_dns_host(host: str) -> bool:
    if not host or len(host) > 253:
        return False
    labels = host.split(".")
    return _valid_dns_labels(labels)


def _valid_dns_labels(labels: list[str]) -> bool:
    for label in labels:
        if not _valid_dns_label(label):
            return False
    return _valid_ipv4_labels(labels) if all(
        label.isascii() and label.isdigit() for label in labels
    ) else True


def _valid_dns_label(label: str) -> bool:
    if not _DNS_LABEL.fullmatch(label):
        return False
    return not label.lower().startswith("xn--") or bool(
        _PUNYCODE_PAYLOAD.fullmatch(label[4:])
    )


def _valid_ipv4_labels(labels: list[str]) -> bool:
    if len(labels) != 4:
        return False
    return all(
        (label == "0" or not label.startswith("0")) and int(label) <= 255
        for label in labels
    )


def _valid_https_authority(authority: str) -> bool:
    if not authority or any(marker in authority for marker in ("@", "%")):
        return False

    if authority.startswith("["):
        return _valid_bracketed_authority(authority)

    if "[" in authority or "]" in authority or authority.count(":") > 1:
        return False
    host, separator, port = authority.partition(":")
    if separator and not _valid_port(port):
        return False
    return _valid_dns_host(host)


def _valid_bracketed_authority(authority: str) -> bool:
    closing = authority.find("]")
    if closing <= 1 or authority.count("[") != 1 or authority.count("]") != 1:
        return False
    host = authority[1:closing]
    suffix = authority[closing + 1 :]
    if suffix and (not suffix.startswith(":") or not _valid_port(suffix[1:])):
        return False
    try:
        ipaddress.IPv6Address(host)
    except ValueError:
        return False
    return True


def normalize_renderable_image_url(raw: object) -> str | None:
    """Return an approved local or absolute HTTPS image URL."""
    if type(raw) is not str:
        return None
    normalized = raw.strip()
    if _unsafe_image_url(normalized):
        return None

    if normalized.startswith("/"):
        return normalized

    if not normalized[:8].lower() == "https://":
        return None
    authority = _https_authority(normalized[8:])
    if not _valid_https_authority(authority):
        return None
    return normalized


def _unsafe_image_url(normalized: str) -> bool:
    return (
        not normalized
        or _UNSAFE_URL_CHARS.search(normalized) is not None
        or normalized.startswith("//")
    )


def _https_authority(remainder: str) -> str:
    authority_end = len(remainder)
    for delimiter in ("/", "?"):
        position = remainder.find(delimiter)
        if position >= 0:
            authority_end = min(authority_end, position)
    return remainder[:authority_end]


def _require_disclosure(disclosure: object) -> LoadedAiDisclosure:
    if type(disclosure) is not LoadedAiDisclosure:
        raise TypeError("disclosure must be LoadedAiDisclosure")
    return disclosure


def describe_entity_image(
    raw: object,
    *,
    entity_name: object,
    index: object,
    disclosure: object,
    total: int | None = None,
) -> ImageDescriptor | None:
    """Describe one current editorial entity image as disclosed AI media."""
    loaded_disclosure = _require_disclosure(disclosure)
    if (
        type(entity_name) is not str
        or not entity_name.strip()
        or type(index) is not int
        or index < 0
    ):
        return None
    if not is_canonical_legacy_entity_image(raw):
        return None
    url = normalize_renderable_image_url(raw)
    if url is None:
        return None
    copy = loaded_disclosure.entity_ai
    clean_name = entity_name.strip()
    alt_text = (
        f"Ảnh minh họa {clean_name}"
        if total == 1
        else f"Ảnh minh họa {clean_name} ({index + 1})"
    )
    return ImageDescriptor(
        url=url,
        alt=alt_text,
        source_class="ai-generated",
        source_kind="entity-editorial",
        disclosure_key="entity-ai",
        short_label=copy.short_label,
        full_disclosure=copy.full_disclosure,
        credit=None,
        source_url=None,
        width=None,
        height=None,
    )


def describe_review_image(
    raw: object,
    *,
    entity_name: object,
    credit: object,
    disclosure: object,
) -> ImageDescriptor | None:
    """Describe one trusted review photo as user-uploaded media."""
    loaded_disclosure = _require_disclosure(disclosure)
    if type(entity_name) is not str or not entity_name.strip():
        return None
    normalized_credit = (
        credit if type(credit) is str and credit.strip() else None
    )
    url = normalize_renderable_image_url(raw)
    if url is None:
        return None
    copy = loaded_disclosure.ugc_photo
    return ImageDescriptor(
        url=url,
        alt=f"{entity_name} — ảnh đánh giá",
        source_class="user-uploaded",
        source_kind="review-ugc",
        disclosure_key="ugc-photo",
        short_label=copy.short_label,
        full_disclosure=copy.full_disclosure,
        credit=normalized_credit,
        source_url=None,
        width=None,
        height=None,
    )


def _valid_descriptor_dimensions(width: object, height: object) -> bool:
    if (width is None) != (height is None):
        return False
    if width is None:
        return True
    return (
        type(width) is int
        and width > 0
        and type(height) is int
        and height > 0
    )


def _supplied_entity_descriptor_copy(
    raw: dict,
    source: tuple[object, object, object] | None,
    disclosure: LoadedAiDisclosure,
) -> tuple[str | None, object] | None:
    if source == ENTITY_AI_SOURCE:
        url = normalize_renderable_image_url(raw.get("url"))
        return (url, disclosure.entity_ai) if url is not None else None
    if source == ENTITY_PLACEHOLDER_SOURCE and raw.get("url") is None:
        return None, disclosure.placeholder
    return None


def _parse_supplied_entity_descriptor(
    raw: object,
    *,
    disclosure: LoadedAiDisclosure,
) -> ImageDescriptor | None:
    if type(raw) is not dict or (set(raw) | {"source_url"}) != _IMAGE_DESCRIPTOR_KEYS:
        return None
    alt = raw.get("alt")
    source = descriptor_source(raw)
    short_label = raw.get("short_label")
    full_disclosure = raw.get("full_disclosure")
    credit = raw.get("credit")
    source_url = raw.get("source_url")
    width = raw.get("width")
    height = raw.get("height")
    if type(alt) is not str or not alt.strip():
        return None
    if not is_renderable_entity_descriptor(raw):
        return None
    normalized = _supplied_entity_descriptor_copy(raw, source, disclosure)
    if normalized is None:
        return None
    url, copy = normalized
    if short_label != copy.short_label:
        return None
    if full_disclosure != copy.full_disclosure:
        return None
    if credit is not None or source_url is not None:
        return None
    if not _valid_descriptor_dimensions(width, height):
        return None
    source_class, source_kind, disclosure_key = source
    return ImageDescriptor(
        url=url,
        alt=alt,
        source_class=source_class,
        source_kind=source_kind,
        disclosure_key=disclosure_key,
        short_label=short_label,
        full_disclosure=full_disclosure,
        credit=None,
        source_url=None,
        width=width,
        height=height,
    )


def _supplied_entity_descriptors(
    entity: Mapping[str, object],
    *,
    disclosure: LoadedAiDisclosure,
) -> tuple[ImageDescriptor, ...]:
    raw_values: list[object] = []
    plural = entity.get("image_descriptors", _MISSING)
    if plural is not _MISSING:
        if type(plural) is not list:
            return ()
        raw_values.extend(plural)
    singular = entity.get("image_descriptor", _MISSING)
    if singular is not _MISSING:
        raw_values.append(singular)
    return tuple(
        descriptor
        for raw in raw_values
        if (descriptor := _parse_supplied_entity_descriptor(
            raw,
            disclosure=disclosure,
        ))
        is not None
    )


def describe_entity_images(
    entity: object,
    *,
    disclosure: object,
) -> tuple[ImageDescriptor, ...]:
    """Return descriptors only for a well-formed entity image collection."""
    loaded_disclosure = _require_disclosure(disclosure)
    if not isinstance(entity, Mapping):
        return ()
    entity_name = entity.get("name")
    if type(entity_name) is not str or not entity_name.strip():
        return ()

    if "image_descriptors" in entity or "image_descriptor" in entity:
        return _supplied_entity_descriptors(entity, disclosure=loaded_disclosure)

    images = entity.get("images")
    if type(images) not in {list, tuple}:
        return ()

    valid_count = sum(1 for raw in images if is_canonical_legacy_entity_image(raw))
    descriptors: list[ImageDescriptor] = []
    for index, raw in enumerate(images):
        descriptor = describe_entity_image(
            raw,
            entity_name=entity_name,
            index=index,
            disclosure=loaded_disclosure,
            total=valid_count,
        )
        if descriptor is not None:
            descriptors.append(descriptor)
    return tuple(descriptors)
