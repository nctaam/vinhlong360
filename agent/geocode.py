"""
vinhlong360 — Geocoder (OpenMap.vn), scoped to the province.

Gives the self-learning pipeline precise map coordinates for auto-found places.
CRITICAL DESIGN: coordinates come from a geocoding API, NEVER from the LLM —
LLMs hallucinate plausible-but-wrong lat/lon (a documented "misevolution" risk).

Safety / politeness:
  - Restricted to the merged Vĩnh Long province bounding box (viewbox + bounded),
    and every result is re-validated to be inside the box.
  - Rate-limited to ~1 req/sec with a proper User-Agent (OpenMap.vn usage policy).
  - Results (hits AND misses) are cached to disk to avoid repeat lookups.
  - Fully offline-safe: any network/API error returns None (no coords, no crash).
"""

import json
import logging
from contextlib import contextmanager
import os
import time
from pathlib import Path
from threading import Lock
from urllib.parse import urlencode

from pinned_http import EgressPolicy, PinnedHTTPClient
from search_contract import normalize_search_text
from versioned_json_store import atomic_write_json
if __package__:
    from .province_config import load_province_config
else:
    from province_config import load_province_config

logger = logging.getLogger(__name__)
_PROVINCE = load_province_config()

AGENT_DIR = Path(__file__).resolve().parent
DATA_DIR = AGENT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
CACHE_FILE = DATA_DIR / "geocode_cache.json"

# Bounding box of configured province.
_BBOX = _PROVINCE.schema_bbox
LAT_MIN, LAT_MAX = _BBOX["lat"]
LON_MIN, LON_MAX = _BBOX["lng"]
# OpenMap.vn bounds = left,top,right,bottom = lon_min,lat_max,lon_max,lat_min
_VIEWBOX = f"{LON_MIN},{LAT_MAX},{LON_MAX},{LAT_MIN}"

NOMINATIM = "https://mapapis.openmap.vn/v1/geocode/forward"
NOMINATIM_ORIGIN = "https://mapapis.openmap.vn"
USER_AGENT = f"{_PROVINCE.slug}-agent/1.0 (tourism knowledge-base geocoder)"
MIN_INTERVAL = 1.1  # seconds between requests (politeness)

_NOMINATIM_EGRESS_POLICY = EgressPolicy(
    max_encoded_bytes=64 * 1024,
    max_decoded_bytes=256 * 1024,
    accepted_encodings=("gzip", "identity"),
    inactivity_timeout_seconds=15.0,
    total_timeout_seconds=15.0,
    max_redirects=2,
    allowed_origins=(NOMINATIM_ORIGIN,),
)
_PINNED_HTTP = PinnedHTTPClient()

_lock = Lock()
_last_request = [0.0]
_cache = None


_cache_lock = Lock()
_cache_mtime_ns: int | None = None
_cache_snapshot: dict | None = None
_cache_stats = {
    "cache_hits": 0,
    "duplicate_writes": 0,
    "lost_update_prevented": 0,
    "cache_refreshes": 0,
}


