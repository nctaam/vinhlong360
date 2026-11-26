"""
vinhlong360 — Knowledge layer.

Đọc dữ liệu từ web/data.json, cung cấp các hàm truy vấn
cho Knowledge Agent (tương đương store.js phía Python).
"""

import json
import logging
import os
from ocop import is_ocop_certified
import threading
from pathlib import Path
if __package__:
    from .province_config import load_province_config
else:
    from province_config import load_province_config

logger = logging.getLogger(__name__)
_PROVINCE = load_province_config()

DATA_DIR = Path(__file__).resolve().parent.parent / "web"

# ── Đọc data.json ──

def _load_data_json():
    """Trích xuất entities, relationships, itineraries từ data.json."""

    # Tên cũ của hàm này quảng cáo một bản export JS, và khối comment ở đây bàn
    # chuyện eval file đó. Module chưa bao giờ mở nó — luôn đọc data.json — nên
    # cái tên là một định danh chết, đủ sai để đọc nhầm module hai lần trong ba
    # phút. Bản export JS đã gỡ hẳn ngày 2026-08-22 (8afdbfb0). Tên cũ cố ý
    # KHÔNG viết ra đây: test_the_module_names_the_file_it_actually_opens quét
    # cả file, nên nhắc lại nguyên văn sẽ làm chính nó đỏ.
    json_path = DATA_DIR / "data.json"
    if json_path.exists():
        with open(json_path, encoding="utf-8") as f:
            return json.load(f)
    raise FileNotFoundError(
        "data.json chưa được sinh. Chạy: python agent/export_data.py"
    )


def _load_from_json():
    """Seed/fallback: đọc trực tiếp từ web/data.json."""
    data = _load_data_json()
    entities = {e["id"]: e for e in data["entities"]}
    relationships = data["relationships"]
    itineraries = {it["id"]: it for it in data["itineraries"]}
    return entities, relationships, itineraries


def _load_from_db():
    """GĐ3.5: DB là nguồn sự thật. Nạp toàn bộ vào in-memory (giữ tốc độ).

    Nếu DB rỗng (fresh deploy/CI), tự seed từ web/data.json một lần.
    """
    from database import db  # lazy import: tránh vòng import lúc khởi tạo

    Path(db.db_path).parent.mkdir(parents=True, exist_ok=True)
    db.initialize()
    stats = db.stats()
    if (stats.get("entities", 0) + stats.get("places", 0)) == 0:
        json_path = DATA_DIR / "data.json"
        if json_path.exists():
            db.migrate_from_json(str(json_path))
    entities = {e["id"]: e for e in db.all_entities()}
    relationships = db.all_relationships()
    itineraries = {it["id"]: it for it in db.all_itineraries()}
    return entities, relationships, itineraries


# Nguồn dữ liệu thực tế đã dùng ở lần load gần nhất ("db" | "json") — để introspect.
_data_source = None


def _load():
    """DB-primary; production PostgreSQL must fail hard instead of masking drift."""
    global _data_source
    try:
        entities, relationships, itineraries = _load_from_db()
        if entities:
            _data_source = "db"
            return entities, relationships, itineraries
    except Exception as exc:  # noqa: BLE001 - degrade gracefully
        env = os.environ.get("ENVIRONMENT", "development").strip().lower()
        database_url = os.environ.get("DATABASE_URL", "")
        allow_json_fallback = os.environ.get("VL360_ALLOW_JSON_FALLBACK", "").strip().lower() in {"1", "true", "yes", "on"}
        if database_url.startswith("postgresql") and env == "production" and not allow_json_fallback:
            _data_source = "db_error"
            logger.error("Production DB load failed; refusing data.json fallback (%s: %s)",
                         type(exc).__name__, exc)
            raise
        logger.warning("DB load failed (%s: %s); falling back to data.json",
                       type(exc).__name__, exc)
    _data_source = "json"
    return _load_from_json()


_entities, _relationships, _itineraries = None, None, None
# GĐ11.2: index kề {entity_id: [rel,...]} -> related() O(degree). Tự dựng lại (self-healing)
# khi _relationships đổi identity (qua reload HOẶC test patch trực tiếp).
_adjacency = None
_adj_src = None
_adj_lock = threading.Lock()


