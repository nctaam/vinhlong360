# -*- coding: utf-8 -*-
"""Convert/sync multi-angle entity gallery images to WebP and refresh entity-image-manifest.json.

Usage:
    python scripts/sync_entity_gallery_images.py --input map.json
    python scripts/sync_entity_gallery_images.py --pairs src1.png=ao-ba-om-2,src2.jpg=ao-ba-om-3
    python scripts/sync_entity_gallery_images.py --refresh-manifest-only
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ENTITIES_DIR = REPO_ROOT / "web-nuxt" / "public" / "img" / "entities"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "web-nuxt" / ".output" / "public" / "img" / "entities"
DEFAULT_MANIFEST_PATH = REPO_ROOT / "config" / "entity-image-manifest.json"

DEFAULT_SIZE = (1200, 800)
DEFAULT_QUALITY = 82
DEFAULT_METHOD = 6

_IMAGE_SUFFIXES = frozenset({".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"})
_CANONICAL_STEM_RE = re.compile(r"^[a-z0-9]+(?:-+[a-z0-9]+)*-*$")


def normalize_target_filename(raw_target: str) -> str:
    """Validate and normalize target name into `<canonical-slug>.webp`."""
    cleaned = raw_target.strip()
    if cleaned.startswith("/img/entities/"):
        cleaned = cleaned[len("/img/entities/"):]
    if cleaned.endswith(".webp"):
        cleaned = cleaned[:-5]
    if not cleaned or "/" in cleaned or "\\" in cleaned or ".." in cleaned:
        raise ValueError(f"Invalid target gallery image name: {raw_target!r}")
    if not _CANONICAL_STEM_RE.fullmatch(cleaned):
        raise ValueError(f"Target name violates canonical entity image slug policy: {raw_target!r}")
    return f"{cleaned}.webp"


def _looks_like_source_path(value: str) -> bool:
    path = Path(value)
    return (
        path.suffix.lower() in _IMAGE_SUFFIXES
        or "/" in value
        or "\\" in value
        or path.is_file()
    )


def _pair_from_dict_entry(key: str, val: str) -> tuple[Path, str]:
    key_is_src = _looks_like_source_path(key)
    val_is_src = _looks_like_source_path(val)
    if val_is_src and not key_is_src:
        return Path(val), normalize_target_filename(key)
    return Path(key), normalize_target_filename(val)


def _pair_from_list_item(item: object) -> tuple[Path, str]:
    if isinstance(item, dict):
        src = item.get("src") or item.get("source")
        target = item.get("name") or item.get("slug") or item.get("target") or item.get("dest")
        if isinstance(src, str) and isinstance(target, str):
            return Path(src), normalize_target_filename(target)
    if isinstance(item, (list, tuple)) and len(item) == 2:
        src, target = item
        if isinstance(src, str) and isinstance(target, str):
            return Path(src), normalize_target_filename(target)
    raise ValueError(f"Unsupported gallery mapping entry: {item!r}")


def load_input_map(map_path: Path) -> list[tuple[Path, str]]:
    """Load `(source_path, target_filename)` pairs from a JSON mapping file."""
    raw = json.loads(map_path.read_text(encoding="utf-8-sig"))
    if isinstance(raw, dict):
        pairs: list[tuple[Path, str]] = []
        for k, v in raw.items():
            if not isinstance(k, str) or not isinstance(v, str):
                raise ValueError(f"Mapping values must be strings: {k!r}: {v!r}")
            pairs.append(_pair_from_dict_entry(k, v))
        return pairs
    if isinstance(raw, list):
        return [_pair_from_list_item(item) for item in raw]
    raise ValueError("Input JSON map must be an object or a list of pairs")


def parse_pairs_args(pair_args: Sequence[str]) -> list[tuple[Path, str]]:
    """Parse one or more `--pairs src=slug-2,...` arguments."""
    pairs: list[tuple[Path, str]] = []
    for raw_arg in pair_args:
        for token in raw_arg.split(","):
            entry = token.strip()
            if not entry:
                continue
            if "=" not in entry:
                raise ValueError(f"Invalid --pairs entry (expected src=slug): {entry!r}")
            src_str, target_str = entry.rsplit("=", 1)
            pairs.append((Path(src_str.strip()), normalize_target_filename(target_str)))
    return pairs


def convert_to_webp(
    src: Path,
    dest: Path,
    *,
    size: tuple[int, int] = DEFAULT_SIZE,
    quality: int = DEFAULT_QUALITY,
    method: int = DEFAULT_METHOD,
) -> Path:
    """Convert PNG/JPG/WebP source image into optimized 3:2 WebP at `dest`."""
    if not src.is_file():
        raise FileNotFoundError(f"Source image not found: {src}")
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise RuntimeError(
            "Pillow is required for image conversion (install with: pip install Pillow)"
        ) from exc
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as img:
        transposed = ImageOps.exif_transpose(img)
        rgb = transposed.convert("RGB") if transposed.mode != "RGB" else transposed
        fitted = ImageOps.fit(
            rgb,
            size,
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )
        fitted.save(dest, format="WEBP", quality=quality, method=method)
    return dest


def scan_entity_webp_urls(entities_dir: Path = DEFAULT_ENTITIES_DIR) -> list[str]:
    """Return sorted `/img/entities/*.webp` URLs for all non-empty WebP files."""
    if not entities_dir.is_dir():
        return []
    urls: list[str] = []
    for entry in entities_dir.iterdir():
        if entry.is_file() and entry.suffix == ".webp" and entry.stat().st_size > 0:
            urls.append(f"/img/entities/{entry.name}")
    return sorted(urls)


def refresh_manifest(
    entities_dir: Path = DEFAULT_ENTITIES_DIR,
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
) -> list[str]:
    """Scan `entities_dir` and write sorted URLs to `manifest_path`."""
    urls = scan_entity_webp_urls(entities_dir)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(urls, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return urls


def sync_gallery_images(
    pairs: Sequence[tuple[Path, str]],
    *,
    entities_dir: Path = DEFAULT_ENTITIES_DIR,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
    size: tuple[int, int] = DEFAULT_SIZE,
    quality: int = DEFAULT_QUALITY,
    method: int = DEFAULT_METHOD,
) -> dict[str, object]:
    """Convert all pairs, mirror into local Nitro .output if present, and refresh manifest."""
    converted: list[str] = []
    mirrored: list[str] = []
    output_exists = output_dir.is_dir()
    for src, filename in pairs:
        dest = entities_dir / filename
        convert_to_webp(src, dest, size=size, quality=quality, method=method)
        converted.append(f"/img/entities/{filename}")
        if output_exists:
            shutil.copy2(dest, output_dir / filename)
            mirrored.append(f"/img/entities/{filename}")
    urls = refresh_manifest(entities_dir=entities_dir, manifest_path=manifest_path)
    return {
        "converted": converted,
        "mirrored_to_output": mirrored,
        "manifest_count": len(urls),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert entity gallery images to 1200x800 WebP and refresh entity-image-manifest.json."
    )
    parser.add_argument("--input", type=Path, help="JSON mapping file (src->slug or list of pairs)")
    parser.add_argument(
        "--pairs",
        action="append",
        default=[],
        help="Comma-separated src=slug-2 pairs (repeatable)",
    )
    parser.add_argument(
        "--refresh-manifest-only",
        action="store_true",
        help="Only rescan entities/*.webp and update config/entity-image-manifest.json",
    )
    parser.add_argument("--entities-dir", type=Path, default=DEFAULT_ENTITIES_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST_PATH)
    parser.add_argument("--width", type=int, default=DEFAULT_SIZE[0])
    parser.add_argument("--height", type=int, default=DEFAULT_SIZE[1])
    parser.add_argument("--quality", type=int, default=DEFAULT_QUALITY)
    parser.add_argument("--method", type=int, default=DEFAULT_METHOD)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.refresh_manifest_only:
        urls = refresh_manifest(entities_dir=args.entities_dir, manifest_path=args.manifest)
        print(json.dumps({"refreshed_manifest": str(args.manifest), "manifest_count": len(urls)}))
        return 0
    pairs: list[tuple[Path, str]] = []
    if args.input:
        pairs.extend(load_input_map(args.input))
    if args.pairs:
        pairs.extend(parse_pairs_args(args.pairs))
    if not pairs:
        print("Error: specify --input, --pairs, or --refresh-manifest-only", file=sys.stderr)
        return 2
    report = sync_gallery_images(
        pairs,
        entities_dir=args.entities_dir,
        output_dir=args.output_dir,
        manifest_path=args.manifest,
        size=(args.width, args.height),
        quality=args.quality,
        method=args.method,
    )
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
