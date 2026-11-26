# -*- coding: utf-8 -*-
"""R10.schema (R10.1-R10.4) — schema gate cho web/data.json (tầng HARD)
+ R10.3b per-type required + R10.8 RICH-source (tầng HARD-RATCHET, SP2 T3).

Chỉ chạy khi data.json nằm trong tập file (staged) hoặc chạy --all.
Enum type đọc THẬT từ TYPE_META (web-nuxt/composables/useConstants.ts);
per-type schema tái dùng agent/entity_schemas.py; RICH tái dùng agent/index_policy.py
— 1 nguồn sự thật, không chế chuẩn thứ hai.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .common import repo_root

DATA_REL = "web/data.json"
_DEFAULT_BBOX = {"lat": (9.0, 10.6), "lng": (105.6, 107.1)}
REQUIRED = ["id", "type", "name", "summary"]


def _load_bbox(root: Path | None) -> dict[str, tuple[float, float]]:
    if root is None:
        return _DEFAULT_BBOX
    cfg_path = root / "config" / "province.config.json"
    if not cfg_path.exists():
        return _DEFAULT_BBOX
    try:
        payload = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        raw = payload["bounds"]["schemaBbox"]
        return {
            "lat": (float(raw["lat"][0]), float(raw["lat"][1])),
            "lng": (float(raw["lng"][0]), float(raw["lng"][1])),
        }
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return _DEFAULT_BBOX


BBOX = _load_bbox(Path(__file__).resolve().parents[2])

# agent/ của repo THẬT (không phụ thuộc root fixture — policy là logic thuần)
_AGENT_DIR = str(Path(__file__).resolve().parents[2] / "agent")


def load_type_enum(root: Path) -> set[str]:
    src = (root / "web-nuxt" / "composables" / "useConstants.ts").read_text(encoding="utf-8")
    m = re.search(r"TYPE_META[^=]*=\s*\{(.*?)\n\}", src, re.S)
    if not m:
        raise RuntimeError("Không parse được TYPE_META từ useConstants.ts")
    return set(re.findall(r"^\s*'?\"?([a-z_]+)'?\"?:\s*\{", m.group(1), re.M))


class DataSchemaCheck:
    name, level, rule = "data_schema", "hard", "R10.schema"

    def __init__(self, root: Path | None = None):
        self._root = root

    @property
    def root(self) -> Path:
        return self._root or repo_root()

    def run(self, files: list[str] | None = None) -> dict:
        if files is not None and DATA_REL not in [f.replace("\\", "/") for f in files]:
            return {"check": self.name, "level": self.level, "rule": self.rule, "count": 0, "violations": []}
        violations = []
        path = self.root / DATA_REL
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            return self._result([{"file": DATA_REL, "line": 0, "rule": self.rule, "msg": f"parse fail: {e}"}])
        enum = load_type_enum(self.root)
        seen: set[str] = set()
        for e in data.get("entities", []):
            self._check_entity(e, enum, seen, violations)
        return self._result(violations)

    def _check_entity(self, e: dict, enum: set, seen: set, violations: list) -> None:
        eid = e.get("id") or "<no-id>"
        if eid in seen:
            violations.append({"file": DATA_REL, "line": 0, "rule": self.rule, "msg": f"id trùng: {eid}"})
        seen.add(eid)
        if e.get("type") not in enum:
            violations.append({"file": DATA_REL, "line": 0, "rule": self.rule,
                               "msg": f"{eid}: type '{e.get('type')}' ngoài enum {len(enum)} loại"})
        for f in REQUIRED:
            if not e.get(f):
                violations.append({"file": DATA_REL, "line": 0, "rule": self.rule,
                                   "msg": f"{eid}: thiếu trường bắt buộc '{f}'"})
        self._check_coords(e, eid, violations)

    def _check_coords(self, e: dict, eid: str, violations: list) -> None:
        c = e.get("coordinates")
        if isinstance(c, dict) and c.get("lat") is not None:
            bbox = _load_bbox(self.root)
            lat, lng = c.get("lat"), c.get("lng")
            if not (bbox["lat"][0] <= lat <= bbox["lat"][1] and bbox["lng"][0] <= lng <= bbox["lng"][1]):
                violations.append({"file": DATA_REL, "line": 0, "rule": self.rule,
                                   "msg": f"{eid}: coords ({lat},{lng}) ngoài bbox tỉnh"})

    def _result(self, violations: list) -> dict:
        return {"check": self.name, "level": self.level, "rule": self.rule,
                "count": len(violations), "violations": violations}


class _DataJsonCheck:
    """Nền chung cho các gate trên web/data.json: skip khi không staged, parse 1 lần."""

    name = level = rule = ""  # lớp con định nghĩa

    def __init__(self, root: Path | None = None):
        self._root = root

    @property
    def root(self) -> Path:
        return self._root or repo_root()

    def run(self, files: list[str] | None = None) -> dict:
        if files is not None and DATA_REL not in [f.replace("\\", "/") for f in files]:
            return self._result([])
        try:
            data = json.loads((self.root / DATA_REL).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            return self._result([{"file": DATA_REL, "line": 0, "rule": self.rule, "msg": f"parse fail: {e}"}])
        return self._result(self.check_entities(data.get("entities", [])))

    def check_entities(self, entities: list) -> list:  # pragma: no cover — lớp con
        raise NotImplementedError

    def _result(self, violations: list) -> dict:
        return {"check": self.name, "level": self.level, "rule": self.rule,
                "count": len(violations), "violations": violations}


class DataTypedRequiredCheck(_DataJsonCheck):
    """R10.3b — trường bắt buộc PER-TYPE (registry agent/entity_schemas.py).

    Hard-ratchet: baseline = nợ đo lúc bật; entity mới/sửa không được thêm nợ.
    """

    name, level, rule = "data_typed_required", "hard-ratchet", "R10.3b"

    def check_entities(self, entities: list) -> list:
        if _AGENT_DIR not in sys.path:
            sys.path.insert(0, _AGENT_DIR)
        from entity_schemas import validate_attributes  # lazy — chỉ khi data.json trong tập file

        violations = []
        for e in entities:
            _, warns = validate_attributes(e.get("type") or "", e.get("attributes") or {})
            for w in warns:
                if "bắt buộc" in w:
                    violations.append({"file": DATA_REL, "line": 0, "rule": self.rule,
                                       "msg": f"{e.get('id') or '<no-id>'}: {w}"})
        return violations


class DataRichSourceCheck(_DataJsonCheck):
    """R10.8 — non-place entity indexable theo agent/index_policy.py phải có nguồn.

    Hard-ratchet baseline 0: thành quả 0/405 RICH thiếu nguồn không được thụt lùi.
    """

    name, level, rule = "data_rich_source", "hard-ratchet", "R10.8"

    def _artifact_load_failure(self, exc: Exception) -> dict:
        return {
            "file": DATA_REL,
            "line": 0,
            "rule": self.rule,
            "code": "index-policy-artifact-load-failed",
            "msg": f"index policy artifact load failed ({type(exc).__name__})",
        }

    def run(self, files: list[str] | None = None) -> dict:
        if _AGENT_DIR not in sys.path:
            sys.path.insert(0, _AGENT_DIR)
        from launch_evidence import current_policy_evidence

        try:
            current_policy_evidence()
        except Exception as exc:
            return self._result([self._artifact_load_failure(exc)])
        return super().run(files)

    def check_entities(self, entities: list) -> list:
        if _AGENT_DIR not in sys.path:
            sys.path.insert(0, _AGENT_DIR)
        from index_policy import decide_entity
        from launch_evidence import current_policy_evidence
        from source_policy import has_external_source_url

        violations = []
        try:
            evidence = current_policy_evidence()
        except Exception as exc:
            return [self._artifact_load_failure(exc)]
        for e in entities:
            if e.get("type") == "place" or not decide_entity(e, evidence).indexable:
                continue
            if not has_external_source_url(e.get("source")):
                violations.append({
                    "file": DATA_REL,
                    "line": 0,
                    "rule": self.rule,
                    "code": "external-source-missing",
                    "msg": (
                        f"{e.get('id') or '<no-id>'}: "
                        "RICH nhưng thiếu external source URL"
                    ),
                })
        return violations


CANONICAL_JSON_HASHES = {
    "a3ca36d23f0a90c972aa056e7dbf07874e2df3750e3777e3d39215003a39c0c4",
}
CANONICAL_DB_HASH = "c4b4ae2c2e3ffb46e6f621fef1b2492d81573ec056fb54465233c51bb4dca893"


class DataStoreHashGuard:
    """R10.hash — guard dữ liệu versioned và kiểm DB local khi được yêu cầu.

    `web/data.json` thuộc Git nên được quét ở cả --all và staged. DB local nằm
    trong .gitignore và bị runtime ghi liên tục, vì vậy chỉ hash khi caller
    truyền tường minh đường dẫn DB; nếu không, --all sẽ đỏ theo trạng thái máy.
    """

    name, level, rule = "data_store_hash", "hard", "R10.hash"

    def __init__(self, root: Path | None = None):
        self._root = root

    @property
    def root(self) -> Path:
        return self._root or repo_root()

    def _expected_hashes(self) -> tuple[set[str] | None, str | None, str]:
        cfg_path = self.root / "config" / "province.config.json"
        if cfg_path.exists():
            try:
                cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
                db_name = (cfg.get("deploy") or {}).get("dbFilename") or "vinhlong360.db"
                hashes = cfg.get("dataHashes")
                if isinstance(hashes, dict):
                    raw_json_hash = hashes.get("dataJsonSha256")
                    raw_db_hash = hashes.get("dbSha256")
                    json_set = {str(raw_json_hash).lower()} if isinstance(raw_json_hash, str) and raw_json_hash else None
                    db_hash = str(raw_db_hash).lower() if isinstance(raw_db_hash, str) and raw_db_hash else None
                    return json_set, db_hash, f"agent/data/{db_name}"
            except (OSError, ValueError, TypeError):
                pass
        return CANONICAL_JSON_HASHES, CANONICAL_DB_HASH, "agent/data/vinhlong360.db"

    def _should_check(self, rel_path: str, files: list[str] | None, *, check_when_all: bool) -> bool:
        if files is None:
            return check_when_all
        normalized = {f.replace("\\", "/") for f in files}
        return rel_path in normalized

    def _verify_hash(self, rel_path: str, allowed_hashes: set[str], msg_builder) -> list[dict]:
        import hashlib

        target = self.root / rel_path
        if not target.exists():
            return []
        digest = hashlib.sha256(target.read_bytes()).hexdigest().lower()
        if digest in allowed_hashes:
            return []
        return [{"file": rel_path, "line": 0, "rule": self.rule, "msg": msg_builder(digest)}]

    def run(self, files: list[str] | None = None) -> dict:
        import os

        if os.environ.get("ALLOW_DATA_MUTATION") == "1":
            return {"check": self.name, "level": self.level, "rule": self.rule, "count": 0, "violations": []}

        json_hashes, db_expected, db_rel = self._expected_hashes()
        violations: list[dict] = []
        if json_hashes and self._should_check(DATA_REL, files, check_when_all=True):
            violations.extend(
                self._verify_hash(
                    DATA_REL,
                    json_hashes,
                    lambda h: f"data.json có mã băm SHA-256 {h} không khớp baseline ({sorted(json_hashes)[0]}). Nghiêm cấm sửa trực tiếp data.json!",
                )
            )
        if db_expected and self._should_check(db_rel, files, check_when_all=False):
            violations.extend(
                self._verify_hash(
                    db_rel,
                    {db_expected},
                    lambda h: f"{db_rel} có mã băm {h} lệch chuẩn ({db_expected})!",
                )
            )

        return {
            "check": self.name,
            "level": self.level,
            "rule": self.rule,
            "count": len(violations),
            "violations": violations,
        }


CHECKS = [DataSchemaCheck(), DataTypedRequiredCheck(), DataRichSourceCheck(), DataStoreHashGuard()]

