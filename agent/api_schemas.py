# -*- coding: utf-8 -*-
"""Pydantic response models cho public_api (SP3 W6.3).

Chiến lược AN TOÀN chống field-strip (đã verify thực nghiệm FastAPI):
- `response_model=StrictModel` mặc định LỌC BỎ field không khai → thiếu = vỡ FE.
- Base `ApiModel` đặt `extra="allow"` → FastAPI GIỮ NGUYÊN mọi field trả về
  (kể cả field không khai) → KHÔNG bao giờ strip → FE luôn nhận đủ.
- Mảng dùng `list` (untyped) → không validate item → không 500 do item mismatch.
- Field top-level khai `| None`/mặc định → validate nhẹ + document, gần như không 500.

Giá trị: OpenAPI document shape + validate nhẹ contract, mà TUYỆT ĐỐI không rủi ro
strip/500. Item-shape chi tiết đi qua nhờ extra="allow" (FE nhận nguyên).
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, StrictStr, field_validator, model_validator

if __package__:
    from .ai_disclosure import (
        CANONICAL_ENTITY_AI,
        CANONICAL_PLACEHOLDER,
        CANONICAL_UGC_PHOTO,
        CANONICAL_SOURCED_PHOTO,
    )
    from .image_descriptor import normalize_renderable_image_url
    from .media_provenance import is_public_provenance_url
else:
    from ai_disclosure import (
        CANONICAL_ENTITY_AI,
        CANONICAL_PLACEHOLDER,
        CANONICAL_UGC_PHOTO,
        CANONICAL_SOURCED_PHOTO,
    )
    from image_descriptor import normalize_renderable_image_url
    from media_provenance import is_public_provenance_url


class ApiModel(BaseModel):
    """Base: extra='allow' → không strip field trả về (an toàn FE)."""
    model_config = ConfigDict(extra="allow")


class CorrectionIntakeContract(BaseModel):
    """Shared value discriminator for correction intake payloads."""

    model_config = ConfigDict(extra="forbid")

    reported_value_known: StrictBool
    # Presence is part of the discriminator contract: unknown means explicit
    # null, while known means an actual non-blank current value.
    reported_value: object | None

    @model_validator(mode="after")
    def _validate_discriminator(self) -> "CorrectionIntakeContract":
        if not self.reported_value_known:
            if self.reported_value is not None:
                raise ValueError("reported_value must be null when current value is unknown")
            return self
        if (
            type(self.reported_value) is not str
            or not self.reported_value.strip()
            or len(self.reported_value) > 2000
        ):
            raise ValueError("reported value must be a non-blank string")
        return self


_GALLERY_COMBINATIONS = {
    ("ai-generated", "entity-editorial", "entity-ai"),
    ("placeholder", "generated-placeholder", "entity-placeholder"),
    ("user-uploaded", "review-ugc", "ugc-photo"),
    ("user-uploaded", "post-ugc", "ugc-photo"),
    *{("rights-cleared", image_type, "entity-sourced-photo") for image_type in ("documentary", "journalistic", "official", "press")},
}
_GALLERY_DISCLOSURES = {
    "entity-ai": CANONICAL_ENTITY_AI,
    "entity-placeholder": CANONICAL_PLACEHOLDER,
    "ugc-photo": CANONICAL_UGC_PHOTO,
    "entity-sourced-photo": CANONICAL_SOURCED_PHOTO,
}

def _validate_gallery_source(self: "GalleryImageDescriptor") -> None:
    combination = (self.source_class, self.source_kind, self.disclosure_key)
    if combination not in _GALLERY_COMBINATIONS:
        raise ValueError("image source combination is not allowed")
    canonical = _GALLERY_DISCLOSURES[self.disclosure_key]
    if self.short_label != canonical.short_label or self.full_disclosure != canonical.full_disclosure:
        raise ValueError("image disclosure copy is not canonical")

def _validate_gallery_provenance(self: "GalleryImageDescriptor") -> None:
    if self.source_class != "placeholder" and self.url is None:
        raise ValueError("non-placeholder image must have a URL")
    if self.source_class == "rights-cleared" and (not self.credit or not self.source_url):
        raise ValueError("rights-cleared image requires credit and source_url")
    if self.source_class == "rights-cleared" and not is_public_provenance_url(self.source_url):
        raise ValueError("rights-cleared image source_url must be public")
    if self.source_class != "rights-cleared" and self.source_url is not None:
        raise ValueError("only rights-cleared images may have source_url")
    if self.source_class not in {"rights-cleared", "user-uploaded"} and self.credit is not None:
        raise ValueError("AI and placeholder images cannot have credit")

def _validate_gallery_dimensions(self: "GalleryImageDescriptor") -> None:
    dimensions = (self.width, self.height)
    if (dimensions[0] is None) != (dimensions[1] is None) or any(d is not None and d <= 0 for d in dimensions):
        raise ValueError("image dimensions must be null together and positive")


class GalleryImageDescriptor(BaseModel):
    """Strict, disclosure-backed image descriptor returned by the gallery API."""

    model_config = ConfigDict(extra="forbid")

    url: StrictStr | None
    alt: StrictStr
    source_class: Literal["ai-generated", "placeholder", "user-uploaded", "rights-cleared"]
    source_kind: Literal[
        "entity-editorial",
        "generated-placeholder",
        "review-ugc",
        "post-ugc",
        "documentary",
        "journalistic",
        "official",
        "press",
    ]
    disclosure_key: Literal["entity-ai", "entity-placeholder", "ugc-photo", "entity-sourced-photo"]
    short_label: StrictStr | None
    full_disclosure: StrictStr
    credit: StrictStr | None
    source_url: StrictStr | None = None
    width: StrictInt | None
    height: StrictInt | None

    @field_validator("url", mode="before")
    @classmethod
    def _validate_url(cls, value: object) -> object:
        if value is None:
            return None
        normalized = normalize_renderable_image_url(value)
        if normalized is None:
            raise ValueError("image URL is not renderable")
        return normalized

    @field_validator("alt", "full_disclosure", mode="after")
    @classmethod
    def _require_non_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("image text must be non-blank")
        return value

    @field_validator("short_label", "credit", mode="after")
    @classmethod
    def _require_non_blank_optional_text(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("image optional text must be non-blank")
        return value

    @model_validator(mode="after")
    def _validate_invariants(self) -> "GalleryImageDescriptor":
        _validate_gallery_source(self)
        _validate_gallery_provenance(self)
        _validate_gallery_dimensions(self)
        return self


class GalleryResponse(BaseModel):
    """Exact gallery envelope; no legacy top-level fields are permitted."""

    model_config = ConfigDict(extra="forbid")

    images: list[GalleryImageDescriptor]


# ── list / catalog endpoints ─────────────────────────────────────────
class EntityTypesResponse(ApiModel):
    types: list = []
    total: int | None = None


class AreasResponse(ApiModel):
    areas: list = []
    total_places: int | None = None


class EntityListResponse(ApiModel):
    entities: list = []
    total: int | None = None
    offset: int = 0
    limit: int | None = None
    truncated: bool = False
    ranking_version: str | None = None
    facets: dict | None = None


class FeaturedResponse(ApiModel):
    featured: list = []


class EventsResponse(ApiModel):
    events: list = []
    total: int | None = None


class CollectionsResponse(ApiModel):
    collections: list = []


# ── map / discovery endpoints ────────────────────────────────────────
class EntityMapResponse(ApiModel):
    entities: list = []
    total: int | None = None
    bbox: dict | None = None


class TrendingResponse(ApiModel):
    entities: list = []
    total: int | None = None
    period_days: int | None = None


class CompareResponse(ApiModel):
    entities: list = []
    count: int | None = None


class PopularResponse(ApiModel):
    entities: list = []
    entity_type: str | None = None
    area: str | None = None


class AutocompleteResponse(ApiModel):
    suggestions: list = []
    total: int | None = None
    offset: int = 0
    limit: int | None = None
    truncated: bool = False
    ranking_version: str | None = None


# ── search (đa mảng) ─────────────────────────────────────────────────
class SearchResponse(ApiModel):
    q: str | None = None
    entities: list = []
    posts: list = []
    users: list = []
    results: list = []
    suggestions: list = []
    total: int | None = None
    offset: int = 0
    limit: int | None = None
    truncated: bool = False
    ranking_version: str | None = None


class CaseStatusResponse(BaseModel):
    """Public correction status projection consumed by the Nuxt client.

    Nested item projections intentionally remain open dictionaries: their
    domain vocabulary is owned by the correction-case contract, while this
    model pins the complete public top-level envelope in generated OpenAPI.
    """

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    public_reference: StrictStr = Field(alias="publicReference")
    received_at: StrictStr = Field(alias="receivedAt")
    current_step: StrictStr = Field(alias="currentStep")
    waiting_for: StrictStr | None = Field(alias="waitingFor")
    next_action: StrictStr = Field(alias="nextAction")
    next_update_at: StrictStr = Field(alias="nextUpdateAt")
    promise_health: Literal["on_track", "at_risk", "breached", "recovery"] = Field(alias="promiseHealth")
    item_decisions: list[dict] = Field(alias="itemDecisions")
    item_publication_states: list[dict] = Field(alias="itemPublicationStates")
    review_path: StrictStr = Field(alias="reviewPath")
    current_revision: StrictInt = Field(alias="currentRevision", ge=1)


# ── batch-2: endpoint shape phức tạp (đo bằng cách gọi endpoint thật) ──
class HomepageResponse(ApiModel):
    seasonal: list = []
    experiences: list = []
    products: list = []
    top_dishes: list = []
    stays: list = []
    stays_total: int | None = None
    hero_showcase: dict | None = None
    trending: list = []
    itineraries: list = []
    upcoming_events: list = []
    stats: dict | None = None
    area_counts: dict | None = None
    month: int | None = None
    seasonal_tagline: str | None = None
    product_lead: dict | None = None
    products_total: int | None = None


class IndexPolicyDecisionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["entity", "ward", "itinerary"]
    indexable: bool
    reasons: list[str]
    policy_fingerprint: str
    policy_revision: str


class EntityDetailResponse(ApiModel):
    # CHỈ khai scalar chắc-chắn-kiểu (id/type/name/summary/description luôn str|None).
    # KHÔNG khai field container biến-kiểu theo entity-type (source có thể str/list/
    # dict; images/relationships/attributes/quality...) → để extra="allow" mang qua
    # NGUYÊN KIỂU, tránh 500 ResponseValidation. ~30 field còn lại đi qua an toàn.
    id: str | None = None
    type: str | None = None
    name: str | None = None
    summary: str | None = None
    description: str | None = None
    relationship_total: int | None = None
    index_policy: IndexPolicyDecisionResponse


class StatsResponse(ApiModel):
    entities: int | None = None
    places: int | None = None
    relationships: int | None = None
    itineraries: int | None = None
    feedback_entries: int | None = None
    query_log_entries: int | None = None


class SiteSettingsResponse(ApiModel):
    """Map key→value động — extra='allow' mang toàn bộ setting qua."""


class TransparencyResponse(ApiModel):
    platform: str | None = None
    legal_entity: str | None = None
    contact_email: str | None = None
    content_policy: dict | None = None
    data_practices: dict | None = None
    nd147_compliance: dict | None = None


class MapPin(ApiModel):
    """1 pin bản đồ — /map-pins trả list[MapPin]; extra='allow' mang id/lat/lng/..."""
