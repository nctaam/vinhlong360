# -*- coding: utf-8 -*-
"""Tests for Wave 1-3 Editorial Linter (ED-01..ED-20), overlay (410 entities, 100% verified), and entity_read runtime overlay."""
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
    assert raw_payload.get("wave") == "wave3-batch14-complete"
    assert raw_payload.get("generated_at")
    assert len(raw_payload.get("entities", {})) == 410

    results = linter.lint_overlay_file(WAVE1_OVERLAY_PATH)
    assert len(results) == 410
    ids = {r["entity_id"] for r in results}
    assert len(ids) == 410
    assert {"nha-co-cai-cuong", "cho-noi-dua-song-thom-mo-cay", "chua-ang"}.issubset(ids)
    for r in results:
        assert r["passed"] is True, f"{r['entity_id']} failed: {r['issues']}"
        assert r["hard_gates_failed"] == []
        assert not _has_hard_or_error(r["issues"]), f"{r['entity_id']} has HARD/ERROR: {r['issues']}"
        assert r["score"] >= 90

    exit_code = linter.main(["--overlay", str(WAVE1_OVERLAY_PATH), "--format", "json"])
    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["total"] == 410
    assert payload["summary"]["passed"] == 410
    assert payload["summary"]["failed"] == 0
    assert payload["summary"]["avg_score"] >= 99.9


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
)


def _assert_spotlight_gallery_projection(eid: str, raw_entity: dict) -> None:
    projected = entity_read._project_public_entity_media(raw_entity)
    assert "gallery_images" not in projected
    assert "_editorial_gallery_images" not in projected
    assert "images" not in projected
    descs = projected["image_descriptors"]
    assert len(descs) == 2, f"{eid} expected 2 image_descriptors, got {len(descs)}"
    for item in descs:
        assert set(item.keys()) == _R20_10_DESCRIPTOR_KEYS
    second = descs[1]
    assert second["url"] == f"/img/entities/{eid}-2.webp"
    assert second["source_class"] == "ai-generated"
    assert second["disclosure_key"] == "entity-ai"
    assert second["width"] == 1200
    assert second["height"] == 800
    assert second["alt"]


def test_overlay_forty_five_spotlight_entities_project_two_gallery_descriptors(tmp_path):
    import shutil
    import database

    assert len(_SPOTLIGHT_GALLERY_IDS) == 45
    entities = json.loads(WAVE1_OVERLAY_PATH.read_text(encoding="utf-8"))["entities"]
    with_gallery = {eid for eid, ent in entities.items() if ent.get("gallery_images")}
    assert with_gallery == set(_SPOTLIGHT_GALLERY_IDS)

    db_copy = tmp_path / "vinhlong360_gallery_ro.db"
    shutil.copy2(REPO_ROOT / "agent" / "data" / "vinhlong360.db", db_copy)
    local_db = database.Database(str(db_copy))

    for eid in _SPOTLIGHT_GALLERY_IDS:
        raw_entity = local_db.get_entity(eid)
        assert raw_entity is not None, f"Missing DB entity {eid}"
        _assert_spotlight_gallery_projection(eid, raw_entity)
