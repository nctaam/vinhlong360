# -*- coding: utf-8 -*-
"""R50.2 filler-giọng (SOFT-RATCHET) + R10.9 địa danh ngoài tỉnh (SOFT-RATCHET).

Filler = tell "đọc-như-AI/miền-Tây-generic" theo playbook chống-AI-spam.
Quét template FE (raw) + web/data.json THEO TRƯỜNG BIÊN-TẬP (name/summary/
description/attributes/itinerary), BỎ field `source` (SP6: tên bài báo được
trích dẫn là giọng của NGUỒN, không phải giọng biên tập của site) + metadata
(coords/province/url/images). SP6 kéo nợ xuống; ratchet chặn phát sinh.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .common import RegexCheck, _norm, load_json_cached, repo_root

FILLERS = [
    r"(?<!Xây dựng )(?<!đờn ca tài tử )(?<!ĐCTT )(?<!3 tỉnh )miền Tây",
    r"sông nước hữu tình",
    r"thiên đường",
    r"hidden gem",
    r"must[- ]see",
    r"không thể bỏ lỡ",
    r"đắm chìm",
    r"hòa mình vào",
    r"điểm đến lý tưởng",
    r"trứ danh",
    r"nức tiếng",
    r"nức danh",
    r"vang danh",
    r"bản giao hưởng",
    r"kiệt tác",
    r"viên ngọc",
    r"ngọc quý",
    r"mê hoặc",
    r"hút hồn",
    r"mãn nhãn",
    r"làm say lòng",
    r"đánh thức vị giác",
    r"thơ mộng",
    r"huyền bí",
    r"khó quên",
    r"điền dã",
    r"chứng thư",
    r"(?i)(?<!@)\bcheck[- ]in\b(?!['\"])",
    r"(?i)\bchill\b",
    r"(?i)\bhealing\b",
    r"(?i)\bmust[- ]?try\b",
    r"(?i)sống ảo",
    r"(?i)độc nhất vô nhị",
    r"(?i)có một không hai",
    r"(?i)vươn tầm",
    r"(?i)hành trình khám phá",
    r"(?i)nét đẹp văn hóa",
    r"(?i)vẻ đẹp bình dị",
    r"(?i)mang đậm bản sắc",
    r"(?i)đừng quên ghé",
    r"(?i)nhất định phải",
    r"(?i)không nên bỏ qua",
    r"(?i)lưu giữ ký ức",
    r"(?i)nạp năng lượng",
    r"(?i)bức tranh sống động",
    r"(?i)tinh hoa ẩm thực",
    r"(?i)góp phần không nhỏ",
    r"(?i)hứa hẹn mang đến",
    r"(?i)làm say đắm",
    r"(?i)cảm nhận trọn vẹn",
    r"(?i)một lần đặt chân",
    r"(?i)chữa lành",
    r"(?i)hòa quyện",
    r"(?i)đậm nét",
]

DATA_SLANG = [
    r"(?i)\bview\b",
    r"(?i)\breview\b",
    r"(?i)\btrend\b",
    r"(?i)\bworkshop\b",
    r"(?i)\bshowroom\b",
    r"(?i)\bcombo\b",
    r"(?i)\btour\b",
    r"(?i)chạm vào",
    r"(?i)chạm tay vào",
    r"(?i)nhân chứng sống",
    r"(?i)vẻ đẹp hoang sơ",
    r"(?i)không chỉ .{3,55} mà còn",
    r"(?i)giao thoa",
    r"(?i)\btọa lạc\b",
    r"(?i)(?<!điểm đến )\blý tưởng\b",
    r"(?i)\bbậc nhất\b",
    r"(?i)\bđặc sắc\b",
    r"(?i)\bvẻ đẹp\b",
    r"(?i)\bnơi lưu giữ\b",
    r"(?i)\btạo nên\b",
    r"(?i)\bcâu chuyện về\b",
    r"(?i)không gian (?:yên bình|xanh mát|mở|lý tưởng)",
    # Wave 29 Tier-2 PR cliche lock
    r"(?i)đậm đà bản sắc",
    r"(?i)\bhấp dẫn\b",
    r"(?i)\bđộc đáo\b",
    r"(?i)\btinh tế\b",
    r"(?i)\bhài hòa\b",
    r"(?i)\bđiểm nhấn\b",
    r"(?i)\bkết tinh\b",
    r"(?i)\btinh hoa\b",
    r"(?i)\bbức tranh\b",
    r"\b(?:bình yên|Bình yên|thanh bình|Thanh bình)\b",
    r"(?i)nổi tiếng với",
    r"(?i)thu hút (?:đông đảo|nhiều|hàng)",
    r"(?i)là một trong những",
    r"(?i)lưu giữ (?:nhiều |những )?(?:giá trị|nét)",
    r"(?i)\bthưởng thức\b",
    # Wave 30 Tier-3 PR cliche lock
    r"(?i)nhịp sống chậm rãi",
    r"(?i)(?:giữ|níu) chân du khách",
    r"(?i)chốn dừng chân",
    r"(?i)tận hưởng trọn vẹn",
    r"(?i)dấu ấn thời gian",
    r"(?i)kiến trúc uy nghi",
    r"(?i)không gian thanh tịnh",
    r"(?i)\btuyệt tác\b",
    r"(?i)\bmỹ vị\b",
    r"(?i)quên lối về",
    r"(?i)\bhớp hồn\b",
    r"(?i)say đắm lòng người",
    r"(?i)không thể bỏ (?:qua|lỡ)",
    r"(?i)\bvươn mình\b",
    r"(?i)\bhồn cốt\b",
    r"(?i)\blung linh\b",
    r"(?i)\bhuyền ảo\b",
    r"(?i)hành trình trải nghiệm",
    # Wave 31 Tier-4 AI-prompt & brochure cliche lock
    r"(?i)\bgóc máy\b",
    r"(?i)\bflycam\b",
    r"(?i)\btôn vinh\b",
    r"(?i)\bminh chứng\b",
    r"(?i)\bkhắc họa\b",
    r"(?i)\btráng lệ\b",
    r"(?i)\btuyệt vời\b",
    r"(?i)\bđáng nhớ\b",
    r"(?i)\bnức lòng\b",
    r"(?i)\btinh túy\b",
    r"(?i)di sản sống",
    r"(?i)\bnhịp đập\b",
    r"(?i)\bdanh tiếng\b",
    r"(?i)\bbạt ngàn\b",
    r"(?i)\bbát ngát\b",
    r"(?i)\bxanh mướt\b",
    r"(?i)\bmát rượi\b",
    r"(?i)\bthơm phức\b",
    r"(?i)\bthơm nức\b",
    r"(?i)\bvàng ươm\b",
    r"(?i)\bđỏ au\b",
    # Wave 32 Tier-5 brochure & AI cliche lock
    r"(?i)\blừng danh\b",
    r"(?i)\bnổi danh\b",
    r"(?i)\bđộc bản\b",
    r"(?i)\bbất diệt\b",
    r"(?i)\bhuyền thoại\b",
    r"(?i)\bcái nôi\b",
    r"(?i)\bhồn quê\b",
    r"(?i)\bbề dày lịch sử\b",
    r"(?i)\bthủ phủ\b",
    r"(?i)\bthượng hạng\b",
    r"(?i)\btươi rói\b",
    r"(?i)\bngọt lịm\b",
    r"(?i)\bthơm ngát\b",
    r"(?i)\bngát hương\b",
    r"(?i)\bvàng óng\b",
    r"(?i)\bxanh ngát\b",
    r"(?i)\bxanh biếc\b",
    r"(?i)\blộng gió\b",
    r"(?i)\bbéo ngậy\b",
    r"(?i)\bgiao hòa\b",
    r"(?i)\btròn vị\b",
    r"(?i)\bgửi gắm\b",
    # Wave 33 Tier-6 brochure & purple-prose cliche lock
    r"(?i)\bsoi bóng\b",
    r"(?i)\bnép mình\b",
    r"(?i)\bsừng sững\b",
    r"(?i)\blộng lẫy\b",
    r"(?i)\btài hoa\b",
    r"(?i)\bnguyên sơ\b",
    r"(?i)\bđậm chất\b",
    r"(?i)\bdòng chảy\b",
    r"(?i)\bmát lành\b",
    r"(?i)\bvàng rực\b",
    r"(?i)\bđỏ rực\b",
    r"(?i)\bvàng ruộm\b",
    r"(?i)\byên ả\b",
    r"(?i)\bêm đềm\b",
    r"(?i)\buy nghiêm\b",
    r"(?i)\bhội tụ\b",
    r"(?i)\bvươn cao\b",
    r"(?i)\bghi dấu\b",
    r"(?i)\blan tỏa\b",
    r"(?i)\btinh khôi\b",
    r"(?i)\btrắng phau\b",
    r"(?i)\bhiếm có\b",
    r"(?i)\bhào sảng\b",
    r"(?i)\bbáu vật\b",
    r"(?i)\bđỉnh cao\b",
]
_DEFAULT_OUT_OF_PROVINCE = [r"Cái Bè", r"Lai Vung", r"Định Yên"]
_DEFAULT_OUT_OF_PROVINCE_MSG = "địa danh NGOÀI tỉnh (Đồng Tháp/Tiền Giang cũ) — kiểm xuất xứ (R10.9)"


def _load_out_of_province(root: Path | None) -> tuple[list[str], str]:
    if root is None:
        return _DEFAULT_OUT_OF_PROVINCE, _DEFAULT_OUT_OF_PROVINCE_MSG
    cfg_path = root / "config" / "province.config.json"
    if not cfg_path.exists():
        return _DEFAULT_OUT_OF_PROVINCE, _DEFAULT_OUT_OF_PROVINCE_MSG
    try:
        guards = json.loads(cfg_path.read_text(encoding="utf-8-sig")).get("contentGuards", {})
        patterns = guards.get("outOfProvincePatterns")
        message = guards.get("outOfProvinceMessage") or _DEFAULT_OUT_OF_PROVINCE_MSG
        if isinstance(patterns, list) and all(isinstance(p, str) and p for p in patterns):
            return [re.escape(p) for p in patterns], str(message)
    except (OSError, ValueError, TypeError):
        pass
    return _DEFAULT_OUT_OF_PROVINCE, _DEFAULT_OUT_OF_PROVINCE_MSG


OUT_OF_PROVINCE, _ = _load_out_of_province(Path(__file__).resolve().parents[2])

DATA_REL = "web/data.json"

# Key KHÔNG phải giọng biên tập: id/metadata/nguồn/toạ độ/ảnh. Khớp là bỏ nhánh.
# (anchor cho các cột id-like; substring cho nhóm nguồn/địa-lý-kỹ-thuật)
SKIP_KEY = re.compile(
    r"^(id|type|placeid|area|slug|legacyarea|status|verified|parentid|confidence|"
    r"level|createdat|updatedat|verifiedat|created_at|sub_category|schema_type)$"
    r"|source|url|coord|province|image(?!_caption\b)|link|website",
    re.I,
)


def _walk_authored(obj):
    """Sinh mọi chuỗi biên-tập trong obj, bỏ nhánh có key metadata/nguồn."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if SKIP_KEY.search(k):
                continue
            yield from _walk_authored(v)
    elif isinstance(obj, list):
        for x in obj:
            yield from _walk_authored(x)


