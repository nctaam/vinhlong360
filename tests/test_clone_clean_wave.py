"""Clone clean wave tests: R20.7 agent import coverage + isolated dongthap360 verification."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "agent") not in sys.path:
    sys.path.insert(0, str(ROOT / "agent"))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import achievements  # noqa: E402, F401
import agentic_rag  # noqa: E402, F401
import auth_middleware  # noqa: E402, F401
import auto_learn  # noqa: E402, F401
import data_quality  # noqa: E402, F401
import database  # noqa: E402, F401
import entity_read  # noqa: E402, F401
import geocode  # noqa: E402, F401
import knowledge  # noqa: E402, F401
import proactive  # noqa: E402, F401
import province_config  # noqa: E402, F401
import public_api  # noqa: E402, F401
import realtime  # noqa: E402, F401
import route_manifest  # noqa: E402, F401
import seo  # noqa: E402, F401
import server  # noqa: E402, F401
import sitemap_store  # noqa: E402, F401
import source_policy  # noqa: E402, F401
import storage  # noqa: E402, F401
import tools  # noqa: E402, F401
import twofactor  # noqa: E402, F401
import user_preferences  # noqa: E402, F401
from cases import contact as cases_contact  # noqa: E402, F401
from cases import outbox as cases_outbox  # noqa: E402, F401
from cases import public_api as cases_public_api  # noqa: E402, F401
from chat import api as chat_api  # noqa: E402, F401
from control_plane import contracts as control_plane_contracts  # noqa: E402, F401
from scripts.checks.check_content_voice import VoiceCheck, build_checks as build_voice_checks  # noqa: E402

DONG_THAP_CFG = ROOT / "config" / "province.dongthap.example.json"
LEGACY_TERMS = ("vinhlong360", "Vĩnh Long", "Bến Tre", "Trà Vinh")


def _run_dongthap_python(snippet: str) -> str:
    env = {
        **os.environ,
        "PROVINCE_CONFIG_PATH": str(DONG_THAP_CFG),
        "PROVINCE_CONFIG_FILE": str(DONG_THAP_CFG),
        "PYTHONPATH": f"{ROOT / 'agent'}{os.pathsep}{ROOT}",
        "PYTHONIOENCODING": "utf-8",
    }
    proc = subprocess.run(
        [sys.executable, "-c", snippet],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        raise AssertionError(f"Subprocess failed (exit {proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
    return proc.stdout.strip()


def _assert_no_legacy(value: object, label: str) -> None:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    for term in LEGACY_TERMS:
        assert term not in text, f"Found unexpected legacy term '{term}' in {label}"


def test_dongthap_core_runtime_and_ai_prompt_clean():
    payload = _run_dongthap_python(
        """
import json, province_config, tools, seo, storage, auth_middleware, route_manifest
from scripts.sync_launch_policy import sync_manifest_payload
cfg = province_config.load_province_config()
prompt = tools.build_system_prompt(cfg)
area_ld = seo.build_area_jsonld("dong-thap", {"entities": [{"id": "sa-dec", "name": "Sa Đéc", "type": "place", "area": "dong-thap"}], "itineraries": []})
og = seo.build_og_meta(None)
raw_manifest = json.loads((route_manifest.Path(__file__).resolve().parent.parent if hasattr(route_manifest, "Path") else __import__("pathlib").Path("config/launch-indexing-policy.json")).read_text(encoding="utf-8")) if False else json.loads(__import__("pathlib").Path("config/launch-indexing-policy.json").read_text(encoding="utf-8"))
synced_manifest = sync_manifest_payload(raw_manifest, cfg)
route_manifest._validate_route_manifest_shape(synced_manifest)
print(json.dumps({
    "slug": cfg.slug,
    "domain": cfg.domain,
    "areas": [a.slug for a in cfg.areas],
    "region_id": cfg.canonical_region_id,
    "prompt": prompt,
    "site_ld": seo.site_jsonld(),
    "area_ld": area_ld,
    "og": og,
    "r2_bucket": storage.R2_BUCKET,
    "r2_base": storage.R2_PUBLIC_BASE,
    "cookie_domain": auth_middleware._DEFAULT_COOKIE_DOMAIN,
    "allowed_hosts": sorted(auth_middleware._DEFAULT_ALLOWED_HOSTS),
    "canonical_origin": route_manifest.CANONICAL_ORIGIN,
    "routes": {r["path"]: r for r in synced_manifest["exact_routes"]},
}, ensure_ascii=False))
"""
    )
    data = json.loads(payload)
    assert data["slug"] == "dongthap360"
    assert data["domain"] == "dongthap360.vn"
    assert data["areas"] == ["dong-thap", "tien-giang"]
    assert data["region_id"] == "province-dt"
    assert "Đồng Tháp" in data["prompt"]
    _assert_no_legacy(data["prompt"], "tools.build_system_prompt")
    _assert_no_legacy(data["site_ld"], "seo.site_jsonld")
    _assert_no_legacy(data["area_ld"], "seo.build_area_jsonld")
    _assert_no_legacy(data["og"], "seo.build_og_meta")
    assert "https://dongthap360.vn" in json.dumps(data["site_ld"], ensure_ascii=False)
    assert data["r2_bucket"] == ""
    assert data["r2_base"] == ""
    assert "dongthap360.vn" in data["cookie_domain"]
    assert any("dongthap360.vn" in host for host in data["allowed_hosts"])
    assert data["canonical_origin"] == "https://dongthap360.vn"
    assert data["routes"]["/am-thuc"]["classification"] == "indexable-public"
    assert data["routes"]["/am-thuc"]["sitemap"] is True
    assert data["routes"]["/kham-pha/am-thuc"]["classification"] == "noindex-follow-public"
    assert data["routes"]["/kham-pha/am-thuc"]["sitemap"] is False
    assert "/khu-vuc/dong-thap" in data["routes"]
    assert "/khu-vuc/tien-giang" in data["routes"]
    assert "b0dacfc035669a6b0b4fe331c760a6d7" not in (ROOT / "agent" / "storage.py").read_text(encoding="utf-8")


def test_dongthap_llms_and_voice_check_and_migration(tmp_path: Path):
    data_file = tmp_path / "data.json"
    out_dir = tmp_path / "public"
    data_file.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "tram-chim",
                        "type": "nature",
                        "name": "Vườn Quốc gia Tràm Chim",
                        "area": "dong-thap",
                        "place_name": "Xã Tam Nông",
                        "coordinates": [10.718, 105.517],
                        "summary": "Vùng đất ngập nước tiêu biểu tại Đồng Tháp Mười.",
                        "attributes": {},
                    },
                    {
                        "id": "tam-nong",
                        "type": "place",
                        "name": "Xã Tam Nông",
                        "level": "xa",
                        "area": "dong-thap",
                        "attributes": {"police_phone": "02773827113"},
                    },
                ],
                "relationships": [],
                "itineraries": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    llms_out = json.loads(
        _run_dongthap_python(
            f"""
