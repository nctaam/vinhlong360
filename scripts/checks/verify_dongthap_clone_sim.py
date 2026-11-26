#!/usr/bin/env python3
"""Isolated read-only dongthap360 clean-clone simulation verifier."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[2]
SIM_ROOT = ROOT / ".tmp" / "dongthap-sim"
SIM_PYTEST_TMP = ROOT / ".tmp" / "pytest-dongthap-sim"
DONG_THAP_CFG = ROOT / "config" / "province.dongthap.example.json"
LEGACY_TERMS = ("vinhlong360", "Vĩnh Long", "Bến Tre", "Trà Vinh")


def _synthetic_dongthap_dataset() -> dict:
    return {
        "entities": [
            {
                "id": "vuon-quoc-gia-tram-chim",
                "type": "nature",
                "name": "Vườn Quốc gia Tràm Chim",
                "area": "dong-thap",
                "place_name": "Xã Tam Nông",
                "coordinates": [10.718, 105.517],
                "summary": "Sinh cảnh đất ngập nước tiêu biểu vùng Đồng Tháp Mười.",
                "attributes": {},
            },
            {
                "id": "lang-hoa-sa-dec",
                "type": "craft_village",
                "name": "Làng hoa kiểng Sa Đéc",
                "area": "dong-thap",
                "place_name": "Phường Sa Đéc",
                "coordinates": [10.295, 105.756],
                "summary": "Làng nghề trồng hoa kiểng truyền thống ven sông Tiền.",
                "attributes": {},
            },
            {
                "id": "cho-noi-cai-be",
                "type": "attraction",
                "name": "Chợ nổi Cái Bè & Làng cổ Đông Hòa Hiệp",
                "area": "tien-giang",
                "place_name": "Xã Cái Bè",
                "coordinates": [10.333, 106.031],
                "summary": "Điểm giao thương sông nước lâu đời ven sông Tiền.",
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
    }


def _stage_simulation() -> tuple[Path, Path]:
    shutil.rmtree(SIM_ROOT, ignore_errors=True)
    shutil.rmtree(SIM_PYTEST_TMP, ignore_errors=True)
    (SIM_ROOT / "config").mkdir(parents=True, exist_ok=True)
    (SIM_ROOT / "web").mkdir(parents=True, exist_ok=True)
    (SIM_ROOT / "public").mkdir(parents=True, exist_ok=True)

    staged_cfg = SIM_ROOT / "config" / "province.config.json"
    staged_cfg.write_text(DONG_THAP_CFG.read_text(encoding="utf-8"), encoding="utf-8")

    staged_data = SIM_ROOT / "web" / "data.json"
    staged_data.write_text(
        json.dumps(_synthetic_dongthap_dataset(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return staged_cfg, staged_data


def _dongthap_env(cfg_path: Path) -> dict[str, str]:
    return {
        **os.environ,
        "PROVINCE_CONFIG_FILE": str(cfg_path),
        "PROVINCE_CONFIG_PATH": str(cfg_path),
        "PYTHONIOENCODING": "utf-8",
    }


def _run_checked(cmd: list[str], *, cwd: Path, env: dict[str, str], label: str) -> None:
    proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8")
    if proc.returncode != 0:
        detail = "\n".join(part for part in (proc.stdout[-2000:], proc.stderr[-2000:]) if part)
        raise RuntimeError(f"[{label}] failed (exit {proc.returncode}):\n{detail}")


def _check_backend(cfg_path: Path) -> str:
    env = _dongthap_env(cfg_path)
    _run_checked(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests/test_province_config.py",
            "tests/test_clone_clean_wave.py",
            "-m",
            "not province_data",
            "-q",
            f"--basetemp={SIM_PYTEST_TMP}",
        ],
        cwd=ROOT,
        env=env,
        label="BE DongThap Pytest",
    )
    return "PASS (test_province_config.py + test_clone_clean_wave.py)"


def _check_llms(cfg_path: Path, data_path: Path) -> str:
    env = {
        **_dongthap_env(cfg_path),
        "PYTHONPATH": f"{ROOT / 'agent'}{os.pathsep}{ROOT}",
    }
    snippet = (
        "from pathlib import Path; "
        "from scripts.generate_llms_txt import generate_llms; "
        f"generate_llms(Path({str(data_path)!r}), Path({str(SIM_ROOT / 'public')!r}))"
    )
    _run_checked([sys.executable, "-c", snippet], cwd=ROOT, env=env, label="LLMs DongThap Gen")
    llms_text = (SIM_ROOT / "public" / "llms.txt").read_text(encoding="utf-8")
    full_text = (SIM_ROOT / "public" / "llms-full.txt").read_text(encoding="utf-8")
    combined = llms_text + "\n" + full_text
    for term in LEGACY_TERMS:
        if term in combined:
            raise RuntimeError(f"[LLMs] Legacy term '{term}' leaked into generated Dong Thap llms")
    if "dongthap360.vn" not in llms_text or "Đồng Tháp" not in llms_text:
        raise RuntimeError("[LLMs] Missing expected dongthap360.vn branding in llms.txt")
    return "PASS (0 legacy leaks)"


def _check_launch_policy(cfg_path: Path) -> str:
    staged_policy = SIM_ROOT / "config" / "launch-indexing-policy.json"
    staged_policy.write_bytes((ROOT / "config" / "launch-indexing-policy.json").read_bytes())
    _run_checked(
        [
            sys.executable,
            str(ROOT / "scripts" / "sync_launch_policy.py"),
            "--config",
            str(cfg_path),
            "--manifest",
            str(staged_policy),
        ],
        cwd=ROOT,
        env=_dongthap_env(cfg_path),
        label="Launch Policy Sync",
    )
    _run_checked(
        [
            sys.executable,
            str(ROOT / "scripts" / "sync_launch_policy.py"),
            "--config",
            str(cfg_path),
            "--manifest",
            str(staged_policy),
            "--check",
        ],
        cwd=ROOT,
        env=_dongthap_env(cfg_path),
        label="Launch Policy Check",
    )
    data = json.loads(staged_policy.read_text(encoding="utf-8"))
    if data.get("canonical_origin") != "https://dongthap360.vn":
        raise RuntimeError(f"[LaunchPolicy] Expected https://dongthap360.vn, got {data.get('canonical_origin')}")
    area_paths = [r["path"] for r in data.get("exact_routes", []) if str(r.get("path", "")).startswith("/khu-vuc/")]
    if area_paths != ["/khu-vuc/dong-thap", "/khu-vuc/tien-giang"]:
        raise RuntimeError(f"[LaunchPolicy] Unexpected area paths: {area_paths}")
    return "PASS (canonical_origin + 2 area routes)"


def _check_frontend_core(cfg_path: Path) -> str:
    npx_bin = shutil.which("npx") or shutil.which("npx.cmd") or "npx"
    env = {
        **_dongthap_env(cfg_path),
        "LAUNCH_INDEXING_POLICY_FILE": str(SIM_ROOT / "config" / "launch-indexing-policy.json"),
    }
    _run_checked(
        [npx_bin, "vitest", "run", "--config", "vitest.core.config.ts"],
        cwd=ROOT / "web-nuxt",
        env=env,
        label="FE Core Vitest (Dong Thap)",
    )
    return "PASS (vitest.core.config.ts under dongthap360)"


def _check_deploy_script() -> str:
    deploy = ROOT / "scripts" / "deploy_vps.sh"
    raw = deploy.read_bytes()
    if b"\r\n" in raw:
        raise RuntimeError("[DeployScript] scripts/deploy_vps.sh contains CRLF")
    text = raw.decode("utf-8")
    for token in ("PROVINCE_CONFIG_FILE", "--config", "--migrate"):
        if token not in text:
            raise RuntimeError(f"[DeployScript] Missing expected flag/var {token}")
    git_bash = Path(r"C:\Program Files\Git\bin\bash.exe")
    if git_bash.exists():
        _run_checked([str(git_bash), "-n", str(deploy)], cwd=ROOT, env=dict(os.environ), label="Deploy Bash Syntax")
        return "PASS (LF + git-bash -n + --config/--migrate)"
    bash_bin = shutil.which("bash")
    if bash_bin and "system32" not in bash_bin.lower():
        _run_checked([bash_bin, "-n", str(deploy)], cwd=ROOT, env=dict(os.environ), label="Deploy Bash Syntax")
        return "PASS (LF + bash -n + --config/--migrate)"
    return "PASS (LF + --config/--migrate)"


def main() -> int:
    results: list[tuple[str, str]] = []
    try:
        cfg_path, data_path = _stage_simulation()
        results.append(("1. BE Isolated Pytest", _check_backend(cfg_path)))
        results.append(("2. LLMs Generation", _check_llms(cfg_path, data_path)))
        results.append(("3. Launch Policy Sync", _check_launch_policy(cfg_path)))
        results.append(("4. FE Core Vitest (Dong Thap)", _check_frontend_core(cfg_path)))
        results.append(("5. Deploy Script Gate", _check_deploy_script()))
    finally:
        shutil.rmtree(SIM_ROOT, ignore_errors=True)
        shutil.rmtree(SIM_PYTEST_TMP, ignore_errors=True)

    print("=== DONGTHAP360 CLEAN-CLONE SIMULATION ===")
    for step_name, status in results:
        print(f"  {step_name}: {status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
