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