def _get_adjacency() -> dict:
    """Trả index kề, dựng lại nếu chưa có hoặc _relationships đã đổi (đối tượng khác)."""
    global _adjacency, _adj_src
    if _adjacency is not None and _adj_src is _relationships:
        return _adjacency
    with _adj_lock:
        if _adjacency is not None and _adj_src is _relationships:
            return _adjacency
        adj: dict[str, list] = {}
        for r in (_relationships or []):
            f, t = r.get("from"), r.get("to")
            if f:
                adj.setdefault(f, []).append(r)
            if t and t != f:
                adj.setdefault(t, []).append(r)
        _adjacency = adj
        _adj_src = _relationships
    return _adjacency


def _ensure():
    global _entities, _relationships, _itineraries
    if _entities is None:
        with _reload_lock:  # double-check: chống 2 thread cùng thấy None → double _load
            if _entities is None:
                _entities, _relationships, _itineraries = _load()


# GĐ11.4: khoá tuần-tự-hoá reload (chống 2 reload đua nhau dựng + swap lẫn lộn).
# Reader (/chat, search, related) KHÔNG lấy khoá này → reload không đóng băng đọc;
# phần build nặng (_load đọc DB) nằm trong khoá nên chỉ chặn reload khác, không chặn reader.
_reload_lock = threading.Lock()


def _refresh_dependent_caches(entities_map: dict | None = None) -> None:
    """Invalidate SEO DB snapshot and refresh autocorrect entity names when knowledge updates."""
    try:
        import seo
        seo.invalidate_db_snapshot()
    except Exception:
        pass
    if entities_map is not None:
        try:
            import autocorrect
            autocorrect.load_entity_names(entities_map)
        except Exception:
            pass


def reload():
    """Hot-reload data từ DB (sau admin CRUD / auto-learn / migrate).

    GĐ11.4: build nặng + swap dưới `_reload_lock` (tuần tự hoá reload). Endpoint /reload
    gọi qua asyncio.to_thread nên event loop KHÔNG bị đóng băng trong lúc đọc DB.
    Sau swap, vô hiệu adjacency để dựng lại theo _relationships mới (atomic-ish swap).
    """
    global _entities, _relationships, _itineraries, _adjacency, _adj_src
    with _reload_lock:
        new_e, new_r, new_i = _load()         # nặng (đọc DB) — chỉ chặn reload khác, không chặn reader
        _entities, _relationships, _itineraries = new_e, new_r, new_i
        _adjacency = None                     # vô hiệu index kề -> dựng lại lazy theo rel mới
        _adj_src = None
        _geo_buckets = None
        _geo_buckets_key = None
        src = _data_source
    _refresh_dependent_caches(new_e)
    return {"status": "ok", "entities": len(new_e),
            "itineraries": len(new_i), "source": src}


def sync_entity(entity_id: str) -> None:
    """Incrementally refresh or remove a single entity in _entities from DB."""
    global _geo_buckets, _geo_buckets_key
    if _entities is None:
        return
    try:
        from database import db
        eid = str(entity_id)
        row = db.get_entity(eid)
        with _reload_lock:
            if _entities is None:
                return
            if row:
                _entities[eid] = row
            else:
                _entities.pop(eid, None)
            _geo_buckets = None
            _geo_buckets_key = None
        _refresh_dependent_caches()
    except Exception:
        logger.debug("Incremental sync_entity failed for %s", entity_id, exc_info=True)


def _normalize_vn(text: str) -> str:
    """Bỏ dấu tiếng Việt để fuzzy match."""
    from search_contract import normalize_search_text
    return normalize_search_text(text)


# Common Vietnamese words that don't signal topical relevance
_RELEVANCE_STOPWORDS = frozenset({
    "gi", "la", "co", "cua", "va", "o", "dau", "the", "nao", "khong", "duoc",
    "cho", "den", "tu", "ve", "mot", "cac", "nay", "do", "gia", "re", "cao",
    "dep", "ngon", "hay", "nhat", "tot", "moi", "nhieu", "it", "lon", "nho",
    "di", "an", "mua", "xem", "tim", "bao", "may", "sao", "khi", "tai", "voi",
    # GĐ-audit: từ phân loại/thương mại quá chung (gây khớp giả: "nhà hàng"→Lệ "Hằng",
    # "Nhà hàng X") — KHÔNG phải dấu hiệu phân biệt. Không đụng từ nội dung đặc trưng.
    "nha", "hang", "buffet", "cap", "ve", "phong", "dat",
})