@contextmanager
def _interprocess_file_lock(path: Path):
    """Serialize geocode manifest updates across worker processes."""
    lock_path = path.with_suffix(path.suffix + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            handle.write(b"0")
            handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def _cache_mtime() -> int | None:
    try:
        return CACHE_FILE.stat().st_mtime_ns
    except FileNotFoundError:
        return None


def _clone_cache_dict(source: dict) -> dict:
    return {
        k: (list(v) if isinstance(v, list) else v)
        for k, v in source.items()
    }


def _load_cache() -> dict:
    global _cache, _cache_mtime_ns, _cache_snapshot
    current_mtime = _cache_mtime()
    if _cache is not None and current_mtime == _cache_mtime_ns:
        return _cache
    with _cache_lock:
        current_mtime = _cache_mtime()
        if _cache is not None and current_mtime == _cache_mtime_ns:
            return _cache
        if _cache is not None and current_mtime != _cache_mtime_ns:
            _cache_stats["cache_refreshes"] += 1
        if current_mtime is not None:
            try:
                _cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            except Exception as exc:
                logger.warning("Failed to load geocode cache: %s", exc)
                _cache = {}
        else:
            _cache = {}
        _cache_mtime_ns = current_mtime
        _cache_snapshot = _clone_cache_dict(_cache)
        return _cache


def _read_disk_cache() -> dict:
    """Read the latest on-disk cache, treating malformed data as empty."""
    if not CACHE_FILE.exists():
        return {}
    try:
        raw = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return raw if isinstance(raw, dict) else {}


def _changed_cache_keys(memory_cache: dict, snapshot: dict) -> set:
    return {
        key
        for key in set(memory_cache) | set(snapshot)
        if memory_cache.get(key) != snapshot.get(key)
        or (key in memory_cache) != (key in snapshot)
    }


def _merge_cache_updates(
    disk_cache: dict,
    memory_cache: dict,
    snapshot: dict,
) -> tuple[dict, int]:
    """Merge local changes while preserving concurrent remote updates."""
    changed_keys = _changed_cache_keys(memory_cache, snapshot)
    merged = dict(disk_cache)
    conflicts = 0
    for key, value in memory_cache.items():
        if key not in changed_keys:
            continue
        # If another worker changed the same key since this worker's snapshot,
        # preserve the remote value and record the conflict.
        if key in disk_cache and key in snapshot and disk_cache[key] != snapshot[key]:
            conflicts += 1
            continue
        if key in disk_cache and key not in snapshot:
            conflicts += 1
            continue
        merged[key] = value
    missing_from_memory = set(disk_cache) - set(memory_cache)
    conflicts += len(missing_from_memory)
    return merged, conflicts


def _write_cache(cache: dict) -> int:
    atomic_write_json(CACHE_FILE, cache, indent=2)
    return CACHE_FILE.stat().st_mtime_ns


def _save_cache():
    global _cache_mtime_ns, _cache_snapshot
    try:
        with _interprocess_file_lock(CACHE_FILE):
            disk_cache = _read_disk_cache()
            memory_cache = dict(_cache or {})
            snapshot = _cache_snapshot or {}
            merged, conflicts = _merge_cache_updates(disk_cache, memory_cache, snapshot)
            _cache_stats["lost_update_prevented"] += conflicts
            _cache.clear()
            _cache.update(merged)
            _cache_snapshot = _clone_cache_dict(merged)
            _cache_mtime_ns = _write_cache(_cache)
    except Exception as exc:
        logger.warning("Failed to save geocode cache: %s", exc)


def _norm(text: str) -> str:
    return normalize_search_text(text)


def in_box(lat: float, lon: float) -> bool:
    return LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX


def _extract_coords(data: object) -> tuple[float, float] | None:
    """Extract (lat, lon) from OpenMap.vn {'results': [...]} or list [{'lat', 'lon'}]."""
    items = data.get("results") if isinstance(data, dict) else data
    first = items[0] if (isinstance(items, list) and items) else None
    if not isinstance(first, dict):
        return None
    loc = ((first.get("geometry") or {}).get("location")) or first
    lat, lon = loc.get("lat"), loc.get("lng", loc.get("lon"))
    if lat is None or lon is None:
        return None
    return float(lat), float(lon)


def _query_nominatim(query: str) -> list | None:
    """One rate-limited OpenMap.vn geocode call. Returns [lat, lon] in-box, or None."""
    with _lock:
        wait = MIN_INTERVAL - (time.time() - _last_request[0])
        if wait > 0:
            time.sleep(wait)
        _last_request[0] = time.time()
    try:
        query_params = {
            "address": query,
            "bounds": _VIEWBOX,
        }
        api_key = os.environ.get("NDA_MAP_KEY", "").strip()
        if api_key:
            query_params["apikey"] = api_key
        params = urlencode(query_params)
        resp = _PINNED_HTTP.get(
            f"{NOMINATIM}?{params}",
            user_agent=USER_AGENT,
            policy=_NOMINATIM_EGRESS_POLICY,
            audit_context="geocode",
        )
        if resp.status_code != 200:
            return None
        pair = _extract_coords(json.loads(resp.content))
        if pair and in_box(pair[0], pair[1]):
            return [round(pair[0], 7), round(pair[1], 7)]
    except Exception as exc:
        logger.debug("OpenMap.vn geocode query failed for %r: %s", query, exc)
    return None


def geocode(name: str, region: str | None = None, use_cache: bool = True) -> list | None:
    """Return [lat, lon] for a place name within the province, or None.

    Tries "<name>, <region>" first, then "<name>" alone (viewbox keeps it local).
    Caches both hits and misses.
    """
    if region is None:
        region = _PROVINCE.province_name
    if not name or len(name.strip()) < 3:
        return None
    cache = _load_cache()
    key = _norm(f"{name}|{region}")
    if key in cache:
        if use_cache:
            _cache_stats["cache_hits"] += 1
            return cache[key]
        _cache_stats["duplicate_writes"] += 1

    coords = _query_nominatim(f"{name}, {region}, Việt Nam")
    if coords is None:
        coords = _query_nominatim(name)

    cache[key] = coords  # cache hits AND misses
    _save_cache()
    return coords


def stats() -> dict:
    cache = _load_cache()
    hits = sum(1 for v in cache.values() if v)
    return {
        "available": True,
        "cached_queries": len(cache),
        "cached_hits": hits,
        "cached_misses": len(cache) - hits,
        "cache_hits": _cache_stats["cache_hits"],
        "duplicate_writes": _cache_stats["duplicate_writes"],
        "lost_update_prevented": _cache_stats["lost_update_prevented"],
        "cache_refreshes": _cache_stats["cache_refreshes"],
        "bbox": {"lat": [LAT_MIN, LAT_MAX], "lon": [LON_MIN, LON_MAX]},
    }


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for q in ["Chùa Tuyên Linh", "Nhà cổ Huỳnh Phủ", "Biển Thừa Đức Bình Đại"]:
        print(f"{q!r:40} -> {geocode(q)}")
    print("stats:", stats())
