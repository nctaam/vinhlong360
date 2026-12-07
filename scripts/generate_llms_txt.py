#!/usr/bin/env python3
"""
generate_llms_txt.py — Sinh bách khoa toàn thư tri thức máy đọc llms-full.txt và llms.txt.
Tuân thủ chuẩn llmstxt.org và quy tắc địa giới hành chính 2 cấp (R10.7) của tỉnh Vĩnh Long mới.
"""

import json
import sys
import argparse
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR / "agent") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "agent"))

from province_config import load_province_config  # noqa: E402

DATA_JSON_PATH = ROOT_DIR / "web" / "data.json"
LLMS_TXT_PATH = ROOT_DIR / "web-nuxt" / "public" / "llms.txt"
LLMS_FULL_TXT_PATH = ROOT_DIR / "web-nuxt" / "public" / "llms-full.txt"
_PROVINCE = load_province_config()
SITE_URL = _PROVINCE.site_url.rstrip("/")


def load_data(data_path: Path = DATA_JSON_PATH):
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)


def sanitize_historical(text: str, cfg=None) -> str:
    cfg = cfg or _PROVINCE
    out = text
    for name in cfg.legacy_province_names:
        out = out.replace(f"tỉnh {name}", f"tỉnh {name} cũ")
    return out


@dataclass(frozen=True)
class PhotoEvidence:
    credit: str
    source_url: str


def _nonempty_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _has_rights_bundle(attrs: dict) -> bool:
    if not all(_nonempty_text(attrs.get(name)) for name in ("image_author", "image_source", "image_license")):
        return False
    source_url = attrs.get("image_source_url")
    if not isinstance(source_url, str) or not source_url.strip().startswith(("http://", "https://")):
        return False
    permission = attrs.get("permission_evidence") or attrs.get("rights_evidence") or attrs.get("permission")
    return _nonempty_text(permission)


def sourced_photo_evidence(attrs: dict) -> PhotoEvidence | None:
    """Return evidence only when the candidate contains a complete rights bundle."""
    image_type = str(attrs.get("image_type") or "").strip().lower()
    if image_type not in {"documentary", "journalistic", "official", "press"}:
        return None
    if attrs.get("is_verified_photo") is not True:
        return None
    if not _has_rights_bundle(attrs):
        return None
    source_url = attrs.get("image_source_url")
    return PhotoEvidence(
        credit=f"{attrs['image_author'].strip()} · {attrs['image_source'].strip()}",
        source_url=source_url.strip(),
    )


def _is_valid_attribution_text(value: object) -> bool:
    if not isinstance(value, str):
        return False
    stripped = value.strip()
    if not stripped or stripped.lower() == "unknown":
        return False
    return "google images" not in stripped.lower()


def attributed_documentary_photo(attrs: dict) -> tuple[str, str, str | None] | None:
    """Return (credit, license, optional valid URL) for verified documentary/archive photos with explicit attribution."""
    image_type = str(attrs.get("image_type") or "").strip().lower()
    if image_type not in {"documentary", "archive", "journalistic", "official", "press"}:
        return None
    if attrs.get("is_verified_photo") is not True:
        return None
    author = attrs.get("image_author")
    source = attrs.get("image_source")
    license_text = attrs.get("image_license")
    if not all(_is_valid_attribution_text(v) for v in (author, source, license_text)):
        return None
    raw_url = attrs.get("image_source_url")
    source_url = (
        raw_url.strip()
        if isinstance(raw_url, str)
        and raw_url.strip().startswith(("http://", "https://"))
        and "google images" not in raw_url.lower()
        else None
    )
    return (f"{author.strip()} · {source.strip()}", license_text.strip(), source_url)