def query_relevance(query: str, entity: dict) -> bool:
    """Heuristic: does this entity plausibly match the query topic?

    Used as an abstention gate for the degraded (LLM-down) path so we don't list
    out-of-domain entities surfaced by weak BM25 token matches. An entity is
    relevant if EITHER:
      - the cleaned query (or a ≥4-char fragment) is a substring of the entity's
        name/summary, OR
      - a meaningful content token (len ≥ 3, not a stopword) from the query
        appears in the entity NAME (high-precision signal).
    """
    qn = _normalize_vn(query)
    if not qn:
        return False
    name_n = _normalize_vn(entity.get("name", ""))
    summary_n = _normalize_vn(entity.get("summary", ""))
    if len(qn) >= 4 and qn in f"{name_n} {summary_n}":
        return True

    name_tokens = set(name_n.split())
    return any(
        len(t) >= 3 and t not in _RELEVANCE_STOPWORDS and t in name_tokens
        for t in qn.split()
    )


# ── Query functions (tools cho agent) ──

ALL_MONTHS = list(range(1, 13))

MONTH_NAMES = {
    1: "tháng 1", 2: "tháng 2", 3: "tháng 3", 4: "tháng 4",
    5: "tháng 5", 6: "tháng 6", 7: "tháng 7", 8: "tháng 8",
    9: "tháng 9", 10: "tháng 10", 11: "tháng 11", 12: "tháng 12",
}


def season_text(e: dict) -> str:
    """Mô tả mùa vụ dạng text."""
    s = e.get("season")
    if not s:
        return "quanh năm"
    months = s.get("months", [])
    peak = s.get("peak", [])
    if not months:
        return "quanh năm"
    parts = []
    if peak:
        parts.append("mùa cao điểm " + ", ".join(MONTH_NAMES.get(m, str(m)) for m in peak))
    parts.append("mùa: " + ", ".join(MONTH_NAMES.get(m, str(m)) for m in months))
    return "; ".join(parts)

CARD_TYPES = ["experience", "product", "dish", "craft_village", "attraction", "accommodation",
              "person", "event", "history", "nature", "economy"]

# GĐ4.5: cấp hành chính của type=place. 'place' phi-hành-chính (level ngoài tập này) thực chất
# là quán/nhà hàng/doanh nghiệp/địa danh bị gán nhầm type=place -> nên cho vào tìm kiếm.
ADMIN_LEVELS = {"phuong", "xa", "tinh", "huyen", "quan", "thi-tran", "thanh-pho"}


def _is_searchable(e: dict) -> bool:
    """Entity hiển thị trong tìm kiếm: card-type, place phi-hành-chính (quán/DN), HOẶC facility (cơ quan)."""
    t = e.get("type")
    if t in CARD_TYPES or t == "facility":  # GĐ13: cho cơ quan nhà nước vào tìm kiếm
        return True
    return t == "place" and e.get("level") not in ADMIN_LEVELS

AREA_META = {
    **{
        area.slug: {"name": area.name, "emoji": area.emoji}
        for area in _PROVINCE.areas
    },
    _PROVINCE.multi_region_slug: {"name": _PROVINCE.multi_region_meta_name if hasattr(_PROVINCE, "multi_region_meta_name") else "Liên vùng", "emoji": "🧭"},
}

CURRENT_PROVINCE_SLUG = _PROVINCE.canonical_area_slug
CURRENT_ADMIN_LEVELS = frozenset({"xa", "phuong"})
_CURRENT_AREA_SLUGS = frozenset(_PROVINCE.area_slugs_tuple)
_CURRENT_AREA_NAMES = frozenset(area.name for area in _PROVINCE.areas)
CURRENT_AREA_ALIASES = {
    slug: CURRENT_PROVINCE_SLUG for slug in _CURRENT_AREA_SLUGS
}


def normalize_current_area(area: str | None) -> str | None:
    """Normalize a current-scope selector while preserving provenance fields."""
    if area is None:
        return None
    return CURRENT_AREA_ALIASES.get(str(area), str(area))


def normalize_current_areas(areas: list[str] | None) -> list[str]:
    """Normalize/dedupe a current-scope selector list in stable order."""
    if not areas:
        return [CURRENT_PROVINCE_SLUG]
    return list(dict.fromkeys(normalize_current_area(area) for area in areas if area))


