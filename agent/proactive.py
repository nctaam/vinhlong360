"""
vinhlong360 — Proactive Agent Engine.

Tham khảo: Booking.com Smart Messenger, Google CC Agent (2026).

Agent KHÔNG CHỈ phản hồi — mà CHỦ ĐỘNG gợi ý:
  1. Seasonal alerts — "Mùa chôm chôm bắt đầu!"
  2. Weather-aware — "Trời mưa → gợi ý trong nhà"
  3. Time-of-day — "Buổi sáng → chợ nổi, buổi chiều → vườn trái cây"
  4. User-context — "Bạn đã xem Bến Tre → gợi ý thêm"
  5. Trending — "Nhiều người đang hỏi về lễ hội..."
  6. Follow-up — "Bạn hỏi về A → bạn có muốn biết thêm B?"

Output: danh sách proactive suggestions inject vào responses.
"""

import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock

import knowledge
if __package__:
    from .province_config import load_province_config as _load_province_config
else:
    from province_config import load_province_config as _load_province_config

_PROVINCE = _load_province_config()
_VN_TZ = timezone(timedelta(hours=7))
_TRENDING_LOCK = Lock()
_trending_cache_key: tuple[str, int, int] | None = None
_trending_sorted_hits: list[tuple[str, int]] = []

logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════
#  SEASONAL CALENDAR — Lịch mùa vụ theo cấu hình tỉnh
# ══════════════════════════════════════════════════


def _load_seasonal_events() -> dict[int, list[dict]]:
    raw = _PROVINCE.ai_config.get("seasonalEvents")
    if isinstance(raw, dict) and raw:
        return {int(k): v for k, v in raw.items() if str(k).isdigit() and isinstance(v, list)}
    return {}


SEASONAL_EVENTS = _load_seasonal_events()

# ══════════════════════════════════════════════════
#  TIME-OF-DAY SUGGESTIONS
# ══════════════════════════════════════════════════

TIME_SUGGESTIONS = dict(_PROVINCE.ai_config.get("timeSuggestions") or {}) or {
    "early_morning": {"text": "Buổi sáng sớm", "activities": ["Khám phá địa phương buổi sáng sớm"]},
    "morning": {"text": "Buổi sáng", "activities": ["Tham quan điểm nổi bật địa phương"]},
    "noon": {"text": "Giờ trưa", "activities": ["Thưởng thức ẩm thực địa phương"]},
    "afternoon": {"text": "Buổi chiều", "activities": ["Tham quan làng nghề và sinh thái"]},
    "evening": {"text": "Buổi tối", "activities": ["Khám phá ẩm thực đêm địa phương"]},
}


def get_time_period() -> str:
    hour = datetime.now(_VN_TZ).hour
    if 5 <= hour < 8:
        return "early_morning"
    elif 8 <= hour < 11:
        return "morning"
    elif 11 <= hour < 14:
        return "noon"
    elif 14 <= hour < 17:
        return "afternoon"
    else:
        return "evening"


# ══════════════════════════════════════════════════
#  PROACTIVE SUGGESTION ENGINE
# ══════════════════════════════════════════════════

def get_seasonal_suggestions(month: int = None) -> list[dict]:
    """Lấy gợi ý theo mùa."""
    if not month:
        month = datetime.now(_VN_TZ).month
    return SEASONAL_EVENTS.get(month, [])


def get_time_suggestions() -> dict:
    """Lấy gợi ý theo thời gian trong ngày."""
    period = get_time_period()
    return TIME_SUGGESTIONS.get(period, TIME_SUGGESTIONS["morning"])


def _get_sorted_entity_hits(analytics_path: Path) -> list[tuple[str, int]]:
    """Đọc và sắp xếp entity_hits từ analytics.json với cache theo mtime/size."""
    global _trending_cache_key, _trending_sorted_hits
    st = analytics_path.stat()
    cache_key = (str(analytics_path), st.st_mtime_ns, st.st_size)
    with _TRENDING_LOCK:
        if _trending_cache_key == cache_key:
            return _trending_sorted_hits
    data = json.loads(analytics_path.read_text(encoding="utf-8"))
    hits = data.get("entity_hits", {})
    sorted_hits = sorted(hits.items(), key=lambda x: x[1], reverse=True)
    with _TRENDING_LOCK:
        _trending_cache_key = cache_key
        _trending_sorted_hits = sorted_hits
    return sorted_hits


def get_trending_entities(limit: int = 5) -> list[dict]:
    """Lấy entities đang được hỏi nhiều."""
    try:
        analytics_path = Path(__file__).resolve().parent / "data" / "analytics.json"
        if not analytics_path.exists():
            return []

        sorted_hits = _get_sorted_entity_hits(analytics_path)
        trending = []
        for eid, count in sorted_hits[:limit]:
            e = knowledge.get_entity(eid)
            if e:
                trending.append({
                    "id": eid,
                    "name": e["name"],
                    "type": e["type"],
                    "hit_count": count,
                })
        return trending
    except Exception as exc:
        logger.warning("Failed to load trending entities: %s", exc)
        return []


