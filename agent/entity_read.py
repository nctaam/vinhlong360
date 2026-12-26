# -*- coding: utf-8 -*-
"""Tầng ĐỌC ENTITY dùng chung — tách khỏi `public_api.py` (2026-08-28).

Bước 1a của lát `entities/`. Đo trước cho thấy 10 helper đọc-entity bị KẸT: cả
gói `entities/` sắp bóc LẪN phần còn lại của `public_api` đều gọi chúng, nên để
nguyên chỗ cũ là buộc `entities/` import ngược `public_api` — vòng.

Đây KHÔNG phải phình việc: chúng vốn là một tầng có thật (đọc entity công khai +
lọc + chiếu media + cache place), chỉ chưa được đặt tên. Cùng loại với
`agent/features.py` và `agent/http_errors.py` ở hai lát trước — hạ tầng dùng
chung thì tách ra, KHÔNG chia theo miền (bản đồ module §5).

Kèm ba thứ hạ tầng quét-toàn-kho (`_FULL_SCAN_LIMIT`, `_EVENT_SCAN_LIMIT`,
`_warn_if_scan_truncated`) vì các hàm ở đây và bên `entities/` đều dùng — xem
ROADMAP về "năm truy vấn quét-toàn-kho cắt lặng lẽ".
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import threading as _threading
from collections import OrderedDict
from typing import Optional

from fastapi import HTTPException
from fastapi.responses import JSONResponse

from data_quality import entity_quality
from config import settings
from database import db
import logging

# Logger CHUAN, khong phai `middleware.logger`. `StructuredLogger.warning()`
# chi nhan MOT doi so; ma o day goi kieu `warning(fmt, a, b)` nen import nham
# loai la TypeError luc chay. Test _warn_if_scan_truncated bat duoc ngay.
logger = logging.getLogger(__name__)


# Doi tu public_api cung dot boc entities/ (2026-08-28): ca public_api LAN
# entities/ deu doc co rollout, de nguyen mot ben la ben kia phai import
# nguoc — vong.
def _rollout_enabled(name: str) -> bool:
    """Co rollout co bat khong — TRA CUU MUON, khong ghim namespace.

    Ham nay gac MOI route co co (khong rieng mien entity), va bo test hien co va
    co qua `public_api.settings` (10 cho / 4 file). Doc thang `settings` cua
    module nay lam ban va do vo hieu — do duoc 70 bai do khi thu. Nen: uu tien
    `public_api.settings` neu module do da nap, roi moi den ban cua chinh minh.

    Import trong THAN ham chu khong o dau file: dau file la vong (public_api
    import nguoc entity_read). Trong than thi den luc goi moi tra, luc do ca hai
    module deu da nap xong.
    """
    import sys

    mod = sys.modules.get("public_api")
    nguon = getattr(mod, "settings", settings) if mod is not None else settings
    return getattr(nguon, name, False) is True


def _require_rollout(name: str) -> None:
    if not _rollout_enabled(name):
        raise HTTPException(404, "Not found")

# Import KÉP như public_api.py: gói `agent` được nạp cả dạng phẳng lẫn
# dạng gói tuỳ ngữ cảnh. Chỉ viết một lối là vỡ ở lối kia.
if __package__:
    from .ai_disclosure import load_ai_disclosure
    from .image_descriptor import ImageDescriptor, describe_entity_images
    from .media_policy import (
        is_canonical_legacy_entity_image,
        is_existing_entity_image_url,
        is_renderable_entity_descriptor,
    )
    from .publication_status import PUBLISHED_V1_EXCLUSIONS
else:
    from ai_disclosure import load_ai_disclosure
    from image_descriptor import ImageDescriptor, describe_entity_images
    from media_policy import (
        is_canonical_legacy_entity_image,
        is_existing_entity_image_url,
        is_renderable_entity_descriptor,
    )
    from publication_status import PUBLISHED_V1_EXCLUSIONS


_GALLERY_DISCLOSURE = load_ai_disclosure()


def _err(status_code: int, detail: str, **extra) -> JSONResponse:
    """Error-shape chuẩn (SP3 W6.2): {detail, ...} — đồng nhất với
    server._error_response và HTTPException handler. Trước đây public_api trả
    {error: code} bypass handler; nay dùng detail (FE dựa HTTP status, không đọc
    error-code — đã verify grep web-nuxt)."""
    body: dict = {"detail": detail}
    body.update(extra)
    return JSONResponse(status_code=status_code, content=body)


_PLACE_CACHE_MAX = 500


_place_cache: OrderedDict[str, dict] = OrderedDict()


_place_cache_lock = _threading.Lock()


def _index_by_entity_id(items: list, required_key: str) -> dict[str, dict]:
    return {
        item["entityId"]: item
        for item in items
        if isinstance(item, dict) and item.get("entityId") and item.get(required_key)
    }


def _load_ground_truth_overlays() -> tuple[dict[str, dict], dict[str, dict], dict[str, dict], dict[str, dict]]:
    """Load verified overlays from outputs/ground-truth-9router-verification-2026-10-21.json
    in-memory without mutating web/data.json or agent/data/vinhlong360.db on disk."""
    try:
        gt_path = Path(__file__).resolve().parent.parent / "outputs" / "ground-truth-9router-verification-2026-10-21.json"
        if not gt_path.exists():
            return {}, {}, {}, {}
        payload = json.loads(gt_path.read_text(encoding="utf-8"))
        summary_fixes = _index_by_entity_id(payload.get("truncatedSummaryFixes", []), "verifiedSummary")
        dossier_fixes = _index_by_entity_id(payload.get("verifiedDossiers", []), "verifiedGroundTruth")
        place_items = payload.get("ruralPlaceIdCorrections", []) + payload.get("placeSelfIdFixes", [])
        place_fixes = _index_by_entity_id(place_items, "verifiedPlaceId")
        type_fixes = _index_by_entity_id(payload.get("mistypedEntities", []), "verifiedType")
        return summary_fixes, dossier_fixes, place_fixes, type_fixes
    except Exception:
        return {}, {}, {}, {}


_EDITORIAL_OVERLAY_PATH = Path(__file__).resolve().parent.parent / "outputs" / "editorial-overlay-wave1.json"
_EDITORIAL_OVERLAY_LOCK = _threading.Lock()
_editorial_overlay_cache: tuple[Path, float, dict[str, dict]] | None = None
_EDITORIAL_ATTR_WHITELIST: frozenset[str] = frozenset({
    "key_facts",
    "travel_tips",
    "kbyg_tips",
    "source_citations",
    "heritage_level",
    "address",
    "hours",
    "admission",
    "best_time",
    "transit_guidance",
    "cultural_notes",
    "culinary_secrets",
    "stay_experience",
    "ocop_star",
    "highlight",
    "area_km2",
    "population",
    "merged_from",
    "terroir_anchors",
    "former_district",
    "waterway_access",
    "headquarters",
    "sub_category",
})


def _load_editorial_overlay(path: Path | None = None) -> dict[str, dict]:
    """Read-only loader for outputs/editorial-overlay-wave1.json with mtime cache."""
    global _editorial_overlay_cache
    target = path or _EDITORIAL_OVERLAY_PATH
    try:
        if not target.exists():
            return {}
        mtime = target.stat().st_mtime
        with _EDITORIAL_OVERLAY_LOCK:
            if (
                _editorial_overlay_cache is not None
                and _editorial_overlay_cache[0] == target
                and _editorial_overlay_cache[1] == mtime
            ):
                return _editorial_overlay_cache[2]
        payload = json.loads(target.read_text(encoding="utf-8"))
        raw_entities = payload.get("entities") if isinstance(payload, dict) else None
        if not isinstance(raw_entities, dict):
            return {}
        parsed = {str(k): v for k, v in raw_entities.items() if isinstance(v, dict)}
        with _EDITORIAL_OVERLAY_LOCK:
            _editorial_overlay_cache = (target, mtime, parsed)
        return parsed
    except (OSError, ValueError, TypeError):
        return {}


def _clone_overlay_value(val):
    if isinstance(val, list):
        return [dict(item) if isinstance(item, dict) else item for item in val]
    if isinstance(val, dict):
        return dict(val)
    return val


def _merge_editorial_attrs(base_attrs: object, patch_attrs: object) -> dict:
    merged = dict(base_attrs) if isinstance(base_attrs, dict) else {}
    if not isinstance(patch_attrs, dict):
        return merged
    for key, val in patch_attrs.items():
        if key in _EDITORIAL_ATTR_WHITELIST:
            merged[key] = _clone_overlay_value(val)
    return merged


def _apply_editorial_place_fields(out: dict, patch: dict) -> None:
    if out.get("type") != "place":
        return
    for key in ("name", "level", "sub_category"):
        val = patch.get(key)
        if isinstance(val, str) and val.strip():
            out[key] = val.strip()


def _apply_editorial_text(out: dict, patch: dict) -> None:
    for key in ("summary", "description"):
        val = patch.get(key)
        if isinstance(val, str) and val.strip():
            out[key] = val
    src = patch.get("source")
    if isinstance(src, list) and src:
        out["source"] = _clone_overlay_value(src)
    _apply_editorial_place_fields(out, patch)


def _apply_editorial_attrs(out: dict, patch: dict) -> None:
    patch_attrs = patch.get("attributes")
    if not isinstance(patch_attrs, dict):
        return
    merged_attrs = _merge_editorial_attrs(out.get("attributes"), patch_attrs)
    out["attributes"] = merged_attrs
    for mirror_key in ("address", "hours", "best_time", "highlight"):
        if mirror_key in patch_attrs and mirror_key in out:
            out[mirror_key] = merged_attrs[mirror_key]


def _apply_editorial_gallery(out: dict, patch: dict) -> None:
    gallery = patch.get("gallery_images")
    if not isinstance(gallery, list):
        return
    cloned = [dict(item) for item in gallery if isinstance(item, dict)]
    if cloned:
        out["_editorial_gallery_images"] = cloned


def _apply_editorial_overlay(entity: dict, overlay_map: dict[str, dict] | None = None) -> dict:
    """Merge verified Wave 1 editorial overlay into an entity dict without mutating input."""
    eid = entity.get("id")
    if not eid:
        return entity
    overlays = overlay_map if overlay_map is not None else _load_editorial_overlay()
    patch = overlays.get(eid)
    if not isinstance(patch, dict):
        return entity
    out = dict(entity)
    _apply_editorial_text(out, patch)
    _apply_editorial_attrs(out, patch)
    _apply_editorial_gallery(out, patch)
    return out


_SUMMARY_FIXES, _DOSSIER_FIXES, _PLACE_ID_FIXES, _TYPE_FIXES = _load_ground_truth_overlays()


def _apply_summary_fix(e: dict, sfix: dict | None) -> dict:
    if not sfix or e.get("summary") != sfix.get("currentSummary"):
        return e
    out = dict(e)
    out["summary"] = sfix["verifiedSummary"]
    if sfix.get("verifiedDescription") or not out.get("description") or out.get("description") == sfix.get("currentSummary"):
        out["description"] = sfix.get("verifiedDescription") or sfix["verifiedSummary"]
    return out


_TRUNC_PRICE_END_RE = re.compile(
    r"(?:Giá(?: bình dân| tham khảo| rẻ)?(?::\s*Khoảng)?\s+\d{1,3}|"
    r"(?:Bình dân chợ|Bờ sông|Hiện đại bình dân|Cổ điển, dưới bóng cây lớn|Phố đêm sầm uất)\s+000)\.$"
)
_SUMMARY_META_RE = re.compile(
    r"\s*(?:"
    r"Thế mạnh tự khai:[^.!?]+[.!?]|"
    r"Dữ liệu chưa ghi số nhà cụ thể[.!?]|"
    r"Quán xếp nhóm[^.!?]+theo dữ liệu(?: tự khai)?[.!?]|"
    r"Quán bán quanh năm theo dữ liệu(?: tự khai)?[.!?]|"
    r"Món(?: chính)?(?: quán)?(?: tự)? khai:[^.!?]+[.!?]"
    r")",
    re.I,
)
_DESC_META_SENT_RE = re.compile(
    r"(?:"
    r"cần bổ sung|sẽ bổ sung|sẽ được bổ sung|cần khảo sát|chờ bổ sung|"
    r"chờ cập nhật|sẽ cập nhật|cần cập nhật|"
    r"chưa được ghi nhận|chưa được cập nhật|chưa được niêm yết|"
    r"chưa có trong dữ liệu|chưa có trong hồ sơ|chưa có dữ liệu|chưa có thông tin|"
    r"chưa có trong danh bạ|danh bạ chưa có|danh bạ mới ghi nhận|"
    r"chưa có địa chỉ đường cụ thể|chưa có số nhà|chưa rõ số nhà|chưa rõ phường|"
    r"giờ mở cửa và giá món chưa có|giờ bán và giá món cũng chưa có|"
    r"mới rõ tới tên đường|vị trí hiện(?: chỉ)? xác định|vị trí(?: trên)? bản đồ mới|"
    r"hồ sơ chưa ghi|hồ sơ tiện nghi.*còn trống|dữ liệu.*còn trống|"
    r"giờ mở cửa.*còn trống|giờ bán.*còn thiếu|"
    r"theo dữ liệu(?: tự khai| chuyên món| quán)?|"
    r"tự khai trong dữ liệu|dữ liệu hiện chỉ ghi|dữ liệu chuyên món|"
    r"theo hai bản ghi của chính dữ liệu|trong hồ sơ quán"
    r")",
    re.I,
)
_DESC_SEMI_META_RE = re.compile(
    r";\s*[^;.!?\n]*(?:"
    r"chưa có dữ liệu|chưa được ghi nhận|chưa được cập nhật|chưa được niêm yết|"
    r"chưa có trong dữ liệu|chưa có trong hồ sơ|chưa có trong danh bạ|"
    r"còn chờ bổ sung|còn chờ cập nhật|"
    r"cần bổ sung|sẽ bổ sung|khách nên hỏi trước"
    r")[^.!?\n]*",
    re.I,
)
_INLINE_META_SUBS: tuple[tuple[re.Pattern, str], ...] = (
    (re.compile(r"\s*—\s*phần 'chuyên' trong dữ liệu ghi nhận là cà phê", re.I), ""),
    (re.compile(r"\s*như dữ liệu chuyên món ghi nhận", re.I), ""),
    (re.compile(r"\s*theo dữ liệu(?: tự khai| chuyên món| quán)?(?:\s+ghi nhận)?", re.I), ""),
    (re.compile(r"\s*tự khai trong dữ liệu", re.I), ""),
    (re.compile(r"\s*quán tự khai\s*—", re.I), " —"),
    (re.compile(r"\s*được xếp trong dữ liệu", re.I), " phục vụ chính"),
    (re.compile(r"\s*trong dữ liệu", re.I), ""),
    (re.compile(r"\s*trong danh bạ", re.I), ""),
    (re.compile(r"\s*trong danh mục lưu trú", re.I), ""),
    (re.compile(r"\s*theo phân loại hồ sơ", re.I), ""),
    (re.compile(r"\s*theo hồ sơ", re.I), ""),
    (re.compile(r"\s*được hồ sơ quán ghi nhận", re.I), " nổi bật của quán"),
    (re.compile(r"đứng đầu hồ sơ quán", re.I), "đứng đầu thực đơn quán"),
    (re.compile(r"Hồ sơ xếp quán vào nhóm", re.I), "Quán thuộc nhóm"),
    (re.compile(r"Bảng chuyên môn trong danh mục ghi nhóm", re.I), "Quán chuyên phục vụ nhóm"),
    (re.compile(r"Điểm ghi nhận trong hồ sơ đặt ở", re.I), "Lễ hội diễn ra tại"),
    (re.compile(r"\s*theo hai bản ghi của chính dữ liệu", re.I), ""),
    (re.compile(r"Món chủ lực(?: duy nhất)? được ghi nhận là", re.I), "Món chủ lực là"),
    (re.compile(r"món chủ lực(?: duy nhất)? được ghi nhận là", re.I), "món chủ lực là"),
    (re.compile(r"chuyên môn(?: duy nhất)? được ghi nhận(?: của quán)?", re.I), "chuyên môn chính"),
    (re.compile(r"Thực đơn ghi nhận được xoay quanh", re.I), "Thực đơn xoay quanh"),
    (re.compile(r"Thực đơn được ghi nhận theo một hướng duy nhất:", re.I), "Thực đơn chuyên về"),
    (re.compile(r"Thực đơn gói gọn trong hai nhóm ghi nhận được:", re.I), "Thực đơn tập trung vào hai nhóm:"),
    (re.compile(r"Thực đơn xoay quanh hai nhóm được ghi nhận:", re.I), "Thực đơn xoay quanh hai nhóm:"),
    (re.compile(r"Hai nhóm món được ghi nhận:", re.I), "Hai nhóm món chính của quán:"),
    (re.compile(r"Nhóm món được ghi nhận gồm", re.I), "Thực đơn quán gồm"),
    (re.compile(r"Bảng món đi theo một hướng được ghi nhận:", re.I), "Thực đơn đi theo hướng"),
    (re.compile(r"toàn bộ thực đơn ghi nhận được của quán", re.I), "điểm nhấn chủ đạo trong thực đơn của quán"),
    (re.compile(r"mặt hàng ghi nhận duy nhất là", re.I), "thức uống chủ đạo là"),
    (re.compile(r"Món ghi nhận duy nhất của quán là", re.I), "Thức uống chủ đạo của quán là"),
    (re.compile(r"món ghi nhận là", re.I), "món chính là"),
    (re.compile(r"nhưng mô hình ghi nhận là nhà nghỉ", re.I), "nhưng hoạt động theo mô hình nhà nghỉ"),
    (re.compile(r"Hai điểm được ghi nhận của nhà nghỉ này là", re.I), "Hai ưu điểm của nhà nghỉ này là"),
    (re.compile(r"Phòng gần sông là điểm được ghi nhận của", re.I), "Không gian phòng gần sông là điểm nhấn của"),
)
_MOJIBAKE_FIXES: dict[str, str] = {
    "ho-truc-giang": (
        "Hồ Trúc Giang hình thành từ khoảng đầu thập niên 1930 ngay trung tâm phường An Hội (thành phố Bến Tre cũ), "
        "trên khu đất từng bị đào lấy đất rồi tích nước thành hồ. Tên Trúc Giang gắn với giai đoạn "
        "tỉnh lỵ Kiến Hòa, còn người dân quen gọi nơi này là Bờ Hồ. Đường dạo quanh hồ rợp bóng me tây "
        "và phượng vĩ lâu năm; mùa hè, sắc phượng phản chiếu xuống mặt nước tạo khung cảnh rất riêng của "
        "xứ dừa. Giữa hồ có nhà thủy tạ, ven bờ có ghế đá và lối đi bộ, buổi sáng thường có người tập thể dục, "
        "chiều tối là điểm hẹn hóng mát. Phía tây hồ đặt tượng đồng Trần Văn Ơn, gần Đình An Hội, Chợ Bến Tre, "
        "Bảo tàng Bến Tre và Chùa Viên Minh. Hồ mở cửa tự do, không thu phí; thời điểm dễ chịu nhất để dạo Bờ Hồ "
        "là mùa khô từ tháng 11 đến tháng 4."
    ),
    "nha-hang-noi-ttc-ben-tre-ben-tre": (
        "Nhà hàng nổi TTC Bến Tre phục vụ cá sông, tôm càng xanh và hải sản tươi sống trên bè nổi bên sông Hàm Luông. "
        "Giá tham khảo: 100.000–200.000 đ/người. Giờ mở cửa: 10:00–22:00."
    ),
    "nha-hang-lang-be-ben-tre-ben-tre": (
        "Nhà hàng Làng Bè Bến Tre phục vụ cá đồng, cá sông và tôm càng xanh trong không gian sông nước miệt vườn. "
        "Giá tham khảo: 100.000–200.000 đ/người. Giờ mở cửa: 09:00–21:00."
    ),
    "hai-san-ngoc-hiep-binh-dai-ben-tre": (
        "Hải Sản Ngọc Hiệp Bình Đại phục vụ cua biển, tôm biển, mực và bạch tuộc tươi sống từ vùng biển Bình Đại. "
        "Giá tham khảo: 150.000–300.000 đ/người. Giờ mở cửa: 09:00–20:00."
    ),
    "nha-hang-hai-san-song-tra-binh-dai-ben-tre": (
        "Nhà hàng Hải Sản Sông Trà ở Bình Đại phục vụ cá sông, tôm càng xanh, cua đồng và tép bạc từ sông Trà. "
        "Giá tham khảo: 100.000–250.000 đ/người. Giờ mở cửa: 10:00–21:00."
    ),
    "con-cu": (
        "Điểm tham quan nằm trong khu vực biển Ba Động thuộc xã Nhị Long, từng được quy hoạch phát triển du lịch sinh thái "
        "ven biển với dải cồn cát tự nhiên và thảm thực vật ngập mặn phong phú."
    ),
    "agribank-chi-nhanh-vinh-long-vinh-long": (
        "Cơ sở giao dịch chính của Agribank tại số 28 Hưng Đạo Vương, phường Long Châu, tỉnh Vĩnh Long, "
        "cung cấp dịch vụ ngân hàng, tài chính và hệ thống ATM hỗ trợ thẻ quốc tế cho người dân và du khách."
    ),
}
_PROSE_PATCHES: dict[str, tuple[str | None, str | None]] = {
    "xuong-thu-cong-cocohand-vuon-dua-huu-co": (
        "Cơ sở sản xuất tranh dừa thủ công mỹ nghệ Cocohand tại ấp Bình Đông 1, xã Hương Mỹ, kết hợp tham quan vườn dừa hữu cơ rộng hơn 11.000 m².",
        "Cơ sở sản xuất tranh dừa thủ công mỹ nghệ Cocohand tại ấp Bình Đông 1, xã Hương Mỹ, kết hợp tham quan vườn dừa hữu cơ rộng hơn 11.000 m². Khuôn viên có tổ ong lấy mật truyền thống và ao cá, tạo cảnh quan miệt vườn đặc trưng.",
    ),
    "khu-du-lich-sinh-thai-sala": (
        "Khu du lịch sinh thái rộng 20 ha tại xã Mỹ Thạnh Trung, tổng đầu tư hơn 40 tỷ đồng, cách trung tâm phường Long Châu khoảng 25 km.",
        None,
    ),
    "com-chay-au-lac-vinh-long": (
        "Quán cơm chay Âu Lạc bình dân trên đường Trần Văn Ơn, phường Long Châu, tỉnh Vĩnh Long.",
        None,
    ),
    "cong-vien-29": (
        None,
        "Công viên rộng rãi nằm ở trung tâm Tân Quới với không gian xanh mát, nhiều cây xanh và hoa kiểng. Thường xuyên tổ chức các hoạt động văn hóa, thể thao và sinh hoạt cộng đồng.",
    ),
    "hai-dang-ba-dong": (
        None,
        "Ngọn hải đăng ở ấp Nhà Mát, phường Trường Long Hòa, một trong những điểm tham quan tại khu vực biển Ba Động. Công trình mang giá trị lịch sử, cảnh quan biển và là điểm ngắm bình minh, chụp ảnh.",
    ),
    "chua-van-phuoc": (
        None,
        "Ngôi chùa tại khu vực Bình Đại là điểm du lịch tâm linh và chiêm bái quen thuộc giữa vùng rừng ngập mặn ven biển tỉnh Vĩnh Long.",
    ),
    "kem-baskin-robbins---sense-city": (
        None,
        "Chi nhánh kem và tráng miệng quốc tế tại tầng trệt Trung tâm thương mại Sense City, số 26A Trần Quốc Tuấn, phường Bến Tre.",
    ),
    "festival-gach-gom-do-kinh-te-xanh-tinh-vinh-long-vinh-long": (
        None,
        "Giữa vùng lò gạch đỏ trăm tuổi dọc kinh Thầy Cai, Festival Gạch Gốm Đỏ và Kinh tế Xanh tỉnh Vĩnh Long lần I (16–23/11/2024) diễn ra tại khu vực Mang Thít. Sân khấu nổi đặt trên sà lan 3.000 tấn neo giữa làng nghề, hội chợ 700–800 gian hàng công thương, nông nghiệp và du lịch mở rộng ra đường Võ Văn Kiệt. Phó Thủ tướng Hồ Đức Phớc dự khai mạc; kỷ lục Việt Nam 102 món từ tàu hủ ky ra đời tại sự kiện này. Festival gắn với Đề án Di sản đương đại Mang Thít quy mô 3.060 ha.",
    ),
    "lang-van-coffee": (
        None,
        "Quán cà phê tại Quốc lộ 60, phường An Hội, tỉnh Vĩnh Long với không gian sân vườn rộng rãi, thoáng mát, phục vụ đa dạng cà phê và thức uống giải khát.",
    ),
    "xa-hung-khanh-trung": (
        "Xã Hưng Khánh Trung thuộc tỉnh Vĩnh Long (khu vực Chợ Lách cũ), hình thành từ việc sáp nhập xã Vĩnh Hòa và xã Hưng Khánh Trung B theo Nghị quyết 1687/NQ-UBTVQH15.",
        None,
    ),
    "xa-cho-lach": (
        "Xã Chợ Lách thuộc tỉnh Vĩnh Long (khu vực Chợ Lách cũ), ra đời khi TT Chợ Lách, xã Hòa Nghĩa và xã Long Thới nhập lại.",
        None,
    ),
    "xa-an-phu-tan": (
        "Xã An Phú Tân thuộc tỉnh Vĩnh Long (khu vực Cầu Kè cũ), ra đời khi xã Hòa Tân và xã An Phú Tân nhập lại.",
        None,
    ),
    "cho-ben-tre": (
        "Chợ Bến Tre tại phường An Hội là đầu mối thương mại lâu năm của xứ dừa, nơi bày bán kẹo dừa Thanh Long, kẹo chuối ngào đường và mứt dừa non.",
        None,
    ),
    "cu-lao-my-hoa": (
        "Cù lao Mỹ Hòa nằm giữa dòng sông Hậu, là vùng phù sa màu mỡ chuyên canh giống bưởi Năm Roi đặc trưng của tỉnh Vĩnh Long.",
        None,
    ),
    "cong-vien-an-hoi": (
        "Công viên An Hội nằm ngay trên Đại lộ Đồng Khởi, tạo khoảng không gian cây xanh rộng rãi giữa khu vực trung tâm phường An Hội.",
        None,
    ),
    "ba-nhi-bun-bo-hue-vinh-long": (
        "Quán Ba Nhì tại số 258 Nguyễn Văn Thiệt, phường Phước Hậu, tỉnh Vĩnh Long, nổi tiếng với nước dùng xương bò hầm sả và mắm ruốc theo phong vị miền Trung.",
        None,
    ),
    "quan-nhau-san-vuon-tu-da-vinh-long": (
        "Quán Nhậu Sân Vườn Tư Đa tại số 123/3 Tám Tháng Ba, phường Thanh Đức, chuyên các món đặc sản đồng quê Nam Bộ trong không gian sân vườn thoáng mát.",
        None,
    ),
    "am-thuc-san-vuon-1985-vinh-long": (
        "Ẩm Thực Sân Vườn 1985 tại khu vực trung tâm tỉnh Vĩnh Long sở hữu không gian sân vườn cây xanh hoài cổ Nam Bộ, phục vụ các món ăn gia đình và ẩm thực truyền thống.",
        None,
    ),
    "tiem-an-dong-khanh-vinh-long": (
        "Tiệm Ăn Đồng Khánh tại số 49B Đường 2/9, phường Long Châu, tỉnh Vĩnh Long, nổi tiếng với món hủ tiếu khô sốt cà chua đặc trưng của người Hoa.",
        None,
    ),
    "hu-tieu-nam-vang-99-vinh-long": (
        "Quán Hủ Tiếu Nam Vang 99 tại số 182 Nguyễn Văn Thiệt, phường Phước Hậu, tỉnh Vĩnh Long, phục vụ hủ tiếu với nước dùng xương heo hầm ngọt thanh.",
        None,
    ),
    "quan-thuan-phuc-vinh-long": (
        "Quán Thuận Phúc tại số 135 Phạm Thái Bường, phường Phước Hậu, tỉnh Vĩnh Long, phục vụ đa dạng các món ăn gia đình và điểm tâm sáng.",
        None,
    ),
    "hu-tieu-xua-va-nay-vinh-long": (
        "Quán Hủ Tiếu Xưa và Nay tại số 1 Đường Mười Bốn Tháng Chín, phường Thanh Đức, tỉnh Vĩnh Long, nấu hủ tiếu theo hương vị truyền thống Nam Bộ.",
        None,
    ),
    "hu-tieu-go-duyen-hai-tra-vinh": (
        "Quán hủ tiếu gõ Duyên Hải tại trung tâm phường Duyên Hải, tỉnh Vĩnh Long, phục vụ hủ tiếu nước dùng hải sản tươi từ vùng duyên hải.",
        None,
    ),
    "ca-tra": (
        "Cá tra được nuôi phổ biến ở các vùng ven sông lớn của tỉnh Vĩnh Long (gồm cả vùng Bến Tre cũ), là loài thủy sản nước ngọt mang giá trị kinh tế cao của đồng bằng.",
        None,
    ),
    "mieu-quan-tien-hien-phan-cong-an": (
        "Miếu quan tiền hiền Phan Công An nằm sát bờ sông Mỹ Thạnh, là di tích lịch sử, văn hóa ghi dấu công lao tiền nhân khai hoang mở cõi.",
        None,
    ),
    "khach-san-vin-vinh-long": (
        "Khách Sạn Vin Vĩnh Long tại PG2-08A và PG2-18 Phạm Thái Bường, phường Phước Hậu, tỉnh Vĩnh Long, tiêu chuẩn 2 sao tiện nghi cho du khách.",
        None,
    ),
}


def _apply_prose_patch(e: dict, eid: str) -> dict:
    if __package__:
        from .province_config import load_province_config
    else:
        from province_config import load_province_config
    if load_province_config().slug != "vinhlong360" or eid not in _PROSE_PATCHES:
        return e
    s_patch, d_patch = _PROSE_PATCHES[eid]
    out = dict(e)
    if s_patch:
        out["summary"] = s_patch
    if d_patch:
        out["description"] = d_patch
    if eid == "kem-baskin-robbins---sense-city":
        attrs = dict(out.get("attributes") or {})
        if attrs.get("specialty") == "Ốc":
            attrs["specialty"] = "Kem tươi, tráng miệng lạnh"
            out["attributes"] = attrs
    return out


def _drop_meta_sentences(text: str) -> str:
    cleaned_paras = []
    for para in text.split("\n\n"):
        sents = re.split(r"(?<=[.!?])\s+", para.strip())
        kept = [st for st in sents if st and not _DESC_META_SENT_RE.search(st)]
        if kept:
            cleaned_paras.append(" ".join(kept))
    return "\n\n".join(cleaned_paras).strip()


_META_TRIGGER_RE = re.compile(
    r"hồ sơ|dữ liệu|tự khai|bổ sung|cập nhật|ghi nhận|thông tin|danh bạ|danh mục|chưa có|chưa rõ|mới rõ|mới xác định",
    re.I,
)


def _enrich_short_description(s: str, d: str, attrs: dict | None) -> str:
    cap = str((attrs or {}).get("image_caption") or "").strip()
    if not cap or cap in d or cap in s:
        return d
    if not cap.endswith((".", "!", "?")):
        cap += "."
    if not d or d == s:
        return f"{s}\n\n{cap}" if s else cap
    if len(d) < 95:
        return f"{d} {cap}"
    return d


def _enrich_place_description(s: str, d: str, attrs: dict | None) -> str:
    if d and d != s:
        return d
    if not isinstance(attrs, dict):
        return d
    cap = str(attrs.get("image_caption") or "").strip()
    if cap and not cap.endswith((".", "!", "?")):
        cap += "."
    anchors = [str(a).strip() for a in (attrs.get("terroir_anchors") or []) if str(a).strip()]
    anchor_sent = f"Điểm nhấn bản địa: {', '.join(anchors[:4])}." if anchors else ""
    combined = " ".join(part for part in (cap, anchor_sent) if part).strip()
    return combined or d


def _clean_trailing_double_dot(desc: str) -> str:
    if desc.endswith("..") and not desc.endswith("..."):
        return desc[:-1]
    return desc


def _clean_place_summary(s: str) -> str:
    if "thuộc huyện" not in s:
        return s
    if __package__:
        from .province_config import load_province_config
    else:
        from province_config import load_province_config
    pname = load_province_config().province_name
    return re.sub(
        rf"thuộc huyện ([^,]+?)(?:\s*\(cũ\))?,\s*tỉnh {re.escape(pname)}",
        rf"thuộc tỉnh {pname} (khu vực \1 cũ)",
        s,
    )


def _clean_meta_boilerplate(e: dict) -> dict:
    s = str(e.get("summary") or "")
    d = str(e.get("description") or "")
    new_s, new_d = s, d
    if "cổ tự khai sơn" not in s and (_META_TRIGGER_RE.search(s) or _META_TRIGGER_RE.search(d)):
        new_s = _SUMMARY_META_RE.sub("", s).strip()
        new_s = re.sub(r"\bghi trong hồ sơ(?: của)? quán\b", "chủ đạo của quán", new_s)
        new_d = _DESC_SEMI_META_RE.sub("", d)
        for pat, repl in _INLINE_META_SUBS:
            new_s = pat.sub(repl, new_s)
            new_d = pat.sub(repl, new_d)
        new_d = _drop_meta_sentences(new_d) or new_s
    if e.get("type") == "place":
        new_s = _clean_place_summary(new_s)
        new_d = _enrich_place_description(new_s, new_d, e.get("attributes"))
    else:
        new_d = _enrich_short_description(new_s, new_d, e.get("attributes"))
    if new_s == s and new_d == d:
        return e
    return {**e, "summary": new_s, "description": new_d}


def _extract_ref_price(attrs: dict) -> str | None:
    if not isinstance(attrs, dict):
        return None
    return attrs.get("price_range") or attrs.get("price")


def _repair_trunc_price(desc: str, attrs: dict) -> str:
    if not desc or not _TRUNC_PRICE_END_RE.search(desc):
        return desc
    price = _extract_ref_price(attrs)
    suffix = f" Giá tham khảo: {price}." if price else ""
    return _TRUNC_PRICE_END_RE.sub("", desc).rstrip() + suffix


def _repair_mojibake(e: dict, eid: str) -> dict:
    if __package__:
        from .province_config import load_province_config
    else:
        from province_config import load_province_config
    if load_province_config().slug == "vinhlong360" and eid in _MOJIBAKE_FIXES and "?" in str(e.get("description") or ""):
        return {**e, "description": _MOJIBAKE_FIXES[eid]}
    return e


def _repair_corrupted_prose(e: dict) -> dict:
    eid = str(e.get("id") or "")
    e = _repair_mojibake(e, eid)
    e = _apply_prose_patch(e, eid)
    attrs = e.get("attributes") if isinstance(e.get("attributes"), dict) else {}
    cleaned = _clean_trailing_double_dot(str(e.get("description") or "").strip())
    desc = _repair_trunc_price(cleaned, attrs)
    if desc != (e.get("description") or ""):
        e = {**e, "description": desc}
    return _clean_meta_boilerplate(e)


def _apply_dossier_attrs(attrs: dict, gt: dict) -> dict:
    out = dict(attrs)
    for k in ("address", "phone", "hours", "price_range", "admission", "scale", "season", "heritage", "recognition"):
        if gt.get(k):
            out[k] = gt[k]
    if gt.get("foundingYear"):
        out["founding_year"] = gt["foundingYear"]
    return out


def _apply_dossier_sources(out: dict, gt: dict) -> None:
    gt_sources = gt.get("sources")
    if not isinstance(gt_sources, list) or not gt_sources:
        return
    curr_src = out.get("source")
    has_url = isinstance(curr_src, list) and any(isinstance(x, dict) and x.get("url") for x in curr_src)
    if not has_url:
        out["source"] = [
            {"title": s.get("title") or s.get("domain") or "Nguồn đối chiếu", "url": s["url"]}
            for s in gt_sources if isinstance(s, dict) and s.get("url")
        ]


def _apply_dossier_text(out: dict, gt: dict) -> None:
    old_summary = out.get("summary")
    if gt.get("summary"):
        out["summary"] = gt["summary"]
    if gt.get("description"):
        out["description"] = gt["description"]
    elif gt.get("summary") and (not out.get("description") or out.get("description") == old_summary):
        out["description"] = gt["summary"]


def _apply_dossier_fix(e: dict, dfix: dict | None) -> dict:
    if not dfix or len(str(e.get("summary") or "")) <= 25:
        return e
    gt = dfix["verifiedGroundTruth"]
    out = dict(e)
    _apply_dossier_text(out, gt)
    if gt.get("placeId"):
        out["placeId"] = gt["placeId"]
    if gt.get("recommendedType"):
        out["type"] = gt["recommendedType"]
    if gt.get("lat") is not None and gt.get("lng") is not None:
        out["coordinates"] = [float(gt["lat"]), float(gt["lng"])]
    out["attributes"] = _apply_dossier_attrs(out.get("attributes") or {}, gt)
    _apply_dossier_sources(out, gt)
    return out


def _apply_place_and_type_fixes(e: dict, eid: str) -> dict:
    pfix = _PLACE_ID_FIXES.get(eid)
    tfix = _TYPE_FIXES.get(eid)
    if not pfix and not tfix:
        return e
    out = dict(e)
    if pfix and out.get("placeId") == pfix.get("currentPlaceId"):
        out["placeId"] = pfix["verifiedPlaceId"]
    if tfix and out.get("type") == tfix.get("currentType"):
        out["type"] = tfix["verifiedType"]
    return out


def _apply_ground_truth_overlay(e: dict) -> dict:
    eid = e.get("id")
    if not eid:
        return e
    e = _apply_summary_fix(e, _SUMMARY_FIXES.get(eid))
    e = _apply_dossier_fix(e, _DOSSIER_FIXES.get(eid))
    e = _apply_place_and_type_fixes(e, eid)
    e = _repair_corrupted_prose(e)
    return _apply_editorial_overlay(e)


_NON_PUBLIC_STATUSES = frozenset({"provisional", "archived", "deleted"})


def _is_public(e: dict) -> bool:
    """Entity được hiển thị công khai (listing/homepage): loại entity provisional /
    archived / deleted / chưa kiểm chứng (auto-learned) và các ID nằm trong
    PUBLISHED_V1_EXCLUSIONS."""
    return (
        e.get("status") not in _NON_PUBLIC_STATUSES
        and e.get("verified") not in (False, 0)
        and e.get("id") not in PUBLISHED_V1_EXCLUSIONS
    )


def _get_public_entity(entity_id: str) -> Optional[dict]:
    entity = db.get_entity(entity_id)
    if not entity or not _is_public(entity):
        return None
    return _apply_ground_truth_overlay(entity)


def _filter_public_entities(entities: list[dict]) -> list[dict]:
    """Keep only entities eligible for anonymous public projections."""
    return [_apply_ground_truth_overlay(entity) for entity in entities if _is_public(entity)]


def _get_public_entities_batch(entity_ids: list[str]) -> dict[str, dict]:
    """Batch lookup that cannot return provisional or explicitly unverified rows."""
    return {
        entity_id: _apply_ground_truth_overlay(entity)
        for entity_id, entity in db.get_entities_batch(entity_ids).items()
        if _is_public(entity)
    }


# Dời từ public_api.py cùng đợt bóc itineraries/ (2026-08-29, bước 1a lát 2):
# cả route itinerary (sang itineraries/api.py) LẪN homepage của public_api đều
# gọi hai helper này — để nguyên chỗ cũ là gói mới phải import ngược public_api
# (test_itineraries_boundary.py cấm). Nhà tự nhiên: chúng lọc stop theo
# _get_public_entities_batch ngay trên đây.
def _itinerary_stop_entity_id(stop) -> str:
    if isinstance(stop, str):
        return stop
    if isinstance(stop, dict):
        return str(stop.get("entityId") or stop.get("entity_id") or stop.get("id") or "")
    return ""


def _extract_stop_tip(attrs: object) -> str:
    if not isinstance(attrs, dict):
        return ""
    for key in ("travel_tip", "highlight", "note_for_tourists", "best_time", "image_caption"):
        val = attrs.get(key)
        if isinstance(val, list) and val:
            val = val[0]
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


_PLACEHOLDER_STOP_FIXES: dict[str, list[dict] | dict] = {
    "placeholder-tour-p06-1": [
        {"id": "lang-hoa-kieng-cai-mon-cho-lach", "time": "08:00", "note": "Tham quan làng hoa kiểng Cái Mơn, Chợ Lách vào mùa xuân"},
        {"id": "lang-ong-tien-quan-thong-che-dieu-bat", "time": "10:30", "note": "Thắp hương cầu bình an đầu năm tại di tích Lăng Ông Trà Ôn"},
        {"id": "cu-lao-an-binh", "time": "14:00", "note": "Du ngoạn sông nước và thưởng thức trái cây miệt vườn cù lao An Bình"},
    ],
    "placeholder-tour-p09-1": [
        {"id": "lo-gach-mang-thit", "time": "07:30", "note": "Chụp ảnh di sản làng lò gạch gốm đỏ Mang Thít bên dòng Thầy Cai"},
        {"id": "ao-ba-om", "time": "11:00", "note": "Tham quan và chụp ảnh dưới tán sao, dầu cổ thụ hàng trăm năm quanh Ao Bà Om"},
        {"id": "bien-ba-dong", "time": "16:00", "note": "Ngắm hoàng hôn và hàng điện gió ven bờ biển Ba Động"},
    ],
    "placeholder-tour-p10-2": {"id": "khu-du-lich-lan-vuong", "time": "10:00", "note": "Hoạt động team building chèo xuồng, tát mương bắt cá tại Khu du lịch Lan Vương"},
    "placeholder-tour-p10-3": {"id": "keo-dua-mo-cay-dish", "time": "12:00", "note": "Thưởng thức ẩm thực xứ Dừa và trải nghiệm quy trình làm kẹo dừa thủ công"},
    "placeholder-ben-tre-tong-tai-romantic-2day-001-1": {"id": "con-quy-song-tien-chau-thanh-ben-tre", "time": "Ngày 1 – 08:00 - 09:30", "note": "Đón gió sông Tiền và bắt đầu tuyến tham quan cụm cù lao xứ Dừa"},
    "placeholder-ben-tre-tong-tai-romantic-2day-001-6": {"id": "homestay-dua-ben-tre", "time": "Ngày 2 – 06:30 - 07:30", "note": "Đón bình minh sớm giữa không gian vườn dừa yên tĩnh"},
    "placeholder-ben-tre-tong-tai-romantic-2day-001-7": {"id": "banh-canh-ben-tre", "time": "Ngày 2 – 08:00 - 09:00", "note": "Điểm tâm sáng món ngon miệt vườn tại không gian ven sông lộng gió"},
    "placeholder-ben-tre-tong-tai-romantic-2day-001-8": {"id": "du-lich-sinh-thai-miet-vuon-mo-cay-bac", "time": "Ngày 2 – 09:30 - 10:30", "note": "Dạo bước chụp ảnh lưu niệm bên rặng dừa xanh và vườn sinh thái"},
    "placeholder-ben-tre-tong-tai-romantic-2day-001-9": {"id": "tom-cang-xanh-song-tien", "time": "Ngày 2 – 11:00 - 12:00", "note": "Thưởng thức lẩu tôm càng sông nấu chua ngọt thanh mát trước khi trả phòng"},
    "placeholder-ben-tre-tong-tai-romantic-2day-001-12": {"id": "ben-pha-dinh-khao-vinh-long", "time": "Ngày 2 – 16:30 - 17:30", "note": "Vượt phà Đình Khao sang đất Vĩnh Long ngắm hoàng hôn buông trên sông Cổ Chiên"},
    "placeholder-ben-tre-tong-tai-romantic-2day-001-13": {"id": "tuyen-song-co-chien-hoang-hon-bo-ke-vinh-long", "time": "Ngày 2 – 17:45 - 18:30", "note": "Kết thúc tuyến tham quan bằng buổi chiều dạo mát bên bờ sông Cổ Chiên"},
}


def _expand_placeholder_stops(stops: list) -> list:
    expanded = []
    for stop in stops:
        sid = _itinerary_stop_entity_id(stop)
        fix = _PLACEHOLDER_STOP_FIXES.get(sid)
        if isinstance(fix, list):
            expanded.extend(dict(item) for item in fix)
        elif isinstance(fix, dict):
            merged = dict(stop) if isinstance(stop, dict) else {}
            merged.update(fix)
            merged.pop("entityId", None)
            merged.pop("entity_id", None)
            expanded.append(merged)
        else:
            expanded.append(stop)
    return expanded


def _clean_stop_note(stop: dict, stop_id: str, entity: dict) -> None:
    note = stop.get("note")
    if not stop_id or not isinstance(note, str):
        return
    name = str(entity.get("name") or "").strip()
    note_clean = note.strip()
    is_redundant_name = bool(name and (note_clean == name or note_clean in name))
    if stop_id not in note and "Điểm dừng chân trải nghiệm" not in note and not is_redundant_name:
        return
    tip = _extract_stop_tip(entity.get("attributes"))
    if tip:
        stop["note"] = tip
    elif not is_redundant_name:
        stop["note"] = note.replace(stop_id, name)


def _attach_stop_cover(stop: dict, entity: dict) -> None:
    descriptors = _gallery_editorial_images(entity)
    if descriptors:
        stop.setdefault("image_descriptors", descriptors[:1])


def _enrich_itinerary_stop(stop: dict, stop_id: str, entity: dict) -> None:
    stop.setdefault("id", stop_id)
    stop.setdefault("entityId", stop_id)
    stop["name"] = entity["name"]
    if not stop.get("summary"):
        stop["summary"] = entity.get("summary", "")
    stop["type"] = entity["type"]
    if entity.get("coordinates"):
        stop["coordinates"] = entity["coordinates"]
    place_id = entity.get("placeId")
    if place_id:
        stop.setdefault("placeId", place_id)
        place = _get_place(place_id)
        if place and place.get("name"):
            stop.setdefault("place_name", place["name"])
            if place.get("area"):
                stop.setdefault("area", place["area"])
    _attach_stop_cover(stop, entity)


def _resolve_stop_entities(stop_ids: list[str], public_entities: dict[str, dict] | None) -> dict[str, dict]:
    if public_entities is None:
        return _get_public_entities_batch(stop_ids)
    missing = [sid for sid in stop_ids if sid not in public_entities]
    if not missing:
        return public_entities
    return {**public_entities, **_get_public_entities_batch(missing)}


def _public_itinerary_stops(
    stops: list, public_entities: dict[str, dict] | None = None, *, enrich: bool = False,
) -> list:
    stops = _expand_placeholder_stops(stops)
    stop_ids = [sid for sid in (_itinerary_stop_entity_id(stop) for stop in stops) if sid]
    public_entities = _resolve_stop_entities(stop_ids, public_entities)
    result = []
    for stop in stops:
        stop_id = _itinerary_stop_entity_id(stop)
        if stop_id and stop_id not in public_entities:
            continue
        entity = public_entities.get(stop_id) if isinstance(stop, dict) else None
        if entity:
            _clean_stop_note(stop, stop_id, entity)
            if enrich:
                _enrich_itinerary_stop(stop, stop_id, entity)
            else:
                _attach_stop_cover(stop, entity)
        result.append(stop)
    return result


def _public_facilities_by_place(place_id: str | None = None) -> list[dict]:
    return [
        _project_public_entity_media(entity)
        for entity in _filter_public_entities(db.facilities_by_place(place_id))
    ]


EXTERNAL_GATEWAY_PLACE_IDS: frozenset[str] = frozenset({"gateway-hcm"})


def _resolve_place_display_name(place_id: str, fallback_name: str) -> str:
    patch = _load_editorial_overlay().get(place_id)
    if isinstance(patch, dict):
        override = patch.get("name")
        if isinstance(override, str) and override.strip():
            return override.strip()
    return fallback_name


def _get_place(place_id: str) -> dict | None:
    if not place_id or place_id in EXTERNAL_GATEWAY_PLACE_IDS:
        return None
    with _place_cache_lock:
        if place_id in _place_cache:
            _place_cache.move_to_end(place_id)
            cached = _place_cache[place_id]
            return {"name": _resolve_place_display_name(place_id, cached["name"]), "area": cached.get("area")}
    place = db.get_entity(place_id)
    if not place:
        return None
    entry = {"name": _resolve_place_display_name(place_id, place["name"]), "area": place.get("area")}
    with _place_cache_lock:
        _place_cache[place_id] = entry
        _place_cache.move_to_end(place_id)
        if len(_place_cache) > _PLACE_CACHE_MAX:
            _place_cache.popitem(last=False)
    return entry


_PLACE_MISSING = object()


def _apply_cached_place(e: dict, *, cached_place: dict | object = _PLACE_MISSING) -> None:
    explicit_area = e.get("area")
    pid = e.get("placeId")
    if pid:
        if cached_place is _PLACE_MISSING:
            with _place_cache_lock:
                p = _place_cache.get(pid)
        else:
            p = cached_place
        if isinstance(p, dict):
            e["place_name"] = _resolve_place_display_name(pid, p["name"])
            e["place_area"] = explicit_area or p.get("area")
    elif explicit_area:
        e["place_area"] = explicit_area
    e["quality"] = entity_quality(e)


def _warm_and_snapshot_places(needed_ids: set[str]) -> dict[str, dict | None]:
    with _place_cache_lock:
        uncached = [pid for pid in needed_ids if pid not in _place_cache]
    if uncached:
        batch = db.get_entities_batch(uncached)
        with _place_cache_lock:
            for pid, place in batch.items():
                _place_cache[pid] = {
                    "name": _resolve_place_display_name(pid, place["name"]),
                    "area": place.get("area"),
                }
            while len(_place_cache) > _PLACE_CACHE_MAX:
                _place_cache.popitem(last=False)
    with _place_cache_lock:
        return {pid: _place_cache.get(pid) for pid in needed_ids}


def _enrich_place(entities: list[dict]):
    for e in entities:
        e.update(_apply_ground_truth_overlay(e))
    needed_ids = {e["placeId"] for e in entities if e.get("placeId")}
    place_snapshot = _warm_and_snapshot_places(needed_ids) if needed_ids else {}
    for e in entities:
        pid = e.get("placeId")
        _apply_cached_place(e, cached_place=place_snapshot.get(pid) if pid else None)


_PUBLIC_MEDIA_STRIP_KEYS = (
    "image",
    "images",
    "image_url",
    "image_urls",
    "image_descriptor",
    "image_descriptors",
    "gallery_images",
    "_editorial_gallery_images",
)


def _project_public_entity_media(entity: dict, *, limit: int | None = None) -> dict:
    """Return an owned public projection with descriptor-only entity media."""
    entity = _apply_ground_truth_overlay(entity)
    projected = dict(entity)
    for key in _PUBLIC_MEDIA_STRIP_KEYS:
        projected.pop(key, None)
    projected.pop("verifiedAt", None)
    descriptors = _gallery_editorial_images(entity)
    projected["image_descriptors"] = descriptors[:limit] if limit is not None else descriptors
    return projected


def _public_entity_has_media(entity: dict) -> bool:
    """Return whether the public projection contains renderable entity media."""
    return bool(_project_public_entity_media(entity, limit=1)["image_descriptors"])


_FULL_SCAN_LIMIT = 5000


_EVENT_SCAN_LIMIT = 2000


def _warn_if_scan_truncated(rows, limit: int, where: str) -> bool:
    """True khi lát cắt đã CHẠM trần — tức có thể đã mất dữ liệu.

    `>=` chứ không `>`: khi trả về đúng `limit` hàng thì không phân biệt được
    "vừa đủ" với "đã bị cắt", và ở ranh giới đó phải coi như đã cắt.
    """
    if len(rows) < limit:
        return False
    logger.warning(
        "%s: quét toàn kho CHẠM TRẦN %d hàng — dữ liệu vượt trần bị bỏ im lặng. "
        "Nâng trần hoặc chuyển sang phân trang trước khi tin kết quả.",
        where, limit,
    )
    return True


def _normalized_gallery_dimensions(entry: dict) -> tuple[int | None, int | None]:
    width, height = entry.get("width"), entry.get("height")
    if type(width) is int and type(height) is int and width > 0 and height > 0:
        return width, height
    return None, None


def _resolve_editorial_gallery_entries(entity: object) -> list:
    if not isinstance(entity, dict):
        return []
    for key in ("_editorial_gallery_images", "gallery_images"):
        entries = entity.get(key)
        if isinstance(entries, list):
            return entries
    eid = entity.get("id")
    if isinstance(eid, str) and eid:
        patch = _load_editorial_overlay().get(eid)
        if isinstance(patch, dict) and isinstance(patch.get("gallery_images"), list):
            return patch["gallery_images"]
    return []


def _build_editorial_gallery_descriptor(
    entry: object, entity_name: str, index: int
) -> dict | None:
    if not isinstance(entry, dict):
        return None
    url = entry.get("url")
    if not is_canonical_legacy_entity_image(url) or not is_existing_entity_image_url(url):
        return None
    raw_alt = entry.get("alt")
    fallback_alt = (
        f"Ảnh minh họa {entity_name} ({index})" if entity_name else f"Ảnh minh họa ({index})"
    )
    alt = raw_alt.strip() if isinstance(raw_alt, str) and raw_alt.strip() else fallback_alt
    width, height = _normalized_gallery_dimensions(entry)
    copy = _GALLERY_DISCLOSURE.entity_ai
    descriptor = ImageDescriptor(
        url=url,
        alt=alt,
        source_class="ai-generated",
        source_kind="entity-editorial",
        disclosure_key="entity-ai",
        short_label=copy.short_label,
        full_disclosure=copy.full_disclosure,
        credit=None,
        source_url=None,
        width=width,
        height=height,
    )
    return dict(vars(descriptor))


def _append_editorial_gallery_images(
    entity: object, images: list[dict], seen_urls: set[str]
) -> None:
    if not isinstance(entity, dict):
        return
    if not images and ("image_descriptors" in entity or "image_descriptor" in entity):
        return
    entity_name = str(entity.get("name") or "").strip()
    for entry in _resolve_editorial_gallery_entries(entity):
        extra = _build_editorial_gallery_descriptor(entry, entity_name, len(images) + 1)
        if extra is not None and extra["url"] not in seen_urls:
            images.append(extra)
            seen_urls.add(extra["url"])


def _gallery_editorial_images(entity: dict) -> list[dict]:
    images = []
    seen_urls: set[str] = set()
    for descriptor in describe_entity_images(
        entity,
        disclosure=_GALLERY_DISCLOSURE,
    ):
        serialized = dict(vars(descriptor))
        url = serialized.get("url")
        if is_renderable_entity_descriptor(serialized) and is_existing_entity_image_url(url):
            images.append(serialized)
            if isinstance(url, str):
                seen_urls.add(url)
    _append_editorial_gallery_images(entity, images, seen_urls)
    return images


def invalidate_entity_cache(entity_id: str | None = None):
    """Compatibility hook retained after removing policy-bearing response memoization."""
    del entity_id


# Nghe-ngong khi place-cache bi xoa. `invalidate_place_cache` cham HAI tang:
# place-cache (song o day) va homepage-cache (song o public_api). Doi ca khoi
# sang day la keo nham tang; de nguyen ben public_api thi entity-admin phai
# import facade cong khai chi de xoa cache — mui ranh gioi ma boundary-test
# cua goi entities/ bat duoc. Listener giu dung hanh vi: public_api dang ky
# viec-cua-no luc import; khi public_api chua duoc nap thi homepage-cache
# cung chua ton tai nen khong co gi de xoa — van dung.
_place_invalidation_listeners: list = []


def invalidate_place_cache():
    """Xoá cache tên/khu-vực xã/phường — gọi sau /reload hoặc admin sửa place."""
    with _place_cache_lock:
        _place_cache.clear()
    for _fn in list(_place_invalidation_listeners):
        _fn()