def current_places() -> list[dict]:
    """Return the current administrative children of the configured province."""
    _ensure()
    return sorted(
        [
            entity
            for entity in _entities.values()
            if entity.get("type") == "place"
            and entity.get("level") in CURRENT_ADMIN_LEVELS
            and (
                entity.get("parentId") == CURRENT_PROVINCE_SLUG
                or entity.get("area") in _CURRENT_AREA_SLUGS
            )
        ],
        key=lambda place: place.get("name", ""),
    )


def current_scope_matches(entity: dict) -> bool:
    """Match content inside the current province, including legacy area buckets."""
    _ensure()
    if not isinstance(entity, dict):
        return False
    if (
        entity.get("type") == "place"
        and entity.get("level") in CURRENT_ADMIN_LEVELS
        and (
            entity.get("parentId") == CURRENT_PROVINCE_SLUG
            or entity.get("area") in _CURRENT_AREA_SLUGS
        )
    ):
        return True

    place = get_place(entity.get("id", ""))
    if place and (
        place.get("level") in CURRENT_ADMIN_LEVELS
        and (
            place.get("parentId") == CURRENT_PROVINCE_SLUG
            or place.get("area") in _CURRENT_AREA_SLUGS
        )
    ):
        return True

    attrs = entity.get("attributes") or {}
    return (
        entity.get("area") in _CURRENT_AREA_SLUGS
        or attrs.get("province_old") in _CURRENT_AREA_NAMES
    )


def get_entity(entity_id: str) -> dict | None:
    _ensure()
    return _entities.get(entity_id)


def get_place(entity_id: str) -> dict | None:
    """Trả về xã/phường mà entity thuộc về."""
    _ensure()
    e = _entities.get(entity_id)
    if not e:
        return None
    pid = e.get("placeId")
    return _entities.get(pid) if pid else None


def area_of(entity_id: str) -> str | None:
    p = get_place(entity_id)
    return p["area"] if p else None


def places(area: str = None) -> list[dict]:
    _ensure()
    out = [e for e in _entities.values()
           if e["type"] == "place" and e.get("parentId")]
    if area:
        out = [p for p in out if p.get("area") == area]
    return sorted(out, key=lambda p: p["name"])


_AREA_PROV = dict(_PROVINCE.area_names)


def _search_area_match(e: dict, area: str) -> bool:
    """GĐ: entity khớp bộ lọc area (qua places HOẶC province_old fallback)."""
    if area == CURRENT_PROVINCE_SLUG:
        return current_scope_matches(e)
    p = get_place(e["id"])
    if p and p.get("area") == area:
        return True
    prov = (e.get("attributes") or {}).get("province_old", "")
    return bool(prov and prov == _AREA_PROV.get(area, ""))


_geo_buckets: tuple[dict[str, list[dict]], dict[str, list[dict]]] | None = None
_geo_buckets_key: tuple[int, int] | None = None
_geo_lock = threading.Lock()


def _build_geo_buckets(entities: dict) -> tuple[dict[str, list[dict]], dict[str, list[dict]]]:
    by_place: dict[str, list[dict]] = {}
    by_area: dict[str, list[dict]] = {}
    for ent in entities.values():
        if ent.get("type") not in CARD_TYPES:
            continue
        pid = ent.get("placeId")
        if not pid:
            continue
        by_place.setdefault(pid, []).append(ent)
        pl = entities.get(pid) or {}
        ar = pl.get("area")
        if ar:
            by_area.setdefault(ar, []).append(ent)
    return by_place, by_area


def _get_geo_buckets() -> tuple[dict[str, list[dict]], dict[str, list[dict]]]:
    """Self-healing index (by_place, by_area) for CARD_TYPES entities."""
    global _geo_buckets, _geo_buckets_key
    entities = _entities or {}
    cur_key = (id(_entities), len(entities))
    if _geo_buckets is not None and _geo_buckets_key == cur_key:
        return _geo_buckets
    with _geo_lock:
        if _geo_buckets is None or _geo_buckets_key != cur_key:
            _geo_buckets = _build_geo_buckets(entities)
            _geo_buckets_key = cur_key
    return _geo_buckets


