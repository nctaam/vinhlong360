"""
vinhlong360 — object storage (Cloudflare R2 in prod) + WebP pipeline.

Backend selection (first that is fully configured wins):
  1. Cloudflare R2  — R2_ACCESS_KEY_ID + R2_SECRET_ACCESS_KEY (endpoint/bucket/
     public-base default to the project's values, override via env).
  2. Generic S3     — S3_ENDPOINT + S3_ACCESS_KEY + S3_SECRET_KEY (legacy/Bizfly).
  3. Local FS       — web/media/ (dev fallback, served by Nuxt/nginx at /media/).

Public URLs are built from the PUBLIC base (e.g. https://cdn.vinhlong360.vn) so
the private S3 API endpoint is never exposed. Only the two R2_*_KEY values are
secret and must be set in .env; everything else has a safe default.

Usage:
  from storage import storage
  urls = storage.upload_image_set(jpeg_bytes, folder="entities", slug="keo-dua")
  # -> {"sm": ".../entities/keo-dua-<hash>-400.webp", "md": ..., "lg": ...}
  url = await storage.upload_image(webp_bytes, folder="posts")  # single, legacy
  storage.delete(url)
"""

import io
import logging
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

logger = logging.getLogger(__name__)

try:
    from .province_config import load_province_config
except ImportError:
    from province_config import load_province_config

_PROVINCE = load_province_config()
LOCAL_MEDIA_DIR = Path(__file__).resolve().parent.parent / "web" / "media"

# ── Cloudflare R2 (preferred) ──────────────────────────────────────────────
# Endpoint must come from R2_ENDPOINT; bucket/public-base come from env or province config.
R2_ENDPOINT = os.getenv("R2_ENDPOINT", "")
R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID", "")
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY", "")
R2_BUCKET = os.getenv("R2_BUCKET", _PROVINCE.r2_bucket)
R2_PUBLIC_BASE = os.getenv("R2_PUBLIC_BASE", _PROVINCE.r2_public_base).rstrip("/")

# ── Generic S3 (legacy / Bizfly) ───────────────────────────────────────────
S3_ENDPOINT = os.getenv("S3_ENDPOINT", "")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "")
S3_BUCKET = os.getenv("S3_BUCKET", _PROVINCE.s3_bucket)
S3_REGION = os.getenv("S3_REGION", "hn")
S3_PUBLIC_BASE = os.getenv("S3_PUBLIC_BASE", "").rstrip("/")

if R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY:
    _BACKEND = "r2"
    _ENDPOINT, _AK, _SK = R2_ENDPOINT, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY
    _BUCKET, _REGION = R2_BUCKET, "auto"
    _PUBLIC_BASE = R2_PUBLIC_BASE
elif S3_ENDPOINT and S3_ACCESS_KEY and S3_SECRET_KEY:
    _BACKEND = "s3"
    _ENDPOINT, _AK, _SK = S3_ENDPOINT, S3_ACCESS_KEY, S3_SECRET_KEY
    _BUCKET, _REGION = S3_BUCKET, S3_REGION
    _PUBLIC_BASE = S3_PUBLIC_BASE or f"{S3_ENDPOINT}/{S3_BUCKET}"
else:
    _BACKEND = "local"
    _ENDPOINT = _AK = _SK = _BUCKET = ""
    _REGION = ""
    _PUBLIC_BASE = "/media"

_s3 = None
if _BACKEND in ("r2", "s3"):
    import boto3
    from botocore.config import Config

    _s3 = boto3.client(
        "s3",
        endpoint_url=_ENDPOINT,
        aws_access_key_id=_AK,
        aws_secret_access_key=_SK,
        region_name=_REGION,
        config=Config(signature_version="s3v4"),
    )

MAX_IMAGE_SIZE = 12 * 1024 * 1024  # 12MB raw upload before processing
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/avif", "image/gif"}
# Responsive WebP widths (px). Cover/detail images get all three.
WEBP_SIZES = {"sm": 400, "md": 800, "lg": 1600}
WEBP_QUALITY = 82

