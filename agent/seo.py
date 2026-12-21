"""
vinhlong360 SEO endpoints: JSON-LD, media/index sitemaps, robots.txt.

PostgreSQL is the production source of truth. Helpers are intentionally
defensive so older coordinate/source shapes do not break structured data
endpoints, and local development can still fall back to web/data.json.
"""

from __future__ import annotations

import html as _html
import json
import logging
import re
from ocop import ocop_display_label, ocop_tier
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlparse
from xml.sax.saxutils import escape as xml_escape

logger = logging.getLogger(__name__)

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

if __package__:
    from .ai_disclosure import LoadedAiDisclosure, load_ai_disclosure
    from .image_descriptor import ImageDescriptor, describe_entity_images
    from .index_policy import decide_entity
    from .launch_evidence import PolicyEvidence, current_policy_evidence
    from .media_policy import is_existing_entity_image_url, is_renderable_entity_descriptor
    from .province_config import load_province_config
else:
    from ai_disclosure import LoadedAiDisclosure, load_ai_disclosure
    from image_descriptor import ImageDescriptor, describe_entity_images
    from index_policy import decide_entity
    from launch_evidence import PolicyEvidence, current_policy_evidence
    from media_policy import is_existing_entity_image_url, is_renderable_entity_descriptor
    from province_config import load_province_config

router = APIRouter()
_PROVINCE = load_province_config()

DATA_PATH = Path(__file__).parent.parent / "web" / "data.json"
SITE = _PROVINCE.site_url
_OWN_HOSTS = (_PROVINCE.domain.lower(), f"www.{_PROVINCE.domain.lower()}")
AGGREGATE_RATING_MIN_COUNT = 3
_JSONLD_DISCLOSURE = load_ai_disclosure()

AREA_NAMES = dict(_PROVINCE.area_names)
ITINERARY_AREA_NAMES = dict(_PROVINCE.itinerary_area_names)

# Tiền tố đơn vị hành chính cấp xã/phường (§1.6 CLAUDE.md). Giữ khớp với
# PREFIX_PATTERN / PREFIX_LEVEL trong web-nuxt/utils/adminUnit.ts.
_ADMIN_UNIT_PREFIX_RE = re.compile(r"^(Phường|Xã|Tỉnh)\s+(.+)$", re.IGNORECASE)
_ADMIN_UNIT_PREFIX_LEVEL = {
    "phường": "phuong",
    "xã": "xa",
    "tỉnh": "tinh",
}
_SAFE_DATE_EXACT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SAFE_DATE_PREFIX_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})[T ]")
_NON_DIGIT_RE = re.compile(r"[^0-9]")
_DURATION_PATTERNS = (
    (re.compile(r"(\d+)\s*ngày\s*(\d+)\s*đêm"), lambda m: f"P{m.group(1)}D"),
    (re.compile(r"(\d+)\s*giờ\s*(\d+)\s*phút"), lambda m: f"PT{m.group(1)}H{m.group(2)}M"),
    (re.compile(r"(\d+)\s*ngày"), lambda m: f"P{m.group(1)}D"),
    (re.compile(r"(\d+)\s*giờ"), lambda m: f"PT{m.group(1)}H"),
    (re.compile(r"(\d+)\s*đêm"), lambda m: f"P{int(m.group(1)) + 1}D"),
    (re.compile(r"(\d+)\s*phút"), lambda m: f"PT{m.group(1)}M"),
)

TYPE_SCHEMA = {
    "accommodation": "LodgingBusiness",
    "attraction": "TouristAttraction",
    "cafe": "CafeOrCoffeeShop",
    "craft_village": "LocalBusiness",
    "dish": "Recipe",
    "drink": "Product",
    "economy": "LocalBusiness",
    "event": "Event",
    "experience": "TouristAttraction",
    "facility": "CivicStructure",
    "history": "LandmarksOrHistoricalBuildings",
    "itinerary": "TouristTrip",
    "nature": "TouristAttraction",
    "organization": "Organization",
    "person": "Person",
    "place": "Place",
    "product": "Product",
    "restaurant": "Restaurant",
    "artisan": "LocalBusiness",
    "craft": "LocalBusiness",
    "market": "LocalBusiness",
    "festival": "Event",
}

# Maps entity type -> existing catalog/list route used as the breadcrumb's
# "type" tier. Kept in sync with web-nuxt/pages/dia-diem/[id].vue TYPE_BREADCRUMB
# so on-page and JSON-LD breadcrumbs point to the same real routes.
TYPE_BREADCRUMB_PATH = {
    "product": "/san-pham",
    "experience": "/du-lich",
    "attraction": "/du-lich",
    "nature": "/du-lich",
    "history": "/du-lich",
    "dish": "/du-lich",
    "restaurant": "/am-thuc",
    "cafe": "/am-thuc",
    "drink": "/san-pham",
    "craft_village": "/du-lich",
    "accommodation": "/luu-tru",
    "event": "/le-hoi",
    "organization": "/danh-ba",
    "facility": "/danh-ba",
    "person": "/du-lich",
    "place": "/xa-phuong",
}

TYPE_BREADCRUMB_LABEL = {
    "product": "Sản phẩm",
    "experience": "Du lịch",
    "attraction": "Du lịch",
    "nature": "Du lịch",
    "history": "Du lịch",
    "dish": "Du lịch",
    "restaurant": "Ẩm thực",
    "cafe": "Ẩm thực",
    "drink": "Sản phẩm",
    "craft_village": "Du lịch",
    "accommodation": "Lưu trú",
    "event": "Lễ hội",
    "organization": "Danh bạ",
    "facility": "Danh bạ",
    "person": "Du lịch",
    "place": "Xã phường",
}

# Catalog collections served as ItemList JSON-LD. Each maps a public route to
# the set of entity types it lists, plus SEO/GEO name + description. Pages exist
# at web-nuxt/pages/{du-lich,ocop,san-pham,luu-tru,le-hoi}.vue.
def _build_collections() -> dict[str, dict[str, Any]]:
    pname = _PROVINCE.province_name
    legacy_csv = ", ".join(_PROVINCE.legacy_province_names)
    merged_note = (
        f" (gồm vùng {legacy_csv} trước {_PROVINCE.merged_date})"
        if legacy_csv
        else ""
    )
    area_count = len(_PROVINCE.areas)
    return {
        "du-lich": {
            "types": {"experience", "attraction", "nature", "craft_village", "history", "dish"},
            "name": f"Du lịch: trải nghiệm {pname}",
            "description": (
                f"Khám phá điểm tham quan, trải nghiệm, vườn cây trái, làng nghề và "
                f"di tích trên toàn tỉnh {pname}{merged_note}."
            ),
        },
        "ocop": {
            "types": {"product", "dish"},
            "name": "Sản phẩm OCOP: mỗi xã một sản phẩm",
            "description": (
                f"Sản phẩm OCOP chất lượng cao từ {area_count} khu vực: đặc sản, thủ công mỹ nghệ, "
                "ẩm thực địa phương."
            ),
            "require_attr": "ocop",
        },
        "san-pham": {
            "types": {"product", "dish", "drink"},
            "name": "Đặc sản và sản phẩm địa phương",
            "description": (
                f"Các sản phẩm đặc trưng của {pname}: đặc sản, thủ công mỹ "
                "nghệ, ẩm thực và đồ uống địa phương."
            ),
        },
        "luu-tru": {
            "types": {"accommodation"},
            "name": "Lưu trú và nơi ở",
            "description": f"Khách sạn, homestay, resort, nhà vườn lưu trú trên toàn tỉnh {pname}{merged_note}.",
        },
        "am-thuc": {
            "types": {"dish", "restaurant", "cafe", "product"},
            "name": f"Ẩm thực và đặc sản {pname}",
            "description": (
                f"Món ngon địa phương, quán ăn tiêu biểu và đặc sản vùng miền trên toàn tỉnh {pname}{merged_note}."
            ),
        },
        "le-hoi": {
            "types": {"event"},
            "name": "Lễ hội và sự kiện",
            "description": "Lễ hội truyền thống, sự kiện cộng đồng, ngày hội đặc sắc quanh năm.",
        },
    }


COLLECTIONS: dict[str, dict[str, Any]] = _build_collections()

_EMPTY_DATA: dict[str, Any] = {"entities": [], "relationships": [], "itineraries": []}

_data: dict[str, Any] | None = None
_data_mtime_ns: int | None = None
_by_id_cache: dict[str, dict[str, Any]] | None = None
_by_id_cache_key: int | None = None