def _authored_texts(data: dict):
    for e in data.get("entities", []):
        yield from _walk_authored(e)
    for it in data.get("itineraries", []):
        yield from _walk_authored(it)


def _scan_data_texts(path: Path, patterns: list[re.Pattern], rule: str, msg: str) -> list[dict]:
    """Scan authored fields in data.json for voice/slang patterns."""
    if not path.exists():
        return []
    try:
        data = load_json_cached(path)
    except (OSError, ValueError):
        return []
    if not data:
        return []
    return [
        {"file": DATA_REL, "line": 0, "rule": rule, "msg": msg}
        for txt in _authored_texts(data)
        for p in patterns
        for _ in p.finditer(txt)
    ]


class VoiceCheck:
    """R50.2 (HARD) / R10.9 (SOFT-RATCHET) — FE raw per-match + data.json theo trường biên-tập."""

    def __init__(self, name: str, level: str, rule: str, patterns: list[str],
                 fe_roots: list[str], msg: str, root: Path | None = None,
                 data_only_patterns: list[str] | None = None):
        self.name, self.level, self.rule = name, level, rule
        self._patterns = [re.compile(p) for p in patterns]
        self._raw_patterns = patterns
        self._data_patterns = [re.compile(p) for p in (data_only_patterns or [])]
        self.fe_roots = fe_roots
        self.msg = msg
        self._root = root

    @property
    def root(self) -> Path:
        return self._root or repo_root()

    def _effective_patterns(self) -> tuple[list[str], list[re.Pattern], str]:
        if self.name == "out_of_province" and self._root is not None:
            raw_pats, msg = _load_out_of_province(self.root)
            return raw_pats, [re.compile(p) for p in raw_pats], msg
        return self._raw_patterns, self._patterns, self.msg

    def run(self, files: list[str] | None = None) -> dict:
        raw_patterns, compiled_patterns, msg = self._effective_patterns()
        violations: list[dict] = []
        # 1) FE template — raw per-match (không đổi so với bản cũ)
        fe = RegexCheck(
            name=self.name, level=self.level, rule=self.rule, patterns=raw_patterns,
            globs=["*.vue", "*.ts", "*.py"], roots=self.fe_roots,
            exclude_paths=["web-nuxt/node_modules"], msg=msg,
            root=self._root, count_matches=True,
        )
        violations.extend(fe.run(files)["violations"])
        # 2) data.json — chỉ trường biên-tập (bỏ source/metadata)
        want_data = files is None or DATA_REL in [_norm(f) for f in files]
        if want_data:
            data_patterns = [*compiled_patterns, *self._data_patterns]
            violations.extend(_scan_data_texts(self.root / DATA_REL, data_patterns, self.rule, msg))
        return {"check": self.name, "level": self.level, "rule": self.rule,
                "count": len(violations), "violations": violations}


def build_checks(root: Path | None = None) -> list:
    out_patterns, out_msg = _load_out_of_province(root)
    return [
        VoiceCheck(
            name="content_fillers", level="hard", rule="R50.2", patterns=FILLERS,
            data_only_patterns=DATA_SLANG,
            fe_roots=["web-nuxt/pages", "web-nuxt/components", "web-nuxt/utils", "web-nuxt/composables", "agent/seo.py"],
            msg="filler giọng generic / sáo ngữ / slang — thay bằng đặc-thù bản địa (R50.2, playbook)", root=root,
        ),
        VoiceCheck(
            name="out_of_province", level="soft-ratchet", rule="R10.9", patterns=out_patterns,
            fe_roots=["web-nuxt/pages", "web-nuxt/components", "web-nuxt/utils"],
            msg=out_msg, root=root,
        ),
    ]


CHECKS = build_checks()
