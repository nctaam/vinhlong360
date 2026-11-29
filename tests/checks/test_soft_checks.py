# -*- coding: utf-8 -*-
"""Test 4 module SOFT (SP01 T5)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from checks.check_complexity import BareExceptCheck, ComplexityCheck  # noqa: E402
from checks.check_content_voice import build_checks as voice_checks  # noqa: E402
from checks.check_test_pairing import TestPairingCheck  # noqa: E402
from checks.check_thin_content import ThinContentCheck  # noqa: E402


def _mk(tmp_path: Path, rel: str, text: str) -> Path:
    p = tmp_path / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def test_content_voice_fillers_and_out_of_province(tmp_path):
    _mk(tmp_path, "web-nuxt/pages/x.vue", "<p>thiên đường miền Tây, chợ nổi Cái Bè</p>\n")
    results = {r["rule"]: r["count"] for r in (c.run() for c in voice_checks(root=tmp_path))}
    assert results["R50.2"] == 2  # per-match: thiên đường + miền Tây
    assert results["R10.9"] == 1  # Cái Bè


def test_content_voice_scans_data_json_per_match(tmp_path):
    # data.json 1-dòng: đếm TỪNG match (2 filler = 2), không bị neg-context nuốt cả dòng
    _mk(tmp_path, "web/data.json", json.dumps({"entities": [{"summary": "must-see điểm đến lý tưởng, KHÔNG liên quan"}]}, ensure_ascii=False))
    results = {r["rule"]: r["count"] for r in (c.run() for c in voice_checks(root=tmp_path))}
    assert results["R50.2"] == 2


def test_content_gates_formula_superlative_oldadmin(tmp_path):
    _mk(tmp_path, "web/data.json", json.dumps({"entities": [
        # formula mở bài (Tọa lạc) + superlative trơ ("nổi tiếng" không số) + huyện cũ
        {"id": "a", "summary": "s", "description": "Tọa lạc ở huyện Long Hồ, chùa nổi tiếng linh thiêng."},
        # "là một" đầu câu + kết sáo
        {"id": "b", "summary": "s", "description": "Chợ X là một điểm giao thương. Hãy đến và cảm nhận."},
        # SẠCH: mở bằng chi tiết + số (không superlative trơ), không huyện
        {"id": "c", "summary": "s", "description": "Năm 1852 làng dựng đình bên sông Cổ Chiên, thờ Thành Hoàng."},
    ]}, ensure_ascii=False))
    from checks.check_content_gates import FormulaCheck, SuperlativeCheck, OldAdminCheck
    assert FormulaCheck(root=tmp_path).run()["count"] == 3   # Tọa lạc + "là một" + Hãy đến
    assert SuperlativeCheck(root=tmp_path).run()["count"] == 1  # "nổi tiếng" không số (câu 1852 có số → bỏ)
    assert OldAdminCheck(root=tmp_path).run()["count"] == 1     # "huyện Long Hồ"


def test_content_gates_skip_when_not_staged(tmp_path):
    from checks.check_content_gates import FormulaCheck

    _mk(tmp_path, "web/data.json", json.dumps({"entities": [
        {"id": "a", "summary": "s", "description": "Tọa lạc ở đâu đó."}]}, ensure_ascii=False))
    assert FormulaCheck(root=tmp_path).run(files=["agent/x.py"])["count"] == 0


def test_content_voice_skips_source_titles(tmp_path):
    # SP6: filler trong tên bài NGUỒN (field source) là giọng của báo, KHÔNG tính;
    # nhưng filler trong summary/attributes (giọng biên tập) VẪN tính.
    _mk(tmp_path, "web/data.json", json.dumps({"entities": [{
        "id": "x", "summary": "Chợ nổi họp lúc tinh mơ",
        "attributes": {"best_time": "mùa nước nổi miền Tây", "coords_source": "OSM miền Tây"},
        "source": [{"title": "Về miền Tây thăm chợ nổi Cái Bè", "url": "https://x.vn/mien-tay"}],
    }]}, ensure_ascii=False))
    results = {r["rule"]: r["count"] for r in (c.run() for c in voice_checks(root=tmp_path))}
    assert results["R50.2"] == 1   # best_time đếm; source.title + coords_source KHÔNG
    assert results["R10.9"] == 0   # "Cái Bè" chỉ trong source.title → bỏ


def test_thin_content_counts_under_threshold(tmp_path):
    _mk(tmp_path, "web/data.json", json.dumps({"entities": [
        {"id": "a", "summary": "ngắn", "description": ""},
        {"id": "b", "summary": "x" * 250, "description": ""},
    ]}, ensure_ascii=False))
    r = ThinContentCheck(root=tmp_path).run()
    # R50.4 lên soft-ratchet 2026-08-05: tầng `soft` thuần không bao giờ chặn,
    # kể cả khi số entity mỏng tăng vọt.
    assert r["count"] == 1 and r["level"] == "soft-ratchet"


def test_test_pairing_blocks_agent_without_tests(tmp_path):
    r = TestPairingCheck(root=tmp_path).run(files=["agent/server.py"])
    assert r["count"] == 1
    assert TestPairingCheck(root=tmp_path).run(files=["docs/a.md"])["count"] == 0
    assert TestPairingCheck(root=tmp_path).run(files=None)["count"] == 0  # --all: không áp


def test_complexity_flags_deep_function(tmp_path):
    body = "\n".join(f"    if x > {i}: x += {i}" for i in range(15))
    _mk(tmp_path, "agent/deep.py", f"def f(x):\n{body}\n    return x\n")
    r = ComplexityCheck(root=tmp_path).run()
    assert r["count"] == 1 and "f()" in r["violations"][0]["msg"]


def test_complexity_staged_mode_excludes_agent_tests(tmp_path):
    body = "\n".join(f"    if x > {i}: x += {i}" for i in range(15))
    _mk(tmp_path, "agent/tests/test_deep.py", f"def test_deep(x):\n{body}\n    return x\n")

    result = ComplexityCheck(root=tmp_path).run(files=["agent/tests/test_deep.py"])

    assert result["count"] == 0


def test_bare_except_flagged_typed_ok(tmp_path):
    _mk(tmp_path, "agent/e.py", "try:\n    x = 1\nexcept:\n    pass\ntry:\n    y = 1\nexcept ValueError:\n    pass\n")
    r = BareExceptCheck(root=tmp_path).run()
    assert r["count"] == 1


def test_complexity_still_scans_file_with_utf8_bom(tmp_path):
    """BOM sống sót qua utf-8 thuần → ast.parse ném SyntaxError → file bị bỏ qua âm thầm."""
    body = "\n".join(f"    if x > {i}: x += {i}" for i in range(15))
    path = _mk(tmp_path, "agent/deep.py", f"﻿def f(x):\n{body}\n    return x\n")
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")  # chốt chặn: BOM thật

    r = ComplexityCheck(root=tmp_path).run()

    assert r["count"] == 1 and "f()" in r["violations"][0]["msg"]


def test_bare_except_still_scans_file_with_utf8_bom(tmp_path):
    _mk(tmp_path, "agent/e.py", "﻿try:\n    x = 1\nexcept:\n    pass\n")

    r = BareExceptCheck(root=tmp_path).run()

    assert r["count"] == 1


def test_r50_anti_slop_rules_are_hard_and_nonskippable(tmp_path):
    from checks import run_hard
    from checks.check_content_gates import FormulaCheck, SuperlativeCheck

    r50_2 = next(c for c in voice_checks(root=tmp_path) if c.rule == "R50.2")
    r50_3 = FormulaCheck(root=tmp_path)
    r50_7 = SuperlativeCheck(root=tmp_path)
    assert r50_2.level == "hard"
    assert r50_3.level == "hard"
    assert r50_7.level == "hard"

    _mk(
        tmp_path,
        "web/data.json",
        json.dumps(
            {
                "entities": [
                    {
                        "id": "x",
                        "summary": "Nơi đây có view chill để check-in, hòa quyện hương vị.",
                        "description": "Tọa lạc ở đâu đó, nơi này nổi tiếng.",
                    }
                ]
            },
            ensure_ascii=False,
        ),
    )
    code, msgs = run_hard.run(
        None,
        checks=[r50_2, r50_3, r50_7],
        root=tmp_path,
        baseline={"R50.2": 99, "R50.3": 99, "R50.7": 99},
        skips={"R50.2", "R50.3", "R50.7"},
    )
    assert code == 1
    assert any("HARD R50.2" in m for m in msgs)
    assert any("HARD R50.3" in m for m in msgs)
    assert any("HARD R50.7" in m for m in msgs)


def test_r50_2_data_slang_isolation_from_fe_code(tmp_path):
    _mk(
        tmp_path,
        "web-nuxt/components/EntityReviews.vue",
        "<template><div class='lvn-check input' @check-in=\"toggle()\" @click=\"$emit('check-in')\">view review trend</div></template>\n",
    )
    _mk(
        tmp_path,
        "web/data.json",
        json.dumps({"entities": [{"id": "x", "summary": "Quán view sông nhận nhiều review và bắt trend."}]}, ensure_ascii=False),
    )
    r50_2 = next(c for c in voice_checks(root=tmp_path) if c.rule == "R50.2")
    res = r50_2.run()
    assert res["count"] == 3
    assert all(v["file"] == "web/data.json" for v in res["violations"])
