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
