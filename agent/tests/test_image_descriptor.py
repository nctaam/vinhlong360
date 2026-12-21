from __future__ import annotations

import sys
from dataclasses import asdict
from pathlib import Path

import pytest
from pydantic import ValidationError


AGENT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AGENT))

from ai_disclosure import load_ai_disclosure  # noqa: E402
from image_descriptor import (  # noqa: E402
    ImageDescriptor,
    describe_entity_image,
    describe_entity_images,
    describe_review_image,
    normalize_renderable_image_url,
)
from api_schemas import GalleryImageDescriptor, GalleryResponse  # noqa: E402


DISCLOSURE = load_ai_disclosure()

def test_gallery_source_url_defaults_to_null_for_legacy_descriptors():
    descriptor = describe_entity_image('/img/entities/test.webp', entity_name='Test', index=0, disclosure=DISCLOSURE)
    assert descriptor is not None and descriptor.source_url is None


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (" /media/minh-họa.webp?size=large&crop=wide ", "/media/minh-họa.webp?size=large&crop=wide"),
        ("https://cdn.example/ảnh.webp?size=large", "https://cdn.example/ảnh.webp?size=large"),
        ("https://[2001:db8::1]:443/ảnh.webp", "https://[2001:db8::1]:443/ảnh.webp"),
        ("https://xn--strae-oqa.example/image.webp", "https://xn--strae-oqa.example/image.webp"),
        ("https://xn--fa-hia.example/image.webp", "https://xn--fa-hia.example/image.webp"),
    ],
)
def test_normalize_renderable_image_url_accepts_local_and_external_https(
    raw: str,
    expected: str,
):
    assert normalize_renderable_image_url(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        None,
        7,
        "",
        "   ",
        "relative/image.webp",
        "/image with-space.webp",
        "/image\twith-tab.webp",
        "/image\nwith-newline.webp",
        "/image\x1fcontrol.webp",
        "/image\x7fdel.webp",
        "/image\\backslash.webp",
        "/image.webp#fragment",
        "//cdn.example/image.webp",
        "///media/image.webp",
        "http://cdn.example/image.webp",
        "ftp://cdn.example/image.webp",
        "mailto:image@example.com",
        "https:///image.webp",
        "https://@cdn.example/image.webp",
        "https://:@cdn.example/image.webp",
        "https://%40cdn.example/image.webp",
        "https://user@cdn.example/image.webp",
        "https://user:secret@cdn.example/image.webp",
        "https://host^x/image.webp",
        "https://host|x/image.webp",
        "https://host<x/image.webp",
        "https://host>x/image.webp",
        "https://[v1.fe]/image.webp",
        "https://999.999.999.999/image.webp",
        "https://256.256.256.256/image.webp",
        "https://xn--/image.webp",
        "https://cdn.example:not-a-port/image.webp",
        "https://cdn.example:" + "9" * 4301 + "/image.webp",
        "https://[2001:db8::1/image.webp",
        "https://example.com：443/image.webp",
    ],
)
def test_normalize_renderable_image_url_rejects_unsafe_or_malformed_values(raw: object):
    assert normalize_renderable_image_url(raw) is None


def test_normalize_renderable_image_url_preserves_ip_authority_boundaries():
    assert normalize_renderable_image_url("https://192.168.1.1/image.webp") == (
        "https://192.168.1.1/image.webp"
    )
    assert normalize_renderable_image_url("https://192.168.001.1/image.webp") is None
    assert normalize_renderable_image_url("https://[2001:db8::1]:443/image.webp") == (
        "https://[2001:db8::1]:443/image.webp"
    )


def test_describe_entity_image_returns_the_exact_frozen_ai_editorial_contract():
    descriptor = describe_entity_image(
        "/img/entities/chua-phuoc-hau.webp",
        entity_name="Chùa Phước Hậu",
        index=2,
        disclosure=DISCLOSURE,
    )

    assert descriptor == ImageDescriptor(
        url="/img/entities/chua-phuoc-hau.webp",
        alt="Ảnh minh họa Chùa Phước Hậu (3)",
        source_class="ai-generated",
        source_kind="entity-editorial",
        disclosure_key="entity-ai",
        short_label=DISCLOSURE.entity_ai.short_label,
        full_disclosure=DISCLOSURE.entity_ai.full_disclosure,
        credit=None,
        width=None,
        height=None,
    )
    with pytest.raises(AttributeError):
        descriptor.url = "/changed.webp"  # type: ignore[misc]