def _load() -> dict[str, Any]:
    global _data, _data_mtime_ns, _by_id_cache, _by_id_cache_key
    if _data is not None and _data_mtime_ns is None:
        _data.setdefault("entities", [])
        _data.setdefault("relationships", [])
        _data.setdefault("itineraries", [])
        return _data
    try:
        mtime_ns = DATA_PATH.stat().st_mtime_ns
    except FileNotFoundError:
        return _EMPTY_DATA
    if _data is None or _data_mtime_ns != mtime_ns:
        try:
            _data = json.loads(DATA_PATH.read_text(encoding="utf-8-sig"))
        except (json.JSONDecodeError, OSError):
            return _EMPTY_DATA
        _data.setdefault("entities", [])
        _data.setdefault("relationships", [])
        _data.setdefault("itineraries", [])
        _data_mtime_ns = mtime_ns
        _by_id_cache = None
        _by_id_cache_key = None
    return _data


# Audit vòng 2 fix #7: _load_db_data chạy trên MỖI request /seo/jsonld (trang detail
# SSR await nó mọi pageview) — query cả 1780 entity + rels + itins mỗi lần. Cache
# Snapshot TTL 300s; structured SEO data does not need real-time reads.
_db_snapshot: dict[str, Any] | None = None
_db_snapshot_ts: float = 0.0
_db_snapshot_lock = threading.Lock()
_DB_SNAPSHOT_TTL = 300.0


def _snapshot_from_knowledge_memory(db_obj: Any) -> dict[str, Any] | None:
    """Reuse in-memory DB-backed knowledge state when database.db is not monkeypatched."""
    try:
        from database import Database
        import knowledge
        if (
            isinstance(db_obj, Database)
            and getattr(knowledge, "_data_source", None) == "db"
            and getattr(knowledge, "_entities", None)
        ):
            return {
                "entities": list(knowledge._entities.values()),
                "relationships": list(getattr(knowledge, "_relationships", None) or []),
                "itineraries": list((getattr(knowledge, "_itineraries", None) or {}).values()),
            }
    except Exception:
        pass
    return None


def _load_db_data() -> dict[str, Any] | None:
    """Load SEO data from the DB in the same rough shape as web/data.json."""
    global _db_snapshot, _db_snapshot_ts
    now = time.time()
    if _db_snapshot is not None and (now - _db_snapshot_ts) < _DB_SNAPSHOT_TTL:
        return _db_snapshot
    with _db_snapshot_lock:
        now = time.time()
        if _db_snapshot is not None and (now - _db_snapshot_ts) < _DB_SNAPSHOT_TTL:
            return _db_snapshot
        try:
            from database import db
            snapshot = _snapshot_from_knowledge_memory(db)
            if snapshot is None:
                entities = db.all_entities()
                if not entities:
                    return None
                snapshot = {
                    "entities": entities,
                    "relationships": db.all_relationships(),
                    "itineraries": db.all_itineraries(),
                }
            _db_snapshot = snapshot
            _db_snapshot_ts = time.time()
            return snapshot
        except Exception:  # noqa: BLE001 - JSON fallback remains useful in dev
            logger.debug("SEO DB load failed; falling back to data.json", exc_info=True)
            return None

def invalidate_db_snapshot() -> None:
    """Clear the cached DB snapshot so SEO/JSON-LD endpoints reflect entity mutations immediately."""
    global _db_snapshot, _db_snapshot_ts, _by_id_cache, _by_id_cache_key, _rel_adj_cache, _rel_adj_cache_key
    with _db_snapshot_lock:
        _db_snapshot = None
        _db_snapshot_ts = 0.0
        _by_id_cache = None
        _by_id_cache_key = None
        _rel_adj_cache = None
        _rel_adj_cache_key = None


def _load_seo_data() -> dict[str, Any]:
    return _load_db_data() or _load()

_by_id_lock = threading.Lock()


def _by_id(data: dict[str, Any] | None = None) -> dict[str, dict[str, Any]]:
    global _by_id_cache, _by_id_cache_key
    data = data or _load_seo_data()
    data_key = id(data)
    if _by_id_cache is None or _by_id_cache_key != data_key:
        with _by_id_lock:
            if _by_id_cache is None or _by_id_cache_key != data_key:
                _by_id_cache = {str(e.get("id")): e for e in data["entities"] if isinstance(e, dict) and e.get("id")}
                _by_id_cache_key = data_key
    return _by_id_cache


