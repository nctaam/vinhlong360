"""Wave v15 backend contract and plain-Vietnamese regression tests (R20.7 paired)."""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT_DIR = ROOT / "agent"
if str(AGENT_DIR) not in sys.path:
    sys.path.insert(0, str(AGENT_DIR))

import bot_gateway  # noqa: E402
from cases import service as cases_service  # noqa: E402
from chat import api as chat_api  # noqa: E402
import circuit_breaker  # noqa: E402
from entities import api as entities_api  # noqa: E402
import entity_read  # noqa: E402
import entity_schemas  # noqa: E402
from identity import api as identity_api  # noqa: E402
import plans  # noqa: E402
import proactive  # noqa: E402
import saved  # noqa: E402
import server  # noqa: E402


def test_v15_circuit_breaker_and_chat_error_reply_compatibility():
    assert "tạm gián đoạn" in circuit_breaker.FALLBACK_MESSAGE
    assert chat_api._is_error_reply(circuit_breaker.FALLBACK_MESSAGE) is True
    assert chat_api._is_error_reply("Hệ thống hỏi đáp đang bảo trì. Vui lòng thử lại sau.") is True
    assert chat_api._is_error_reply("Xin lỗi, hệ thống AI đang tạm gặp sự cố.") is True
    assert chat_api._is_error_reply("Làng gốm Mang Thít mở cửa từ 7h đến 17h hàng ngày.") is False


def test_v15_cases_urgent_message_and_server_branding():
    assert "cứu hỏa" in cases_service._SAFE_URGENT_MESSAGE
    assert "cứu hoả" not in cases_service._SAFE_URGENT_MESSAGE
    assert server.TYPE_LABELS_VI["culture"] == "Văn hóa"
    assert "Vĩnh Long 360" in server.CHAT_HTML


def test_v15_proactive_and_entity_read_clean_vietnamese():
    assert "và" in proactive.TIME_SUGGESTIONS["afternoon"]["activities"][0] or "&" not in str(
        proactive.TIME_SUGGESTIONS["afternoon"]
    )
    proactive_src = inspect.getsource(proactive.get_proactive_context)
    assert "[Đang nổi bật]" in proactive_src
    assert "[Đang hot]" not in proactive_src

    entity_read_src = inspect.getsource(entity_read)
    assert "Entity không tồn tại" not in entity_read_src


def test_v15_api_and_schema_plain_vietnamese_messages():
    assert "Địa điểm không tồn tại" in inspect.getsource(entities_api.get_nearby_entities)
    assert "Tệp không phải ảnh hợp lệ" in inspect.getsource(identity_api)
    assert "Hãy xóa bớt." in inspect.getsource(plans.add_plan)
    assert "Hãy xóa bớt." in inspect.getsource(saved.add_saved)
    assert "xoá" not in inspect.getsource(bot_gateway)
    assert entity_schemas.KIND_META["product"]["label"] == "Sản phẩm và OCOP"
    assert entity_schemas.KIND_META["food"]["label"] == "Ẩm thực và ăn uống"
    assert entity_schemas.KIND_META["event"]["label"] == "Sự kiện và lễ hội"
    assert entity_schemas.KIND_META["facility"]["label"] == "Cơ quan và tiện ích"
    assert all("&" not in item["label"] for item in entity_schemas.KIND_META.values())
