from __future__ import annotations

import json
from pathlib import Path

from scripts.checks.check_content_voice import build_checks


def _content_check(root: Path):
    return next(c for c in build_checks(root) if c.rule == "R50.2")


def test_r50_2_flags_newly_banned_cliches_in_fe_and_data(tmp_path: Path) -> None:
    fe_page = tmp_path / "web-nuxt" / "pages" / "demo.vue"
    fe_page.parent.mkdir(parents=True, exist_ok=True)
    fe_page.write_text("<template><p>Món ngon trứ danh vùng sông nước thơ mộng.</p></template>", encoding="utf-8")

    data_file = tmp_path / "web" / "data.json"
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "demo-entity",
                        "type": "dish",
                        "name": "Bánh mẫu",
                        "summary": "Hương vị khó quên mang dấu ấn điền dã.",
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] >= 4


def test_r50_2_passes_clean_plain_vietnamese(tmp_path: Path) -> None:
    fe_page = tmp_path / "web-nuxt" / "pages" / "demo.vue"
    fe_page.parent.mkdir(parents=True, exist_ok=True)
    fe_page.write_text("<template><p>Đặc sản quen thuộc của người dân địa phương.</p></template>", encoding="utf-8")

    data_file = tmp_path / "web" / "data.json"
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "demo-entity",
                        "type": "dish",
                        "name": "Bánh mẫu",
                        "summary": "Bánh làm từ gạo dẻo và nước cốt dừa, bán tại chợ từ 06:00.",
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] == 0


def test_r50_2_flags_new_slop_but_allows_homestay_ocop_and_subcategory(tmp_path: Path) -> None:
    data_file = tmp_path / "web" / "data.json"
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "bad-entity",
                        "type": "experience",
                        "name": "Điểm mẫu xấu",
                        "summary": "Có workshop và giao thoa, không chỉ đẹp mà còn chạm vào ký ức.",
                    },
                    {
                        "id": "good-entity",
                        "type": "accommodation",
                        "name": "Điểm mẫu sạch",
                        "summary": "Homestay vườn dừa đạt chuẩn OCOP 3 sao từ 2024.",
                        "attributes": {"sub_category": "craft-workshop"},
                    },
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] == 4


def test_r50_2_flags_wave28_pr_slop_in_data(tmp_path: Path) -> None:
    data_file = tmp_path / "web" / "data.json"
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "slop-w28",
                        "type": "attraction",
                        "name": "Điểm mẫu",
                        "summary": "Tọa lạc bên sông, điểm dừng chân lý tưởng bậc nhất với vẻ đẹp đặc sắc.",
                        "description": "Nơi lưu giữ hiện vật tạo nên câu chuyện về một không gian yên bình.",
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] == 9