def get_proactive_context(user_preferences: dict = None, month: int = None) -> str:
    """
    Tạo proactive context để inject vào system prompt.
    Giúp agent chủ động gợi ý thay vì chỉ trả lời.
    """
    parts = []

    # 1. Seasonal
    seasonal = get_seasonal_suggestions(month)
    if seasonal:
        season_text = "; ".join(s["text"] for s in seasonal)
        parts.append(f"[Mùa này]: {season_text}")

    # 2. Time of day
    time_info = get_time_suggestions()
    parts.append(f"[{time_info['text']}]: Gợi ý: {', '.join(time_info['activities'][:2])}")

    # 3. Trending
    trending = get_trending_entities(3)
    if trending:
        trending_text = ", ".join(f"{t['name']} ({t['hit_count']} lượt)" for t in trending)
        parts.append(f"[Đang nổi bật]: {trending_text}")

    return "\n".join(parts)


def generate_welcome_message(user_preferences: dict = None) -> dict:
    """
    Tạo welcome message cá nhân hóa.
    Dùng cho lần đầu user mở chat hoặc quay lại.
    """
    month = datetime.now(_VN_TZ).month
    time_info = get_time_suggestions()
    seasonal = get_seasonal_suggestions(month)

    # Build personalized greeting
    greeting = f"Chào bạn, sổ tay thực địa {_PROVINCE.province_name} sẵn sàng hỗ trợ tra cứu lịch trình, ẩm thực và điểm đến tại {_PROVINCE.ward_count} xã/phường."

    # Add seasonal highlight
    if seasonal:
        greeting += f"\n\nTháng này: {seasonal[0]['text']}"

    # Add time-aware suggestion
    greeting += f"\n\n{time_info['text']}: {time_info['activities'][0]}"

    # Personalized if returning user
    if user_preferences:
        interests = user_preferences.get("interests", [])
        if interests:
            greeting += f"\n\nDựa trên sở thích của bạn ({', '.join(interests[:2])}), đây là vài gợi ý phù hợp."

    suggestions = [
        f"Tháng {month} nên đi đâu?",
        "Đặc sản OCOP nổi bật?",
        "Lập lịch trình 2 ngày",
    ]

    return {
        "greeting": greeting,
        "suggestions": suggestions,
    }


def _followup_nearby(entities_mentioned: list[str]) -> list[str]:
    """Block 1 — gợi ý khám phá gần entity vừa nhắc. Verbatim từ get_followup_suggestions."""
    out = []
    if entities_mentioned:
        last_entity = entities_mentioned[-1]
        e = knowledge.get_entity(last_entity)
        if e:
            out.append(f"Gần {e['name']} có gì thú vị?")
    return out


def _followup_cross_area(area: str) -> list[str]:
    """Block 2 — gợi ý khu vực khác. Verbatim từ get_followup_suggestions."""
    out = []
    all_areas = set(_PROVINCE.area_slugs_tuple)
    if area:
        other_areas = all_areas - {area}
        area_names = dict(_PROVINCE.area_names)
        for other in list(other_areas)[:1]:
            out.append(f"Còn ở {area_names.get(other, other)} thì sao?")
    return out


def _followup_topic_deepening(query: str) -> list[str]:
    """Block 3 — đào sâu theo chủ đề. Verbatim từ get_followup_suggestions."""
    out = []
    q_lower = query.lower()
    if "ẩm thực" in q_lower or "ăn" in q_lower:
        out.append("Quán ăn nào được đánh giá cao nhất?")
    elif "lịch sử" in q_lower:
        out.append("Nhân vật lịch sử nổi tiếng nhất vùng?")
    elif "chùa" in q_lower or "khmer" in q_lower:
        out.append("Lễ hội Khmer sắp tới là khi nào?")
    elif "lịch trình" in q_lower:
        out.append("Nên đặt homestay ở đâu?")
    return out


def _followup_pad_defaults(suggestions: list[str]) -> None:
    """Block 4 — bảo đảm đủ 3 gợi ý (mutate in-place). Verbatim từ get_followup_suggestions."""
    defaults = [
        f"Tháng {datetime.now(_VN_TZ).month} nên trải nghiệm gì?",
        f"So sánh {len(_PROVINCE.areas)} khu vực",
        "Sản phẩm OCOP nổi bật",
    ]
    while len(suggestions) < 3:
        for d in defaults:
            if d not in suggestions:
                suggestions.append(d)
                break
        else:
            break


def get_followup_suggestions(
    query: str,
    answer_topics: list[str],
    entities_mentioned: list[str],
    area: str = None,
) -> list[str]:
    """
    Tạo gợi ý follow-up thông minh dựa trên context.
    Thay vì random, dựa trên:
      - Entities vừa thảo luận → nearby + related
      - Khu vực → gợi ý khu vực khác
      - Chủ đề → mở rộng hoặc đào sâu
    """
    suggestions = []

    # 1. Nearby exploration
    suggestions.extend(_followup_nearby(entities_mentioned))

    # 2. Cross-area suggestion
    suggestions.extend(_followup_cross_area(area))

    # 3. Topic deepening
    suggestions.extend(_followup_topic_deepening(query))

    # Ensure 3 suggestions
    _followup_pad_defaults(suggestions)

    return suggestions[:3]
