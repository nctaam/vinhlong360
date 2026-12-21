"""Wave v16 homepage visual curation & Mang Thít top-5 deduplication tests."""

from __future__ import annotations

import ast
from pathlib import Path
from unittest.mock import patch

import public_api


def _make_entity(eid: str, name: str, etype: str = "experience", area: str = "vinh-long", score: float = 10.0) -> dict:
    return {
        "id": eid,
        "name": name,
        "type": etype,
        "area": area,
        "place_area": area,
        "place_name": f"Khu {eid}",
        "_score": score,
        "images": [f"/images/entities/{eid}.webp"],
    }


def test_lo_gach_mang_thit_excluded_from_homepage_visuals() -> None:
    assert "lo-gach-mang-thit" in public_api._HOMEPAGE_VISUAL_EXCLUDE_IDS


def test_song_mang_thit_promoted_and_no_duplicate_mang_thit_in_top5() -> None:
    pool = [
        _make_entity("lo-gach-mang-thit", "Lò gạch Mang Thít", "experience", "vinh-long", 99.0),
        _make_entity("song-mang-thit-vinh-long", "Sông Mang Thít", "nature", "vinh-long", 95.0),
        _make_entity("lang-gach-gom-mang-thit", "Làng gạch gốm Mang Thít", "craft_village", "vinh-long", 94.0),
        _make_entity("de-an-di-san-duong-dai-mang-thit", "Đề án Di sản Đương đại Mang Thít", "history", "vinh-long", 93.0),
        _make_entity("cu-lao-an-binh", "Cù lao An Bình", "experience", "vinh-long", 85.0),
        _make_entity("chua-ang", "Chùa Âng", "attraction", "tra-vinh", 84.0),
        _make_entity("con-phung", "Cồn Phụng", "experience", "ben-tre", 83.0),
        _make_entity("ao-ba-om", "Ao Bà Om", "nature", "tra-vinh", 82.0),
        _make_entity("nha-co-cai-cuong", "Nhà cổ Cai Cường", "history", "vinh-long", 81.0),
    ]
    with patch.object(public_api, "_entity_has_disk_image", return_value=True):
        tourism, experiences, *_ = public_api._pick_homepage_pools(pool, exclude_ids=set())

    assert all(e["id"] != "lo-gach-mang-thit" for e in tourism)
    assert all(e["id"] != "lo-gach-mang-thit" for e in experiences)
    assert experiences[0]["id"] == "song-mang-thit-vinh-long"

    top5 = experiences[:5]
    mang_thit_in_top5 = [e for e in top5 if public_api._is_mang_thit_cluster(e)]
    assert len(mang_thit_in_top5) == 1
    assert mang_thit_in_top5[0]["id"] == "song-mang-thit-vinh-long"


def test_v16_curation_helpers_ast_complexity_within_limit() -> None:
    src = Path(public_api.__file__).read_text(encoding="utf-8")
    tree = ast.parse(src)
    branch_nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.AsyncWith, ast.IfExp)
    targets = {"_is_mang_thit_cluster", "_dedup_mang_thit_top", "_pick_homepage_pools"}
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in targets:
            found.add(node.name)
            complexity = 1 + sum(1 for child in ast.walk(node) if isinstance(child, branch_nodes))
            assert complexity <= 12, f"{node.name} complexity {complexity} > 12"
    assert found == targets