def test_r50_2_flags_wave29_tier2_pr_slop_in_data(tmp_path: Path) -> None:
    data_file = tmp_path / "web" / "data.json"
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "slop-w29",
                        "type": "dish",
                        "name": "Món mẫu",
                        "summary": "Món ăn đậm đà bản sắc, hấp dẫn, độc đáo, tinh tế, hài hòa và tinh hoa.",
                        "description": (
                            "Đây là một trong những điểm nhấn kết tinh thành bức tranh thanh bình, "
                            "bình yên, nổi tiếng với cách chế biến lưu giữ nhiều nét xưa, thu hút đông đảo "
                            "du khách đến thưởng thức."
                        ),
                    },
                    {
                        "id": "proper-noun-thanh-binh",
                        "type": "history",
                        "name": "Di tích xã Thanh Bình",
                        "summary": "Di tích nằm ở ấp Thái Bình, xã Thanh Bình cũ nay thuộc Xã Quới Thiện.",
                    },
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] == 16

    clean_only = tmp_path / "clean_only"
    clean_only.mkdir(parents=True, exist_ok=True)
    (clean_only / "web").mkdir(parents=True, exist_ok=True)
    (clean_only / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "proper-noun-thanh-binh",
                        "type": "history",
                        "name": "Di tích xã Thanh Bình",
                        "summary": "Di tích nằm ở ấp Thái Bình, xã Thanh Bình cũ nay thuộc Xã Quới Thiện.",
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    assert _content_check(clean_only).run(files=None)["count"] == 0


def test_r50_2_flags_wave30_tier3_pr_slop_and_image_caption(tmp_path: Path) -> None:
    data_file = tmp_path / "web" / "data.json"
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "slop-w30",
                        "type": "attraction",
                        "name": "Điểm tham quan mẫu",
                        "summary": (
                            "Nhịp sống chậm rãi và hành trình trải nghiệm giúp tận hưởng trọn vẹn "
                            "hồn cốt nơi chốn dừng chân này."
                        ),
                        "description": (
                            "Công trình mang dấu ấn thời gian với kiến trúc uy nghi và không gian thanh tịnh, "
                            "là tuyệt tác giữa vùng sông nước lung linh huyền ảo, quyến rũ say đắm lòng người "
                            "và níu chân du khách quên lối về. Đây là điểm vươn mình hớp hồn, không thể bỏ qua "
                            "cùng nhiều mỹ vị."
                        ),
                        "attributes": {
                            "image_caption": "Bến nước thanh bình tại làng nghề trứ danh giữa không gian thanh tịnh.",
                            "image_author": "Tuyệt tác Studio",
                            "image_source": "Ảnh Mỹ Vị",
                            "image_license": "Lung Linh CC-BY",
                            "image_source_url": "https://example.org/vuon-minh-huyen-ao",
                        },
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] == 21

    clean_caption = tmp_path / "clean_caption"
    (clean_caption / "web").mkdir(parents=True, exist_ok=True)
    (clean_caption / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "clean-w30",
                        "type": "attraction",
                        "name": "Bến đò An Bình",
                        "summary": "Bến đò ngang nối cù lao An Bình với đất liền.",
                        "description": "Khách đi phà qua sông Cổ Chiên mất khoảng mười phút.",
                        "attributes": {
                            "image_caption": "Bến phà An Bình buổi sáng đón khách qua cù lao.",
                            "image_author": "Tuyệt tác Studio",
                            "image_source": "Báo địa phương",
                            "image_license": "Bản quyền tác giả",
                            "image_source_url": "https://example.org/vuon-minh",
                        },
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
    )
    assert _content_check(clean_caption).run(files=None)["count"] == 0


