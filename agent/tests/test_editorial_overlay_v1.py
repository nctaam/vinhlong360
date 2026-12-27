# -*- coding: utf-8 -*-
"""Tests for Wave 1-4 Editorial Linter (ED-01..ED-20), overlay (535/535 entities: 410/410 non-place + 124/124 places: 48/48 Ben Tre, 35/35 Vinh Long, 41/41 Tra Vinh + 1/1 province vinh-long), and entity_read runtime overlay."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "agent"))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import entity_read  # noqa: E402
import lint_entity_editorial as linter  # noqa: E402


WAVE1_OVERLAY_PATH = REPO_ROOT / "outputs" / "editorial-overlay-wave1.json"


def _make_valid_entity(**overrides) -> dict:
    base = {
        "id": "demo-entity",
        "type": "dish",
        "name": "Món mẫu Vĩnh Long",
        "placeId": "xa-an-binh",
        "summary": (
            "Ra đời tại vùng vườn cây ăn trái ven sông Cổ Chiên, món ăn dân dã này dùng "
            "nguyên liệu tươi tại chỗ và cách chế biến giữ trọn vị ngọt tự nhiên. "
            "Thực khách tại xã An Bình thường thưởng thức món nóng cùng rau vườn theo mùa."
        ),
        "description": (
            "## Nguồn gốc nguyên liệu tại xã An Bình\n\n"
            "Người dân xã An Bình chọn nguồn cá đồng và rau vườn thu hoạch sáng sớm bên rạch Cái Muối "
            "để bảo đảm độ tươi trước khi sơ chế. Quy trình làm sạch tuân theo kinh nghiệm truyền đời của "
            "các hộ nấu ăn ven sông, dùng nước dừa tươi và gia vị bản địa như sả, tỏi, ớt hiểm tạo nền "
            "hương thơm nhẹ. Trong các dịp họp mặt gia đình hay tiếp khách phương xa, mâm ăn luôn dọn kèm "
            "đĩa rau sống gồm đọt cóc, lá cách, chuối chát xắt mỏng và khế chua thái lát. Cách kết hợp này "
            "giúp cân bằng vị béo của nước cốt dừa và giữ cảm giác thanh miệng suốt bữa ăn.\n\n"
            "## Kỹ thuật chế biến và cách thưởng thức đúng điệu\n\n"
            "Đầu bếp địa phương canh lửa than vừa phải trong khoảng 25 phút để thịt chín đều mà không bở, "
            "sau đó mới rưới phần nước sốt sánh mịn lên mặt món. Từ năm 1998 đến nay, nhiều quán gia đình "
            "trong vùng vẫn giữ nồi đất nung để giữ nhiệt lâu hơn khi bưng ra bàn. Khung giờ phục vụ phổ biến "
            "từ 8:00–17:00 hằng ngày, đông nhất vào T5–T7 khi khách đi tuyến cù lao ghé ăn trưa. Thực khách "
            "nên gọi khẩu phần vừa nhóm 3–5 người để thưởng thức nóng ngay tại chỗ cùng nước chấm pha chanh ớt "
            "và cơm trắng nấu từ gạo dẻo đồng bằng. Khi đi theo đoàn đông, khách có thể liên hệ quán trước "
            "khoảng 1 giờ để bếp chuẩn bị mẻ nguyên liệu tươi mới trong ngày."
        ),
        "attributes": {
            "address": "Ấp Bình Hòa, xã An Bình, tỉnh Vĩnh Long",
            "key_facts": [
                "Thời gian canh lửa than tiêu chuẩn khoảng 25 phút trong nồi đất nung (nguồn: Báo Vĩnh Long).",
                "Dùng nguyên liệu thu hoạch tại xã An Bình và phục vụ phổ biến khung giờ 8:00–17:00 (nguồn: VnExpress).",
                "Các quán gia đình duy trì công thức truyền thống từ giai đoạn 1990–2000 đến nay (nguồn: Tuổi Trẻ).",
            ],
            "travel_tips": [
                "Nên đi buổi trưa từ 11:00–13:00 để thưởng thức mẻ nấu mới nhất trong ngày.",
                "Gọi kèm đĩa rau vườn địa phương gồm lá cách, đọt cóc và chuối chát để cân bằng vị béo.",
                "Nếu đi nhóm đông vào cuối tuần T5–T7, nên báo trước khoảng 1 giờ cho bếp chuẩn bị.",
            ],
            "source_citations": [
                {"title": "Ẩm thực miệt vườn cù lao An Bình (Báo Vĩnh Long)", "url": "https://baovinhlong.vn/am-thuc-an-binh-1.htm"},
                {"title": "Món ngon vùng sông nước Vĩnh Long (Báo VnExpress)", "url": "https://vnexpress.net/mon-ngon-vinh-long-2.html"},
                {"title": "Hương vị vườn cây An Bình (Báo Tuổi Trẻ)", "url": "https://tuoitre.vn/huong-vi-an-binh-3.htm"},
            ],
        },
    }
    for k, v in overrides.items():
        if k == "attributes" and isinstance(v, dict):
            base["attributes"].update(v)
        else:
            base[k] = v
    return base


def test_valid_baseline_entity_passes_and_preserves_numeric_en_dash():
    res = linter.lint_entity(_make_valid_entity(), {"xa-an-binh": "Xã An Bình"})
    assert res["passed"] is True
    assert res["hard_gates_failed"] == []
    assert res["score"] >= 90


def test_linter_catches_em_dash_en_dash_and_ampersand():
    ent = _make_valid_entity(
        summary="Món ngon Vĩnh Long — đặc sản văn hóa – ẩm thực & du lịch bản địa nổi bật.",
    )
    res = linter.lint_entity(ent, {"xa-an-binh": "Xã An Bình"})
    codes = {iss["code"] for iss in res["issues"]}
    assert "ED-01" in codes
    assert "ED-02" in codes
    assert "ED-03" in codes
    assert res["passed"] is False


def test_linter_catches_broken_h2_heading():
    ent = _make_valid_entity()
    ent["description"] = "## Tiêu đề gãy thiếu dòng trống\nĐoạn văn dính sát ngay dưới heading.\n\n" + ent["description"]
    res = linter.lint_entity(ent, {"xa-an-binh": "Xã An Bình"})
    assert "ED-04" in res["hard_gates_failed"]
    assert res["passed"] is False


def test_linter_catches_summary_lead_repetition():
    ent = _make_valid_entity()
    ent["description"] = "## Mở đầu\n\n" + ent["summary"] + "\n\n" + ent["description"]
    res = linter.lint_entity(ent, {"xa-an-binh": "Xã An Bình"})
    assert "ED-05" in res["hard_gates_failed"]


def test_linter_catches_ai_slop_and_ocop_mismatch():
    ent = _make_valid_entity(
        summary="Đây là viên ngọc ẩn với sản phẩm đạt chuẩn OCOP 4 sao tại xã An Bình, tỉnh Vĩnh Long.",
        attributes={"ocop_star": 3},
    )
    res = linter.lint_entity(ent, {"xa-an-binh": "Xã An Bình"})
    assert "ED-11" in res["hard_gates_failed"]
    assert "ED-14" in res["hard_gates_failed"]


def test_linter_catches_single_domain_and_orphan_tip():
    ent = _make_valid_entity(
        attributes={
            "tip": "Khóa mồ côi không được FE đọc",
            "source_citations": [
                {"title": "Bài 1 (THVL)", "url": "https://thvl.vn/bai-1.html"},
                {"title": "Bài 2 (THVL)", "url": "https://thvl.vn/bai-2.html"},
                {"title": "Bài 3 (THVL)", "url": "https://thvl.vn/bai-3.html"},
            ],
        },
    )
    res = linter.lint_entity(ent, {"xa-an-binh": "Xã An Bình"})
    codes = {iss["code"] for iss in res["issues"]}
    assert "ED-18" in res["hard_gates_failed"]
    assert "ED-19" in codes


def test_linter_catches_ward_conflict_and_pre_merger_without_context():
    ent = _make_valid_entity(
        description=(
            "## Vị trí hiện nay tại phường Long Đức\n\n"
            "Công trình đặt tại phường Long Đức, thuộc tỉnh Trà Vinh với khuôn viên thoáng rộng "
            "và nhiều hạng mục phục vụ khách tham quan quanh năm."
        ),
    )
    res = linter.lint_entity(ent, {"xa-an-binh": "Xã An Bình"})
    assert "ED-15" in res["hard_gates_failed"]
    assert "ED-16" in res["hard_gates_failed"]


def test_linter_catches_duplicate_word_and_stuck_unit_but_allows_chom_chom():
    ent = _make_valid_entity()
    ent["description"] += "\n\nVườn chôm chôm rộng 700ha cần có sự sự chung tay bảo tồn."
    res = linter.lint_entity(ent, {"xa-an-binh": "Xã An Bình"})
    ed13_details = [iss["detail"] for iss in res["issues"] if iss["code"] == "ED-13"]
    assert any("sự sự" in d for d in ed13_details)
    assert any("700ha" in d for d in ed13_details)
    assert not any("chôm chôm" in d for d in ed13_details)


def _has_hard_or_error(issues: list[dict]) -> bool:
    return any(iss.get("severity") in {"HARD", "ERROR"} for iss in issues)


def test_wave1_overlay_passes_100_percent_with_gold_score(capsys):
    assert WAVE1_OVERLAY_PATH.exists()
    raw_payload = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))
    assert raw_payload.get("schema_version") == "editorial-overlay-v1"
    assert raw_payload.get("wave") == "wave5-batch30"
    assert raw_payload.get("generated_at")
    assert len(raw_payload.get("entities", {})) == 535

    results = linter.lint_overlay_file(WAVE1_OVERLAY_PATH)
    assert len(results) == 535
    ids = {r["entity_id"] for r in results}
    assert len(ids) == 535
    assert {"nha-co-cai-cuong", "cho-noi-dua-song-thom-mo-cay", "chua-ang", "vinh-long"}.issubset(ids)
    for r in results:
        assert r["passed"] is True, f"{r['entity_id']} failed: {r['issues']}"
        assert r["hard_gates_failed"] == []
        assert not _has_hard_or_error(r["issues"]), f"{r['entity_id']} has HARD/ERROR: {r['issues']}"
        assert r["issues"] == [], f"{r['entity_id']} has unexpected WARN/issue: {r['issues']}"
        assert r["score"] == 100, f"{r['entity_id']} expected score 100, got {r['score']}"

    exit_code = linter.main(["--overlay", str(WAVE1_OVERLAY_PATH), "--format", "json"])
    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["total"] == 535
    assert payload["summary"]["passed"] == 535
    assert payload["summary"]["failed"] == 0
    assert payload["summary"]["avg_score"] == 100.0
    assert payload["summary"]["grades"] == {"GOLD": 535}


def _assert_benchmark_entities(entities: dict, benchmarks: dict[str, tuple[str, ...]], min_h2: int = 2) -> None:
    for eid, required_tokens in benchmarks.items():
        ent = entities[eid]
        attrs = ent["attributes"]
        blob = "\n".join(
            [ent["summary"], ent["description"], attrs.get("address", ""), *attrs.get("key_facts", [])]
        )
        assert "—" not in blob, f"{eid} contains em-dash"
        h2_count = sum(1 for b in ent["description"].split("\n\n") if b.strip().startswith("## "))
        assert h2_count >= min_h2, f"{eid} has only {h2_count} H2 headings"
        assert len(attrs.get("key_facts", [])) >= 4
        assert len(attrs.get("travel_tips", [])) >= 3
        assert len(attrs.get("source_citations", [])) >= 3
        for token in required_tokens:
            assert token in blob, f"{eid} missing verified benchmark token '{token}'"


def test_wave1_batch2_benchmark_corrections():
    raw_payload = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))
    benchmarks = {
        "ao-ba-om": ("phường Nguyệt Hóa", "1994", "921/QĐ-BT"),
        "khu-luu-niem-thu-tuong-vo-van-kiet": ("xã Trung Thành", "2012", "1999/QĐ-BVHTTDL"),
        "somo-farm-cuu-long": ("xã Cái Nhum", "9/2022", "OCOP 4 sao"),
        "thien-hau-cung": ("phường Long Châu", "1898", "929"),
        "khu-tuong-niem-co-chu-tich-hdbt-pham-hung": ("xã Long Hồ", "2004", "2133/QĐ-BVHTTDL"),
        "khu-tuong-niem-nguyen-thi-ut-ut-tich": ("xã Tam Ngãi", "2016", "1235/QĐ-UBND"),
    }
    _assert_benchmark_entities(raw_payload["entities"], benchmarks)


def test_wave1_batch3_benchmark_corrections():
    raw_payload = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))
    benchmarks = {
        "buoi-da-xanh": ("00062", "297/QĐ-SHTT", "Xã Chợ Lách"),
        "buoi-nam-roi-binh-minh": ("00036", "2064/QĐ-SHTT", "phường Cái Vồn"),
        "dinh-cai-von": ("2444/QĐ.UBND", "phường Cái Vồn", "1854"),
        "tau-nha-hang-sai-gon-vinh-long": ("VL-8989", "phường Long Châu", "10/6/2006"),
        "lo-gach-mang-thit": ("3502/QĐ-UBND", "3.060 ha", "xã Nhơn Phú"),
        "lang-nghe-nau-ruou-phu-le": ("xã Tân Xuân", "1826", "OCOP 4 sao"),
    }
    _assert_benchmark_entities(raw_payload["entities"], benchmarks, min_h2=3)


def test_wave1_batch4_benchmark_corrections():
    raw_payload = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))
    benchmarks = {
        "tau-hu-ky-my-hoa": ("1832/QĐ-BVHTTDL", "phường Cái Vồn", "2022"),
        "dong-muoi-bao-thanh": ("cấp tỉnh", "2008", "xã Bảo Thạnh"),
        "chua-lo-gach": ("5399/QĐ-BVHTTDL", "73/QĐ-TTg", "xã Song Lộc"),
        "mekong-lodge-resort": ("Cái Bè", "Đồng Tháp", "1663/NQ-UBTVQH15"),
        "den-that-phu-vo-mieu": ("cấp tỉnh", "2019", "xã Ba Tri"),
        "mo-nha-tho-nhieu-tam": ("3440/QĐ.UBT", "2000", "phường Thanh Đức"),
    }
    _assert_benchmark_entities(raw_payload["entities"], benchmarks, min_h2=3)


def test_wave1_batch5_benchmark_corrections():
    raw_payload = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))
    benchmarks = {
        "nuoc-dua-tuoi-ben-tre": ("00063", "298/QĐ-SHTT", "Mỏ Cày"),
        "xoai-tu-quy": ("00124", "5371/QĐ-SHTT", "Thới Thuận"),
        "cua-binh-dai": ("00102", "14/4/2021", "1047/QĐ-SHTT"),
        "lang-ong-con-tau": ("4482/QĐ-BVHTTDL", "1870", "Trường Long Hòa"),
        "dinh-long-thanh-w3": ("2329/QĐ-BVHTTDL", "1830", "Phú Thuận"),
        "ben-pha-dai-ngai-dau-cau-quan-tra-vinh-tra-vinh": ("Tân Hoà", "Đại Ngãi", "18/12/2025"),
    }
    _assert_benchmark_entities(raw_payload["entities"], benchmarks, min_h2=3)


def test_wave2_batch6_benchmark_corrections():
    raw_payload = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))
    benchmarks = {
        "diamond-stars-ben-tre-hotel": ("5 sao", "138 phòng", "phường An Hội"),
        "rooster-mekong-resort": ("hơn 5 ha", "Hàm Luông", "xã Chợ Lách"),
        "nha-tho-chanh-toa-ben-tre-ben-tre": ("Họ Đạo Bến Tre", "1885", "1955"),
        "lang-ong-nam-hai-binh-thang": ("829/QĐ-BVHTTDL", "1951", "Xã Bình Đại"),
        "thanh-tinh-ngoc-son-quang": ("1811-QĐ/BT", "1936", "xã Tân Long Hội"),
        "khu-du-lich-lan-vuong": ("32.137,6 m²", "356/QĐ-UBND", "phường An Hội"),
    }
    _assert_benchmark_entities(raw_payload["entities"], benchmarks, min_h2=3)


def test_wave2_batch7_benchmark_corrections():
    raw_payload = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))
    benchmarks = {
        "dinh-tan-hoa": ("95/QĐ-BVHTT", "1798", "phường Tân Ngãi"),
        "duong-dua": ("Rhynchophorus ferrugineus", "phường Phú Tân"),
        "bun-suong": ("Kỷ lục châu Á", "VCCA", "Phường Trà Vinh"),
        "bun-suong-du-van-tra-vinh": ("644 đường Võ Nguyên Giáp", "1986", "phường Nguyệt Hóa"),
        "cang-ca-binh-thang": ("1399/QĐ-TTg", "5,2 ha", "xã Bình Đại"),
        "cho-ben-tre": ("605", "984", "Phường An Hội"),
    }
    _assert_benchmark_entities(raw_payload["entities"], benchmarks, min_h2=3)


def test_wave2_batch8_benchmark_corrections():
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    benchmarks = {
        "nha-gom-tu-buoi": ("phường Thanh Đức", "VietKings", "11/9/2023"),
        "lang-nghe-banh-trang-my-long": ("4069/QĐ-BVHTTDL", "xã Lương Phú", "30/10/2018"),
        "lang-nghe-che-tac-mat-na-khmer-nguyet-hoa": ("2209/QĐ-BVHTTDL", "phường Nguyệt Hóa", "27/6/2025"),
        "lang-nghe-det-chieu-ca-hom-ben-ba": ("2321/QĐ-BVHTTDL", "xã Hàm Giang", "09/8/2024"),
        "lang-nghe-banh-tet-tra-cuon": ("2085/QĐ-UBND", "xã Vinh Kim", "121 món"),
        "bao-tang-van-hoa-dan-toc-khmer": ("phường Nguyệt Hóa", "1995", "800 hiện vật"),
    }
    _assert_benchmark_entities(entities, benchmarks, min_h2=3)
    expected_places = {
        "nha-gom-tu-buoi": "p-thanh-duc",
        "lang-nghe-banh-trang-my-long": "xa-luong-phu",
        "lang-nghe-che-tac-mat-na-khmer-nguyet-hoa": "p-nguyet-hoa",
        "lang-nghe-det-chieu-ca-hom-ben-ba": "xa-ham-giang",
        "lang-nghe-banh-tet-tra-cuon": "xa-vinh-kim",
        "bao-tang-van-hoa-dan-toc-khmer": "p-nguyet-hoa",
    }
    for eid, expected_pid in expected_places.items():
        assert entities[eid].get("placeId") == expected_pid


def test_wave2_batch9_benchmark_corrections():
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    benchmarks = {
        "cay-goi-nuoc-di-san-ben-tre": ("Aphanamixis polystachya", "VACNE", "24/4/2026"),
        "khu-bao-ton-thien-nhien-thanh-phu": ("1026/QĐ-TTg", "57/2005/QĐ-TTg", "2.584 ha"),
        "bien-con-bung": ("3777-QĐ/BT", "xã Thạnh Hải", "635 ha"),
        "song-lang-the-tra-vinh": ("16,3 km", "1.330 tỷ đồng", "xã Nhị Long"),
        "con-chim": ("CBT ASEAN", "xã Hòa Minh", "sông Cổ Chiên"),
        "rung-ngap-man-thanh-phong": ("57/2005/QĐ-TTg", "2.043 ha", "119 loài thực vật"),
    }
    _assert_benchmark_entities(entities, benchmarks, min_h2=3)
    expected_places = {
        "cay-goi-nuoc-di-san-ben-tre": "p-ben-tre",
        "khu-bao-ton-thien-nhien-thanh-phu": "xa-thanh-phong",
        "bien-con-bung": "xa-thanh-hai",
        "song-lang-the-tra-vinh": "xa-nhi-long",
        "con-chim": "xa-hoa-minh",
        "rung-ngap-man-thanh-phong": "xa-thanh-phong",
    }
    for eid, expected_pid in expected_places.items():
        assert entities[eid].get("placeId") == expected_pid


def test_wave2_batch10_benchmark_corrections():
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    benchmarks = {
        "mat-hoa-dua-va-duong-hoa-dua-tra-vinh-ocop-5-sao": ("2476/QĐ-BNN-VPĐP", "OCOP 5 sao", "Sokfarm"),
        "keo-dua-sap-vicosap": ("2361/QĐ-BNNMT", "OCOP 5 sao", "xã Tam Ngãi"),
        "dua-sap-cau-ke": ("00142", "653/QĐ-SHTT", "xã Cầu Kè"),
        "ngheu-ben-tre": ("00139", "438/QĐ-SHTT", "MSC"),
        "chom-chom-cai-mon": ("00131", "1172/QĐ-SHTT", "xã Chợ Lách"),
        "sau-rieng-ri6": ("OCOP 4 sao", "Nguyễn Minh Châu", "xã An Bình"),
    }
    _assert_benchmark_entities(entities, benchmarks, min_h2=3)
    expected_places = {
        "ngheu-ben-tre": "xa-thanh-phu",
        "chom-chom-cai-mon": "xa-cho-lach",
        "sau-rieng-ri6": "xa-an-binh",
    }
    for eid, expected_pid in expected_places.items():
        assert entities[eid].get("placeId") == expected_pid


def test_wave3_batch11_benchmark_corrections():
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    benchmarks = {
        "nghe-thuat-hat-boi-tinh-vinh-long": ("385/QĐ-BVHTTDL", "Đồng Thinh", "phường Long Châu"),
        "le-hoi-van-thanh-mieu": ("384/QĐ-BVHTTDL", "10.322 m²", "phường Phước Hậu"),
        "lang-ong-tien-quan-thong-che-dieu-bat-tuong-quan-nguyen-van-": ("261/QĐ-BVHTTDL", "Nguyễn Văn Tồn", "xã Trà Ôn"),
        "le-hoi-nguyen-tieu-o-tra-cu": ("2210/QĐ-BVHTTDL", "Phước Thắng Cung", "xã Đại An"),
        "le-hoi-dom-long-neak-ta": ("377/QĐ-BVHTTDL", "Bai Sây", "phường Trà Vinh"),
        "ben-xe-mien-tay-hcm": ("395 Kinh Dương Vương", "1900 7373", "47.392,4 m²"),
    }
    _assert_benchmark_entities(entities, benchmarks, min_h2=3)
    expected_places = {
        "nghe-thuat-hat-boi-tinh-vinh-long": "p-long-chau",
        "le-hoi-van-thanh-mieu": "p-phuoc-hau",
        "lang-ong-tien-quan-thong-che-dieu-bat-tuong-quan-nguyen-van-": "p-tra-on",
        "ben-xe-mien-tay-hcm": "gateway-hcm",
    }
    for eid, expected_pid in expected_places.items():
        assert entities[eid].get("placeId") == expected_pid


def test_wave3_batch12_benchmark_corrections():
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    benchmarks = {
        "van-thanh-mieu": ("25/3/1991", "10.322 m²", "phường Phước Hậu"),
        "chua-phat-ngoc-xa-loi": ("45 m", "phường Tân Ngãi", "1970"),
        "chua-vam-ray": ("54 m", "xã Hàm Giang", "22/5/2010"),
        "bien-ba-dong": ("368 ha", "phường Trường Long Hòa", "Nhà Mát"),
        "con-phung-con-ong-dao-dua": ("1963", "xã Phú Túc", "Nguyễn Thành Nam"),
        "cho-dem-tra-vinh-pho-di-bo-hung-vuong-tra-vinh": ("143/KH-UBND", "Phường Long Đức", "2009"),
        "mieu-ba-chua-xu-vinh-long-vinh-long": ("Chợ Cua", "phường Phước Hậu"),
        "bao-tang-ben-tre": ("2243/QĐ-BVHTTDL", "1876", "phường An Hội"),
        "bao-tang-dua-sap-tra-vinh": ("13/12/2024", "VICOSAP", "xã Tam Ngãi"),
    }
    _assert_benchmark_entities(entities, benchmarks, min_h2=3)
    expected_places = {
        "van-thanh-mieu": "p-phuoc-hau",
        "chua-phat-ngoc-xa-loi": "p-tan-ngai",
        "chua-vam-ray": "xa-ham-giang",
        "bien-ba-dong": "p-truong-long-hoa",
        "con-phung-con-ong-dao-dua": "p-phu-tuc",
        "cho-dem-tra-vinh-pho-di-bo-hung-vuong-tra-vinh": "p-long-duc",
        "mieu-ba-chua-xu-vinh-long-vinh-long": "p-phuoc-hau",
        "bao-tang-ben-tre": "p-an-hoi",
        "bao-tang-dua-sap-tra-vinh": "xa-tam-ngai",
    }
    for eid, expected_pid in expected_places.items():
        assert entities[eid].get("placeId") == expected_pid


def test_wave3_batch13_benchmark_corrections():
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    benchmarks = {
        "chua-hang-kompong-chray": ("1637", "1158/QĐ-UBND", "xã Châu Thành"),
        "nha-co-cau-ke": ("Huỳnh Kỳ", "1454/QĐ-UBND", "xã Cầu Kè"),
        "khu-di-tich-dong-khoi": ("2499/QĐ-TTg", "17/1/1960", "Xã Đồng Khởi"),
        "den-tho-chu-tich-ho-chi-minh-long-duc": ("1570/VH-QĐ", "10/3/1970", "phường Long Đức"),
        "den-tho-lanh-binh-nguyen-ngoc-thang": ("985-QĐ/VH", "xã Lương Phú", "1866"),
        "chua-giac-linh": ("95-1998-QĐ/BVHTT", "1871", "xã Mỹ Long"),
        "phuoc-minh-cung-chua-ong-tra-vinh": ("76/2005/QĐ-BVHTT", "44 đường Điện Biên Phủ", "phường Trà Vinh"),
        "toa-thanh-cao-dai-ban-chinh-dao": ("7.015,1 m²", "19/6/2017", "Phường Sơn Đông"),
    }
    _assert_benchmark_entities(entities, benchmarks, min_h2=3)
    expected_places = {
        "chua-hang-kompong-chray": "xa-chau-thanh",
        "khu-di-tich-dong-khoi": "xa-dong-khoi",
        "den-tho-lanh-binh-nguyen-ngoc-thang": "xa-luong-phu",
        "chua-khai-tuong": "p-ba-tri",
        "nha-tho-giao-xu-cai-nhum": "xa-cho-lach",
        "toa-thanh-cao-dai-ban-chinh-dao": "p-son-dong",
        "chua-giac-linh": "xa-my-long",
    }
    for eid, expected_pid in expected_places.items():
        assert entities[eid].get("placeId") == expected_pid


def test_wave3_batch14_benchmark_corrections():
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    benchmarks = {
        "chua-tien-chau-tien-chau-tu": ("3211/QĐ-BT", "1899", "xã An Bình"),
        "chua-ong": ("152 QĐ/BT", "1872", "phường Thanh Đức"),
        "khu-di-tich-cach-mang-cai-ngang": ("3744/QĐ-BVHTTDL", "10,3 ha", "xã Cái Ngang"),
        "chua-khmer-phu-ly": ("1672", "phường Đông Thành", "Compong Rek Bô-pha"),
        "lang-ong-tien-quan-thong-che-dieu-bat": ("310/QĐ", "8.000 m²", "xã Trà Ôn"),
        "dinh-long-thanh-long-thanh-vo-mieu": ("457-QĐ", "1754", "phường Thanh Đức"),
        "mieu-cong-than": ("1811/1998-QĐ-BVHTT", "85 đạo sắc phong", "phường Thanh Đức"),
        "dinh-binh-phung": ("2964/QĐ-BVHTTDL", "3.050 m²", "xã Trung Hiệp"),
        "dai-tuong-niem-liet-si-le-can-nguyen-giao": ("52/QĐ-UBND", "1872", "xã Trung Thành"),
        "vung-di-san-duong-dai-mang-thit-vuong-quoc-lo-gach": ("2312/QĐ-UBND", "3.060 ha", "xã Nhơn Phú"),
    }
    _assert_benchmark_entities(entities, benchmarks, min_h2=3)
    expected_places = {
        "khu-di-tich-cach-mang-cai-ngang": "xa-hau-loc",
        "lang-ong-tien-quan-thong-che-dieu-bat": "p-tra-on",
        "dinh-binh-phung": "xa-trung-hiep",
        "dai-tuong-niem-liet-si-le-can-nguyen-giao": "p-vung-liem",
        "vung-di-san-duong-dai-mang-thit-vuong-quoc-lo-gach": "xa-nhon-phu",
    }
    for eid, expected_pid in expected_places.items():
        assert entities[eid].get("placeId") == expected_pid


def _assert_full_type_coverage(entity_type: str, expected_count: int) -> None:
    overlay_ids = set(json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"].keys())
    db_entities = linter.load_db_entities(linter.DEFAULT_DB_PATH, include_places=False)
    active_ids = {
        eid for eid, ent in db_entities.items() if ent.get("type") == entity_type
    }
    assert len(active_ids) == expected_count
    missing = sorted(active_ids - overlay_ids)
    assert missing == [], f"Active {entity_type} missing from editorial overlay: {missing}"


def test_overlay_covers_100_percent_active_products():
    _assert_full_type_coverage("product", 69)


def test_overlay_covers_100_percent_active_nature():
    _assert_full_type_coverage("nature", 43)


def test_overlay_covers_100_percent_active_accommodations():
    _assert_full_type_coverage("accommodation", 26)


def test_overlay_covers_100_percent_active_dishes_and_restaurants():
    _assert_full_type_coverage("dish", 32)
    _assert_full_type_coverage("restaurant", 7)


def test_overlay_covers_100_percent_active_person_event_experience_and_facility():
    _assert_full_type_coverage("person", 21)
    _assert_full_type_coverage("event", 15)
    _assert_full_type_coverage("experience", 12)
    _assert_full_type_coverage("facility", 2)


def test_overlay_covers_100_percent_verified_craft_villages():
    overlay_ids = set(json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"].keys())
    db_entities = linter.load_db_entities(linter.DEFAULT_DB_PATH, include_places=False)
    active_ids = {
        eid for eid, ent in db_entities.items() if ent.get("type") == "craft_village"
    }
    assert len(active_ids) == 36
    missing = sorted(active_ids - overlay_ids)
    assert missing == ["lang-nghe-dan-non-la-an-hiep"]


_QUARANTINED_PHANTOM_IDS = frozenset({
    "chua-ang-ka-nguol-an-truong",
    "lang-nghe-dan-non-la-an-hiep",
    "chua-can-tho-ngu-lac",
    "chua-bang-trau-song-loc",
})


_BENTRE_TRAVINH_HISTORY_IDS = frozenset({
    # 17 Bến Tre cũ
    "khu-di-tich-dong-khoi",
    "dinh-ran-dinh-thuy",
    "khu-luu-niem-nguyen-thi-dinh",
    "di-tich-duong-ho-chi-minh-tren-bien-ben-thanh-phong",
    "nha-ong-nguyen-van-cung-dia-diem-thanh-lap-chi-bo-dang-dau-tien-ben-tre",
    "chua-tuyen-linh",
    "den-tho-lanh-binh-nguyen-ngoc-thang",
    "khu-di-tich-mo-va-den-tho-phan-thanh-gian",
    "mo-va-khu-luu-niem-vo-truong-toan",
    "khu-luu-niem-truong-vinh-ky",
    "dinh-an-hoi",
    "dinh-tan-thach",
    "chua-khai-tuong",
    "lang-ong-nam-hai-con-bung",
    "nha-tho-cai-mon",
    "nha-tho-giao-xu-cai-nhum",
    "toa-thanh-cao-dai-ban-chinh-dao",
    # 9 Trà Vinh cũ
    "chua-co-nodol",
    "chua-hang-kompong-chray",
    "chua-ong-met-bodonisaraj",
    "chua-samrong-ek",
    "chua-giac-linh",
    "ben-tiep-nhan-vu-khi-con-tau",
    "den-tho-chu-tich-ho-chi-minh-long-duc",
    "nha-co-cau-ke",
    "phuoc-minh-cung-chua-ong-tra-vinh",
})


def test_overlay_covers_100_percent_active_history():
    _assert_full_type_coverage("history", 89)


def test_overlay_covers_100_percent_all_twelve_verified_categories():
    overlay_ids = set(json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"].keys())
    db_entities = linter.load_db_entities(linter.DEFAULT_DB_PATH, include_places=False)
    assert not (_QUARANTINED_PHANTOM_IDS & overlay_ids)
    assert len(_BENTRE_TRAVINH_HISTORY_IDS) == 26
    assert _BENTRE_TRAVINH_HISTORY_IDS.issubset(overlay_ids)

    all_types = {ent.get("type") for ent in db_entities.values()}
    assert len(all_types) == 12

    attr_ids = {eid for eid, ent in db_entities.items() if ent.get("type") == "attraction"}
    assert len(attr_ids) == 62
    assert sorted(attr_ids - overlay_ids) == [
        "chua-ang-ka-nguol-an-truong",
        "chua-bang-trau-song-loc",
        "chua-can-tho-ngu-lac",
    ]

    remaining_verified = {
        eid: ent.get("type")
        for eid, ent in db_entities.items()
        if eid not in overlay_ids and eid not in _QUARANTINED_PHANTOM_IDS
    }
    assert remaining_verified == {}, f"Verified entities still missing from overlay: {remaining_verified}"
    assert set(db_entities.keys()) - overlay_ids == _QUARANTINED_PHANTOM_IDS


def _count_h2_headings(description: str) -> int:
    return sum(1 for block in (description or "").split("\n\n") if block.strip().startswith("## "))


def test_active_non_place_corpus_has_zero_missing_h2_after_overlay():
    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    db_entities = linter.load_db_entities(linter.DEFAULT_DB_PATH, include_places=False)
    assert len(db_entities) == 414

    missing_h2 = [
        eid
        for eid, ent in db_entities.items()
        if _count_h2_headings(
            str(entity_read._apply_editorial_overlay(ent, overlay_map=overlay_entities).get("description") or "")
        ) == 0
    ]
    assert missing_h2 == [], f"Active non-place entities missing H2 after overlay: {missing_h2}"


def _extract_homepage_entity_ids(payload: dict) -> set[str]:
    sections = (
        "seasonal", "experiences", "products", "top_dishes", "stays",
        "hero_showcase", "trending", "product_lead", "hero_gallery",
    )
    found: set[str] = set()
    for sec in sections:
        val = payload.get(sec)
        items = val if isinstance(val, list) else ([val] if isinstance(val, dict) else [])
        for item in items:
            if isinstance(item, dict) and item.get("id"):
                found.add(str(item["id"]))
    return found


def test_wave1_overlay_covers_100_percent_homepage_entities(tmp_path, monkeypatch):
    import asyncio
    from collections import OrderedDict
    import shutil
    import database
    import knowledge
    import public_api

    db_src = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
    db_copy = tmp_path / "vinhlong360_ro.db"
    shutil.copy2(db_src, db_copy)
    local_db = database.Database(str(db_copy))

    orig_db = database.db
    monkeypatch.setattr(database, "db", local_db)
    for mod in list(sys.modules.values()):
        if mod is not None and getattr(mod, "db", None) is orig_db:
            monkeypatch.setattr(mod, "db", local_db)
    for attr in ("_data_source", "_entities", "_relationships", "_itineraries"):
        monkeypatch.setattr(knowledge, attr, getattr(knowledge, attr, None))
    monkeypatch.setattr(entity_read, "_place_cache", OrderedDict())
    monkeypatch.setattr(public_api, "_homepage_cache", {"data": None, "month": None, "ts": 0.0})

    overlay_ids = set(json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"].keys())
    payload = asyncio.run(public_api._build_homepage_payload(12))
    homepage_ids = _extract_homepage_entity_ids(payload)
    assert len(homepage_ids) >= 30
    missing = sorted(homepage_ids - overlay_ids)
    assert missing == [], f"Homepage entities missing from editorial overlay: {missing}"


def test_apply_editorial_overlay_merges_cleanly_without_mutating_input():
    original = {
        "id": "nha-co-cai-cuong",
        "type": "attraction",
        "summary": "Tóm tắt cũ",
        "description": "Mô tả cũ",
        "address": "Địa chỉ cũ",
        "source": ["https://old.example.com"],
        "attributes": {
            "address": "Địa chỉ cũ",
            "existing_key": "keep-me",
            "image_type": "documentary",
        },
    }
    snapshot = copy.deepcopy(original)
    overlay_map = {
        "nha-co-cai-cuong": {
            "summary": "Tóm tắt mới chuẩn vàng",
            "description": "## Mục 1\n\nNội dung mới.\n\n## Mục 2\n\nChi tiết mới.",
            "source": ["https://vietnam.vnanet.vn/a.html", "https://scov.gov.vn/b.html"],
            "attributes": {
                "key_facts": ["Mốc 1885."],
                "travel_tips": ["Đi buổi sáng."],
                "address": "Xã An Bình, tỉnh Vĩnh Long",
                "unauthorized_field": "must-not-leak",
            },
        }
    }

    merged = entity_read._apply_editorial_overlay(original, overlay_map=overlay_map)

    assert original == snapshot, "Input entity dict must not be mutated"
    assert merged["summary"] == "Tóm tắt mới chuẩn vàng"
    assert merged["description"].startswith("## Mục 1")
    assert merged["address"] == "Xã An Bình, tỉnh Vĩnh Long"
    assert merged["attributes"]["address"] == "Xã An Bình, tỉnh Vĩnh Long"
    assert merged["attributes"]["existing_key"] == "keep-me"
    assert merged["attributes"]["key_facts"] == ["Mốc 1885."]
    assert "unauthorized_field" not in merged["attributes"]

    merged["attributes"]["key_facts"].append("mutated-by-caller")
    assert overlay_map["nha-co-cai-cuong"]["attributes"]["key_facts"] == ["Mốc 1885."]


def test_load_editorial_overlay_handles_missing_and_mtime_refresh(tmp_path, monkeypatch):
    overlay_file = tmp_path / "editorial-overlay-wave1.json"
    monkeypatch.setattr(entity_read, "_EDITORIAL_OVERLAY_PATH", overlay_file)
    monkeypatch.setattr(entity_read, "_editorial_overlay_cache", None)

    assert entity_read._load_editorial_overlay() == {}

    overlay_file.write_text(
        json.dumps({"schema_version": "editorial-overlay-v1", "entities": {"demo": {"summary": "V1"}}}),
        encoding="utf-8",
    )
    loaded_v1 = entity_read._load_editorial_overlay()
    assert loaded_v1["demo"]["summary"] == "V1"

    overlay_file.write_text(
        json.dumps({"schema_version": "editorial-overlay-v1", "entities": {"demo": {"summary": "V2"}}}),
        encoding="utf-8",
    )
    new_mtime = overlay_file.stat().st_mtime + 5
    os.utime(overlay_file, (new_mtime, new_mtime))
    loaded_v2 = entity_read._load_editorial_overlay()
    assert loaded_v2["demo"]["summary"] == "V2"

    base_entity = {"id": "demo", "summary": "Old", "description": "Old desc", "attributes": {}}
    applied = entity_read._apply_ground_truth_overlay(base_entity)
    assert applied["summary"] == "V2"


def test_entity_read_prose_patches_free_of_banned_slop_and_stale_places():
    banned_tokens = (
        "trứ danh",
        "xanh mướt",
        "hành trình khám phá",
        "thơ mộng",
        "TP. Vĩnh Long",
        "Phường 3",
        "thị xã Duyên Hải",
    )
    texts: list[str] = []
    for s_patch, d_patch in entity_read._PROSE_PATCHES.values():
        if s_patch:
            texts.append(s_patch)
        if d_patch:
            texts.append(d_patch)
    for item in entity_read._PLACEHOLDER_STOP_FIXES.values():
        entries = item if isinstance(item, list) else [item]
        for entry in entries:
            if isinstance(entry, dict) and entry.get("note"):
                texts.append(str(entry["note"]))

    joined = "\n".join(texts)
    for token in banned_tokens:
        assert token not in joined, f"Found stale/banned token '{token}' in entity_read.py patches"


_R20_10_DESCRIPTOR_KEYS = frozenset({
    "url",
    "alt",
    "source_class",
    "source_kind",
    "disclosure_key",
    "short_label",
    "full_disclosure",
    "credit",
    "source_url",
    "width",
    "height",
})


def test_editorial_overlay_gallery_images_preserves_sourced_cover_and_projects_r20_10(tmp_path, monkeypatch):
    existing_urls = frozenset({
        "/img/entities/ao-ba-om.webp",
        "/img/entities/ao-ba-om-2.webp",
        "/img/entities/ao-ba-om-3.webp",
    })
    monkeypatch.setattr(
        entity_read,
        "is_existing_entity_image_url",
        lambda url: isinstance(url, str) and url in existing_urls,
    )

    overlay_file = tmp_path / "editorial-overlay-wave1.json"
    overlay_file.write_text(
        json.dumps({
            "schema_version": "editorial-overlay-v1",
            "entities": {
                "ao-ba-om": {
                    "summary": "Tóm tắt biên tập Ao Bà Om.",
                    "gallery_images": [
                        {
                            "url": "/img/entities/ao-ba-om.webp",
                            "alt": "Bản trùng ảnh bìa phải bị bỏ qua",
                            "source_class": "ai-generated",
                            "width": 1200,
                            "height": 800,
                        },
                        {
                            "url": "/img/entities/ao-ba-om-2.webp",
                            "alt": "Góc nhìn hàng cổ thụ quanh Ao Bà Om",
                            "source_class": "ai-generated",
                            "width": 1200,
                            "height": 800,
                        },
                        {
                            "url": "/img/entities/ao-ba-om-3.webp",
                            "alt": "Mặt nước Ao Bà Om phản chiếu tán sao dầu",
                            "source_class": "ai-generated",
                            "width": 1200,
                            "height": 800,
                        },
                        {
                            "url": "/img/entities/ao-ba-om-2.webp",
                            "alt": "Bản lặp góc 2 phải bị bỏ qua",
                            "source_class": "ai-generated",
                            "width": 1200,
                            "height": 800,
                        },
                        {
                            "url": "/img/entities/ao-ba-om-missing.webp",
                            "alt": "Ảnh chưa tồn tại trên đĩa phải bị lọc",
                            "source_class": "ai-generated",
                            "width": 1200,
                            "height": 800,
                        },
                        {
                            "url": "https://cdn.example.net/external-angle.webp",
                            "alt": "URL ngoài không canonical phải bị lọc",
                            "source_class": "ai-generated",
                            "width": 1200,
                            "height": 800,
                        },
                    ],
                }
            },
        }),
        encoding="utf-8",
    )
    monkeypatch.setattr(entity_read, "_EDITORIAL_OVERLAY_PATH", overlay_file)
    monkeypatch.setattr(entity_read, "_editorial_overlay_cache", None)

    raw_entity = {
        "id": "ao-ba-om",
        "type": "attraction",
        "name": "Ao Bà Om",
        "summary": "Tóm tắt cũ",
        "description": "Mô tả cũ",
        "images": ["/img/entities/ao-ba-om.webp"],
        "attributes": {
            "image_type": "documentary",
            "is_verified_photo": True,
            "image_author": "Nguyễn Văn A",
            "image_source": "Báo Vĩnh Long",
            "image_source_url": "https://baovinhlong.vn/du-lich/ao-ba-om-2025.htm",
            "image_license": "CC BY 4.0",
            "permission_evidence": "Văn bản xác nhận cho phép tái sử dụng ảnh tư liệu có ghi nguồn",
        },
    }
    snapshot = copy.deepcopy(raw_entity)

    merged = entity_read._apply_editorial_overlay(raw_entity)
    assert raw_entity == snapshot, "Input entity must not be mutated"
    assert "gallery_images" not in merged

    descriptors = entity_read._gallery_editorial_images(merged)
    assert len(descriptors) == 3

    # Cover #1 retains exact rights-cleared provenance
    cover = descriptors[0]
    assert set(cover.keys()) == _R20_10_DESCRIPTOR_KEYS
    assert cover["url"] == "/img/entities/ao-ba-om.webp"
    assert cover["source_class"] == "rights-cleared"
    assert cover["disclosure_key"] == "entity-sourced-photo"
    assert cover["credit"] == "Nguyễn Văn A · Báo Vĩnh Long"
    assert cover["source_url"] == "https://baovinhlong.vn/du-lich/ao-ba-om-2025.htm"

    # Extra #2 and #3 carry strict R20.10 11-key AI disclosure
    ai_copy = entity_read._GALLERY_DISCLOSURE.entity_ai
    for idx, expected_url in ((1, "/img/entities/ao-ba-om-2.webp"), (2, "/img/entities/ao-ba-om-3.webp")):
        item = descriptors[idx]
        assert set(item.keys()) == _R20_10_DESCRIPTOR_KEYS
        assert item["url"] == expected_url
        assert item["source_class"] == "ai-generated"
        assert item["source_kind"] == "entity-editorial"
        assert item["disclosure_key"] == "entity-ai"
        assert item["short_label"] == ai_copy.short_label
        assert item["full_disclosure"] == ai_copy.full_disclosure
        assert item["credit"] is None
        assert item["source_url"] is None
        assert item["width"] == 1200
        assert item["height"] == 800

    # Public projection exposes only image_descriptors and never leaks raw gallery keys
    projected = entity_read._project_public_entity_media(raw_entity)
    assert "gallery_images" not in projected
    assert "_editorial_gallery_images" not in projected
    assert "images" not in projected
    assert [d["url"] for d in projected["image_descriptors"]] == [
        "/img/entities/ao-ba-om.webp",
        "/img/entities/ao-ba-om-2.webp",
        "/img/entities/ao-ba-om-3.webp",
    ]
    assert projected["image_descriptors"][0]["source_class"] == "rights-cleared"
    assert projected["image_descriptors"][1]["source_class"] == "ai-generated"
    assert projected["image_descriptors"][2]["source_class"] == "ai-generated"

    # Limit=1 keeps only original cover #1
    projected_card = entity_read._project_public_entity_media(raw_entity, limit=1)
    assert len(projected_card["image_descriptors"]) == 1
    assert projected_card["image_descriptors"][0]["source_class"] == "rights-cleared"


def test_sync_entity_gallery_images_converts_mirrors_and_refreshes_manifest(tmp_path):
    from PIL import Image
    import sync_entity_gallery_images as sync_tool

    src_png = tmp_path / "src_angle2.png"
    Image.new("RGB", (1600, 1200), color=(34, 120, 88)).save(src_png)
    src_jpg = tmp_path / "src_angle3.jpg"
    Image.new("RGB", (900, 900), color=(180, 95, 42)).save(src_jpg)

    entities_dir = tmp_path / "public_entities"
    output_dir = tmp_path / "output_entities"
    entities_dir.mkdir()
    output_dir.mkdir()
    manifest_path = tmp_path / "entity-image-manifest.json"

    # Pre-existing cover image
    Image.new("RGB", (1200, 800), color=(10, 20, 30)).save(entities_dir / "ao-ba-om.webp", format="WEBP")

    map_file = tmp_path / "map.json"
    map_file.write_text(json.dumps({str(src_png): "ao-ba-om-2"}), encoding="utf-8")

    rc = sync_tool.main([
        "--input", str(map_file),
        "--pairs", f"{src_jpg}=ao-ba-om-3",
        "--entities-dir", str(entities_dir),
        "--output-dir", str(output_dir),
        "--manifest", str(manifest_path),
    ])
    assert rc == 0

    for fname in ("ao-ba-om-2.webp", "ao-ba-om-3.webp"):
        pub_file = entities_dir / fname
        out_file = output_dir / fname
        assert pub_file.is_file() and pub_file.stat().st_size > 0
        assert out_file.is_file() and out_file.stat().st_size > 0
        with Image.open(pub_file) as converted:
            assert converted.size == (1200, 800)
            assert converted.format == "WEBP"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest == [
        "/img/entities/ao-ba-om-2.webp",
        "/img/entities/ao-ba-om-3.webp",
        "/img/entities/ao-ba-om.webp",
    ]

    # --refresh-manifest-only updates manifest without converting images
    (entities_dir / "ao-ba-om-3.webp").unlink()
    rc_refresh = sync_tool.main([
        "--refresh-manifest-only",
        "--entities-dir", str(entities_dir),
        "--manifest", str(manifest_path),
    ])
    assert rc_refresh == 0
    assert json.loads(manifest_path.read_text(encoding="utf-8")) == [
        "/img/entities/ao-ba-om-2.webp",
        "/img/entities/ao-ba-om.webp",
    ]


_SPOTLIGHT_GALLERY_IDS = (
    "chua-ang",
    "nha-co-cai-cuong",
    "cho-noi-dua-song-thom-mo-cay",
    "ao-ba-om",
    "con-phu-da",
    "khu-luu-niem-thu-tuong-vo-van-kiet",
    "lo-gach-mang-thit",
    "khu-luu-niem-nguyen-dinh-chieu",
    "tau-hu-ky-my-hoa",
    "cu-lao-an-binh",
    "buoi-nam-roi-binh-minh",
    "bao-tang-van-hoa-dan-toc-khmer",
    "chua-phuoc-hau-ngai-tu",
    "lang-nghe-banh-trang-my-long",
    "san-chim-vam-ho",
    "con-chim",
    "dinh-binh-hoa",
    "khu-tuong-niem-co-chu-tich-hdbt-pham-hung",
    "nha-tho-chanh-toa-vinh-long",
    "nha-co-huynh-phu-thanh-phu",
    "keo-dua-ben-tre",
    "dua-sap-cau-ke",
    "banh-tet-tra-cuon",
    "sau-rieng-ri6",
    "buoi-da-xanh",
    "chua-lo-gach",
    "dinh-phu-le",
    "lang-hoa-kieng-cai-mon-cho-lach",
    "bien-con-bung",
    "con-ho",
    "nghe-don-ca-tai-tu",
    "van-thanh-mieu",
    "chua-phat-ngoc-xa-loi",
    "chua-vam-ray",
    "bien-ba-dong",
    "con-phung-con-ong-dao-dua",
    "chua-hang-kompong-chray",
    "nha-co-cau-ke",
    "khu-di-tich-dong-khoi",
    "den-tho-chu-tich-ho-chi-minh-long-duc",
    "chua-tien-chau-tien-chau-tu",
    "chua-ong",
    "khu-di-tich-cach-mang-cai-ngang",
    "chua-khmer-phu-ly",
    "lang-ong-tien-quan-thong-che-dieu-bat",
    "bun-nuoc-leo-tra-vinh",
    "ca-tai-tuong-chien-xu",
    "banh-canh-bot-xat-ben-tre",
    "homestay-ut-trinh",
    "nha-dua-cocohome",
    "le-hoi-ok-om-bok",
    "le-chol-chhnam-thmay",
    "le-hoi-cung-bien-my-long",
    "mekong-riverside-homestay",
    "ca-loc-nuong-trui",
    "cho-noi-tra-on",
    "mat-hoa-dua-va-duong-hoa-dua-tra-vinh-ocop-5-sao",
    "banh-xeo-mien-tay",
    "khu-du-lich-lan-vuong",
    "cam-sanh-tam-binh",
    "khoai-lang-binh-tan",
    "banh-phong-son-doc",
    "chua-co-nodol",
    "le-hoi-van-thanh-mieu",
    "khu-du-lich-vinh-sang",
    "chua-shanghamangala-khmer-vung-liem",
    "khoai-lang-mam-song-cuon-la-cach",
    "lang-nghe-banh-phong-son-doc",
    "khu-luu-niem-tran-dai-nghia",
    "lang-det-chieu-cu-lao-dai",
    "lang-nghe-det-chieu-ca-hom-ben-ba",
)

_BATCH19_GALLERY_IDS = (
    "mat-hoa-dua-va-duong-hoa-dua-tra-vinh-ocop-5-sao",
    "banh-xeo-mien-tay",
    "khu-du-lich-lan-vuong",
    "cam-sanh-tam-binh",
)

_BATCH20_GALLERY_IDS = (
    "khoai-lang-binh-tan",
    "banh-phong-son-doc",
    "chua-co-nodol",
    "le-hoi-van-thanh-mieu",
    "khu-du-lich-vinh-sang",
    "chua-shanghamangala-khmer-vung-liem",
    "khoai-lang-mam-song-cuon-la-cach",
)

_HOMEPAGE_DISH_GALLERY_IDS = frozenset({
    "bun-nuoc-leo-tra-vinh",
    "ca-tai-tuong-chien-xu",
    "banh-canh-bot-xat-ben-tre",
    "ca-loc-nuong-trui",
})

_HOMEPAGE_STAY_GALLERY_IDS = frozenset({
    "homestay-ut-trinh",
    "nha-dua-cocohome",
    "mekong-riverside-homestay",
})

_ICH_FESTIVAL_GALLERY_IDS = frozenset({
    "le-hoi-ok-om-bok",
    "le-chol-chhnam-thmay",
    "le-hoi-cung-bien-my-long",
})

_HOMEPAGE_DESTINATION_GALLERY_IDS = frozenset({
    "cho-noi-tra-on",
    "cu-lao-an-binh",
    "ao-ba-om",
    "con-chim",
    "lo-gach-mang-thit",
})


_BATCH21_TRIPLE_GALLERY_IDS = frozenset({
    "chua-ang",
    "van-thanh-mieu",
    "lo-gach-mang-thit",
})

_BATCH22_TRIPLE_GALLERY_IDS = frozenset({
    "ao-ba-om",
    "nha-co-cai-cuong",
    "cu-lao-an-binh",
})

_BATCH23_TRIPLE_GALLERY_IDS = frozenset({
    "chua-vam-ray",
    "bien-ba-dong",
    "con-phung-con-ong-dao-dua",
})

_BATCH24_TRIPLE_GALLERY_IDS = frozenset({
    "cho-noi-dua-song-thom-mo-cay",
})

_BATCH25_TRIPLE_GALLERY_IDS = frozenset({
    "buoi-nam-roi-binh-minh",
    "keo-dua-ben-tre",
    "dua-sap-cau-ke",
})

_BATCH26_TRIPLE_GALLERY_IDS = frozenset({
    "banh-tet-tra-cuon",
    "lang-nghe-banh-trang-my-long",
})

_BATCH27_TRIPLE_GALLERY_IDS = frozenset({
    "khu-luu-niem-thu-tuong-vo-van-kiet",
    "con-chim",
})

_BATCH28_TRIPLE_GALLERY_IDS = frozenset({
    "khu-di-tich-dong-khoi",
    "san-chim-vam-ho",
})

_BATCH29_TRIPLE_GALLERY_IDS = frozenset({
    "mat-hoa-dua-va-duong-hoa-dua-tra-vinh-ocop-5-sao",
    "chua-co-nodol",
})

_BATCH30_TRIPLE_GALLERY_IDS = frozenset({
    "cam-sanh-tam-binh",
    "khoai-lang-binh-tan",
})

_TRIPLE_GALLERY_IDS = (
    _BATCH21_TRIPLE_GALLERY_IDS
    | _BATCH22_TRIPLE_GALLERY_IDS
    | _BATCH23_TRIPLE_GALLERY_IDS
    | _BATCH24_TRIPLE_GALLERY_IDS
    | _BATCH25_TRIPLE_GALLERY_IDS
    | _BATCH26_TRIPLE_GALLERY_IDS
    | _BATCH27_TRIPLE_GALLERY_IDS
    | _BATCH28_TRIPLE_GALLERY_IDS
    | _BATCH29_TRIPLE_GALLERY_IDS
    | _BATCH30_TRIPLE_GALLERY_IDS
)

_BATCH21_PLACE_GALLERY_IDS = frozenset({
    "p-long-chau",
    "xa-an-binh",
})

_BATCH22_PLACE_GALLERY_IDS = frozenset({
    "p-ben-tre",
    "p-tra-vinh",
})

_BATCH23_PLACE_GALLERY_IDS = frozenset({
    "xa-cho-lach",
    "xa-nhon-phu",
})

_BATCH24_PLACE_GALLERY_IDS = frozenset({
    "p-duyen-hai",
    "p-mo-cay",
})

_BATCH25_PLACE_GALLERY_IDS = frozenset({
    "p-cai-von",
    "p-long-duc",
})

_BATCH26_PLACE_GALLERY_IDS = frozenset({
    "vinh-long",
    "p-ba-tri",
    "xa-cau-ke",
})

_BATCH27_PLACE_GALLERY_IDS = frozenset({
    "p-binh-minh",
    "xa-thanh-phu",
})

_BATCH28_PLACE_GALLERY_IDS = frozenset({
    "p-tra-on",
})

_BATCH29_PLACE_GALLERY_IDS = frozenset({
    "p-vung-liem",
    "xa-cau-ngang",
})

_BATCH30_PLACE_GALLERY_IDS = frozenset({
    "p-an-hoi",
    "p-tan-ngai",
})

_ILLUSTRATED_PLACE_GALLERY_IDS = (
    _BATCH21_PLACE_GALLERY_IDS
    | _BATCH22_PLACE_GALLERY_IDS
    | _BATCH23_PLACE_GALLERY_IDS
    | _BATCH24_PLACE_GALLERY_IDS
    | _BATCH25_PLACE_GALLERY_IDS
    | _BATCH26_PLACE_GALLERY_IDS
    | _BATCH27_PLACE_GALLERY_IDS
    | _BATCH28_PLACE_GALLERY_IDS
    | _BATCH29_PLACE_GALLERY_IDS
    | _BATCH30_PLACE_GALLERY_IDS
)


def _assert_spotlight_gallery_projection(eid: str, raw_entity: dict) -> None:
    projected = entity_read._project_public_entity_media(raw_entity)
    assert "gallery_images" not in projected
    assert "_editorial_gallery_images" not in projected
    assert "images" not in projected
    descs = projected["image_descriptors"]
    expected_len = 3 if eid in _TRIPLE_GALLERY_IDS else 2
    assert len(descs) == expected_len, f"{eid} expected {expected_len} image_descriptors, got {len(descs)}"
    for item in descs:
        assert set(item.keys()) == _R20_10_DESCRIPTOR_KEYS
    second = descs[1]
    assert second["url"] == f"/img/entities/{eid}-2.webp"
    assert second["source_class"] == "ai-generated"
    assert second["disclosure_key"] == "entity-ai"
    assert second["width"] == 1200
    assert second["height"] == 800
    assert second["alt"]
    if eid in _TRIPLE_GALLERY_IDS:
        assert descs[2]["url"] == f"/img/entities/{eid}-3.webp"


def test_overlay_sixty_seven_spotlight_entities_project_gallery_descriptors(tmp_path):
    import shutil
    import database

    assert len(_SPOTLIGHT_GALLERY_IDS) == 71
    assert len(_TRIPLE_GALLERY_IDS) == 23
    assert len(_ILLUSTRATED_PLACE_GALLERY_IDS) == 20
    spotlight_set = set(_SPOTLIGHT_GALLERY_IDS)
    assert _HOMEPAGE_DISH_GALLERY_IDS.issubset(spotlight_set)
    assert _HOMEPAGE_STAY_GALLERY_IDS.issubset(spotlight_set)
    assert _ICH_FESTIVAL_GALLERY_IDS.issubset(spotlight_set)
    assert _HOMEPAGE_DESTINATION_GALLERY_IDS.issubset(spotlight_set)
    assert set(_BATCH19_GALLERY_IDS).issubset(spotlight_set)
    assert set(_BATCH20_GALLERY_IDS).issubset(spotlight_set)

    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    with_gallery = {eid for eid, ent in entities.items() if ent.get("gallery_images")}
    assert with_gallery == spotlight_set | _ILLUSTRATED_PLACE_GALLERY_IDS

    db_copy = tmp_path / "vinhlong360_gallery_ro.db"
    shutil.copy2(REPO_ROOT / "agent" / "data" / "vinhlong360.db", db_copy)
    local_db = database.Database(str(db_copy))

    for eid in _SPOTLIGHT_GALLERY_IDS:
        raw_entity = local_db.get_entity(eid)
        assert raw_entity is not None, f"Missing DB entity {eid}"
        _assert_spotlight_gallery_projection(eid, raw_entity)


_OFFICIAL_WARD_IDS = frozenset({
    "p-an-hoi",
    "p-phu-khuong",
    "p-ben-tre",
    "p-son-dong",
    "p-phu-tan",
    "p-long-chau",
    "p-phuoc-hau",
    "p-tan-hanh",
    "p-thanh-duc",
    "p-tan-ngai",
    "p-binh-minh",
    "p-cai-von",
    "p-dong-thanh",
    "p-tra-vinh",
    "p-long-duc",
    "p-nguyet-hoa",
    "p-hoa-thuan",
    "p-duyen-hai",
    "p-truong-long-hoa",
})

_RECLASSIFIED_P_COMMUNES: dict[str, str] = {
    "p-ba-tri": "Xã Ba Tri",
    "p-binh-dai": "Xã Bình Đại",
    "p-mo-cay": "Xã Mỏ Cày",
    "p-phu-tuc": "Xã Phú Túc",
    "p-tan-thuy": "Xã Tân Thủy",
    "p-tien-thuy": "Xã Tiên Thủy",
    "p-cang-long": "Xã Càng Long",
    "p-hung-hoa": "Xã Hùng Hòa",
    "p-tan-hoa": "Xã Tân Hòa",
    "p-tap-ngai": "Xã Tập Ngãi",
    "p-tieu-can": "Xã Tiểu Cần",
    "p-long-ho": "Xã Long Hồ",
    "p-tam-binh": "Xã Tam Bình",
    "p-tan-quoi": "Xã Tân Quới",
    "p-tra-on": "Xã Trà Ôn",
    "p-vung-liem": "Xã Trung Thành",
}

_SAMPLE_COMMUNE_OVERVIEW_IDS = (
    "p-ba-tri",
    "p-mo-cay",
    "p-phu-tuc",
    "p-tieu-can",
    "p-long-ho",
    "p-vung-liem",
)

_SAMPLE_WARD_BENCHMARKS = {
    "p-long-chau": ("1687/NQ-UBTVQH15", "Phường 1", "Trường An"),
    "p-phuoc-hau": ("1687/NQ-UBTVQH15", "Văn Thánh Miếu", "Phường 3"),
    "p-dong-thanh": ("1687/NQ-UBTVQH15", "Thanh trà", "Phù Ly"),
    "p-hoa-thuan": ("1687/NQ-UBTVQH15", "Đại học Trà Vinh", "Hòa Thuận"),
    "p-an-hoi": ("1687/NQ-UBTVQH15", "Mỹ Thạnh An", "Hàm Luông"),
    "p-nguyet-hoa": ("1687/NQ-UBTVQH15", "Ao Bà Om", "Chùa Âng"),
}


_BATCH17_XA_COMMUNES: dict[str, str] = {
    "xa-an-binh": "Xã An Bình",
    "xa-nhon-phu": "Xã Nhơn Phú",
    "xa-luc-si-thanh": "Xã Lục Sĩ Thành",
    "xa-quoi-thien": "Xã Quới Thiện",
    "xa-cai-nhum": "Xã Cái Nhum",
    "xa-ngai-tu": "Xã Ngãi Tứ",
    "xa-cho-lach": "Xã Chợ Lách",
    "xa-vinh-thanh": "Xã Vĩnh Thành",
    "xa-phu-phung": "Xã Phú Phụng",
    "xa-tan-xuan": "Xã Tân Xuân",
    "xa-bao-thanh": "Xã Bảo Thạnh",
    "xa-dong-khoi": "Xã Đồng Khởi",
    "xa-thanh-phu": "Xã Thạnh Phú",
    "xa-thanh-hai": "Xã Thạnh Hải",
    "xa-thanh-phong": "Xã Thạnh Phong",
    "xa-thoi-thuan": "Xã Thới Thuận",
    "xa-dai-dien": "Xã Đại Điền",
    "xa-phu-thuan": "Xã Phú Thuận",
    "xa-nhi-long": "Xã Nhị Long",
    "xa-cau-ke": "Xã Cầu Kè",
    "xa-ham-giang": "Xã Hàm Giang",
    "xa-my-long": "Xã Mỹ Long",
    "xa-tam-ngai": "Xã Tam Ngãi",
    "xa-hoa-minh": "Xã Hòa Minh",
}

_SAMPLE_BATCH17_XA_OVERVIEW_IDS = (
    "xa-an-binh",
    "xa-nhon-phu",
    "xa-cho-lach",
    "xa-thanh-hai",
    "xa-cau-ke",
    "xa-hoa-minh",
)

_BATCH18_XA_COMMUNES: dict[str, str] = {
    "xa-phuoc-long": "Xã Phước Long",
    "xa-an-dinh": "Xã An Định",
    "xa-hung-nhuong": "Xã Hưng Nhượng",
    "xa-luong-hoa": "Xã Lương Hòa",
    "xa-luong-phu": "Xã Lương Phú",
    "xa-phuoc-my-trung": "Xã Phước Mỹ Trung",
    "xa-thanh-phuoc": "Xã Thạnh Phước",
    "xa-thanh-thoi": "Xã Thành Thới",
    "xa-an-hiep": "Xã An Hiệp",
    "xa-an-ngai-trung": "Xã An Ngãi Trung",
    "xa-an-qui": "Xã An Qui",
    "xa-chau-hoa": "Xã Châu Hòa",
    "xa-dai-an": "Xã Đại An",
    "xa-vinh-kim": "Xã Vinh Kim",
    "xa-an-phu-tan": "Xã An Phú Tân",
    "xa-cau-ngang": "Xã Cầu Ngang",
    "xa-chau-thanh": "Xã Châu Thành",
    "xa-song-loc": "Xã Song Lộc",
    "xa-quoi-an": "Xã Quới An",
    "xa-tan-long-hoi": "Xã Tân Long Hội",
    "xa-trung-hiep": "Xã Trung Hiệp",
    "xa-nhi-truong": "Xã Nhị Trường",
    "xa-phong-thanh": "Xã Phong Thạnh",
    "xa-giong-trom": "Xã Giồng Trôm",
}

_SAMPLE_BATCH18_XA_OVERVIEW_IDS = (
    "xa-luong-phu",
    "xa-an-hiep",
    "xa-dai-an",
    "xa-chau-thanh",
    "xa-song-loc",
    "xa-trung-hiep",
)

_BATCH18_BENCHMARKS: dict[str, tuple[str, ...]] = {
    "xa-an-hiep": ("1687/NQ-UBTVQH15", "Phan Ngọc Tòng", "Cồn Đất"),
    "xa-song-loc": ("1687/NQ-UBTVQH15", "Chùa Lò Gạch", "Khmer"),
    "xa-trung-hiep": ("1687/NQ-UBTVQH15", "Đình Bình Phụng", "Thành Mới"),
    "xa-luong-hoa": ("1687/NQ-UBTVQH15", "Nguyễn Thị Định", "Phong Điền"),
    "xa-luong-phu": ("1687/NQ-UBTVQH15", "Mỹ Lồng", "Nguyễn Ngọc Thăng"),
    "xa-dai-an": ("1687/NQ-UBTVQH15", "Chùa Cò", "Nguyên tiêu"),
    "xa-chau-thanh": ("1687/NQ-UBTVQH15", "Chùa Hang", "Đa Lộc"),
    "xa-vinh-kim": ("1687/NQ-UBTVQH15", "tôm khô Vinh Kim", "Trà Cuôn"),
    "xa-giong-trom": ("1687/NQ-UBTVQH15", "Đình Bình Hòa", "Chợ Giồng Trôm"),
}


_BATCH19_XA_COMMUNES: dict[str, str] = {
    # 12 xã cuối Bến Tre cũ (hoàn tất 48/48 = 100%)
    "xa-chau-hung": "Xã Châu Hưng",
    "xa-giao-long": "Xã Giao Long",
    "xa-hung-khanh-trung": "Xã Hưng Khánh Trung",
    "xa-huong-my": "Xã Hương Mỹ",
    "xa-loc-thuan": "Xã Lộc Thuận",
    "xa-my-chanh-hoa": "Xã Mỹ Chánh Hòa",
    "xa-nhuan-phu-tan": "Xã Nhuận Phú Tân",
    "xa-quoi-dien": "Xã Quới Điền",
    "xa-tan-hao": "Xã Tân Hào",
    "xa-tan-phu": "Xã Tân Phú",
    "xa-tan-thanh-binh": "Xã Tân Thành Bình",
    "xa-thanh-tri": "Xã Thạnh Trị",
    # 13 xã cuối Vĩnh Long cũ (hoàn tất 35/35 = 100%)
    "xa-binh-phuoc": "Xã Bình Phước",
    "xa-hau-loc": "Xã Cái Ngang",
    "xa-hieu-phung": "Xã Hiếu Phụng",
    "xa-hieu-thanh": "Xã Hiếu Thành",
    "xa-hoa-binh": "Xã Hòa Bình",
    "xa-hoa-hiep": "Xã Hòa Hiệp",
    "xa-my-thuan": "Xã Mỹ Thuận",
    "xa-phu-quoi": "Xã Phú Quới",
    "xa-song-phu": "Xã Song Phú",
    "xa-tan-luoc": "Xã Tân Lược",
    "xa-tra-con": "Xã Trà Côn",
    "xa-trung-ngai": "Xã Trung Ngãi",
    "xa-vinh-xuan": "Xã Vĩnh Xuân",
}

_SAMPLE_BATCH19_XA_OVERVIEW_IDS = (
    "xa-hau-loc",
    "xa-giao-long",
    "xa-phu-quoi",
    "xa-tan-luoc",
    "xa-my-chanh-hoa",
    "xa-tan-phu",
)

_BATCH19_BENCHMARKS: dict[str, tuple[str, ...]] = {
    "xa-hau-loc": ("1687/NQ-UBTVQH15", "Xã Cái Ngang", "3744/QĐ-BVHTTDL"),
    "xa-giao-long": ("1687/NQ-UBTVQH15", "Giao Long", "Hội Tôn"),
    "xa-phu-quoi": ("1687/NQ-UBTVQH15", "Hòa Phú", "50,58 km²"),
    "xa-tan-luoc": ("1687/NQ-UBTVQH15", "khoai lang tím Nhật", "56,39 km²"),
    "xa-hieu-phung": ("1687/NQ-UBTVQH15", "Đình làng Hiếu Phụng", "81/QĐ-UBND"),
    "xa-tan-phu": ("1687/NQ-UBTVQH15", "Cồn Tiên", "1.170,18 ha"),
    "xa-my-chanh-hoa": ("1687/NQ-UBTVQH15", "Sân chim Vàm Hồ", "67,6 ha"),
    "xa-vinh-xuan": ("1687/NQ-UBTVQH15", "Đình Vĩnh Xuân", "57,79 km²"),
}


_BATCH20_XA_COMMUNES: dict[str, str] = {
    # 16 xã cuối Trà Vinh cũ (hoàn tất 41/41 = 100% Trà Vinh, 124/124 = 100% xã/phường toàn tỉnh)
    "xa-an-truong": "Xã An Trường",
    "xa-binh-phu": "Xã Bình Phú",
    "xa-hiep-my": "Xã Hiệp Mỹ",
    "xa-hung-my": "Xã Hưng Mỹ",
    "xa-tan-an": "Xã Tân An",
    "xa-long-hoa": "Xã Long Hòa",
    "xa-tra-cu": "Xã Trà Cú",
    "xa-long-hiep": "Xã Long Hiệp",
    "xa-luu-nghiep-anh": "Xã Lưu Nghiệp Anh",
    "xa-tap-son": "Xã Tập Sơn",
    "xa-don-chau": "Xã Đôn Châu",
    "xa-ngu-lac": "Xã Ngũ Lạc",
    "xa-dong-hai": "Xã Đông Hải",
    "xa-long-huu": "Xã Long Hữu",
    "xa-long-thanh": "Xã Long Thành",
    "xa-long-vinh": "Xã Long Vĩnh",
}

_PROVINCE_PLACE_ID = "vinh-long"

_SAMPLE_BATCH20_XA_OVERVIEW_IDS = (
    "xa-an-truong",
    "xa-tra-cu",
    "xa-ngu-lac",
    "xa-long-thanh",
    "xa-long-vinh",
)

_BATCH20_BENCHMARKS: dict[str, tuple[str, ...]] = {
    "vinh-long": ("19 phường", "105 xã", "6.296,20 km²", "1687/NQ-UBTVQH15", "202/2025/QH15"),
    "xa-an-truong": ("1687/NQ-UBTVQH15", "72,61 km²", "Chi bộ Đảng"),
    "xa-tra-cu": ("1687/NQ-UBTVQH15", "37,33 km²", "thị trấn Trà Cú"),
    "xa-ngu-lac": ("1687/NQ-UBTVQH15", "60,92 km²", "Chùa Trà Khúp"),
    "xa-long-thanh": ("1687/NQ-UBTVQH15", "51,51 km²", "Long Khánh"),
    "xa-long-vinh": ("1687/NQ-UBTVQH15", "810/QĐ-TTg", "Chùa Tà Lôn"),
}


def test_wave4_batch15_covers_all_19_official_wards_and_zero_warn_pilots():
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    assert len(_OFFICIAL_WARD_IDS) == 19
    assert len(_RECLASSIFIED_P_COMMUNES) == 16
    assert len(_BATCH17_XA_COMMUNES) == 24
    assert len(_BATCH18_XA_COMMUNES) == 24
    assert len(_BATCH19_XA_COMMUNES) == 25
    assert len(_BATCH20_XA_COMMUNES) == 16
    assert _PROVINCE_PLACE_ID in entities
    assert _OFFICIAL_WARD_IDS.issubset(entities.keys())
    assert set(_RECLASSIFIED_P_COMMUNES.keys()).issubset(entities.keys())
    assert set(_BATCH17_XA_COMMUNES.keys()).issubset(entities.keys())
    assert set(_BATCH18_XA_COMMUNES.keys()).issubset(entities.keys())
    assert set(_BATCH19_XA_COMMUNES.keys()).issubset(entities.keys())
    assert set(_BATCH20_XA_COMMUNES.keys()).issubset(entities.keys())

    db_all = linter.load_db_entities(linter.DEFAULT_DB_PATH, include_places=True)
    db_non_places = linter.load_db_entities(linter.DEFAULT_DB_PATH, include_places=False)
    assert len(db_all) == 539
    assert set(entities.keys()).issubset(db_all.keys())
    assert set(db_all.keys()) - set(entities.keys()) == _QUARANTINED_PHANTOM_IDS

    place_ids_in_overlay = {eid for eid in entities if db_all[eid].get("type") == "place"}
    non_place_ids_in_overlay = set(entities.keys()) - place_ids_in_overlay
    all_p_ids = {eid for eid, ent in db_all.items() if ent.get("type") == "place" and eid.startswith("p-")}
    expected_places = (
        _OFFICIAL_WARD_IDS
        | set(_RECLASSIFIED_P_COMMUNES.keys())
        | set(_BATCH17_XA_COMMUNES.keys())
        | set(_BATCH18_XA_COMMUNES.keys())
        | set(_BATCH19_XA_COMMUNES.keys())
        | set(_BATCH20_XA_COMMUNES.keys())
        | {_PROVINCE_PLACE_ID}
    )
    assert place_ids_in_overlay == expected_places
    assert all_p_ids.issubset(place_ids_in_overlay)
    assert len(place_ids_in_overlay) == 125
    assert len(non_place_ids_in_overlay) == 410
    assert set(db_non_places.keys()) - non_place_ids_in_overlay == _QUARANTINED_PHANTOM_IDS

    _assert_benchmark_entities(entities, _SAMPLE_WARD_BENCHMARKS, min_h2=3)
    assert len(entities["nha-co-cai-cuong"].get("gallery_images") or []) == 2
    assert len(entities["cho-noi-dua-song-thom-mo-cay"].get("gallery_images") or []) == 2
    assert len(entities["chua-ang"].get("gallery_images") or []) == 2


def _mount_readonly_db_for_api(tmp_path, monkeypatch):
    from collections import OrderedDict
    import shutil
    import database
    import public_api

    db_copy = tmp_path / "vinhlong360_wards_ro.db"
    shutil.copy2(REPO_ROOT / "agent" / "data" / "vinhlong360.db", db_copy)
    local_db = database.Database(str(db_copy))
    orig_db = database.db
    monkeypatch.setattr(database, "db", local_db)
    for mod in list(sys.modules.values()):
        if mod is not None and getattr(mod, "db", None) is orig_db:
            monkeypatch.setattr(mod, "db", local_db)
    monkeypatch.setattr(entity_read, "_place_cache", OrderedDict())
    monkeypatch.setattr(public_api, "_homepage_cache", {"data": None, "month": None, "ts": 0.0})
    return public_api


def _assert_ward_overview_payload(wid: str, payload: dict, expected_desc: str) -> None:
    place = payload["place"]
    attrs = place["attributes"]
    assert place["id"] == wid
    assert place["description"] == expected_desc
    assert _count_h2_headings(place["description"]) >= 3
    assert "gallery_images" not in place
    assert "_editorial_gallery_images" not in place
    assert attrs.get("area_km2") is not None
    assert attrs.get("population") is not None
    assert isinstance(attrs.get("terroir_anchors"), list) and len(attrs["terroir_anchors"]) >= 1
    assert isinstance(attrs.get("source_citations"), list) and len(attrs["source_citations"]) >= 3


def test_wave4_batch15_place_overview_api_returns_upgraded_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for wid in _SAMPLE_WARD_BENCHMARKS:
        resp = client.get(f"/api/places/{wid}/overview")
        assert resp.status_code == 200, f"{wid} returned {resp.status_code}: {resp.text}"
        _assert_ward_overview_payload(wid, resp.json(), overlay_entities[wid]["description"])


def _assert_commune_runtime_record(pid: str, expected_name: str) -> None:
    rec = entity_read._get_public_entity(pid)
    assert rec is not None, f"Missing public place {pid}"
    assert rec["level"] == "xa", f"{pid} expected level='xa', got {rec.get('level')!r}"
    assert rec["name"].startswith("Xã "), f"{pid} name must start with 'Xã ', got {rec['name']!r}"
    assert rec["name"] == expected_name, f"{pid} expected name {expected_name!r}, got {rec['name']!r}"
    assert rec.get("sub_category") == "commune"
    attrs = rec.get("attributes") or {}
    assert attrs.get("headquarters")
    assert attrs.get("area_km2") is not None
    assert attrs.get("population") is not None


def test_wave4_batch16_reclassified_communes_and_child_place_name(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for pid, expected_name in _RECLASSIFIED_P_COMMUNES.items():
        _assert_commune_runtime_record(pid, expected_name)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for cid in _SAMPLE_COMMUNE_OVERVIEW_IDS:
        resp = client.get(f"/api/places/{cid}/overview")
        assert resp.status_code == 200, f"{cid} returned {resp.status_code}: {resp.text}"
        body = resp.json()
        _assert_ward_overview_payload(cid, body, overlay_entities[cid]["description"])
        assert body["place"]["level"] == "xa"
        assert body["place"]["name"] == _RECLASSIFIED_P_COMMUNES[cid]

    child_resp = client.get("/api/entities/khu-luu-niem-thu-tuong-vo-van-kiet")
    assert child_resp.status_code == 200
    child_data = child_resp.json()
    assert child_data["place_name"] == "Xã Trung Thành"


def _assert_batch17_commune_attrs(cid: str, expected_name: str) -> None:
    _assert_commune_runtime_record(cid, expected_name)
    rec = entity_read._get_public_entity(cid)
    attrs = (rec or {}).get("attributes") or {}
    assert isinstance(attrs.get("terroir_anchors"), list) and len(attrs["terroir_anchors"]) >= 3
    assert isinstance(attrs.get("source_citations"), list) and len(attrs["source_citations"]) >= 5


def test_wave4_batch17_communes_overlay_and_place_overview_api(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for cid, expected_name in _BATCH17_XA_COMMUNES.items():
        _assert_batch17_commune_attrs(cid, expected_name)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for cid in _SAMPLE_BATCH17_XA_OVERVIEW_IDS:
        resp = client.get(f"/api/places/{cid}/overview")
        assert resp.status_code == 200, f"{cid} returned {resp.status_code}: {resp.text}"
        body = resp.json()
        _assert_ward_overview_payload(cid, body, overlay_entities[cid]["description"])
        assert body["place"]["level"] == "xa"
        assert body["place"]["name"] == _BATCH17_XA_COMMUNES[cid]
        assert body["place"]["attributes"].get("headquarters")


def _assert_batch18_commune_attrs(cid: str, expected_name: str) -> None:
    _assert_commune_runtime_record(cid, expected_name)
    rec = entity_read._get_public_entity(cid)
    attrs = (rec or {}).get("attributes") or {}
    assert isinstance(attrs.get("terroir_anchors"), list) and len(attrs["terroir_anchors"]) >= 1
    assert isinstance(attrs.get("source_citations"), list) and len(attrs["source_citations"]) >= 5


def _public_place_text_blob(ent: dict) -> str:
    attrs = ent.get("attributes") or {}
    parts = [
        ent.get("summary") or "",
        ent.get("description") or "",
        attrs.get("administrative_history") or "",
        *(attrs.get("terroir_anchors") or []),
        *(attrs.get("key_facts") or []),
        *(attrs.get("travel_tips") or []),
    ]
    return "\n".join(str(p) for p in parts).lower()


def test_wave4_batch18_communes_overlay_phantom_guards_and_api(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for cid, expected_name in _BATCH18_XA_COMMUNES.items():
        _assert_batch18_commune_attrs(cid, expected_name)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    _assert_benchmark_entities(overlay_entities, _BATCH18_BENCHMARKS, min_h2=3)

    an_hiep_blob = _public_place_text_blob(overlay_entities["xa-an-hiep"])
    assert "nón lá" not in an_hiep_blob
    assert "lang-nghe-dan-non-la-an-hiep" not in an_hiep_blob

    song_loc_blob = _public_place_text_blob(overlay_entities["xa-song-loc"])
    assert "bâng trau" not in song_loc_blob
    assert "chua-bang-trau-song-loc" not in song_loc_blob

    for cid in _SAMPLE_BATCH18_XA_OVERVIEW_IDS:
        resp = client.get(f"/api/places/{cid}/overview")
        assert resp.status_code == 200, f"{cid} returned {resp.status_code}: {resp.text}"
        body = resp.json()
        _assert_ward_overview_payload(cid, body, overlay_entities[cid]["description"])
        assert body["place"]["level"] == "xa"
        assert body["place"]["name"] == _BATCH18_XA_COMMUNES[cid]
        assert body["place"]["attributes"].get("headquarters")

    tra_on_resp = client.get("/api/entities/cho-noi-tra-on")
    assert tra_on_resp.status_code == 200
    tra_on_body = tra_on_resp.json()
    assert len(tra_on_body["image_descriptors"]) == 2
    assert tra_on_body["image_descriptors"][1]["url"] == "/img/entities/cho-noi-tra-on-2.webp"
    assert "gallery_images" not in tra_on_body


def _assert_batch19_commune_attrs(cid: str, expected_name: str) -> None:
    _assert_commune_runtime_record(cid, expected_name)
    rec = entity_read._get_public_entity(cid)
    attrs = (rec or {}).get("attributes") or {}
    assert isinstance(attrs.get("terroir_anchors"), list) and len(attrs["terroir_anchors"]) >= 1
    assert isinstance(attrs.get("source_citations"), list) and len(attrs["source_citations"]) >= 3


def _assert_batch19_gallery_endpoint(client, eid: str) -> None:
    resp = client.get(f"/api/entities/{eid}")
    assert resp.status_code == 200, f"{eid} returned {resp.status_code}: {resp.text}"
    body = resp.json()
    assert "gallery_images" not in body
    assert "_editorial_gallery_images" not in body
    expected_len = 3 if eid in _TRIPLE_GALLERY_IDS else 2
    assert len(body["image_descriptors"]) == expected_len
    assert body["image_descriptors"][1]["url"] == f"/img/entities/{eid}-2.webp"
    if eid in _TRIPLE_GALLERY_IDS:
        assert body["image_descriptors"][2]["url"] == f"/img/entities/{eid}-3.webp"


def test_wave4_batch19_communes_overlay_cai_ngang_and_api(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for cid, expected_name in _BATCH19_XA_COMMUNES.items():
        _assert_batch19_commune_attrs(cid, expected_name)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    _assert_benchmark_entities(overlay_entities, _BATCH19_BENCHMARKS, min_h2=3)

    for cid in _SAMPLE_BATCH19_XA_OVERVIEW_IDS:
        resp = client.get(f"/api/places/{cid}/overview")
        assert resp.status_code == 200, f"{cid} returned {resp.status_code}: {resp.text}"
        body = resp.json()
        _assert_ward_overview_payload(cid, body, overlay_entities[cid]["description"])
        assert body["place"]["level"] == "xa"
        assert body["place"]["name"] == _BATCH19_XA_COMMUNES[cid]
        assert body["place"]["attributes"].get("headquarters")

    cai_ngang_resp = client.get("/api/entities/khu-di-tich-cach-mang-cai-ngang")
    assert cai_ngang_resp.status_code == 200
    assert cai_ngang_resp.json()["place_name"] == "Xã Cái Ngang"

    for gid in _BATCH19_GALLERY_IDS:
        _assert_batch19_gallery_endpoint(client, gid)


def _assert_batch20_commune_attrs(cid: str, expected_name: str) -> None:
    rec = entity_read._get_public_entity(cid)
    assert rec is not None, f"Missing public place {cid}"
    assert rec["level"] == "xa", f"{cid} expected level='xa', got {rec.get('level')!r}"
    assert rec["name"] == expected_name, f"{cid} expected name {expected_name!r}, got {rec['name']!r}"
    attrs = rec.get("attributes") or {}
    assert attrs.get("headquarters")
    assert attrs.get("area_km2") is not None
    assert attrs.get("population") is not None
    assert isinstance(attrs.get("terroir_anchors"), list) and len(attrs["terroir_anchors"]) >= 1
    assert isinstance(attrs.get("source_citations"), list) and len(attrs["source_citations"]) >= 3


def _assert_batch20_phantom_guards(overlay_entities: dict) -> None:
    an_truong_blob = _public_place_text_blob(overlay_entities["xa-an-truong"])
    assert "ang ka nguol" not in an_truong_blob
    assert "chua-ang-ka-nguol-an-truong" not in an_truong_blob

    ngu_lac_blob = _public_place_text_blob(overlay_entities["xa-ngu-lac"])
    assert "chùa cần thơ" not in ngu_lac_blob
    assert "cần thơ" not in ngu_lac_blob
    assert "chua-can-tho-ngu-lac" not in ngu_lac_blob


def _assert_vinh_long_province_endpoint(client, overlay_entities: dict) -> None:
    resp = client.get("/api/entities/vinh-long")
    assert resp.status_code == 200, f"vinh-long returned {resp.status_code}: {resp.text}"
    body = resp.json()
    assert body["id"] == "vinh-long"
    assert body["level"] == "tinh"
    assert "gallery_images" not in body
    assert "_editorial_gallery_images" not in body
    attrs = body.get("attributes") or {}
    assert attrs.get("area_km2") == 6296.2
    assert attrs.get("population") == 4257581
    assert attrs.get("headquarters")
    blob = _public_place_text_blob(overlay_entities["vinh-long"])
    assert "19 phường" in blob
    assert "105 xã" in blob
    assert "6.296,20 km²" in blob


def test_wave4_batch20_complete_communes_province_phantoms_and_api(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for cid, expected_name in _BATCH20_XA_COMMUNES.items():
        _assert_batch20_commune_attrs(cid, expected_name)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    _assert_benchmark_entities(overlay_entities, _BATCH20_BENCHMARKS, min_h2=3)
    _assert_batch20_phantom_guards(overlay_entities)
    _assert_vinh_long_province_endpoint(client, overlay_entities)

    for cid in _SAMPLE_BATCH20_XA_OVERVIEW_IDS:
        resp = client.get(f"/api/places/{cid}/overview")
        assert resp.status_code == 200, f"{cid} returned {resp.status_code}: {resp.text}"
        body = resp.json()
        _assert_ward_overview_payload(cid, body, overlay_entities[cid]["description"])
        assert body["place"]["level"] == "xa"
        assert body["place"]["name"] == _BATCH20_XA_COMMUNES[cid]
        assert body["place"]["attributes"].get("headquarters")

    for gid in _BATCH20_GALLERY_IDS:
        _assert_batch19_gallery_endpoint(client, gid)


_BATCH21_DEEPENED_IDS = (
    "nha-dua-cocohome",
    "tau-nha-hang-sai-gon-vinh-long",
    "ut-thuy-homestay",
    "bun-suong-du-van-tra-vinh",
    "nuoc-dua-tuoi-ben-tre",
    "coconut-homestay",
    "hau-sua-thanh-phu",
    "ca-loc-nuong-trui",
    "farmstay-dat-cu-lao",
    "nha-hang-phuong-thuy",
)


def _assert_r20_10_descriptors(descriptors: list[dict], expected_len: int, eid: str) -> None:
    assert len(descriptors) == expected_len, f"{eid} expected {expected_len} descriptors, got {len(descriptors)}"
    for desc in descriptors:
        assert set(desc.keys()) == _R20_10_DESCRIPTOR_KEYS, f"{eid} descriptor keys mismatch: {desc.keys()}"


def _assert_batch21_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 470, f"{eid} expected >= 470 total words, got {total_words}"
    assert len(citations) >= 3, f"{eid} expected >= 3 citations, got {len(citations)}"


def test_wave5_batch21_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("chua-ang", "van-thanh-mieu", "lo-gach-mang-thit"):
        resp = client.get(f"/api/entities/{eid}")
        assert resp.status_code == 200, f"{eid} returned {resp.status_code}: {resp.text}"
        body = resp.json()
        assert "gallery_images" not in body
        assert "_editorial_gallery_images" not in body
        _assert_r20_10_descriptors(body["image_descriptors"], 3, eid)

    for wid in ("p-long-chau", "xa-an-binh"):
        resp = client.get(f"/api/places/{wid}/overview")
        assert resp.status_code == 200, f"{wid} returned {resp.status_code}: {resp.text}"
        place = resp.json()["place"]
        _assert_r20_10_descriptors(place["image_descriptors"], 2, wid)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH21_DEEPENED_IDS:
        _assert_batch21_deepened_article(did, overlay_entities[did])


_BATCH22_DEEPENED_IDS = (
    "chuot-dong-nuong",
    "le-ngan-homestay",
    "the-grand-hotel-vinh-long",
    "somo-farm-cuu-long",
    "banh-xeo-mien-tay",
    "ga-hap-ruou",
    "oc-lac-hap-la-gung",
    "mekong-riverside-homestay",
    "oc-gao-cu-lao-dai",
    "diamond-stars-ben-tre-hotel",
    "khoai-lang-mam-song-cuon-la-cach",
)


def _assert_batch22_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 470, f"{eid} expected >= 470 total words, got {total_words}"
    assert len(citations) >= 4, f"{eid} expected >= 4 citations, got {len(citations)}"


def test_wave5_batch22_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("ao-ba-om", "nha-co-cai-cuong", "cu-lao-an-binh"):
        resp = client.get(f"/api/entities/{eid}")
        assert resp.status_code == 200, f"{eid} returned {resp.status_code}: {resp.text}"
        body = resp.json()
        assert "gallery_images" not in body
        assert "_editorial_gallery_images" not in body
        _assert_r20_10_descriptors(body["image_descriptors"], 3, eid)

    for wid in ("p-ben-tre", "p-tra-vinh"):
        resp = client.get(f"/api/places/{wid}/overview")
        assert resp.status_code == 200, f"{wid} returned {resp.status_code}: {resp.text}"
        place = resp.json()["place"]
        _assert_r20_10_descriptors(place["image_descriptors"], 2, wid)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH22_DEEPENED_IDS:
        _assert_batch22_deepened_article(did, overlay_entities[did])


_BATCH23_DEEPENED_IDS = (
    "resort-ben-tre-riverside",
    "ba-linh-homestay",
    "banh-dua-giong-luong",
    "banh-ray-khmer-la-dua",
    "khach-san-kim-chi-hoang-gia",
    "le-hoi-dom-long-neak-ta",
    "bun-nuoc-leo-tra-vinh",
    "oc-gao-phu-da",
    "riverside-park-eco-resort",
    "homestay-bep-nam-bo-xua-con-chim",
    "banh-canh-ben-co",
)


def _assert_batch23_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 470, f"{eid} expected >= 470 total words, got {total_words}"
    assert len(citations) >= 4, f"{eid} expected >= 4 citations, got {len(citations)}"


def test_wave5_batch23_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("chua-vam-ray", "bien-ba-dong", "con-phung-con-ong-dao-dua"):
        resp = client.get(f"/api/entities/{eid}")
        assert resp.status_code == 200, f"{eid} returned {resp.status_code}: {resp.text}"
        body = resp.json()
        assert "gallery_images" not in body
        assert "_editorial_gallery_images" not in body
        _assert_r20_10_descriptors(body["image_descriptors"], 3, eid)

    for wid in ("xa-cho-lach", "xa-nhon-phu"):
        resp = client.get(f"/api/places/{wid}/overview")
        assert resp.status_code == 200, f"{wid} returned {resp.status_code}: {resp.text}"
        place = resp.json()["place"]
        _assert_r20_10_descriptors(place["image_descriptors"], 2, wid)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH23_DEEPENED_IDS:
        _assert_batch23_deepened_article(did, overlay_entities[did])


_BATCH24_DEEPENED_IDS = (
    "co-diem---banh-canh-vit-bot-xat",
    "hoan-my-homestay",
    "homestay-ut-trinh",
    "ca-coc-kho-nuoc-dua",
    "ca-khoai-tra-vinh",
    "le-hoi-nguyen-tieu",
    "ca-keo-nuong-ong-say",
    "festival-gach-gom-do-kinh-te-xanh-tinh-vinh-long-vinh-long",
    "le-chol-chhnam-thmay",
    "suonsia-homestay",
    "tom-duyen-hai",
)


def _assert_batch24_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 470, f"{eid} expected >= 470 total words, got {total_words}"
    assert len(citations) >= 4, f"{eid} expected >= 4 citations, got {len(citations)}"


def _assert_entity_descriptor_count(client, eid: str, expected_len: int) -> None:
    resp = client.get(f"/api/entities/{eid}")
    assert resp.status_code == 200, f"{eid} returned {resp.status_code}: {resp.text}"
    body = resp.json()
    assert "gallery_images" not in body
    assert "_editorial_gallery_images" not in body
    _assert_r20_10_descriptors(body["image_descriptors"], expected_len, eid)


def _assert_place_descriptor_count(client, wid: str, expected_len: int) -> None:
    resp = client.get(f"/api/places/{wid}/overview")
    assert resp.status_code == 200, f"{wid} returned {resp.status_code}: {resp.text}"
    place = resp.json()["place"]
    _assert_r20_10_descriptors(place["image_descriptors"], expected_len, wid)


def test_wave5_batch24_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    _assert_entity_descriptor_count(client, "cho-noi-dua-song-thom-mo-cay", 3)
    for eid in ("chua-shanghamangala-khmer-vung-liem", "khoai-lang-mam-song-cuon-la-cach"):
        _assert_entity_descriptor_count(client, eid, 2)
    for wid in ("p-duyen-hai", "p-mo-cay"):
        _assert_place_descriptor_count(client, wid, 2)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH24_DEEPENED_IDS:
        _assert_batch24_deepened_article(did, overlay_entities[did])


_BATCH25_DEEPENED_IDS = (
    "maison-du-pays-de-ben-tre",
    "mekong-lodge-resort",
    "mut-me-cai-von",
    "ca-chay-tra-on-rim-kho",
    "bo-to-ba-tri---cac-mon-bo",
    "hoi-thi-giong-ca-cai-luong-ut-tra-on",
    "canh-chua-ca-linh",
    "cua-com-duyen-hai",
    "cocohut-homestay",
    "le-hoi-van-thanh-mieu",
    "mekong-garden-homestay",
)


def _assert_batch25_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 470, f"{eid} expected >= 470 total words, got {total_words}"
    assert len(citations) >= 4, f"{eid} expected >= 4 citations, got {len(citations)}"


def test_wave5_batch25_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("buoi-nam-roi-binh-minh", "keo-dua-ben-tre", "dua-sap-cau-ke"):
        _assert_entity_descriptor_count(client, eid, 3)
    for wid in ("p-cai-von", "p-long-duc"):
        _assert_place_descriptor_count(client, wid, 2)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH25_DEEPENED_IDS:
        _assert_batch25_deepened_article(did, overlay_entities[did])


_BATCH26_DEEPENED_IDS = (
    "duong-dua",
    "ca-tai-tuong-chien-xu",
    "hu-tieu-pate-ben-tre",
    "ca-lang-ho-nhung-giam",
    "le-gio-nguyen-dinh-chieu",
    "bun-nuoc-leo-cay-sung-tra-vinh",
    "cha-hoa-nam-thuy",
    "tom-su-nuong-than-binh-dai",
    "le-hoi-cau-ngu",
    "bun-suong",
    "khu-pho-am-thuc-bo-ho",
)


def _assert_batch26_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 470, f"{eid} expected >= 470 total words, got {total_words}"
    assert len(citations) >= 4, f"{eid} expected >= 4 citations, got {len(citations)}"


def test_wave5_batch26_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("banh-tet-tra-cuon", "lang-nghe-banh-trang-my-long"):
        _assert_entity_descriptor_count(client, eid, 3)
    _assert_entity_descriptor_count(client, "vinh-long", 2)
    for wid in ("p-ba-tri", "xa-cau-ke"):
        _assert_place_descriptor_count(client, wid, 2)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH26_DEEPENED_IDS:
        _assert_batch26_deepened_article(did, overlay_entities[did])


_BATCH27_DEEPENED_IDS = (
    "ngay-hoi-thanh-tra",
    "chao-am-tra-vinh",
    "le-hoi-cung-bien-my-long",
    "bun-mam-vinh-long",
    "sen-dolta",
    "rooster-mekong-resort",
    "tom-hap-nuoc-dua",
    "coco-riverside-lodge",
    "lang-ong-tien-quan-thong-che-dieu-bat-tuong-quan-nguyen-van-",
    "le-hoi-nguyen-tieu-o-tra-cu",
    "banh-canh-bot-xat-ben-tre",
)


def _assert_batch27_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 468, f"{eid} expected >= 468 total words, got {total_words}"
    assert len(citations) >= 4, f"{eid} expected >= 4 citations, got {len(citations)}"


def _assert_batch27_son_doc_queued(ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 500, f"lang-nghe-banh-phong-son-doc expected >= 500 words, got {total_words}"
    assert len(citations) >= 5, f"lang-nghe-banh-phong-son-doc expected >= 5 citations, got {len(citations)}"
    gallery_urls = [item.get("url") for item in (ent.get("gallery_images") or [])]
    assert gallery_urls == ["/img/entities/lang-nghe-banh-phong-son-doc-2.webp"], (
        f"lang-nghe-banh-phong-son-doc expected synced gallery URL in Batch 28, got {gallery_urls}"
    )


def test_wave5_batch27_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("khu-luu-niem-thu-tuong-vo-van-kiet", "con-chim"):
        _assert_entity_descriptor_count(client, eid, 3)
    for wid in ("p-binh-minh", "xa-thanh-phu"):
        _assert_place_descriptor_count(client, wid, 2)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    _assert_batch27_son_doc_queued(overlay_entities["lang-nghe-banh-phong-son-doc"])
    for did in _BATCH27_DEEPENED_IDS:
        _assert_batch27_deepened_article(did, overlay_entities[did])


_BATCH28_DEEPENED_IDS = (
    "le-thi-thuy-an-homestay",
    "mam-chung-chuoi-dap",
    "lang-nghe-tom-kho-vinh-kim",
    "lang-nghe-thu-cong-my-nghe-luc-binh-my-an-vinh-long",
    "dua-xiem-xanh",
    "le-gio-phan-thanh-gian-tai-van-thanh-mieu",
    "homestay-tu-pha-con-chim",
    "homestay-ut-trinh-con-tam-hiep",
    "lang-nghe-com-dep-ba-so",
    "song-lang-the-tra-vinh",
    "lang-nghe-gom-do-mang-thit",
)


def _assert_batch28_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 470, f"{eid} expected >= 470 total words, got {total_words}"
    assert len(citations) >= 4, f"{eid} expected >= 4 citations, got {len(citations)}"


def test_wave5_batch28_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("khu-di-tich-dong-khoi", "san-chim-vam-ho"):
        _assert_entity_descriptor_count(client, eid, 3)
    for eid in ("lang-nghe-banh-phong-son-doc", "khu-luu-niem-tran-dai-nghia"):
        _assert_entity_descriptor_count(client, eid, 2)
    _assert_place_descriptor_count(client, "p-tra-on", 2)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH28_DEEPENED_IDS:
        _assert_batch28_deepened_article(did, overlay_entities[did])


_BATCH29_DEEPENED_IDS = (
    "mang-cut-binh-hoa-phuoc",
    "xoai-tu-quy",
    "thach-oai",
    "lang-nghe-dan-dat-phuoc-tuy",
    "dau-phong-tra-vinh",
    "lo-com-cuu-long-vlt",
    "tep-kho-my-long",
    "vuon-dua-sap-ba-thuy",
    "bot-nua-tra-cu",
    "peace-farm",
    "dinh-long-duc",
)


def _assert_batch29_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 485, f"{eid} expected >= 485 total words, got {total_words}"
    assert len(citations) >= 4, f"{eid} expected >= 4 citations, got {len(citations)}"


def test_wave5_batch29_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("mat-hoa-dua-va-duong-hoa-dua-tra-vinh-ocop-5-sao", "chua-co-nodol"):
        _assert_entity_descriptor_count(client, eid, 3)
    _assert_entity_descriptor_count(client, "lang-det-chieu-cu-lao-dai", 2)
    for wid in ("p-vung-liem", "xa-cau-ngang"):
        _assert_place_descriptor_count(client, wid, 2)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH29_DEEPENED_IDS:
        _assert_batch29_deepened_article(did, overlay_entities[did])


_BATCH30_DEEPENED_IDS = (
    "lang-nghe-thach-dua-hung-phong",
    "mam-bo-hoc-prohok",
    "lang-dan-luc-binh-ngai-tu",
    "lang-nghe-tau-hu-ky-my-hoa",
    "nha-san-ong-muoi-day",
    "cay-giong-hoa-kieng-cho-lach",
    "cua-binh-dai",
    "canh-dong-dieu-tra-vinh",
    "chom-chom-cai-mon",
    "diem-du-lich-sinh-thai-tam-trong",
    "diem-du-lich-sinh-thai-tu-do",
)


def _assert_batch30_deepened_article(eid: str, ent: dict) -> None:
    total_words = len(f"{ent.get('summary', '')} {ent.get('description', '')}".split())
    citations = (ent.get("attributes") or {}).get("source_citations") or []
    assert total_words >= 500, f"{eid} expected >= 500 total words, got {total_words}"
    assert len(citations) >= 5, f"{eid} expected >= 5 citations, got {len(citations)}"


def test_wave5_batch30_inline_flagships_and_wards(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    public_api = _mount_readonly_db_for_api(tmp_path, monkeypatch)
    app = FastAPI()
    app.include_router(public_api.router)
    client = TestClient(app)

    for eid in ("cam-sanh-tam-binh", "khoai-lang-binh-tan"):
        _assert_entity_descriptor_count(client, eid, 3)
    _assert_entity_descriptor_count(client, "lang-nghe-det-chieu-ca-hom-ben-ba", 2)
    for wid in ("p-an-hoi", "p-tan-ngai"):
        _assert_place_descriptor_count(client, wid, 2)

    overlay_entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    for did in _BATCH30_DEEPENED_IDS:
        _assert_batch30_deepened_article(did, overlay_entities[did])