import json
from pathlib import Path
from scripts.generate_llms_txt import generate_llms
res = generate_llms(Path({str(data_file)!r}), Path({str(out_dir)!r}))
print(json.dumps({{
    "llms": res["llms"].read_text(encoding="utf-8"),
    "full": res["llms_full"].read_text(encoding="utf-8"),
}}, ensure_ascii=False))
"""
        )
    )
    assert "dongthap360.vn" in llms_out["llms"]
    assert "Đồng Tháp" in llms_out["llms"]
    assert "https://dongthap360.vn/am-thuc" in llms_out["llms"]
    _assert_no_legacy(llms_out["llms"], "llms.txt")
    _assert_no_legacy(llms_out["full"], "llms-full.txt")

    dt_cfg_copy = tmp_path / "config" / "province.config.json"
    dt_cfg_copy.parent.mkdir(parents=True, exist_ok=True)
    dt_cfg_copy.write_text(DONG_THAP_CFG.read_text(encoding="utf-8"), encoding="utf-8")
    voice_data = tmp_path / "web" / "data.json"
    voice_data.parent.mkdir(parents=True, exist_ok=True)
    voice_data.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "bad-leak",
                        "name": "Mang Thít gốm",
                        "area": "dong-thap",
                        "summary": "Làng nghề gần Ao Bà Om nổi tiếng.",
                    },
                    {
                        "id": "good-dt",
                        "name": "Làng cổ Đông Hòa Hiệp",
                        "area": "tien-giang",
                        "summary": "Điểm du lịch sinh thái Cái Bè và hoa kiểng Sa Đéc.",
                    },
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (tmp_path / "web-nuxt" / "composables").mkdir(parents=True, exist_ok=True)
    (tmp_path / "web-nuxt" / "pages").mkdir(parents=True, exist_ok=True)
    voice_checks = {c.name: c for c in build_voice_checks(root=tmp_path) if isinstance(c, VoiceCheck)}
    res = voice_checks["out_of_province"].run()
    flagged_msgs = " | ".join(v["msg"] for v in res["violations"])
    assert res["count"] >= 1
    assert "NGOÀI tỉnh" in flagged_msgs
    assert "good-dt" not in flagged_msgs

    (tmp_path / "web" / "data.json").write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "id": "good-dt",
                        "name": "Làng cổ Đông Hòa Hiệp",
                        "area": "tien-giang",
                        "summary": "Điểm du lịch sinh thái Cái Bè và hoa kiểng Sa Đéc.",
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    clean_res = voice_checks["out_of_province"].run()
    assert clean_res["count"] == 0

    mig = ROOT / "agent" / "migrations" / "091_province_agnostic_region_preferences.sql"
    assert mig.exists()
    assert "^province-[a-z0-9-]+$" in mig.read_text(encoding="utf-8")