def _is_valid_url(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _is_external_url(url: Any) -> bool:
    """Valid http(s) URL that is NOT our own site (self-citation is not a source)."""
    if not isinstance(url, str) or not url.strip():
        return False
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return False
    return (parsed.hostname or "").lower() not in _OWN_HOSTS


def _source_info(entity: dict[str, Any]) -> tuple[str | None, str | None]:
    source = entity.get("source")
    if isinstance(source, list):  # source stored as a list of {title,url,maps}; use the first
        source = source[0] if source else None
    if isinstance(source, str):
        return (source, source if _is_external_url(source) else None)
    if isinstance(source, dict):
        url = source.get("url")
        maps_url = source.get("maps")
        title = source.get("title") or source.get("name") or None
        ext_url = url if _is_external_url(url) else (maps_url if _is_external_url(maps_url) else None)
        return (title, ext_url)
    return (None, None)


def parse_coordinates(value: Any) -> tuple[float, float] | None:
    for _ in range(3):
        if not isinstance(value, str):
            break
        try:
            value = json.loads(value)
        except (json.JSONDecodeError, ValueError, TypeError):
            return None
    if isinstance(value, dict):
        value = [value.get("lat", value.get("latitude")), value.get("lng", value.get("lon", value.get("longitude")))]
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        return None
    try:
        lat = float(value[0])
        lng = float(value[1])
    except (TypeError, ValueError):
        return None
    if abs(lat) <= 90 and abs(lng) <= 180:
        return (lat, lng)
    if abs(lng) <= 90 and abs(lat) <= 180:
        return (lng, lat)
    return None


def _entity_area(entity: dict[str, Any], by_id: dict[str, dict[str, Any]]) -> str | None:
    area = entity.get("area")
    if area:
        return str(area)
    place_id = entity.get("placeId")
    place = by_id.get(str(place_id)) if place_id else None
    if place and place.get("area"):
        return str(place["area"])
    return None


def _entity_url(entity_id: str) -> str:
    return f"{SITE}/dia-diem/{quote(entity_id, safe='-_~')}"


def _itinerary_url(itinerary_id: str) -> str:
    return f"{SITE}/lich-trinh/{quote(itinerary_id, safe='-_~')}"


def _safe_date(value: Any, fallback: str | None = None) -> str | None:
    if not isinstance(value, str):
        return fallback
    text = value.strip()
    if _SAFE_DATE_EXACT_RE.match(text):
        return text
    m = _SAFE_DATE_PREFIX_RE.match(text)
    if m:
        return m.group(1)
    return fallback


def _same_as_source_maps(entity: dict[str, Any], values: list[str]) -> None:
    source = entity.get("source")
    if isinstance(source, list):
        source = source[0] if source else None
    if isinstance(source, dict):
        maps_url = source.get("maps")
        if _is_valid_url(maps_url) and str(maps_url) not in values:
            values.append(str(maps_url))


def _same_as_socials(attrs: dict[str, Any], values: list[str]) -> None:
    for key in ("facebook", "zalo_url"):
        social = attrs.get(key) if attrs else None
        if _is_valid_url(social) and str(social) not in values:
            values.append(str(social))


def _same_as_values(entity: dict[str, Any]) -> list[str]:
    values: list[str] = []
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    website = attrs.get("website") if attrs else None
    if _is_valid_url(website):
        values.append(str(website))
    _title, source_url = _source_info(entity)
    if source_url and source_url not in values:
        values.append(source_url)
    _same_as_source_maps(entity, values)
    _same_as_socials(attrs, values)
    return values


def _image_url(value: Any) -> str | None:
    if isinstance(value, str) and value.startswith("http"):
        return value
    if isinstance(value, dict):
        url = value.get("url") or value.get("src") or value.get("contentUrl")
        if isinstance(url, str) and url.startswith("http"):
            return url
    return None

def _build_image_objects(
    images: Any, entity_name: str, attrs: dict[str, Any]
) -> list[dict[str, Any]]:
    """Legacy raw media lists cannot establish image provenance by themselves.

    Cụm ghi-công/cấp-phép ảnh từng sống dưới hàm này (LICENSE_URL_ALIASES,
    _normalise_license_url, _image_credit_direct, _image_credit_for_url) đã gỡ
    2026-08-30: danh sách URL thô không đủ chứng minh tác giả/quyền sử dụng nên
    hàm này vẫn trả [] vô điều kiện. Metadata ảnh tư liệu hợp lệ được xử lý ở
    `_enrich_image_license_fields`; đừng dựng lại bảng alias giấy phép suy đoán.
    """
    del images, entity_name, attrs
    return []


def _valid_jsonld_descriptor_dimensions(width: object, height: object) -> bool:
    if width is None and height is None:
        return True
    return (
        type(width) is int
        and width > 0
        and type(height) is int
        and height > 0
    )


def _is_sourced_jsonld_image_identity(
    descriptor: ImageDescriptor,
    disclosure: LoadedAiDisclosure,
) -> bool:
    copy = disclosure.sourced_photo
    return (
        descriptor.short_label == copy.short_label
        and descriptor.full_disclosure == copy.full_disclosure
        and type(descriptor.credit) is str
        and bool(descriptor.credit.strip())
        and type(descriptor.source_url) is str
        and bool(descriptor.source_url.strip())
    )


def _is_jsonld_entity_image_identity(
    descriptor: object,
    disclosure: LoadedAiDisclosure,
) -> bool:
    if type(descriptor) is not ImageDescriptor:
        return False
    if type(descriptor.url) is not str or type(descriptor.alt) is not str:
        return False
    if not descriptor.alt.strip() or not is_renderable_entity_descriptor(vars(descriptor)):
        return False
    if descriptor.source_class == "rights-cleared":
        return _is_sourced_jsonld_image_identity(descriptor, disclosure)
    copy = disclosure.entity_ai
    return (
        descriptor.short_label == copy.short_label
        and descriptor.full_disclosure == copy.full_disclosure
        and descriptor.credit is None
    )


def _is_jsonld_entity_image_descriptor(
    descriptor: object,
    disclosure: LoadedAiDisclosure,
) -> bool:
    if type(descriptor) is not ImageDescriptor:
        return False
    return _is_jsonld_entity_image_identity(descriptor, disclosure) and _valid_jsonld_descriptor_dimensions(
        descriptor.width,
        descriptor.height,
    )


def _enrich_image_license_fields(
    obj: dict[str, Any],
    attrs: dict[str, Any],
    entity_name: str,
) -> None:
    if not (
        attrs.get("is_verified_photo") is True
        and attrs.get("image_type") == "documentary"
        and attrs.get("image_author")
    ):
        return
    author = str(attrs["image_author"]).strip()
    source = str(attrs.get("image_source") or "").strip()
    credit = f"{author} · {source}" if source else author
    obj["caption"] = f"Ảnh: {credit}"
    obj["description"] = f"{entity_name}, ảnh tư liệu: {credit}"
    obj["creator"] = {"@type": "Person", "name": author}
    obj["creditText"] = credit
    obj["copyrightNotice"] = f"Ảnh tư liệu báo chí: {credit}"
    obj["license"] = f"{SITE}/dieu-khoan-su-dung"
    obj["acquireLicensePage"] = f"{SITE}/lien-he"


def _build_descriptor_image_objects(
    entity: dict[str, Any],
    attrs: dict[str, Any],
) -> list[dict[str, Any]]:
    entity_name = str(entity.get("name") or entity.get("id") or "")
    out: list[dict[str, Any]] = []
    descriptors = [
        d for d in describe_entity_images(entity, disclosure=_JSONLD_DISCLOSURE)
        if is_existing_entity_image_url(d.url)
    ]
    for index, descriptor in enumerate(descriptors):
        if not _is_jsonld_entity_image_descriptor(descriptor, _JSONLD_DISCLOSURE):
            continue
        img_url = (
            f"{SITE}{descriptor.url}"
            if descriptor.url.startswith("/")
            else _image_url(descriptor.url)
        )
        if img_url is None:
            continue
        obj = _image_object(
            img_url,
            entity_name,
            index,
            {},
            descriptor=descriptor,
        )
        _enrich_image_license_fields(obj, attrs, entity_name)
        out.append({key: value for key, value in obj.items() if value not in (None, "", [], {})})
    return out


def _image_object(img_url: str, entity_name: str, idx: int,
                  credit_meta: dict[str, Any], *,
                  descriptor: ImageDescriptor | None = None) -> dict[str, Any]:
    del credit_meta
    obj: dict[str, Any] = {
        "@type": "ImageObject",
        "url": img_url,
        "contentUrl": img_url,
        "name": f"{entity_name} — {idx + 1}" if entity_name else None,
    }
    if descriptor is not None:
        obj["caption"] = descriptor.full_disclosure
        obj["description"] = f"{descriptor.alt} — {descriptor.full_disclosure}"
    return obj


def _admin_unit_label(place_name: Any, level: Any = None) -> str:
    """'Phường An Hội' → 'P. An Hội'; 'Xã Long Hòa' → 'Xã Long Hòa';
    'Tỉnh Vĩnh Long' → 'Vĩnh Long'.

    Mirror của `adminUnitLabel` trong web-nuxt/utils/adminUnit.ts — hai đầu phải
    ra cùng một chuỗi, nếu không HTML và structured data lại lệch nhau.
    Tên không nhận diện được → giữ nguyên văn (không bao giờ trả chuỗi rỗng cho
    một tên có thật). `level` tường minh thắng tiền tố suy từ tên.
    """
    raw = " ".join(str(place_name or "").split())
    if not raw:
        return ""

    matched = _ADMIN_UNIT_PREFIX_RE.match(raw)
    bare = (matched.group(2).strip() if matched else "") or raw
    inferred = _ADMIN_UNIT_PREFIX_LEVEL.get(matched.group(1).lower()) if matched else None
    resolved = str(level or "").strip() or inferred

    if resolved == "phuong":
        return f"P. {bare}"
    if resolved == "xa":
        return f"Xã {bare}"
    if resolved == "tinh":
        return bare
    return raw


def _admin_unit_source(
    entity: dict[str, Any],
    by_id: dict[str, dict[str, Any]],
    place_id: str,
) -> tuple[Any, Any]:
    """(tên, cấp) để dựng nhãn — ưu tiên entity place tra được, sau đó payload đã enrich.

    Tách khỏi ``_admin_unit_crumb`` cho cổng R20.8. Hai nguồn tồn tại vì API công
    khai (``_enrich_entity_place``) chỉ gắn ``place_name``/``place_level`` chứ không
    gắn cả entity place, còn đường build tĩnh thì tra thẳng từ ``by_id``.
    """
    place = by_id.get(place_id) if place_id else None
    if place:
        return place.get("name"), place.get("level")
    return entity.get("place_name"), entity.get("place_level")


EXTERNAL_GATEWAY_PLACE_IDS: frozenset[str] = frozenset({"gateway-hcm"})


def _admin_unit_crumb(
    entity: dict[str, Any],
    by_id: dict[str, dict[str, Any]],
) -> dict[str, Any] | None:
    """Mắt xích ĐƠN VỊ HÀNH CHÍNH (xã/phường) của một entity nội dung.

    Mirror của `adminUnitCrumb` trong web-nuxt/utils/adminUnit.ts:

    - entity `type=place` → None: nó ĐÃ LÀ đơn vị hành chính, không đội một đơn
      vị khác lên chính nó. Guard bắt buộc vì 39/125 place trong dữ liệu có
      `placeId` ≠ `id` (32 trỏ nhầm `p-long-chau`).
    - `placeId` thuộc `EXTERNAL_GATEWAY_PLACE_IDS` (ví dụ `gateway-hcm`) → None:
      điểm đầu mối giao thông liên vùng ngoại tỉnh không thuộc 124 xã/phường.
    - `placeId` trỏ về chính nó → None (cùng lý do).
    - thiếu `placeId`, hoặc `placeId` trỏ tới id không tồn tại → None = BỎ HẲN
      mắt xích, thay vì rơi về `area` (vùng CŨ, không còn là cấp hành chính từ
      1/7/2025 — §1.6 CLAUDE.md).
    - payload đã enrich có `place_name` mà thiếu `placeId` → giữ nhãn, bỏ liên kết.
    """
    if str(entity.get("type") or "").strip() == "place":
        return None

    place_id = str(entity.get("placeId") or "").strip()
    if place_id in EXTERNAL_GATEWAY_PLACE_IDS:
        return None
    self_id = str(entity.get("id") or "").strip()
    if place_id and self_id and place_id == self_id:
        return None

    label = _admin_unit_label(*_admin_unit_source(entity, by_id, place_id))
    if not label:
        return None

    crumb: dict[str, Any] = {"@type": "ListItem", "name": label}
    if place_id:
        crumb["item"] = f"{SITE}/xa-phuong/{quote(place_id, safe='-_~')}"
    return crumb


def _build_breadcrumb(entity: dict[str, Any], by_id: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """BreadcrumbList for an entity detail page.

    Tiers: Trang chủ > Type (catalog route) > Xã/Phường (if resolvable) > Entity.
    The type tier reuses real catalog routes (TYPE_BREADCRUMB_PATH) so the
    JSON-LD breadcrumb matches the on-page breadcrumb in dia-diem/[id].vue and
    never links to a non-existent route.

    Mắt xích giữa là ĐƠN VỊ HÀNH CHÍNH cấp xã/phường (`/xa-phuong/<placeId>`),
    KHÔNG phải `area` (`/khu-vuc/...`). Từ 1/7/2025 tỉnh Vĩnh Long mới chạy
    hành chính 2 cấp; 'Bến Tre'/'Trà Vinh' là vùng CŨ, chỉ còn để tra cứu/lọc
    nên không được đứng trong breadcrumb như một cấp hành chính (§1.6 CLAUDE.md).
    Không xác định được xã/phường → bỏ hẳn mắt xích, không bịa địa bàn.
    """
    entity_id = str(entity.get("id"))
    items: list[dict[str, Any]] = [
        {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": f"{SITE}/"},
    ]
    etype = str(entity.get("type")) if entity.get("type") else None
    type_path = TYPE_BREADCRUMB_PATH.get(etype) if etype else None
    type_label = TYPE_BREADCRUMB_LABEL.get(etype) if etype else None
    if type_path and type_label:
        items.append({
            "@type": "ListItem",
            "position": len(items) + 1,
            "name": type_label,
            "item": f"{SITE}{type_path}",
        })
    admin_unit = _admin_unit_crumb(entity, by_id)
    if admin_unit:
        items.append({**admin_unit, "position": len(items) + 1})
    items.append({
        "@type": "ListItem",
        "position": len(items) + 1,
        "name": entity.get("name") or entity_id,
        "item": _entity_url(entity_id),
    })
    return {
        "@type": "BreadcrumbList",
        "itemListElement": items,
    }


def _jsonld_attraction(ld: dict[str, Any], attrs: dict[str, Any]) -> None:
    if attrs.get("admission") is not None:
        free = str(attrs["admission"]).strip().lower() in ("0", "free", "miễn phí", "")
        ld["isAccessibleForFree"] = free
    if attrs.get("tourist_type"):
        ld["touristType"] = attrs["tourist_type"]


def _jsonld_product(ld: dict[str, Any], attrs: dict[str, Any], entity_id: str,
                    entity: dict[str, Any]) -> None:
    if attrs.get("price"):
        price_digits = _NON_DIGIT_RE.sub("", str(attrs["price"]))
        price_value = price_digits if price_digits else str(attrs["price"])
        if price_value.strip():
            ld["offers"] = {
                "@type": "Offer",
                "price": price_value,
                "priceCurrency": "VND",
                "availability": "https://schema.org/InStock",
                "url": _entity_url(entity_id),
            }
    ocop_label = ocop_display_label(entity)
    if ocop_label:
        ld["brand"] = {"@type": "Brand", "name": ocop_label}
        ld["award"] = ocop_label
        ld["category"] = "Sản phẩm OCOP"
    elif attrs.get("category"):
        ld["category"] = attrs["category"]
    if attrs.get("material"):
        ld["material"] = attrs["material"]
    ld["countryOfOrigin"] = {"@type": "Country", "name": "Việt Nam"}


def _recipe_ingredients(raw: Any) -> list[str]:
    if isinstance(raw, list):
        return [str(item).strip() for item in raw if str(item).strip()]
    if isinstance(raw, str) and raw.strip():
        return [part.strip() for part in re.split(r"[,;]", raw) if part.strip()]
    return []


def _jsonld_food(ld: dict[str, Any], schema_type: str, attrs: dict[str, Any]) -> None:
    cuisine = attrs.get("specialty") or attrs.get("food_type")
    if schema_type == "Recipe":
        if cuisine:
            ld["recipeCuisine"] = cuisine
        ingredients = _recipe_ingredients(attrs.get("ingredients"))
        if ingredients:
            ld["recipeIngredient"] = ingredients
        instructions = attrs.get("instructions") or attrs.get("preparation") or attrs.get("how_to_eat")
        if isinstance(instructions, str) and instructions.strip():
            ld["recipeInstructions"] = instructions.strip()
        return
    if cuisine:
        ld["servesCuisine"] = cuisine
    if attrs.get("price_range"):
        ld["priceRange"] = attrs["price_range"]


def _jsonld_lodging(ld: dict[str, Any], attrs: dict[str, Any]) -> None:
    star = attrs.get("star_rating") or attrs.get("stars")
    if star is not None:
        ld["starRating"] = {"@type": "Rating", "ratingValue": str(star)}
    if attrs.get("price_range"):
        ld["priceRange"] = attrs["price_range"]
    if attrs.get("check_in"):
        ld["checkinTime"] = attrs["check_in"]
    if attrs.get("check_out"):
        ld["checkoutTime"] = attrs["check_out"]
    if attrs.get("rooms"):
        try:
            ld["numberOfRooms"] = int(attrs["rooms"])
        except (TypeError, ValueError):
            pass
    amenities = attrs.get("amenities")
    if isinstance(amenities, list) and amenities:
        ld["amenityFeature"] = [
            {"@type": "LocationFeatureSpecification", "name": a}
            for a in amenities if a
        ]


def _jsonld_event_location(ld: dict[str, Any], place: dict[str, Any] | None, coordinates: Any) -> None:
    if not (place or coordinates):
        return
    loc: dict[str, Any] = {"@type": "Place"}
    if place:
        loc["name"] = place.get("name")
    if ld.get("address"):
        loc["address"] = ld["address"]
    if coordinates:
        loc["geo"] = ld["geo"]
    ld["location"] = loc


def _jsonld_event_dates(ld: dict[str, Any], entity: dict[str, Any], attrs: dict[str, Any]) -> None:
    # P1-6: data thực dùng date_start/date_end (public_api) — trước chỉ đọc startDate camelCase
    for d in (attrs.get("startDate"), attrs.get("date_start"), attrs.get("date"), entity.get("startDate")):
        if d:
            ld["startDate"] = d
            break
    for e in (attrs.get("endDate"), attrs.get("date_end"), entity.get("endDate")):
        if e:
            ld["endDate"] = e
            break


def _jsonld_event_offers(ld: dict[str, Any], entity: dict[str, Any], attrs: dict[str, Any]) -> None:
    fee = str(attrs.get("fee") or attrs.get("price_range") or "").lower()
    free_terms = ("miễn phí", "free", "không thu phí", "0")
    if not fee or any(w in fee for w in free_terms):
        ld["isAccessibleForFree"] = True
        entity_url = ld.get("url") or f"{SITE}/dia-diem/{entity.get('id')}"
        ld["offers"] = {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "VND",
            "availability": "https://schema.org/InStock",
            "url": entity_url,
        }


def _jsonld_event(ld: dict[str, Any], entity: dict[str, Any], attrs: dict[str, Any],
                  place: dict[str, Any] | None, coordinates: Any) -> None:
    _jsonld_event_dates(ld, entity, attrs)
    ld["eventStatus"] = "https://schema.org/EventScheduled"
    ld["eventAttendanceMode"] = "https://schema.org/OfflineEventAttendanceMode"
    if attrs.get("organizer"):
        ld["organizer"] = {"@type": "Organization", "name": attrs["organizer"]}
    _jsonld_event_location(ld, place, coordinates)
    capacity = attrs.get("capacity")
    if isinstance(capacity, int) and capacity > 0:
        ld["maximumAttendeeCapacity"] = capacity
    _jsonld_event_offers(ld, entity, attrs)


def _jsonld_person(ld: dict[str, Any], attrs: dict[str, Any], place: dict[str, Any] | None) -> None:
    if attrs.get("role"):
        ld["jobTitle"] = attrs["role"]
    if place and place.get("name"):
        ld["homeLocation"] = {"@type": "Place", "name": place.get("name")}


def _jsonld_type_fields(ld: dict[str, Any], schema_type: str, entity: dict[str, Any],
                        attrs: dict[str, Any], entity_id: str,
                        place: dict[str, Any] | None, coordinates: Any) -> None:
    """Dispatcher trường JSON-LD đặc thù theo schema_type (tách từ build_entity_jsonld — R20.8)."""
    # `propertyID` đã nói "OCOP" rồi nên `value` chỉ mang HẠNG — lặp lại chữ OCOP
    # trong value là thừa, và một test cũ đã ghim đúng dạng "N sao". Không rút được
    # hạng thì KHÔNG phát identifier: thà thiếu còn hơn phát văn xuôi thô.
    ocop_star = ocop_tier(entity)
    if ocop_star:
        ld["identifier"] = {"@type": "PropertyValue", "propertyID": "OCOP",
                            "value": f"{ocop_star} sao"}
    if schema_type == "TouristAttraction":
        _jsonld_attraction(ld, attrs)
    elif schema_type == "Product":
        _jsonld_product(ld, attrs, entity_id, entity)
    elif schema_type in ("Recipe", "FoodEstablishment", "Restaurant", "CafeOrCoffeeShop"):
        _jsonld_food(ld, schema_type, attrs)
    elif schema_type == "LodgingBusiness":
        _jsonld_lodging(ld, attrs)
    elif schema_type == "Event":
        _jsonld_event(ld, entity, attrs, place, coordinates)
    elif schema_type == "Person":
        _jsonld_person(ld, attrs, place)
    if schema_type == "LocalBusiness" and str(entity.get("type")) == "craft_village":
        ld["additionalType"] = "https://schema.org/TouristAttraction"


def _jsonld_place_containment(ld: dict[str, Any], entity: dict[str, Any],
                              by_id: dict[str, dict[str, Any]], entity_id: str) -> None:
    """Place: containedInPlace (cha) + containsPlace (con công khai, tối đa 30)."""
    ld["additionalType"] = "AdministrativeArea"
    parent_id = entity.get("parentId")
    if parent_id:
        parent = by_id.get(str(parent_id))
        if parent:
            ld["containedInPlace"] = {
                "@type": "Place",
                "name": parent.get("name") or str(parent_id),
                "url": _entity_url(str(parent_id)),
            }
    contained: list[dict[str, Any]] = []
    for e in by_id.values():
        if not isinstance(e, dict) or e.get("type") == "place":
            continue
        if str(e.get("placeId")) == entity_id and _is_listing_visible(e):
            contained.append({
                "@type": TYPE_SCHEMA.get(str(e.get("type")), "Thing"),
                "name": e.get("name") or str(e.get("id")),
                "url": _entity_url(str(e["id"])),
            })
        if len(contained) >= 30:
            break
    if contained:
        ld["containsPlace"] = contained


_rel_adj_lock = threading.Lock()
_rel_adj_cache: dict[str, list[str]] | None = None
_rel_adj_cache_key: tuple[int, int] | None = None


def _rel_peer(rel: Any, entity_id: str, by_id: dict[str, dict[str, Any]]) -> str | None:
    """ID entity đối diện trong 1 quan hệ (nếu đầu kia có trong by_id), else None."""
    if not isinstance(rel, dict):
        return None
    src = str(rel.get("from") or rel.get("from_id") or "")
    dst = str(rel.get("to") or rel.get("to_id") or "")
    if src == entity_id and dst in by_id:
        return dst
    if dst == entity_id and src in by_id:
        return src
    return None


def _build_rel_adjacency(relationships: list[dict[str, Any]]) -> dict[str, list[str]]:
    adj: dict[str, list[str]] = {}
    for rel in relationships:
        if not isinstance(rel, dict):
            continue
        src = str(rel.get("from") or rel.get("from_id") or "")
        dst = str(rel.get("to") or rel.get("to_id") or "")
        if src and dst:
            adj.setdefault(src, []).append(dst)
            adj.setdefault(dst, []).append(src)
    return adj


def _peers_from_index(entity_id: str, relationships: list[dict[str, Any]]) -> list[str]:
    global _rel_adj_cache, _rel_adj_cache_key
    key = (id(relationships), len(relationships))
    if _rel_adj_cache is None or _rel_adj_cache_key != key:
        with _rel_adj_lock:
            if _rel_adj_cache is None or _rel_adj_cache_key != key:
                _rel_adj_cache = _build_rel_adjacency(relationships)
                _rel_adj_cache_key = key
    return _rel_adj_cache.get(entity_id, [])


def _jsonld_related_links(ld: dict[str, Any], entity_id: str,
                          by_id: dict[str, dict[str, Any]],
                          relationships: list[dict[str, Any]]) -> None:
    """relatedLink: URL các entity liên quan (tối đa 10, khử trùng)."""
    related_urls: list[str] = []
    seen_peers: set[str] = set()
    for peer in _peers_from_index(entity_id, relationships):
        if peer in by_id and peer not in seen_peers:
            seen_peers.add(peer)
            related_urls.append(_entity_url(peer))
            if len(related_urls) >= 10:
                break
    if related_urls:
        ld["relatedLink"] = related_urls


def _rating_dict(value: float, count: int) -> dict[str, Any]:
    return {"@type": "AggregateRating", "ratingValue": value, "bestRating": 5, "ratingCount": count}


def _jsonld_rating_primary(ld: dict[str, Any], entity: dict[str, Any], attrs: dict[str, Any]) -> None:
    avg_rating = attrs.get("avg_rating") or entity.get("avg_rating")
    rating_count = attrs.get("rating_count") or entity.get("rating_count")
    if avg_rating is None or not rating_count:
        return
    try:
        rv = float(avg_rating)
        rc = int(rating_count)
    except (ValueError, TypeError):
        return
    if 1.0 <= rv <= 5.0 and rc >= AGGREGATE_RATING_MIN_COUNT:
        ld["aggregateRating"] = _rating_dict(round(rv, 1), rc)


def _jsonld_ratings(ld: dict[str, Any], entity: dict[str, Any], attrs: dict[str, Any]) -> None:
    """aggregateRating CHỈ từ đánh giá của chính site (avg_rating/rating_count).

    Nhánh fallback cũ đọc `attrs.rating`/`attrs.review_count` — dữ liệu điểm sao của
    bên thứ ba (125/126 mục ghi nguồn "foody.vn", chỉ 2 mục có URL). Phát chúng dưới
    dạng AggregateRating là khẳng định với máy tìm kiếm rằng vinhlong360 sở hữu đánh
    giá tổng hợp đó, trong khi site không thu thập đánh giá nào — đo lúc gỡ: 0 entity
    có avg_rating/rating_count riêng, 115 entity kích hoạt fallback bên thứ ba.
    Vi phạm §1.7 (không claim thứ dữ liệu không đỡ được) và §B6 (không re-host nội
    dung bên thứ ba). Chỉ có đường UGC ở dưới, và nó tự bật khi có đánh giá thật.
    """
    _jsonld_rating_primary(ld, entity, attrs)


_MONTH_NAMES: dict[int, str] = {i: f"Tháng {i}" for i in range(1, 13)}


def _jsonld_season(ld: dict[str, Any], entity: dict[str, Any]) -> None:
    """additionalProperty: mùa vụ / mùa cao điểm từ entity.season."""
    season = entity.get("season")
    if not isinstance(season, dict):
        return
    months = season.get("months")
    peak = season.get("peak")
    props: list[dict[str, Any]] = []
    if isinstance(months, list) and months:
        props.append({
            "@type": "PropertyValue",
            "propertyID": "seasonMonths",
            "name": "Mùa vụ",
            "value": ", ".join(_MONTH_NAMES.get(m, str(m)) for m in sorted(months) if isinstance(m, int)),
        })
    if isinstance(peak, list) and peak:
        props.append({
            "@type": "PropertyValue",
            "propertyID": "peakSeason",
            "name": "Mùa cao điểm",
            "value": ", ".join(_MONTH_NAMES.get(m, str(m)) for m in sorted(peak) if isinstance(m, int)),
        })
    if props:
        existing = ld.get("additionalProperty")
        if isinstance(existing, list):
            existing.extend(props)
        else:
            ld["additionalProperty"] = props


def _jsonld_base(ld: dict[str, Any], entity: dict[str, Any], attrs: dict[str, Any]) -> None:
    if entity.get("summary"):
        ld["description"] = entity["summary"]
    image_objects = _build_descriptor_image_objects(entity, attrs)
    if image_objects:
        ld["image"] = image_objects


def _jsonld_location(ld: dict[str, Any], coordinates: Any, area: str | None,
                     place: dict[str, Any] | None, attrs: dict[str, Any]) -> None:
    if coordinates:
        lat, lng = coordinates
        ld["geo"] = {"@type": "GeoCoordinates", "latitude": lat, "longitude": lng}
        ld["hasMap"] = f"https://www.google.com/maps?q={lat},{lng}"
    if area or place or attrs.get("address"):
        address: dict[str, Any] = {"@type": "PostalAddress", "addressCountry": "VN"}
        if attrs.get("address"):
            address["streetAddress"] = attrs["address"]
        if place:
            address["addressLocality"] = place.get("name")
        if area:
            address["addressRegion"] = AREA_NAMES.get(area, area)
        ld["address"] = address


def _jsonld_sources(ld: dict[str, Any], entity: dict[str, Any],
                    source_title: str | None, source_url: str | None) -> None:
    same_as = _same_as_values(entity)
    if same_as:
        ld["sameAs"] = same_as if len(same_as) > 1 else same_as[0]
    if source_url:
        ld["citation"] = {"@type": "CreativeWork", "name": source_title or source_url, "url": source_url}


def _jsonld_contact(ld: dict[str, Any], attrs: dict[str, Any]) -> None:
    phone = attrs.get("phone")
    if isinstance(phone, str) and phone.strip():
        ld["telephone"] = phone.strip()
    elif phone:
        ld["telephone"] = phone
    email = attrs.get("email")
    if isinstance(email, str) and email.strip():
        ld["email"] = email.strip()
    opening = attrs.get("opening_hours")
    if isinstance(opening, str) and opening.strip():
        ld["openingHours"] = opening.strip()
    elif attrs.get("hours"):
        ld["openingHours"] = attrs["hours"]


def _jsonld_dates(ld: dict[str, Any], entity: dict[str, Any]) -> None:
    date_modified = _safe_date(entity.get("updatedAt"))
    if date_modified:
        ld["dateModified"] = date_modified
    date_created = _safe_date(entity.get("created_at"))
    if date_created:
        ld["dateCreated"] = date_created


def _jsonld_keywords(ld: dict[str, Any], entity: dict[str, Any], area: str | None) -> None:
    kw_parts: list[str] = []
    entity_name = entity.get("name")
    if entity_name:
        kw_parts.append(str(entity_name))
    type_label = TYPE_BREADCRUMB_LABEL.get(str(entity.get("type")))
    if type_label and type_label not in kw_parts:
        kw_parts.append(type_label)
    area_name = AREA_NAMES.get(area) if area else None
    if area_name and area_name not in kw_parts:
        kw_parts.append(area_name)
    if kw_parts:
        ld["keywords"] = ", ".join(kw_parts)


def _jsonld_meta(ld: dict[str, Any], entity: dict[str, Any],
                 by_id: dict[str, dict[str, Any]], entity_id: str, entity_url: str = "") -> None:
    url = entity_url or _entity_url(entity_id)
    ld["mainEntityOfPage"] = {
        "@type": "WebPage",
        "@id": url,
        "url": url,
    }
    ld["inLanguage"] = "vi-VN"
    ld["availableLanguage"] = "vi"
    ld["isPartOf"] = {"@id": f"{SITE}/#website"}
    ld["breadcrumb"] = _build_breadcrumb(entity, by_id)


_NON_PLACE_SCHEMA_TYPES = frozenset({"Person", "Recipe", "Product"})


def build_entity_jsonld(entity: dict[str, Any], by_id: dict[str, dict[str, Any]], *, relationships: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    schema_type = TYPE_SCHEMA.get(str(entity.get("type")), "Thing")
    entity_id = str(entity.get("id"))
    entity_url = _entity_url(entity_id)
    area = _entity_area(entity, by_id)
    place = by_id.get(str(entity.get("placeId"))) if entity.get("placeId") else None
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    source_title, source_url = _source_info(entity)
    coordinates = parse_coordinates(entity.get("coordinates") or entity.get("coords"))

    ld: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": schema_type,
        "@id": entity_url,
        "name": entity.get("name") or entity_id,
        "url": entity_url,
    }
    _jsonld_base(ld, entity, attrs)
    if schema_type not in _NON_PLACE_SCHEMA_TYPES:
        _jsonld_location(ld, coordinates, area, place, attrs)
    _jsonld_sources(ld, entity, source_title, source_url)
    _jsonld_type_fields(ld, schema_type, entity, attrs, entity_id, place, coordinates)
    if schema_type not in _NON_PLACE_SCHEMA_TYPES:
        _jsonld_contact(ld, attrs)
    if schema_type == "Place":
        _jsonld_place_containment(ld, entity, by_id, entity_id)
    if relationships:
        _jsonld_related_links(ld, entity_id, by_id, relationships)
    _jsonld_ratings(ld, entity, attrs)
    _jsonld_dates(ld, entity)
    _jsonld_season(ld, entity)
    _jsonld_keywords(ld, entity, area)
    _jsonld_meta(ld, entity, by_id, entity_id, entity_url)
    return {key: value for key, value in ld.items() if value not in (None, "", [], {})}


@router.get("/seo/jsonld/site",
            summary="Site-wide JSON-LD",
            description="Returns WebSite and Organization JSON-LD structured data for the homepage. Used by search engines to understand site identity and search action.")
def site_jsonld():
    """Trả về hai khối JSON-LD cấp site: WebSite (kèm SearchAction) và Organization."""
    logo_url = f"{SITE}/icons/icon-512.png"
    org_node: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": f"{SITE}/#organization",
        "name": _PROVINCE.brand_display_name,
        "url": SITE,
        "inLanguage": "vi-VN",
        "logo": {
            "@type": "ImageObject",
            "url": logo_url,
            "width": 512,
            "height": 512,
        },
        "areaServed": {
            "@type": "AdministrativeArea",
            "name": _PROVINCE.province_full_name,
            "@id": f"{SITE}/#province",
        },
        "publishingPrinciples": f"{SITE}/gioi-thieu#ban-bien-tap",
        "correctionsPolicy": f"{SITE}/yeu-cau/sua-thong-tin",
        "sameAs": [
            f"https://www.facebook.com/{_PROVINCE.slug}",
        ],
    }
    if _PROVINCE.contact_email:
        org_node["email"] = _PROVINCE.contact_email
    knows_about = _PROVINCE.identity_raw.get("knowsAbout")
    if isinstance(knows_about, list) and knows_about:
        org_node["knowsAbout"] = list(knows_about)
    return [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "@id": f"{SITE}/#website",
            "name": _PROVINCE.brand_display_name,
            "alternateName": _PROVINCE.alternate_name,
            "url": SITE,
            "inLanguage": "vi-VN",
            "publisher": {"@id": f"{SITE}/#organization"},
            "potentialAction": {
                "@type": "SearchAction",
                "target": {"@type": "EntryPoint", "urlTemplate": f"{SITE}/tim-kiem?q={{search_term_string}}"},
                "query-input": "required name=search_term_string",
            },
        },
        org_node,
    ]


FAQ_ATTR_QUESTIONS = {
    "travel_tip": "Mẹo du lịch khi đến {name}?",
    "tip": "Lưu ý khi đến {name}?",
    "booking_note": "Cần đặt trước khi đến {name} không?",
    "best_time": "Thời điểm tốt nhất để đến {name}?",
}


def build_faq_jsonld(entity: dict[str, Any]) -> dict[str, Any] | None:
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    name = entity.get("name") or str(entity.get("id"))
    qa_pairs: list[dict[str, Any]] = []
    for attr_key, question_tpl in FAQ_ATTR_QUESTIONS.items():
        answer = attrs.get(attr_key)
        if not answer:
            continue
        if isinstance(answer, list):
            answer = "; ".join(str(a) for a in answer if a)
        if not str(answer).strip():
            continue
        qa_pairs.append({
            "@type": "Question",
            "name": question_tpl.format(name=name),
            "acceptedAnswer": {"@type": "Answer", "text": str(answer).strip()},
        })
    if not qa_pairs:
        return None
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": qa_pairs,
    }


