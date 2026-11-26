#!/usr/bin/env python3
"""Synchronize config/launch-indexing-policy.json from province.config.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agent"))

from province_config import load_province_config  # noqa: E402


def sync_manifest_payload(manifest: dict, cfg) -> dict:
    """Return updated manifest aligned with active province origin and area routes."""
    out = dict(manifest)
    out["canonical_origin"] = cfg.site_url.rstrip("/")

    desired_area_routes = [
        {"path": f"/khu-vuc/{area.slug}", "classification": "indexable-public", "sitemap": True}
        for area in cfg.areas
    ]

    exact_routes = []
    inserted_areas = False
    for route in manifest.get("exact_routes", []):
        path = str(route.get("path") or "")
        if path.startswith("/khu-vuc/"):
            if not inserted_areas:
                exact_routes.extend(desired_area_routes)
                inserted_areas = True
            continue
        exact_routes.append(dict(route))
    if not inserted_areas:
        exact_routes.extend(desired_area_routes)

    out["exact_routes"] = exact_routes
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config" / "province.config.json")
    parser.add_argument("--manifest", type=Path, default=ROOT / "config" / "launch-indexing-policy.json")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if manifest is out of sync")
    args = parser.parse_args(argv)

    cfg = load_province_config(args.config)
    manifest_raw = args.manifest.read_text(encoding="utf-8")
    manifest = json.loads(manifest_raw)
    updated = sync_manifest_payload(manifest, cfg)

    if args.check:
        return 0 if updated == manifest else 1

    rendered = json.dumps(updated, ensure_ascii=False, indent=2) + "\n"
    args.manifest.write_bytes(rendered.replace("\r\n", "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