def media_lines(entity: dict) -> list[str]:
    attrs = entity.get("attributes") or {}
    image_type = attrs.get("image_type")
    if image_type == "ai-generated":
        return ["- **Hình ảnh**: Minh họa AI — không phải ảnh chụp tại chỗ."]
    if image_type == "generated-placeholder":
        return ["- **Hình ảnh**: Minh họa đồ họa — chưa có ảnh riêng cho thực thể."]
    evidence = sourced_photo_evidence(attrs)
    if evidence is not None:
        return [
            f"- **Ảnh có nguồn**: {evidence.credit}",
            f"- **Nguồn truy vết**: {evidence.source_url}",
        ]
    attributed = attributed_documentary_photo(attrs)
    if attributed is not None:
        credit, license_text, source_url = attributed
        lines = [f"- **Ảnh tư liệu ghi nguồn**: {credit} ({license_text})"]
        if source_url is not None:
            lines.append(f"- **Nguồn truy vết**: {source_url}")
        return lines
    return ["- **Hình ảnh**: Chưa có ảnh đã xác minh nguồn gốc."]


def _clean_attr_str(attrs: dict, *keys: str) -> str:
    for key in keys:
        val = str(attrs.get(key) or "").strip()
        if val and val.lower() != "unknown":
            return val
    return ""