# Local proof ledger for media erasure.  Production providers may additionally
# persist this tuple, but the key is deliberately stable so retries are no-ops.
_MEDIA_RECEIPTS: dict[tuple[str, str, str], dict] = {}
_MEDIA_RECEIPTS_LOCK = Lock()
db = None  # Lazy database binding avoids storage/database import cycles.


def _receipt_database():
    global db
    if db is None:
        from database import db as database
        db = database
    return db


def _ensure_receipt_table() -> bool:
    try:
        database = _receipt_database()
        database.initialize()
        if getattr(database, "_use_pg", False):
            with database._conn(commit_on_success=False) as conn:
                database._fetchone(conn, "SELECT 1 FROM media_delete_receipts LIMIT 1", ())
            return True
        with database._conn() as conn:
            database._execute(conn, """
                CREATE TABLE IF NOT EXISTS media_delete_receipts (
                    subject_id TEXT NOT NULL,
                    object_key TEXT NOT NULL,
                    generation TEXT NOT NULL,
                    status TEXT NOT NULL,
                    object_status TEXT NOT NULL,
                    cdn_status TEXT NOT NULL,
                    error TEXT,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (subject_id, object_key, generation)
                )
            """, ())
        return True
    except Exception:
        return False


def _durable_receipt(key: tuple[str, str, str]) -> dict | None:
    if not _ensure_receipt_table():
        return None
    database = _receipt_database()
    try:
        with database._conn(commit_on_success=False) as conn:
            row = database._fetchone(
                conn,
                "SELECT subject_id, object_key, generation, status, object_status, cdn_status, error FROM media_delete_receipts WHERE subject_id = " + database._ph + " AND object_key = " + database._ph + " AND generation = " + database._ph,
                key,
            )
        return database._row_to_dict(row) if row else None
    except Exception:
        return None


def _write_durable_receipt(receipt: dict) -> None:
    if not _ensure_receipt_table():
        return
    database = _receipt_database()
    values = (
        receipt["subject_id"], receipt["object_key"], receipt["generation"],
        receipt["status"], receipt["object_status"], receipt["cdn_status"],
        receipt.get("error"), datetime.now(timezone.utc).isoformat(),
    )
    try:
        with database._conn() as conn:
            ph = database._ph
            database._execute(conn, f"""
                INSERT INTO media_delete_receipts
                    (subject_id, object_key, generation, status, object_status, cdn_status, error, updated_at)
                VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})
                ON CONFLICT (subject_id, object_key, generation) DO UPDATE SET
                    status = excluded.status, object_status = excluded.object_status,
                    cdn_status = excluded.cdn_status, error = excluded.error,
                    updated_at = excluded.updated_at
            """, values)
    except Exception:
        logger.warning("Failed to persist media deletion receipt", exc_info=True)


def _delete_media_object(storage, receipt: dict, object_key: str) -> None:
    if receipt.get("object_status") in {"deleted", "already_absent"}:
        return
    try:
        storage.delete(object_key)
        receipt["object_status"] = "deleted"
    except FileNotFoundError:
        receipt["object_status"] = "already_absent"
    except Exception as exc:
        receipt["object_status"] = "failed"
        receipt["error"] = type(exc).__name__


def _delete_media_cdn(receipt: dict, object_key: str, cdn_purge) -> None:
    if cdn_purge is None:
        receipt["cdn_status"] = "unavailable"
        return
    if receipt.get("cdn_status") in {"deleted", "already_absent"}:
        return
    try:
        cdn_purge(object_key)
        receipt["cdn_status"] = "deleted"
    except FileNotFoundError:
        receipt["cdn_status"] = "already_absent"
    except Exception as exc:
        receipt["cdn_status"] = "failed"
        receipt["error"] = type(exc).__name__


def _terminal_media_receipt_status(receipt: dict) -> str:
    failed = [
        value for value in (receipt.get("object_status"), receipt.get("cdn_status"))
        if value == "failed"
    ]
    if failed or receipt.get("cdn_status") == "unavailable":
        return "failed"
    if receipt.get("object_status") == "deleted" or receipt.get("cdn_status") == "deleted":
        return "deleted"
    return "already_absent"


def _slugify(s: str) -> str:
    s = (s or "img").lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:48] or "img"