def test_describe_entity_image_accepts_zero_based_index_and_formats_alt_one_based():
    descriptor = describe_entity_image(
        "/img/entities/first.webp",
        entity_name="Chùa Phước Hậu",
        index=0,
        disclosure=DISCLOSURE,
    )

    assert descriptor is not None
    assert descriptor.alt == "Ảnh minh họa Chùa Phước Hậu (1)"


@pytest.mark.parametrize("invalid_disclosure", [None, object()])
def test_descriptor_requires_exact_loaded_disclosure_even_for_empty_input(
    invalid_disclosure: object,
):
    with pytest.raises(TypeError, match="disclosure must be LoadedAiDisclosure"):
        describe_entity_image(
            None,
            entity_name="Valid name",
            index=1,
            disclosure=invalid_disclosure,
        )
    with pytest.raises(TypeError, match="disclosure must be LoadedAiDisclosure"):
        describe_entity_images(
            {"name": "Valid name", "images": []},
            disclosure=invalid_disclosure,
        )


@pytest.mark.parametrize(
    "entity",
    [
        None,
        "not-an-entity",
        {"name": None, "images": ["/one.webp"]},
        {"name": "", "images": ["/one.webp"]},
        {"name": "   ", "images": ["/one.webp"]},
        {"name": "Entity", "images": "/one.webp"},
        {"name": "Entity", "images": {"url": "/one.webp"}},
        {"name": "Entity", "images": iter(["/one.webp"])},
    ],
)
def test_describe_entity_images_does_not_iterate_malformed_names_or_collections(
    entity: object,
):
    assert describe_entity_images(entity, disclosure=DISCLOSURE) == ()


def test_describe_entity_images_preserves_source_positions_and_skips_invalid_urls():
    descriptors = describe_entity_images(
        {
            "name": "Vườn trái cây",
            "images": [
                "/img/entities/one.webp",
                "https://cdn.example/two.webp",
                "/img/entities/three.webp",
            ],
        },
        disclosure=DISCLOSURE,
    )

    assert tuple(item.url for item in descriptors) == (
        "/img/entities/one.webp",
        "/img/entities/three.webp",
    )
    assert tuple(item.alt for item in descriptors) == (
        "Ảnh minh họa Vườn trái cây (1)",
        "Ảnh minh họa Vườn trái cây (3)",
    )


def _supplied_entity_descriptor(**overrides: object) -> dict[str, object]:
    descriptor: dict[str, object] = {
        "url": "/media/supplied.webp",
        "alt": "Vườn trái cây — ảnh minh họa đã phân loại",
        "source_class": "ai-generated",
        "source_kind": "entity-editorial",
        "disclosure_key": "entity-ai",
        "short_label": DISCLOSURE.entity_ai.short_label,
        "full_disclosure": DISCLOSURE.entity_ai.full_disclosure,
        "credit": None,
        "source_url": None,
        "width": None,
        "height": None,
    }
    descriptor.update(overrides)
    return descriptor


def test_describe_entity_images_prefers_supplied_canonical_descriptors():
    supplied = _supplied_entity_descriptor()
    descriptors = describe_entity_images(
        {
            "name": "Vườn trái cây",
            "images": ["/legacy.webp"],
            "image_descriptor": supplied,
        },
        disclosure=DISCLOSURE,
    )

    assert descriptors == (ImageDescriptor(**supplied),)


def test_describe_entity_images_accepts_structured_lists_and_https_urls():
    supplied = _supplied_entity_descriptor(url="https://cdn.example/supplied.webp")
    descriptors = describe_entity_images(
        {"name": "Vườn trái cây", "image_descriptors": [supplied]},
        disclosure=DISCLOSURE,
    )

    assert descriptors == (ImageDescriptor(**supplied),)


def test_describe_entity_images_allows_an_explicit_canonical_placeholder():
    supplied = {
        "url": None,
        "alt": "Vườn trái cây — chưa có ảnh riêng",
        "source_class": "placeholder",
        "source_kind": "generated-placeholder",
        "disclosure_key": "entity-placeholder",
        "short_label": DISCLOSURE.placeholder.short_label,
        "full_disclosure": DISCLOSURE.placeholder.full_disclosure,
        "credit": None,
        "source_url": None,
        "width": None,
        "height": None,
    }

    descriptors = describe_entity_images(
        {"name": "Vườn trái cây", "image_descriptor": supplied},
        disclosure=DISCLOSURE,
    )

    assert descriptors == (ImageDescriptor(**supplied),)


def test_describe_entity_images_suppresses_ugc_without_relabeling_it_as_ai():
    supplied = asdict(
        describe_review_image(
            "/img/review.jpg",
            entity_name="Vườn trái cây",
            credit="Lan",
            disclosure=DISCLOSURE,
        )
    )

    descriptors = describe_entity_images(
        {
            "name": "Vườn trái cây",
            "images": ["/img/entities/fallback.webp"],
            "image_descriptor": supplied,
        },
        disclosure=DISCLOSURE,
    )

    assert descriptors == ()