def _parse_duration(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip().lower()
    for pattern, fmt in _DURATION_PATTERNS:
        m = pattern.match(text)
        if m:
            return fmt(m)
    return None


def _itinerary_duration(itinerary: dict[str, Any]) -> str | None:
    days = itinerary.get("days")
    duration = _parse_duration(itinerary.get("duration"))
    if not duration and isinstance(days, int) and days > 0:
        duration = f"P{days}D"
    return duration


def _itinerary_area(ld: dict[str, Any], itinerary: dict[str, Any]) -> None:
    area = itinerary.get("area")
    if area:
        area_name = ITINERARY_AREA_NAMES.get(area, area)
        ld["touristType"] = "Sightseeing"
        ld["contentLocation"] = {
            "@type": "Place",
            "name": area_name,
            "address": {"@type": "PostalAddress", "addressCountry": "VN", "addressRegion": area_name},
        }


def _itinerary_stop_type(stop_entity: dict[str, Any] | None) -> str:
    if stop_entity:
        return TYPE_SCHEMA.get(str(stop_entity.get("type")), "TouristAttraction")
    return "TouristAttraction"


def _itinerary_stop(stop: Any, idx: int, by_id: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    if not isinstance(stop, dict):
        return None
    ref = stop.get("entityId") or stop.get("entity_id") or stop.get("id")
    stop_entity = by_id.get(str(ref)) if ref else None
    stop_name = (stop_entity.get("name") if stop_entity else None) or stop.get("name") or str(ref or f"Stop {idx + 1}")
    st: dict[str, Any] = {"@type": _itinerary_stop_type(stop_entity), "name": stop_name}
    if stop_entity and stop_entity.get("id"):
        st["url"] = _entity_url(str(stop_entity["id"]))
        st["@id"] = _entity_url(str(stop_entity["id"]))
    if stop.get("time"):
        st["description"] = stop["time"]
    return st


def _itinerary_stops(ld: dict[str, Any], itinerary: dict[str, Any],
                     by_id: dict[str, dict[str, Any]]) -> None:
    stops = itinerary.get("stops") or []
    sub_trips: list[dict[str, Any]] = []
    for idx, stop in enumerate(stops):
        st = _itinerary_stop(stop, idx, by_id)
        if st is not None:
            sub_trips.append(st)
    if sub_trips:
        ld["itinerary"] = {
            "@type": "ItemList",
            "numberOfItems": len(sub_trips),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "item": st}
                for i, st in enumerate(sub_trips)
            ],
        }