def sniff_image_type(data: bytes) -> str | None:
    """Nhận dạng ảnh raster qua magic-byte (KHÔNG tin Content-Type client gửi).
    Trả MIME nếu là JPEG/PNG/GIF/WebP/AVIF; None nếu không phải (vd SVG, HTML, polyglot)."""
    if not data or len(data) < 12:
        return None
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    # AVIF/HEIF: hộp 'ftyp' với brand avif/avis/mif1
    if data[4:8] == b"ftyp" and data[8:12] in (b"avif", b"avis", b"mif1"):
        return "image/avif"
    return None


# Trần điểm-ảnh chống decompression-bomb (ảnh nhỏ-byte nhưng giải nén khổng lồ → DoS).
MAX_IMAGE_PIXELS = 40_000_000  # ~40MP, đủ cho ảnh máy ảnh thật


def _to_webp(data: bytes, max_w: int) -> bytes:
    """Re-encode to WebP at <= max_w (strips EXIF, honours orientation).
    Raise ValueError nếu dữ liệu không phải ảnh hợp lệ / là bom giải-nén."""
    from PIL import Image, ImageOps

    Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS  # PIL raise DecompressionBombError khi vượt
    try:
        img = Image.open(io.BytesIO(data))
        img.load()  # buộc giải mã ngay để bắt lỗi/bom sớm (Image.open vốn lazy)
    except Exception as e:  # UnidentifiedImageError, DecompressionBombError, truncated...
        raise ValueError("File ảnh không hợp lệ hoặc đã hỏng") from e
    img = ImageOps.exif_transpose(img)  # apply rotation, then EXIF is dropped on save
    has_alpha = "A" in img.getbands()
    img = img.convert("RGBA" if has_alpha else "RGB")
    if img.width > max_w:
        h = round(img.height * max_w / img.width)
        img = img.resize((max_w, h), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="WEBP", quality=WEBP_QUALITY, method=6)
    return out.getvalue()