@pytest.mark.parametrize(
    "supplied",
    [
        _supplied_entity_descriptor(extra=True),
        _supplied_entity_descriptor(source_kind="review-ugc"),
        _supplied_entity_descriptor(full_disclosure="Ảnh thật."),
        _supplied_entity_descriptor(url="javascript:alert(1)"),
        _supplied_entity_descriptor(width=640, height=None),
    ],
)
def test_describe_entity_images_fails_closed_for_invalid_supplied_descriptors(
    supplied: dict[str, object],
):
    descriptors = describe_entity_images(
        {
            "name": "Vườn trái cây",
            "images": ["/legacy.webp"],
            "image_descriptors": [supplied],
        },
        disclosure=DISCLOSURE,
    )

    assert descriptors == ()


def test_entity_and_review_images_have_distinct_source_classes():
    entity = describe_entity_image(
        "/img/entities/entity.webp",
        entity_name="Chùa Vàm Ray",
        index=0,
        disclosure=DISCLOSURE,
    )
    review = describe_review_image(
        "/img/review.jpg",
        entity_name="Chùa Vàm Ray",
        credit="Lan",
        disclosure=DISCLOSURE,
    )

    assert entity is not None
    assert review is not None
    assert entity.source_class == "ai-generated"
    assert entity.source_kind == "entity-editorial"
    assert review == ImageDescriptor(
        url="/img/review.jpg",
        alt="Chùa Vàm Ray: ảnh đánh giá",
        source_class="user-uploaded",
        source_kind="review-ugc",
        disclosure_key="ugc-photo",
        short_label=DISCLOSURE.ugc_photo.short_label,
        full_disclosure=DISCLOSURE.ugc_photo.full_disclosure,
        credit="Lan",
        width=None,
        height=None,
    )


@pytest.mark.parametrize("credit", [None, "", "   ", 7, object()])
def test_review_image_keeps_valid_image_when_author_credit_is_blank_or_non_string(
    credit: object,
):
    descriptor = describe_review_image(
        "/img/review.jpg",
        entity_name="Chùa Vàm Ray",
        credit=credit,
        disclosure=DISCLOSURE,
    )

    assert descriptor is not None
    assert descriptor.url == "/img/review.jpg"
    assert descriptor.credit is None


def _valid_api_descriptor(**overrides: object) -> dict[str, object]:
    descriptor = describe_review_image(
        "/img/review.jpg",
        entity_name="Chùa Vàm Ray",
        credit="Lan",
        disclosure=DISCLOSURE,
    )
    assert descriptor is not None
    value = asdict(descriptor)
    value.update(overrides)
    return value


@pytest.mark.parametrize(
    "overrides",
    [
        {"extra": True},
        {"source_kind": "entity-editorial"},
        {
            "short_label": DISCLOSURE.entity_ai.short_label,
            "full_disclosure": DISCLOSURE.entity_ai.full_disclosure,
        },
        {"alt": " "},
        {"credit": " "},
        {"width": 640.5, "height": 480},
        {"width": 640, "height": None},
        {"url": "http://cdn.example/review.jpg"},
    ],
)
def test_gallery_image_response_rejects_noncanonical_descriptors(
    overrides: dict[str, object],
):
    with pytest.raises(ValidationError):
        GalleryImageDescriptor.model_validate(_valid_api_descriptor(**overrides))


@pytest.mark.parametrize(
    "triple",
    [
        ("ai-generated", "entity-editorial", "entity-ai"),
        ("placeholder", "generated-placeholder", "entity-placeholder"),
        ("user-uploaded", "review-ugc", "ugc-photo"),
        ("user-uploaded", "post-ugc", "ugc-photo"),
    ],
)
def test_gallery_image_response_accepts_only_the_documented_source_triples(
    triple: tuple[str, str, str],
):
    source_class, source_kind, disclosure_key = triple
    if disclosure_key == "entity-ai":
        copy = DISCLOSURE.entity_ai
        url = "/img/entity.webp"
        credit = None
    elif disclosure_key == "entity-placeholder":
        copy = DISCLOSURE.placeholder
        url = None
        credit = None
    else:
        copy = DISCLOSURE.ugc_photo
        url = "/img/review.jpg"
        credit = "Lan"

    descriptor = GalleryImageDescriptor.model_validate({
        "url": url,
        "alt": "Mô tả ảnh",
        "source_class": source_class,
        "source_kind": source_kind,
        "disclosure_key": disclosure_key,
        "short_label": copy.short_label,
        "full_disclosure": copy.full_disclosure,
        "credit": credit,
        "width": 640,
        "height": 480,
    })

    assert descriptor.source_kind == source_kind