def _itinerary_dates(ld: dict[str, Any], itinerary: dict[str, Any]) -> None:
    date_modified = _safe_date(itinerary.get("updatedAt"))
    if date_modified:
        ld["dateModified"] = date_modified
    date_created = _safe_date(itinerary.get("created_at"))
    if date_created:
        ld["dateCreated"] = date_created


def build_itinerary_jsonld(itinerary: dict[str, Any], by_id: dict[str, dict[str, Any]]) -> dict[str, Any]:
    iid = str(itinerary.get("id"))
    ld: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "TouristTrip",
        "@id": _itinerary_url(iid),
        "name": itinerary.get("title") or itinerary.get("name") or iid,
        "url": _itinerary_url(iid),
        "inLanguage": "vi-VN",
    }
    if itinerary.get("summary"):
        ld["description"] = itinerary["summary"]
    duration = _itinerary_duration(itinerary)
    if duration:
        ld["duration"] = duration
    _itinerary_area(ld, itinerary)
    _itinerary_stops(ld, itinerary, by_id)
    _itinerary_dates(ld, itinerary)
    ld["isPartOf"] = {"@id": f"{SITE}/#website"}
    return {k: v for k, v in ld.items() if v not in (None, "", [], {})}


def build_area_jsonld(area_slug: str, data: dict[str, Any] | None = None) -> dict[str, Any] | None:
    name = AREA_NAMES.get(area_slug)
    if not name:
        return None
    area_url = f"{SITE}/khu-vuc/{quote(area_slug, safe='-_~')}"
    ld: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "TouristDestination",
        "@id": area_url,
        "name": name,
        "url": area_url,
        "description": f"Khám phá {name}: điểm đến, ẩm thực, sản phẩm OCOP, lưu trú và trải nghiệm {_PROVINCE.province_name}.",
        "containedInPlace": {"@type": "Country", "name": "Việt Nam"},
        "inLanguage": "vi-VN",
    }
    if data:
        by_id_map = _by_id(data)
        contained: list[dict[str, Any]] = []
        for e in data.get("entities", []):
            if not isinstance(e, dict) or not e.get("id") or e.get("type") == "place":
                continue
            if not _is_listing_visible(e):
                continue
            if _entity_area(e, by_id_map) == area_slug:
                contained.append({
                    "@type": TYPE_SCHEMA.get(str(e.get("type")), "Thing"),
                    "name": e.get("name") or str(e["id"]),
                    "url": _entity_url(str(e["id"])),
                })
            if len(contained) >= 50:
                break
        if contained:
            ld["containsPlace"] = contained
    return ld