class Storage:
    def __init__(self):
        self.backend = _BACKEND
        self.use_s3 = _BACKEND in ("r2", "s3")
        if self.backend == "local":
            LOCAL_MEDIA_DIR.mkdir(parents=True, exist_ok=True)

    # Magic-byte sniff (truy cập qua instance: storage.sniff_image_type(data))
    sniff_image_type = staticmethod(sniff_image_type)

    # ── low-level put ──────────────────────────────────────────────────────
    def _put(self, data: bytes, key: str, content_type: str) -> str:
        if self.use_s3:
            extra = {"ContentType": content_type, "CacheControl": "public, max-age=31536000, immutable"}
            if self.backend == "s3":
                extra["ACL"] = "public-read"
            _s3.upload_fileobj(io.BytesIO(data), _BUCKET, key, ExtraArgs=extra)
            logger.debug("Uploaded %s to %s/%s (%d bytes)", content_type, self.backend, key, len(data))
            return f"{_PUBLIC_BASE}/{key}"
        path = (LOCAL_MEDIA_DIR / key).resolve()
        if not path.is_relative_to(LOCAL_MEDIA_DIR.resolve()):
            raise ValueError("Invalid storage key")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        logger.debug("Saved local file %s (%d bytes)", path, len(data))
        return f"/media/{key}"

    # ── responsive set (cover/detail images) ───────────────────────────────
    def upload_image_set(self, data: bytes, folder: str = "entities",
                         slug: str = "img") -> dict:
        """Process to WebP at sm/md/lg widths, upload all, return {size: url}."""
        if len(data) > MAX_IMAGE_SIZE:
            raise ValueError(f"Ảnh quá lớn (tối đa {MAX_IMAGE_SIZE // 1024 // 1024}MB)")
        if ".." in folder or folder.startswith("/"):
            raise ValueError(f"Invalid folder path: {folder}")
        base = f"{_slugify(slug)}-{uuid.uuid4().hex[:8]}"
        urls = {}
        for size, width in WEBP_SIZES.items():
            try:
                webp = _to_webp(data, width)
                key = f"{folder}/{base}-{width}.webp"
                urls[size] = self._put(webp, key, "image/webp")
            except Exception as exc:
                # Preserve keys already written so a compensating saga can
                # remove partial provider state after a late upload failure.
                try:
                    exc.urls = dict(urls)
                except Exception:
                    pass
                raise
        return urls

    # ── single image (legacy: posts/reviews already WebP-encoded client side) ─
    async def upload_image(self, data: bytes, folder: str = "uploads",
                           content_type: str = "image/webp") -> str:
        if len(data) > MAX_IMAGE_SIZE:
            raise ValueError(f"File quá lớn (tối đa {MAX_IMAGE_SIZE // 1024 // 1024}MB)")
        if ".." in folder or folder.startswith("/"):
            raise ValueError(f"Invalid folder path: {folder}")
        if content_type not in ALLOWED_TYPES:
            raise ValueError(f"Định dạng không hỗ trợ: {content_type}")
        import asyncio
        def _sync_upload():
            webp = _to_webp(data, WEBP_SIZES["lg"])
            key = f"{folder}/{uuid.uuid4().hex[:12]}.webp"
            return self._put(webp, key, "image/webp")
        return await asyncio.to_thread(_sync_upload)

    def delete(self, key_or_url: str):
        if self.use_s3:
            key = key_or_url
            if key.startswith("http"):
                key = key.split(f"{_PUBLIC_BASE}/")[-1] if _PUBLIC_BASE in key else key.rsplit("/", 1)[-1]
            _s3.delete_object(Bucket=_BUCKET, Key=key)
            logger.debug("Deleted %s/%s", self.backend, key)
        else:
            path = (LOCAL_MEDIA_DIR / key_or_url.replace("/media/", "")).resolve()
            if not path.is_relative_to(LOCAL_MEDIA_DIR.resolve()):
                logger.warning("Path traversal attempt in storage.delete: %s", key_or_url[:100])
                return
            try:
                path.unlink()
                logger.debug("Deleted local file %s", path)
            except FileNotFoundError:
                pass

    def delete_with_receipt(
        self,
        subject_id: str,
        object_key: str,
        generation: str | int = "1",
        *,
        cdn_purge=None,
    ) -> dict:
        """Delete one object and its CDN URL exactly once.

        The receipt key is ``(subject_id, object_key, generation)``.  A retry
        returns the original receipt with ``already_absent`` and never repeats
        a provider call.
        """
        key = (str(subject_id), str(object_key), str(generation))
        with _MEDIA_RECEIPTS_LOCK:
            existing = _MEDIA_RECEIPTS.get(key) or _durable_receipt(key)
            if existing and existing.get("status") in {"deleted", "already_absent"}:
                # Preserve provider-level terminal proof on replay. The overall
                # status remains the historical terminal result for auditability.
                _MEDIA_RECEIPTS[key] = dict(existing)
                return dict(existing)
            # Serialize claim and provider calls. Failed receipts stay retryable;
            # successful object/CDN calls are independently skipped on retry.
            receipt = existing or {
                "subject_id": str(subject_id), "object_key": str(object_key),
                "generation": str(generation), "status": "claimed",
                "object_status": "claimed", "cdn_status": "claimed", "error": None,
            }
            receipt["status"] = "claimed"
            _MEDIA_RECEIPTS[key] = receipt
            _write_durable_receipt(receipt)
            _delete_media_object(self, receipt, str(object_key))
            _delete_media_cdn(receipt, str(object_key), cdn_purge)
            receipt["status"] = _terminal_media_receipt_status(receipt)
            receipt["object"] = {"status": receipt.get("object_status")}
            receipt["cdn"] = {"status": receipt.get("cdn_status")}
            _MEDIA_RECEIPTS[key] = dict(receipt)
            _write_durable_receipt(receipt)
            return dict(receipt)


def media_delete_receipt(subject_id: str, object_key: str, generation: str | int = "1") -> dict | None:
    """Return a previously recorded media deletion receipt."""
    with _MEDIA_RECEIPTS_LOCK:
        value = _MEDIA_RECEIPTS.get((str(subject_id), str(object_key), str(generation)))
        return dict(value) if value is not None else None


def delete_media_with_receipt(
    subject_id: str,
    object_key: str,
    generation: str | int = "1",
    *,
    cdn_purge=None,
) -> dict:
    """Module-level lifecycle adapter used by erasure workers and tests."""
    return storage.delete_with_receipt(
        subject_id, object_key, generation, cdn_purge=cdn_purge
    )


storage = Storage()