def test_gallery_response_is_exactly_an_images_object():
    response = GalleryResponse.model_validate({"images": [_valid_api_descriptor()]})
    assert response.model_dump() == {"images": [_valid_api_descriptor()]}

    with pytest.raises(ValidationError):
        GalleryResponse.model_validate({"images": [], "total": 0})


def test_gallery_helpers_keep_entity_images_before_review_images():
    import public_api

    images = public_api._gallery_editorial_images({
        "name": "Chùa Vàm Ray",
        "images": [
            "/img/entities/entity.webp",
            "https://cdn.example/entity.webp",
        ],
    })
    public_api._append_review_gallery_images(
        images,
        [{"images": '["/img/review.jpg"]', "display_name": "Lan"}],
        "Chùa Vàm Ray",
    )

    assert [image["source_kind"] for image in images] == [
        "entity-editorial",
        "review-ugc",
    ]
    assert GalleryResponse.model_validate({"images": images}).model_dump()["images"] == images


def test_public_editorial_helper_suppresses_explicit_ugc_descriptors():
    import public_api

    images = public_api._gallery_editorial_images({
        "name": "Chùa Vàm Ray",
        "image_descriptor": _valid_api_descriptor(),
        "images": ["/img/entities/fallback.webp"],
    })

    assert images == []


@pytest.mark.parametrize("display_name", [None, "", "   ", 7, object()])
def test_gallery_review_images_normalize_invalid_display_name_to_null_credit(
    display_name: object,
):
    import public_api

    images: list[dict] = []
    public_api._append_review_gallery_images(
        images,
        [{"images": ["/img/review.jpg"], "display_name": display_name}],
        "Chùa Vàm Ray",
    )

    assert len(images) == 1
    assert images[0]["url"] == "/img/review.jpg"
    assert images[0]["credit"] is None


def test_describe_entity_images_returns_rights_cleared_when_sourced_photo_evidence_valid():
    entity = {
        "name": "Cầu Mỹ Thuận",
        "images": ["/img/entities/cau-my-thuan.webp"],
        "attributes": {
            "is_verified_photo": True,
            "image_type": "documentary",
            "image_author": "Nguyễn An",
            "image_source": "Báo Vĩnh Long",
            "image_source_url": "https://baovinhlong.com.vn/du-lich/cau-my-thuan",
            "image_license": "CC BY 4.0",
            "permission_evidence": "Biên bản đồng ý cấp phép đăng tải lại",
        },
    }
    descriptors = describe_entity_images(entity, disclosure=DISCLOSURE)
    assert len(descriptors) == 1
    item = descriptors[0]
    assert item.source_class == "rights-cleared"
    assert item.source_kind == "documentary"
    assert item.disclosure_key == "entity-sourced-photo"
    assert item.short_label == DISCLOSURE.sourced_photo.short_label
    assert item.full_disclosure == DISCLOSURE.sourced_photo.full_disclosure
    assert item.credit == "Nguyễn An · Báo Vĩnh Long"
    assert item.source_url == "https://baovinhlong.com.vn/du-lich/cau-my-thuan"
    assert item.alt == "Ảnh tư liệu Cầu Mỹ Thuận"


@pytest.mark.parametrize(
    "missing_key",
    [
        "is_verified_photo",
        "image_source_url",
        "image_license",
        "permission_evidence",
        "image_author",
    ],
)
def test_describe_entity_images_fails_closed_to_ai_when_sourced_photo_evidence_incomplete(
    missing_key: str,
):
    attrs = {
        "is_verified_photo": True,
        "image_type": "documentary",
        "image_author": "Nguyễn An",
        "image_source": "Báo Vĩnh Long",
        "image_source_url": "https://baovinhlong.com.vn/du-lich/cau-my-thuan",
        "image_license": "CC BY 4.0",
        "permission_evidence": "Biên bản đồng ý cấp phép đăng tải lại",
    }
    attrs.pop(missing_key)
    descriptors = describe_entity_images(
        {
            "name": "Cầu Mỹ Thuận",
            "images": ["/img/entities/cau-my-thuan.webp"],
            "attributes": attrs,
        },
        disclosure=DISCLOSURE,
    )
    assert len(descriptors) == 1
    item = descriptors[0]
    assert item.source_class == "ai-generated"
    assert item.source_kind == "entity-editorial"
    assert item.disclosure_key == "entity-ai"
    assert item.credit is None
    assert item.source_url is None