@router.get("/seo/jsonld/area/{area_slug}",
            summary="Area JSON-LD",
            description="Returns TouristDestination JSON-LD for a geographic area (vinh-long, ben-tre, tra-vinh). Includes contained entities up to 50.")
def area_jsonld(area_slug: str):
    """Trả về JSON-LD TouristDestination của một khu vực theo slug.

    Dữ liệu lấy qua _load_seo_data (snapshot DB, fallback web/data.json); ném 404
    khi slug không nằm trong AREA_NAMES.
    """
    data = _load_seo_data()
    result = build_area_jsonld(area_slug, data)
    if not result:
        raise HTTPException(status_code=404, detail="not found")
    return result


@router.get("/seo/jsonld/itinerary/{itinerary_id}",
            summary="Itinerary JSON-LD",
            description="Returns TouristTrip JSON-LD for a specific itinerary. Includes stops as an ItemList with linked entities.")
def itinerary_jsonld(itinerary_id: str):
    """Trả về JSON-LD TouristTrip của lịch trình có id trùng khớp.

    Quét tuyến tính data["itineraries"] lấy từ _load_seo_data; ném 404 nếu không
    id nào khớp.
    """
    data = _load_seo_data()
    by_id = _by_id(data)
    for it in data.get("itineraries", []):
        if isinstance(it, dict) and str(it.get("id")) == itinerary_id:
            return build_itinerary_jsonld(it, by_id)
    raise HTTPException(status_code=404, detail="not found")