def test_r50_2_flags_wave31_tier4_ai_prompt_and_brochure_slop(tmp_path: Path):
    """Wave 31: Tier-4 AI visual-prompt & brochure clichés in authored fields must fail R50.2."""
    (tmp_path / "web").mkdir(parents=True, exist_ok=True)
    slop = (
        "Góc máy flycam tôn vinh minh chứng khắc họa kiến trúc tráng lệ tuyệt vời đáng nhớ "
        "nức lòng mang tinh túy di sản sống nhịp đập danh tiếng bạt ngàn bát ngát xanh mướt "
        "mát rượi thơm phức thơm nức vàng ươm đỏ au."
    )
    (tmp_path / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "demo-tier4",
                        "type": "attraction",
                        "name": "Điểm mẫu",
                        "summary": slop,
                        "description": slop[:40],
                        "attributes": {},
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] >= 21

    clean = tmp_path / "clean_w31"
    (clean / "web").mkdir(parents=True, exist_ok=True)
    (clean / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "clean-w31",
                        "type": "attraction",
                        "name": "Vườn trái cây Cù lao An Bình",
                        "summary": "Vườn cây ăn trái rộng nhiều mẫu bên bờ sông Cổ Chiên, thu hoạch theo mùa.",
                        "description": "Khách đi xuồng qua rạch nhỏ và chọn trái cây ngay tại vườn.",
                        "attributes": {
                            "image_caption": "Hàng dừa xanh tốt ven kênh sáng sớm tại Xã An Bình."
                        },
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    assert _content_check(clean).run(files=None)["count"] == 0


def test_r50_2_flags_wave32_tier5_brochure_slop(tmp_path: Path):
    """Wave 32: Tier-5 brochure & AI clichés in authored fields must fail R50.2."""
    (tmp_path / "web").mkdir(parents=True, exist_ok=True)
    slop = (
        "Vùng đất lừng danh nổi danh với nghề độc bản, dấu ấn bất diệt gắn liền huyền thoại, "
        "vốn là cái nôi mang hồn quê có bề dày lịch sử của thủ phủ nông sản thượng hạng, "
        "tôm cá tươi rói, trái ngọt lịm, vườn cây thơm ngát ngát hương, đồng lúa vàng óng "
        "rặng dừa xanh ngát bên dòng sông xanh biếc lộng gió, món ăn béo ngậy giao hòa tròn vị "
        "cùng bao tâm huyết gửi gắm."
    )
    (tmp_path / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "demo-tier5",
                        "type": "attraction",
                        "name": "Điểm mẫu",
                        "summary": slop,
                        "description": "Điểm tham quan miệt vườn tại xã An Bình.",
                        "attributes": {},
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] >= 22

    clean = tmp_path / "clean_w32"
    (clean / "web").mkdir(parents=True, exist_ok=True)
    (clean / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "clean-w32",
                        "type": "attraction",
                        "name": "Cù lao An Bình",
                        "summary": "Vườn cây ăn trái ven sông Cổ Chiên phục vụ tham quan theo mùa.",
                        "description": "Khách đi phà từ bến trung tâm và dạo bộ đường làng.",
                        "attributes": {
                            "image_caption": "Hàng dừa xanh tốt ven kênh buổi sáng tại Xã An Bình."
                        },
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    assert _content_check(clean).run(files=None)["count"] == 0


def test_r50_2_flags_wave33_tier6_brochure_slop(tmp_path: Path):
    """Wave 33: Tier-6 purple-prose & brochure clichés in authored fields must fail R50.2."""
    (tmp_path / "web").mkdir(parents=True, exist_ok=True)
    slop = (
        "Ngôi chùa soi bóng hồ sen, nép mình bên rặng dừa và sừng sững cổng tam quan lộng lẫy. "
        "Nghệ nhân tài hoa gìn giữ nét nguyên sơ đậm chất dòng chảy văn hóa với làn gió mát lành, "
        "hoa mai vàng rực, hoa phượng đỏ rực, bánh xèo vàng ruộm bên bến nước yên ả êm đềm. "
        "Không gian uy nghiêm hội tụ giá trị vươn cao, ghi dấu sức lan tỏa trên ruộng muối tinh khôi trắng phau, "
        "xứng là di sản hiếm có cùng tính cách hào sảng, báu vật đỉnh cao."
    )
    (tmp_path / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "demo-tier6",
                        "type": "attraction",
                        "name": "Điểm mẫu",
                        "summary": slop,
                        "description": "Điểm tham quan tại xã An Bình.",
                        "attributes": {},
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    res = _content_check(tmp_path).run(files=None)
    assert res["count"] >= 25

    clean = tmp_path / "clean_w33"
    (clean / "web").mkdir(parents=True, exist_ok=True)
    (clean / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "clean-w33",
                        "type": "attraction",
                        "name": "Cù lao An Bình",
                        "summary": "Vườn cây ăn trái ven sông Cổ Chiên phục vụ tham quan theo mùa.",
                        "description": "Khách đi phà từ bến trung tâm và dạo bộ đường làng.",
                        "attributes": {
                            "image_caption": "Hàng dừa xanh tốt ven kênh buổi sáng tại Xã An Bình."
                        },
                    }
                ],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    assert _content_check(clean).run(files=None)["count"] == 0