def _entity_searchable_text(e: dict) -> str:
    place_info = get_place(e["id"]) or {}
    attrs = e.get("attributes") or {}
    return " ".join(filter(None, (
        e.get("name"), e.get("summary"),
        place_info.get("alias"), place_info.get("legacyArea"), place_info.get("name"),
        attrs.get("ward"), attrs.get("district"),
        attrs.get("province_old"), attrs.get("address"),
    ))).lower()


def _search_q_match(e: dict, q: str, ql: str | None = None, ql_norm: str | None = None) -> bool:
    """GĐ: entity khớp truy vấn text q (so cả bản gốc lẫn bản normalize dấu)."""
    ql_val = ql if ql is not None else q.lower()
    searchable = _entity_searchable_text(e)
    if ql_val in searchable:
        return True
    norm_val = ql_norm if ql_norm is not None else _normalize_vn(q)
    return bool(norm_val and norm_val in _normalize_vn(searchable))


def _search_month_ok(e: dict, month: int) -> bool:
    """GĐ: entity qua bộ lọc month (guard mùa, tách nguyên văn)."""
    season = e.get("season")
    if season and month not in season.get("months", ALL_MONTHS):
        return False
    return True


def _search_ocop_ok(e: dict) -> bool:
    """GĐ: entity qua bộ lọc ocop_only (tách nguyên văn)."""
    return is_ocop_certified(e)


def _search_matches_scalar_filters(e, entity_type, place_id):
    """GĐ: guard searchable + entity_type + place_id (tách nguyên văn)."""
    if not _is_searchable(e):  # GĐ4.5: gồm cả place phi-hành-chính (quán/nhà hàng)
        return False
    if entity_type and e["type"] != entity_type:
        return False
    if place_id and e.get("placeId") != place_id:
        return False
    return True


def _search_matches_facet_filters(e, area, month, ocop_only, q):
    """GĐ: guard area + month + ocop_only + q (tách nguyên văn)."""
    if area and not _search_area_match(e, area):
        return False
    if month and not _search_month_ok(e, month):
        return False
    if ocop_only and not _search_ocop_ok(e):
        return False
    if q and not _search_q_match(e, q):
        return False
    return True


def _search_matches_filters(e, entity_type, area, place_id, month, ocop_only, q):
    """GĐ: entity qua toàn bộ bộ lọc của search_entities (guard tách nguyên văn)."""
    return (
        _search_matches_scalar_filters(e, entity_type, place_id)
        and _search_matches_facet_filters(e, area, month, ocop_only, q)
    )


def _search_fallback_sort(results: list[dict], month: int) -> None:
    """GĐ: sắp xếp fallback theo mùa khi thiếu smart_rank (in-place, giữ nguyên logic)."""
    def score(e):
        s = e.get("season")
        if not month or not s:
            return 1
        if month in (s.get("peak") or []):
            return 4
        if month in s.get("months", []):
            return 3
        return 1
    results.sort(key=score, reverse=True)


def search_entities(
    q: str = None,
    entity_type: str = None,
    area: str = None,
    place_id: str = None,
    month: int = None,
    ocop_only: bool = False,
    limit: int = 20,
) -> list[dict]:
    """Tìm kiếm entities theo nhiều tiêu chí."""
    _ensure()
    results = [
        e for e in _entities.values()
        if _search_matches_filters(e, entity_type, area, place_id, month, ocop_only, q)
    ]

    # Smart ranking: popularity + season + content richness
    try:
        from smart_rank import smart_score
        results.sort(key=lambda e: smart_score(e, month=month), reverse=True)
    except ImportError:
        _search_fallback_sort(results, month)

    return results[:limit]


def seasonal_now(month: int) -> list[dict]:
    """Sản phẩm/trải nghiệm đang vào mùa."""
    _ensure()
    results = []
    for e in _entities.values():
        if e["type"] not in ("product", "experience"):
            continue
        s = e.get("season")
        if not s:
            continue
        if month in (s.get("peak") or []):
            results.append(e)
    return results[:10]


_REL_FWD = {
    "hosts": "Tổ chức",
    "offered_by": "Đặt qua",
    "made_by": "Sản xuất bởi",
    "produced_in": "Sản xuất tại",
    "supplies_to": "Cung ứng cho",
    "near": "Gần",
}
_REL_BWD = {
    "hosts": "Diễn ra tại",
    "offered_by": "Cung cấp",
    "made_by": "Sản phẩm",
    "produced_in": "Đặc sản",
    "supplies_to": "Nguồn cung",
    "near": "Gần",
}