@router.get("/seo/jsonld/{entity_id}",
            summary="Entity JSON-LD",
            description="Returns schema.org JSON-LD for a single entity. Includes type-specific fields, breadcrumb, FAQ, geo, ratings, and relationships.")
def entity_jsonld(entity_id: str):
    """Trả về JSON-LD schema.org của một entity, gộp thêm khối FAQPage vào @graph nếu có.

    Ném 404 khi không tìm thấy entity hoặc entity không qua _is_listing_visible
    (status là "provisional", hoặc verified là False).
    """
    data = _load_seo_data()
    by_id = _by_id(data)
    entity = by_id.get(entity_id)
    if not entity or not _is_listing_visible(entity):
        raise HTTPException(status_code=404, detail="not found")
    entity_ld = build_entity_jsonld(entity, by_id, relationships=data.get("relationships", []))
    return entity_ld


def _is_listing_visible(entity: dict[str, Any]) -> bool:
    """An entity is listable in public collection schema unless it is explicitly
    provisional/archived/deleted or explicitly marked verified=False (Track-H:
    only surface moderated public entities)."""
    if entity.get("status") in ("provisional", "archived", "deleted"):
        return False
    if entity.get("verified") is False:
        return False
    return True


def _collection_item_sort_key(e: dict[str, Any]) -> tuple[float, str]:
    try:
        conf = float(e.get("confidence") or 0.5)
    except (TypeError, ValueError):
        conf = 0.5
    return (-conf, str(e.get("name") or ""))


def _collection_items(data: dict[str, Any], types: Any, require_attr: Any) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for e in data.get("entities", []):
        if not isinstance(e, dict) or e.get("type") not in types or not e.get("id"):
            continue
        if not _is_listing_visible(e):
            continue
        if require_attr:
            attrs = e.get("attributes") if isinstance(e.get("attributes"), dict) else {}
            if not attrs.get(require_attr):
                continue
        items.append(e)
    items.sort(key=_collection_item_sort_key)
    return items[:100]


def _collection_element(e: dict[str, Any], idx: int) -> dict[str, Any]:
    element: dict[str, Any] = {
        "@type": "ListItem",
        "position": idx + 1,
        "name": e.get("name") or str(e.get("id")),
        "url": _entity_url(str(e.get("id"))),
    }
    summary = e.get("summary")
    if isinstance(summary, str) and summary.strip():
        element["description"] = summary.strip()[:200]
    return element


def build_collection_jsonld(collection_type: str, data: dict[str, Any]) -> dict[str, Any] | None:
    """ItemList JSON-LD for a catalog collection route, or None if unknown."""
    collection = COLLECTIONS.get(collection_type)
    if not collection:
        return None
    types = collection["types"]
    require_attr = collection.get("require_attr")
    items = _collection_items(data, types, require_attr)

    elements: list[dict[str, Any]] = [_collection_element(e, idx) for idx, e in enumerate(items)]

    collection_url = f"{SITE}/{collection_type}"
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "@id": collection_url,
        "name": collection["name"],
        "description": collection["description"],
        "url": collection_url,
        "numberOfItems": len(elements),
        "itemListElement": elements,
        "isPartOf": {"@id": f"{SITE}/#website"},
    }


@router.get("/seo/jsonld/collection/{collection_type}",
            summary="Collection JSON-LD",
            description="Returns ItemList JSON-LD for a catalog collection (du-lich, ocop, san-pham, luu-tru, le-hoi). Lists up to 100 public entities.")
