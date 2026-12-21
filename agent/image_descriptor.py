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
        ENTITY_RIGHTS_CLEARED_SOURCES,
        descriptor_source,
        is_canonical_legacy_entity_image,
        is_renderable_entity_descriptor,
    )
    from .media_provenance import (
        SourcedPhotoEvidence,
        is_public_provenance_url,
        sourced_photo_evidence,
    )
else:
    from ai_disclosure import LoadedAiDisclosure
    from media_policy import (
        ENTITY_AI_SOURCE,
        ENTITY_PLACEHOLDER_SOURCE,
        ENTITY_RIGHTS_CLEARED_SOURCES,
        descriptor_source,
        is_canonical_legacy_entity_image,
        is_renderable_entity_descriptor,
    )
    from media_provenance import (
        SourcedPhotoEvidence,
        is_public_provenance_url,
        sourced_photo_evidence,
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


def _describe_sourced_entity_image(
    url: str,
    *,
    clean_name: str,
    index: int,
    total: int | None,
    evidence: SourcedPhotoEvidence,
    disclosure: LoadedAiDisclosure,
) -> ImageDescriptor:
    copy = disclosure.sourced_photo
    alt_text = (
        f"Ảnh tư liệu {clean_name}"
        if total == 1
        else f"Ảnh tư liệu {clean_name} ({index + 1})"
    )
    return ImageDescriptor(
        url=url,
        alt=alt_text,
        source_class="rights-cleared",
        source_kind=evidence.image_type,
        disclosure_key="entity-sourced-photo",
        short_label=copy.short_label,
        full_disclosure=copy.full_disclosure,
        credit=evidence.credit,
        source_url=evidence.source_url,
        width=None,
        height=None,
    )


def describe_entity_image(
    raw: object,
    *,
    entity_name: object,
    index: object,
    disclosure: object,
    total: int | None = None,
    evidence: SourcedPhotoEvidence | None = None,
) -> ImageDescriptor | None:
    """Describe one current editorial entity image as sourced or disclosed AI media."""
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
    clean_name = entity_name.strip()
    if evidence is not None:
        return _describe_sourced_entity_image(
            url,
            clean_name=clean_name,
            index=index,
            total=total,
            evidence=evidence,
            disclosure=loaded_disclosure,
        )
    copy = loaded_disclosure.entity_ai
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
        alt=f"{entity_name}: ảnh đánh giá",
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
    if source in ENTITY_RIGHTS_CLEARED_SOURCES:
        url = normalize_renderable_image_url(raw.get("url"))
        return (url, disclosure.sourced_photo) if url is not None else None
    return None


def _valid_supplied_provenance(
    source_class: object,
    credit: object,
    source_url: object,
) -> tuple[str | None, str | None] | None:
    if source_class == "rights-cleared":
        if type(credit) is not str or not credit.strip():
            return None
        if type(source_url) is not str or not is_public_provenance_url(source_url):
            return None
        return credit.strip(), source_url.strip()
    if credit is not None or source_url is not None:
        return None
    return None, None


def _parse_supplied_entity_descriptor(
    raw: object,
    *,
    disclosure: LoadedAiDisclosure,
) -> ImageDescriptor | None:
    if type(raw) is not dict or (set(raw) | {"source_url"}) != _IMAGE_DESCRIPTOR_KEYS:
        return None
    alt = raw.get("alt")
    source = descriptor_source(raw)
    if type(alt) is not str or not alt.strip() or not is_renderable_entity_descriptor(raw):
        return None
    normalized = _supplied_entity_descriptor_copy(raw, source, disclosure)
    if normalized is None:
        return None
    url, copy = normalized
    if raw.get("short_label") != copy.short_label or raw.get("full_disclosure") != copy.full_disclosure:
        return None
    source_class, source_kind, disclosure_key = source
    provenance = _valid_supplied_provenance(source_class, raw.get("credit"), raw.get("source_url"))
    if provenance is None or not _valid_descriptor_dimensions(raw.get("width"), raw.get("height")):
        return None
    norm_credit, norm_source_url = provenance
    return ImageDescriptor(
        url=url,
        alt=alt,
        source_class=source_class,
        source_kind=source_kind,
        disclosure_key=disclosure_key,
        short_label=copy.short_label,
        full_disclosure=copy.full_disclosure,
        credit=norm_credit,
        source_url=norm_source_url,
        width=raw.get("width"),
        height=raw.get("height"),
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

    evidence = sourced_photo_evidence(entity.get("attributes"))
    valid_count = sum(1 for raw in images if is_canonical_legacy_entity_image(raw))
    descriptors: list[ImageDescriptor] = []
    for index, raw in enumerate(images):
        descriptor = describe_entity_image(
            raw,
            entity_name=entity_name,
            index=index,
            disclosure=loaded_disclosure,
            total=valid_count,
            evidence=evidence,
        )
        if descriptor is not None:
            descriptors.append(descriptor)
    return tuple(descriptors)