def related(entity_id: str) -> list[dict]:
    """Các thực thể liên quan qua relationships."""
    _ensure()
    out = []
    for r in (_get_adjacency().get(entity_id) or []):  # GĐ11.2: chỉ duyệt cạnh kề entity này
        if r["from"] == entity_id and r["to"] in _entities:
            other = _entities[r["to"]]
            out.append({"label": _REL_FWD.get(r["type"], r["type"]),
                        "entity": other["name"], "id": other["id"]})
        elif r["to"] == entity_id and r["from"] in _entities:
            other = _entities[r["from"]]
            out.append({"label": _REL_BWD.get(r["type"], r["type"]),
                        "entity": other["name"], "id": other["id"]})
    return out


def _source_ref(entity: dict) -> str | None:
    """Trích 1 giá trị nguồn để hiển thị danh bạ: ưu tiên URL, rồi tới title.

    `source` trong dữ liệu thật là list-of-dict (dạng export, vd
    ``[{"title": "curated"}, {"title": "...", "url": "..."}]``); code cũ giả định
    dict đơn nên crash ``'list' object has no attribute 'get'`` (bug 2026-07-10).
    Chuẩn hoá cả list / dict / str để không crash và giữ đúng ý cũ (url || title).
    """
    source = entity.get("source")
    items = source if isinstance(source, list) else [source]
    title = None
    for s in items:
        if isinstance(s, dict):
            if s.get("url"):
                return s["url"]
            if title is None and s.get("title"):
                title = s["title"]
        elif isinstance(s, str) and s and title is None:
            title = s
    return title


def directory_search(query: str, limit: int = 12) -> list[dict]:
    """GĐ13: tra danh bạ cơ quan (facility) theo tên cơ quan HOẶC tên xã/phường.

    Trả [{name, office_kind, address, phone, hours, ward, source, updated_at}].
    Trống nếu chưa nạp dữ liệu danh bạ thật (13.6).
    """
    _ensure()
    qn = _normalize_vn(query or "")
    out = []
    for e in _entities.values():
        if e.get("type") != "facility":
            continue
        ward = _entities.get(e.get("placeId")) or {}
        hay = _normalize_vn(f"{e.get('name', '')} {ward.get('name', '')}")
        if not qn or qn in hay:
            attrs = e.get("attributes") or {}
            out.append({
                "name": e.get("name"),
                "office_kind": attrs.get("office_kind"),
                "address": attrs.get("address"),
                "phone": attrs.get("phone"),
                "hours": attrs.get("hours"),
                "ward": ward.get("name"),
                "source": _source_ref(e),
                "updated_at": e.get("updatedAt"),
            })
        if len(out) >= limit:
            break
    return out


def get_itinerary(itinerary_id: str) -> dict | None:
    _ensure()
    return _itineraries.get(itinerary_id)


def list_itineraries(area: str = None) -> list[dict]:
    _ensure()
    out = list(_itineraries.values())
    if area:
        if area == CURRENT_PROVINCE_SLUG:
            out = [
                it for it in out
                if normalize_current_area(it.get("area")) == CURRENT_PROVINCE_SLUG
                or any(
                    normalize_current_area(item) == CURRENT_PROVINCE_SLUG
                    for item in (it.get("areas") or [])
                )
            ]
        else:
            out = [it for it in out if it.get("area") == area or area in (it.get("areas") or [])]
    return out


def stats() -> dict:
    _ensure()
    by_type = {}
    for e in _entities.values():
        if e["type"] in CARD_TYPES:
            by_type[e["type"]] = by_type.get(e["type"], 0) + 1
    all_places = places()
    return {
        "total_content": sum(by_type.values()),
        "by_type": by_type,
        "places": len(all_places),
        "phuong": sum(1 for p in all_places if p.get("level") == "phuong"),
        "xa": sum(1 for p in all_places if p.get("level") == "xa"),
        "itineraries": len(_itineraries),
    }


def health_check() -> dict:
    """Quick readiness probe for the knowledge layer."""
    _ensure()
    entity_count = len(_entities) if _entities else 0
    return {
        "status": "ok" if entity_count > 0 else "degraded",
        "data_source": _data_source or "unknown",
        "entity_count": entity_count,
        "relationship_count": len(_relationships) if _relationships else 0,
        "itinerary_count": len(_itineraries) if _itineraries else 0,
    }