def collection_jsonld(collection_type: str):
    """Trả về JSON-LD ItemList cho một collection danh mục khai trong COLLECTIONS.

    Dùng _load_seo_data() (snapshot DB, fallback web/data.json) cho khớp với các
    endpoint JSON-LD còn lại. Trước 2026-08-06 nó đọc thẳng web/data.json qua
    _load(), mà theo CLAUDE.md §1.1 file đó đã phân kỳ với DB — nên collection
    có thể liệt kê entity khác hẳn /seo/jsonld/{id} của cùng entity đó.
    Ném 404 khi collection_type không có trong COLLECTIONS.
    """
    data = _load_seo_data()
    result = build_collection_jsonld(collection_type, data)
    if result is None:
        raise HTTPException(status_code=404, detail="not found")
    return result


def _descriptor_image_url(descriptor: ImageDescriptor) -> str | None:
    if not is_renderable_entity_descriptor(vars(descriptor)) or descriptor.url is None:
        return None
    return f"{SITE}{descriptor.url}" if descriptor.url.startswith("/") else descriptor.url


def _media_image_tag(descriptor: ImageDescriptor, attrs: dict[str, Any], ename: str,
                     caption_tag: str, geo_tag: str) -> str:
    del attrs
    img_url = _descriptor_image_url(descriptor)
    if not img_url:
        return ""
    return (f"\n    <image:image>"
            f"<image:loc>{xml_escape(img_url)}</image:loc>"
            f"<image:title>{ename}</image:title>"
            f"{caption_tag}"
            f"{geo_tag}"
            f"</image:image>")


def _media_geo_tag(entity: dict[str, Any]) -> str:
    area = entity.get("area")
    if isinstance(area, str) and area in AREA_NAMES:
        return f"<image:geo_location>{xml_escape(AREA_NAMES[area])}</image:geo_location>"
    return ""


def _media_caption_tag(entity: dict[str, Any]) -> str:
    summary = entity.get("summary")
    if isinstance(summary, str) and summary.strip():
        cap = summary.strip()[:200]
        return f"<image:caption>{xml_escape(cap)}</image:caption>"
    return ""


def _media_entity_url(entity: Any, evidence: PolicyEvidence) -> str | None:
    if not isinstance(entity, dict) or not entity.get("id") or entity.get("type") == "place":
        return None
    if not decide_entity(entity, evidence).indexable:
        return None
    descriptors = [
        d for d in describe_entity_images(entity, disclosure=_JSONLD_DISCLOSURE)
        if is_existing_entity_image_url(d.url)
    ]
    if not descriptors:
        return None
    ename = xml_escape(entity.get("name") or str(entity["id"]))
    attrs = entity.get("attributes") if isinstance(entity.get("attributes"), dict) else {}
    geo_tag = _media_geo_tag(entity)
    caption_tag = _media_caption_tag(entity)
    loc = _entity_url(str(entity["id"]))
    tags = ""
    for descriptor in descriptors[:20]:
        tags += _media_image_tag(descriptor, attrs, ename, caption_tag, geo_tag)
    if tags:
        return f"  <url>\n    <loc>{xml_escape(loc)}</loc>{tags}\n  </url>"
    return None


def sitemap_media():
    """GĐ8.5: image sitemap — entity detail URLs with their image(s) so Google
    Images can index them. Auto-populates as entities gain images (GĐ8.2/8.4)."""
    data = _load()
    evidence = current_policy_evidence()
    urls: list[str] = []
    for entity in data.get("entities", []):
        url_block = _media_entity_url(entity, evidence)
        if url_block:
            urls.append(url_block)

    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n')
    xml += "\n".join(urls)
    xml += "\n</urlset>"
    return Response(
        content=xml,
        media_type="application/xml",
        headers={"Cache-Control": "public, max-age=600, stale-while-revalidate=1200"},
    )


def sitemap_index():
    """Sitemap index pointing to the main and media sitemaps."""
    now = datetime.now(UTC).strftime("%Y-%m-%d")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for loc in [f"{SITE}/sitemap.xml", f"{SITE}/sitemap-media.xml"]:
        xml += f"  <sitemap>\n    <loc>{xml_escape(loc)}</loc>\n    <lastmod>{now}</lastmod>\n  </sitemap>\n"
    xml += "</sitemapindex>"
    return Response(
        content=xml,
        media_type="application/xml",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@router.get("/favicon.ico", include_in_schema=False,
            summary="Favicon placeholder",
            description="Returns 204 No Content to prevent browser 404 errors for favicon requests.")
def favicon():
    """Trả về phản hồi rỗng HTTP 204 cho /favicon.ico."""
    return Response(status_code=204)


def robots():
    # RFC 9309: named User-agent groups ignore User-agent: *, so every
    # explicitly listed search/AI crawler must share the Disallow directives
    # for sensitive/internal endpoints while still being allowed full public
    # access without Crawl-delay throttling.
    return f"""User-agent: *
Allow: /
Disallow: /admin
Disallow: /admin-api
Disallow: /api/
Disallow: /seo/
Disallow: /tim-kiem
Crawl-delay: 2

User-agent: Googlebot
User-agent: Bingbot
User-agent: GPTBot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: ClaudeBot
User-agent: Claude-SearchBot
User-agent: Claude-User
User-agent: PerplexityBot
User-agent: Perplexity-User
User-agent: Google-Extended
User-agent: Applebot-Extended
Allow: /
Disallow: /admin
Disallow: /admin-api
Disallow: /api/
Disallow: /seo/
Disallow: /tim-kiem

Host: {SITE}
Sitemap: {SITE}/sitemap-index.xml
"""


def build_og_meta(entity: dict[str, Any] | None = None) -> dict[str, str]:
    """Open Graph + Twitter Card + Zalo meta data."""
    meta: dict[str, str] = {
        "og:site_name": _PROVINCE.brand_display_name,
        "og:locale": "vi_VN",
        "og:type": "website",
        "twitter:card": "summary_large_image",
        "twitter:site": _PROVINCE.twitter_handle,
    }
    if not entity:
        title = _PROVINCE.seo_title
        desc = _PROVINCE.og_description
        meta["og:title"] = title
        meta["og:description"] = desc
        meta["og:url"] = SITE
        meta["twitter:title"] = title
        meta["twitter:description"] = desc
        return meta

    entity_id = str(entity.get("id", ""))
    title = _html.escape(entity.get("name") or entity_id)
    url = _entity_url(entity_id)
    meta["og:title"] = title
    meta["og:url"] = url
    meta["og:type"] = "article"
    meta["twitter:title"] = title

    summary = entity.get("summary")
    if summary:
        desc = _html.escape(str(summary)[:200])
    else:
        ename = _html.escape(entity.get("name", ""))
        area = _html.escape(entity.get("area", ""))
        desc = f"{ename} — {area}" if area else ename
    meta["og:description"] = desc
    meta["twitter:description"] = desc

    for descriptor in describe_entity_images(entity, disclosure=_JSONLD_DISCLOSURE):
        if not is_existing_entity_image_url(descriptor.url):
            continue
        img_url = _descriptor_image_url(descriptor)
        if img_url:
            meta["og:image"] = img_url
            meta["twitter:image"] = img_url
            break
    return meta


@router.get("/seo/og/{entity_id}",
            summary="Entity Open Graph meta",
            description="Returns Open Graph, Twitter Card, and Zalo meta tags for a specific entity. Used by the frontend for social sharing previews.")
def entity_og_meta(entity_id: str):
    """Trả về map meta Open Graph/Twitter Card của một entity theo id.

    Cùng luật hiển thị với `/seo/jsonld/{entity_id}`: ném 404 khi không có id
    HOẶC entity không qua `_is_listing_visible`. Trước 2026-08-06 endpoint này
    bỏ bước lọc, nên entity `provisional` / `verified=False` vẫn lộ tiêu đề, mô
    tả và ảnh ra ngoài qua đường OG — trái Track-H (chỉ đưa ra nội dung đã duyệt).
    """
    data = _load_seo_data()
    by_id = _by_id(data)
    entity = by_id.get(entity_id)
    if not entity or not _is_listing_visible(entity):
        raise HTTPException(status_code=404, detail="not found")
    return build_og_meta(entity)


@router.get("/seo/og",
            summary="Site-wide Open Graph meta",
            description="Returns default Open Graph, Twitter Card, and Zalo meta tags for the homepage. Provides fallback social sharing data.")
def site_og_meta():
    """Trả về map meta Open Graph/Twitter Card mặc định cấp site (không gắn entity)."""
    return build_og_meta()