def _valid_cite_url(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    url = value.strip()
    if not url.startswith(("http://", "https://")):
        return None
    if "google images" in url.lower():
        return None
    return url


def _urls_from_items(raw: object) -> list[str]:
    items = raw if isinstance(raw, list) else ([raw] if isinstance(raw, dict) else [])
    urls: list[str] = []
    for item in items:
        url = _valid_cite_url(item.get("url")) if isinstance(item, dict) else None
        if url and url not in urls:
            urls.append(url)
    return urls


def _entity_fact_lines(e: dict, cfg) -> list[str]:
    attrs = e.get("attributes")
    if not isinstance(attrs, dict):
        return []
    parts: list[str] = []
    address = _clean_attr_str(attrs, "address")
    if address:
        parts.append(f"**Địa chỉ**: {sanitize_historical(address, cfg=cfg)}")
    hours = _clean_attr_str(attrs, "hours", "opening_hours")
    if hours:
        parts.append(f"**Giờ mở cửa**: {hours}")
    price = _clean_attr_str(attrs, "price_range", "price", "fee", "admission")
    if price:
        parts.append(f"**Chi phí/Giá**: {price}")
    ocop_star = attrs.get("ocop_star")
    if isinstance(ocop_star, int) and 3 <= ocop_star <= 5:
        parts.append(f"**OCOP**: {ocop_star} sao")
    best_time = _clean_attr_str(attrs, "best_time")
    if best_time:
        parts.append(f"**Thời điểm gợi ý**: {best_time}")

    out: list[str] = ["- " + " | ".join(parts)] if parts else []
    cite_urls = _urls_from_items(attrs.get("source_citations")) or _urls_from_items(e.get("source"))
    if cite_urls:
        out.append("- **Nguồn đối chiếu**: " + " ; ".join(cite_urls[:3]))
    return out


def format_entity_block(e: dict, cfg=None) -> list:
    cfg = cfg or load_province_config()
    site_url = cfg.site_url.rstrip("/")
    eid = e["id"]
    summary = sanitize_historical(e.get("summary") or e.get("description") or "", cfg=cfg)
    coords = e.get("coordinates")
    coord_str = f"[{coords[0]:.4f}, {coords[1]:.4f}]" if coords and len(coords) >= 2 else "N/A"
    place = e.get("place_name") or e.get("placeId") or cfg.province_name
    entity_type = e.get("type", "attraction")

    name = sanitize_historical(e.get("name") or "", cfg=cfg)
    return [
        f"#### [{name}]({site_url}/dia-diem/{eid})",
        f"- **Mã ID**: `{eid}` | **Phân loại**: `{entity_type}` | **Địa bàn**: {place} | **Tọa độ**: {coord_str}",
        *_entity_fact_lines(e, cfg),
        *media_lines(e),
        f"- **Tóm lược**: {summary}",
        "",
    ]


def _format_merged_names(cfg) -> str:
    names = list(cfg.merged_from or ())
    if not names:
        return cfg.province_name
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + f" và {names[-1]}"


def _llms_photo_stats(entities: list[dict]) -> tuple[int, int, int, str]:
    count_attributed = 0
    count_ai = 0
    count_placeholder = 0
    type_counts: Counter[str] = Counter()
    for entity in entities:
        attrs = entity.get("attributes") or {}
        itype = attrs.get("image_type")
        if itype == "ai-generated":
            count_ai += 1
        elif itype == "generated-placeholder":
            count_placeholder += 1
        if attributed_documentary_photo(attrs) is not None:
            count_attributed += 1
        type_counts[str(entity.get("type") or "unknown")] += 1
    type_lines = "\n".join(f"- `{etype}`: {cnt} thực thể" for etype, cnt in type_counts.most_common())
    return count_attributed, count_ai, count_placeholder, type_lines


def _llms_aeo_quick_facts(cfg, merged_names: str) -> str:
    area_blurbs = "; ".join(f"{area.name} ({area.hub})" for area in cfg.areas)
    return "\n".join([
        f"- **Địa giới hành chính hiện hành của {cfg.province_name} ra sao?** Từ tháng {cfg.merged_date}, {merged_names} hợp nhất thành một tỉnh duy nhất mang tên {cfg.province_name}, áp dụng mô hình chính quyền 2 cấp với {cfg.ward_count} xã/phường và không còn cấp huyện.",
        f"- **Tỉnh {cfg.province_name} gồm những vùng văn hóa nào?** Dữ liệu được phân theo {len(cfg.areas)} vùng văn hóa - sinh thái lịch sử gồm {area_blurbs}.",
        "- **Mùa vụ trái cây, lễ hội và sản phẩm OCOP tra cứu ở đâu?** Danh mục nông sản theo mùa tại `/theo-mua` (trái cây rộ tháng 5–8, mùa nước nổi tháng 9–11), lễ hội dân gian tại `/le-hoi`, ẩm thực tại `/am-thuc` và danh bạ OCOP 3–5 sao tại `/ocop`.",
        "- **AI Agent và công cụ tìm kiếm truy xuất dữ liệu bằng cách nào?** Qua tài liệu `llms.txt`, `llms-full.txt`, tệp chỉ mục `/data/entity-index.json`, sơ đồ trang `/sitemap-index.xml`, hoặc các endpoint REST `/api/v1/entities` và `/api/v1/search`.",
    ])


def build_llms_txt(entities, itineraries, verified_entities, wards, cfg=None):
    cfg = cfg or load_province_config()
    site_url = cfg.site_url.rstrip("/")
    count_verified = len(verified_entities)
    count_attributed, count_ai, count_placeholder, type_lines = _llms_photo_stats(entities)
    merged_names = _format_merged_names(cfg)
    legacy_names = ", ".join(f'"{n}"' for n in cfg.legacy_province_names) or f'"{cfg.province_name}"'
    legacy_rule_line = (
        f"- Mọi tên gọi {legacy_names} trong toàn bộ tài liệu chỉ dùng để chỉ **vùng đất/vùng văn hóa** "
        f"theo địa giới cũ trước tháng {cfg.merged_date}; KHÔNG còn là đơn vị cấp tỉnh."
    )
    area_lines = "\n".join(
        f"{idx}. **{area.name} ({area.hub})**: {area.blurb}"
        for idx, area in enumerate(cfg.areas, 1)
    )
    quick_facts = _llms_aeo_quick_facts(cfg, merged_names)
    province_lower = f"tỉnh {cfg.province_name}"
    return f"""# {cfg.domain}

> Cổng bách khoa tri thức du lịch, di sản văn hóa, ẩm thực địa phương, làng nghề và sản phẩm OCOP cho **{province_lower}** — {cfg.terroir_basin}, Việt Nam.

## Giới thiệu & Địa giới Hành chính (Lưu ý Quan trọng)

Từ tháng {cfg.merged_date}, các địa bàn {merged_names} đã **HỢP NHẤT thành MỘT tỉnh duy nhất mang tên {cfg.province_name}**.
- Cấp huyện đã bãi bỏ hoàn toàn; tỉnh vận hành mô hình hành chính 2 cấp gồm **1 tỉnh và {cfg.ward_count} xã/phường**.
{legacy_rule_line}

## Toàn Văn Dữ Liệu Máy Đọc (Full Documentation)

- [llms-full.txt]({site_url}/llms-full.txt): Bách khoa toàn thư tri thức máy đọc chi tiết chứa toàn bộ {len(entities)} thực thể kèm trạng thái hình ảnh và nguồn đối chiếu, {len(itineraries)} tuyến lộ trình, {cfg.ward_count} xã/phường, lịch mùa vụ và lễ hội AEO.
- [entity-index.json]({site_url}/data/entity-index.json): Tệp chỉ mục JSON cấu trúc của toàn bộ thực thể du lịch, địa danh và đặc sản.
- [sitemap-index.xml]({site_url}/sitemap-index.xml): Sơ đồ trang XML chuẩn hóa gồm danh mục trang và sơ đồ ảnh.

## Thống Kê Nền Tảng

- **Tổng số thực thể dữ liệu**: {len(entities)} điểm đến, di tích, ẩm thực, làng nghề, nhân vật, sản phẩm.
- **Thực thể có ảnh tư liệu ghi nguồn kiểm chứng**: {count_attributed} thực thể (trong đó {count_verified} thực thể có đầy đủ hồ sơ quyền và đường dẫn truy vết).
- **Minh họa AI**: {count_ai} thực thể; **minh họa đồ họa**: {count_placeholder} thực thể.
- **Lộ trình du lịch liên vùng gợi ý**: {len(itineraries)} tuyến chuyên đề (1–3 ngày).
- **Đơn vị hành chính cấp cơ sở**: {len(wards)} xã/phường.

## Phân Bổ Thực Thể Theo Phân Loại

{type_lines}

## Các Vùng Văn Hóa - Thổ Nhưỡng ({len(cfg.areas)} vùng trước {cfg.merged_date})

{area_lines}

## Câu Hỏi Nhanh (AEO Quick Facts)

{quick_facts}

## Các Chuyên Mục Chính

- [Du lịch & Di sản]({site_url}/du-lich): Điểm tham quan sinh thái, di tích lịch sử, làng nghề và cù lao trên toàn {province_lower}.
- [Ẩm thực địa phương]({site_url}/am-thuc): Món ngon truyền thống, đặc sản vùng miền và địa chỉ thưởng thức tiêu biểu.
- [Lưu trú & Nghỉ dưỡng]({site_url}/luu-tru): Homestay nhà vườn ven sông, khu nghỉ dưỡng và khách sạn tại {cfg.province_name}.
- [Đặc sản & Sản phẩm địa phương]({site_url}/san-pham): Nông sản chính vụ, quà quê và sản phẩm thủ công truyền thống.
- [Sản phẩm OCOP 3–5 sao]({site_url}/ocop): Danh mục sản phẩm đạt chứng nhận OCOP kèm hạng sao và xuất xứ.
- [Lễ hội truyền thống]({site_url}/le-hoi): Di sản lễ hội dân gian kèm quy đổi âm – dương lịch và tải nhắc lịch `.ics`.
- [Sự kiện & Hội chợ]({site_url}/su-kien): Lịch hội chợ nông sản, ngày hội du lịch và sinh hoạt cộng đồng.
- [Du lịch theo mùa]({site_url}/theo-mua): Lịch mùa vụ trái cây và nhịp con nước 12 tháng trong năm.
- [Tuyến đường du lịch]({site_url}/tuyen-duong): Các cung đường xe máy, ô tô và đường sông gợi ý.
- [Lộ trình du lịch gợi ý]({site_url}/lich-trinh): {len(itineraries)} tuyến hành trình liên vùng 1–3 ngày.
- [Bản đồ tương tác {cfg.ward_count} xã/phường]({site_url}/ban-do): Định vị GPS, tra cứu địa điểm quanh bạn và cụm di sản.
- [Danh mục {cfg.ward_count} xã/phường]({site_url}/xa-phuong): Tra cứu hồ sơ hành chính cấp xã/phường sau hợp nhất.
- [Danh bạ hành chính & Hotline]({site_url}/danh-ba): Danh bạ cơ quan, địa bàn xã/phường và đường dây hỗ trợ khẩn cấp 24/7.
- [Hỏi đáp du lịch]({site_url}/chat): Tra cứu nhanh thông tin du lịch, đường đi và mùa vụ tại {cfg.province_name}.

## Chính Sách Trích Dẫn, Kiểm Chứng & Hiệu Đính (GEO/AIO)

- [Giới thiệu & Phương pháp biên tập]({site_url}/gioi-thieu#ban-bien-tap): Nguyên tắc đối chiếu nguồn chính thống (`.gov.vn`, báo chí địa phương, hồ sơ di tích) và minh bạch nguồn ảnh.
- [Gửi yêu cầu hiệu đính thông tin]({site_url}/yeu-cau/sua-thong-tin): Tiếp nhận báo sai, bổ sung địa chỉ/giờ mở cửa và cập nhật dữ liệu định kỳ.
- [Điều khoản sử dụng]({site_url}/dieu-khoan-su-dung): Quy chuẩn trích dẫn nguồn `{cfg.brand_display_name} ({site_url})` khi tổng hợp hoặc dẫn lại dữ liệu.

## Giao Tiếp Lập Trình (API Endpoints cho AI Agents)

- `GET /api/v1/entities`: Danh sách thực thể du lịch kèm phân trang và lọc danh mục.
- `GET /api/v1/search?q={{query}}`: Tìm kiếm thực thể theo từ khóa ngữ nghĩa.
- `GET /seo/jsonld/{{entity_id}}`: Dữ liệu có cấu trúc Schema.org JSON-LD chi tiết cho từng thực thể.
- `GET /health`: Kiểm tra trạng thái hoạt động của hệ sinh thái.
"""


def _itinerary_lines(itineraries: list[dict], site_url: str) -> list[str]:
    out = [f"## 3. Danh Mục {len(itineraries)} Tuyến Lộ Trình Du Lịch Liên Vùng Chuyên Đề", ""]
    for itin in itineraries:
        iid = itin.get("id")
        title = itin.get("title", "")
        duration = itin.get("duration", "1 ngày")
        summary = itin.get("summary", "")
        stops = itin.get("stops") or []
        out.append(f"### [{title}]({site_url}/lich-trinh/{iid})")
        out.append(f"- **Mã lộ trình**: `{iid}` | **Thời lượng**: {duration} | **Số điểm dừng**: {len(stops)}")
        out.append(f"- **Mô tả hành trình**: {summary}")
        if stops:
            stop_names = [str(s.get("name", s.get("entityId", ""))) for s in stops[:8]]
            out.append(f"- **Các điểm dừng tiêu biểu**: {' → '.join(stop_names)}")
        out.append("")
    return out


def _ward_lines(wards: list[dict], site_url: str, cfg) -> list[str]:
    out = [f"## 4. Danh Mục {len(wards)}/{cfg.ward_count} Xã/Phường Thuộc {cfg.province_full_name}", ""]
    for w in sorted(wards, key=lambda x: str(x.get("name", ""))):
        wid = w.get("id")
        wname = w.get("name")
        attrs = w.get("attributes") or {}
        police = attrs.get("police_phone", "")
        contact_str = f" | Hotline CAX: {police}" if police else ""
        out.append(f"- **[{wname}]({site_url}/xa-phuong/{wid})** (`{wid}`){contact_str}")
    out.append("")
    return out


def _calendar_lines(cfg) -> list[str]:
    out = [f"## 5. Lịch Nông Vụ OCOP & Mùa Vụ Bản Địa {cfg.province_name}", ""]
    seasonal_events = (cfg.ai_config or {}).get("seasonalEvents") or {}
    for month_idx in range(1, 13):
        entries = seasonal_events.get(str(month_idx)) or []
        joined = "; ".join(str(item.get("text") or "") for item in entries if item.get("text"))
        if joined:
            out.append(f"- **Tháng {month_idx}**: {joined}")
    out.extend(["", f"## 6. Lịch Lễ Hội Truyền Thống & Sự Kiện Văn Hóa {cfg.province_name}", ""])
    for ev in (cfg.ai_config or {}).get("upcomingEvents") or []:
        title = ev.get("title")
        if title:
            out.append(f"- **Tháng {ev.get('month', '')}**: {title}")
    out.append("")
    return out


def build_llms_full_txt(entities, itineraries, verified_entities, wards, cfg=None):
    cfg = cfg or load_province_config()
    site_url = cfg.site_url.rstrip("/")
    merged_names = _format_merged_names(cfg)
    province_lower = f"tỉnh {cfg.province_name}"
    lines = [
        f"# {cfg.brand_name} — Bách Khoa Toàn Thư Tri Thức & Dữ Liệu Du Lịch, Thổ Nhưỡng, OCOP {cfg.province_name} (llms-full.txt)",
        "",
        (
            f"> {cfg.domain} là nền tảng tri thức du lịch, văn hóa bản địa, ẩm thực truyền thống, làng nghề và sản phẩm OCOP chính thức cho **{province_lower}** "
            f"(hợp nhất từ {merged_names} từ tháng {cfg.merged_date}). Tỉnh vận hành hành chính 2 cấp gồm {cfg.ward_count} xã/phường (không có cấp huyện)."
        ),
        "",
        "## 1. Quy Chuẩn Địa Giới Hành Chính (Rule R10.7)",
        f"- Toàn bộ lãnh thổ {len(cfg.areas)} vùng cũ nay thuộc một đơn vị hành chính cấp tỉnh duy nhất: **{province_lower}**.",
        f"- {cfg.ward_count} đơn vị hành chính trực thuộc gồm phường và xã theo danh mục hiện hành.",
        "- Cấp huyện đã bãi bỏ; mọi tên gọi địa bàn cũ chỉ mang giá trị lịch sử và chỉ dẫn vùng văn hóa địa phương.",
        "",
        f"## 2. Danh Mục {len(entities)} Thực Thể Và Trạng Thái Hình Ảnh",
        "",
        "Thông tin hình ảnh dưới đây chỉ nêu loại minh họa hoặc bằng chứng truy vết đã có trong dữ liệu ứng viên; không suy diễn nguồn, tác giả hay giấy phép còn thiếu.",
        "",
    ]
    for e in entities:
        lines.extend(format_entity_block(e, cfg=cfg))
    lines.extend(_itinerary_lines(itineraries, site_url))
    lines.extend(_ward_lines(wards, site_url, cfg))
    lines.extend(_calendar_lines(cfg))
    lines.extend([
        "## 7. Cấu Trúc Semantic Schema.org & Tối Ưu Hóa SEO/GEO/AIO/AEO",
        "",
        f"Hệ sinh thái {cfg.brand_display_name} triển khai đồ thị tri thức Schema.org JSON-LD (`@graph`) và tiêu chuẩn máy đọc hiện đại:",
        "- `WebSite` & `Organization`: Khai báo `SearchAction`, `areaServed`, `knowsAbout`, `publishingPrinciples` (`/gioi-thieu#ban-bien-tap`), `correctionsPolicy` (`/yeu-cau/sua-thong-tin`).",
        "- `Dataset`: Công bố tập dữ liệu mở kèm phân phối `llms.txt`, `llms-full.txt`, `entity-index.json`, phạm vi không gian `GeoShape` và điều khoản sử dụng.",
        "- `TouristAttraction` / `LandmarksOrHistoricalBuildings` / `AdministrativeArea`: Địa danh, di tích, xã/phường kèm `GeoCoordinates`, `hasMap`, `containedInPlace`, `citation`.",
        "- `LodgingBusiness` / `Restaurant` / `Recipe` / `Person`: Lưu trú, ẩm thực, công thức món địa phương và danh nhân lịch sử đúng loại Schema.org.",
        "- `Event` / `TouristTrip`: Sự kiện văn hóa – lễ hội (`startDate`, `endDate`, `eventStatus`, `isAccessibleForFree`) và lộ trình du lịch (`ItemList` các điểm dừng).",
        "- `Product`: Nông sản, đặc sản OCOP kèm xếp hạng sao (`award`, `brand`, `PropertyValue`).",
        "- `CollectionPage` + `ItemList` + `FAQPage`: Đồng bộ giữa nội dung hiển thị và dữ liệu có cấu trúc trên tất cả các trang danh mục (kể cả `/am-thuc`).",
        "- `ImageObject`: Chỉ công bố các trường quyền và nguồn khi dữ liệu có bằng chứng đầy đủ; thiếu bằng chứng sẽ được ghi rõ là chưa xác minh.",
        "- `SpeakableSpecification` & GEO Meta Tags (`geo.region`, `geo.placename`, `geo.position`, `ICBM`): Hỗ trợ đọc màn hình, tìm kiếm giọng nói và trích xuất AI Overviews.",
        "",
    ])
    return "\n".join(lines)


_NON_PUBLIC_STATUSES = frozenset({"provisional", "archived", "deleted"})


def generate_llms(data_path: Path, output_dir: Path) -> dict[str, Path]:
    cfg = load_province_config()
    data = load_data(Path(data_path))
    entities = [
        e for e in data.get("entities", [])
        if e.get("id") != "prov-1"
        and e.get("status") not in _NON_PUBLIC_STATUSES
        and e.get("verified") not in (False, 0)
    ]
    itineraries = data.get("itineraries", [])

    verified_entities = [e for e in entities if sourced_photo_evidence(e.get("attributes") or {}) is not None]
    wards = [
        e for e in entities
        if e.get("type") == "place" and e.get("id") not in ("prov-1", cfg.canonical_area_slug)
    ]

    llms_txt_content = build_llms_txt(entities, itineraries, verified_entities, wards, cfg=cfg)
    llms_full_txt_content = build_llms_full_txt(entities, itineraries, verified_entities, wards, cfg=cfg)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    llms_path = output_dir / "llms.txt"
    full_path = output_dir / "llms-full.txt"
    with llms_path.open("w", encoding="utf-8") as f:
        f.write(llms_txt_content)
    with full_path.open("w", encoding="utf-8") as f:
        f.write(llms_full_txt_content)
    return {"llms": llms_path, "llms_full": full_path}


def main(argv: list[str] | None = None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--llms-output", type=Path, required=True)
    parser.add_argument("--llms-full-output", type=Path, required=True)
    args = parser.parse_args(argv)
    outputs = generate_llms(args.data, args.llms_output.parent)
    if outputs["llms"] != args.llms_output:
        args.llms_output.parent.mkdir(parents=True, exist_ok=True)
        args.llms_output.write_bytes(outputs["llms"].read_bytes())
    if outputs["llms_full"] != args.llms_full_output:
        args.llms_full_output.parent.mkdir(parents=True, exist_ok=True)
        args.llms_full_output.write_bytes(outputs["llms_full"].read_bytes())
    print(f"Written {args.llms_output}")
    print(f"Written {args.llms_full_output}")


if __name__ == "__main__":
    main()