def compare_areas(area_1: str, area_2: str) -> dict:
    """So sánh 2 khu vực theo nhiều tiêu chí."""
    _ensure()
    _, by_area = _get_geo_buckets()

    def area_stats(area: str) -> dict:
        area_entities = by_area.get(area, ())
        by_type: dict[str, int] = {}
        for e in area_entities:
            etype = e["type"]
            by_type[etype] = by_type.get(etype, 0) + 1

        ps = places(area)
        return {
            "area": area,
            "area_name": AREA_META.get(area, {}).get("name", area),
            "total_content": len(area_entities),
            "by_type": by_type,
            "places_count": len(ps),
            "highlights": _top_entities(area, 5),
        }

    return {
        "area_1": area_stats(area_1),
        "area_2": area_stats(area_2),
    }


def _top_entities(area: str, limit: int = 5) -> list[dict]:
    """Top entities của 1 area."""
    _ensure()
    _, by_area = _get_geo_buckets()
    entries = sorted(by_area.get(area, ()), key=lambda e: e.get("name", ""))
    return [
        {"id": e["id"], "name": e["name"], "type": e["type"], "summary": e.get("summary", "")[:100]}
        for e in entries[:limit]
    ]


def _nearby_same_place(nearby, entity_id, pid, limit):
    """GĐ: gom entity cùng placeId qua chỉ mục O(1) _get_geo_buckets."""
    if not pid:
        return
    by_place, _ = _get_geo_buckets()
    for other in by_place.get(pid, ()):
        if len(nearby) >= limit:
            break
        if other["id"] == entity_id:
            continue
        nearby.append({"id": other["id"], "name": other["name"], "type": other["type"],
                       "summary": other.get("summary", "")[:80], "proximity": "cùng xã/phường"})


def _nearby_same_area(nearby, entity_id, pid, area, limit):
    """GĐ: gom entity cùng area qua chỉ mục O(1) _get_geo_buckets."""
    if not (len(nearby) < limit and area):
        return
    _, by_area = _get_geo_buckets()
    for other in by_area.get(area, ()):
        if other["id"] == entity_id or other.get("placeId") == pid:
            continue
        nearby.append({"id": other["id"], "name": other["name"], "type": other["type"],
                       "summary": other.get("summary", "")[:80], "proximity": "cùng khu vực"})
        if len(nearby) >= limit:
            break


def _nearby_via_relationships(nearby, entity_id, limit):
    """GĐ: gom entity qua relationships (khối 3, tách nguyên văn — mutate nearby)."""
    if len(nearby) >= limit:
        return
    seen_ids = {n["id"] for n in nearby}
    for r in related(entity_id):
        if len(nearby) >= limit:
            break
        rid = r["id"]
        if rid not in seen_ids:
            re_entity = _entities.get(rid)
            if re_entity:
                seen_ids.add(rid)
                nearby.append({"id": rid, "name": r["entity"], "type": re_entity.get("type", ""),
                               "summary": re_entity.get("summary", "")[:80], "proximity": r["label"]})


def nearby_entities(entity_id: str, limit: int = 8) -> list[dict]:
    """Tìm entities gần 1 entity (cùng placeId hoặc cùng area)."""
    _ensure()
    e = _entities.get(entity_id)
    if not e:
        return []

    pid = e.get("placeId")
    place = _entities.get(pid) if pid else None
    area = place.get("area") if place else None

    nearby = []
    _nearby_same_place(nearby, entity_id, pid, limit)          # 1. Cùng placeId
    _nearby_same_area(nearby, entity_id, pid, area, limit)     # 2. Cùng area (nếu chưa đủ)
    _nearby_via_relationships(nearby, entity_id, limit)        # 3. Qua relationships

    return nearby[:limit]


def entity_detail(entity_id: str) -> dict | None:
    """Thông tin đầy đủ về 1 entity, bao gồm place + related."""
    _ensure()
    e = _entities.get(entity_id)
    if not e:
        return None
    place = get_place(entity_id)
    rels = related(entity_id)
    area = place["area"] if place else None
    return {
        **e,
        "place_name": place["name"] if place else None,
        "place_alias": place.get("alias") if place else None,
        "legacy_area": place.get("legacyArea") if place else None,
        "area": area,
        "area_name": AREA_META.get(area, {}).get("name") if area else None,
        "related": rels,
    }
