"""
saved.py — Saved entities (favorites) synced to the user account (P1).

Lets a logged-in user's saved places follow them across devices. Entity ids
are slugs (TEXT). A lightweight `snapshot` (name/type/image…) is stored so a new
device can render saved cards without fetching each entity. Postgres-only
(UGC parity); returns 503 on SQLite dev, like the rest of the social layer.
"""

import asyncio
import json
import logging
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from api_schemas import GalleryImageDescriptor

from auth_middleware import require_csrf, require_pg as _require_pg, require_user, validate_path_id
from database import db
from ratelimit import check_rate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/saved", tags=["saved"], dependencies=[Depends(_require_pg)])

MAX_SAVED = 2000


class SavedItem(BaseModel):
    id: str = Field(max_length=200)
    name: Optional[str] = Field(None, max_length=300)
    type: Optional[str] = Field(None, max_length=50)
    kind: Optional[str] = Field("entity", max_length=20)
    place_name: Optional[str] = Field(None, max_length=300)
    place_area: Optional[str] = Field(None, max_length=100)
    summary: Optional[str] = Field(None, max_length=1000)
    image: Optional[str] = Field(None, max_length=500)
    image_descriptor: Optional[GalleryImageDescriptor] = None
    descriptor_revision: Optional[Literal["ai-disclosure-v1"]] = None


class MergeBody(BaseModel):
    items: list[SavedItem] = Field(default_factory=list, max_length=500)


def _snapshot(item: SavedItem) -> dict:
    snap = item.model_dump(exclude={"id"}, exclude_none=True)
    if item.image_descriptor is not None:
        # Descriptor null fields are part of the strict frontend parser contract.
        snap["image_descriptor"] = item.image_descriptor.model_dump()
    return snap


def _entity_is_public(conn, entity_id: str) -> bool:
    ph = db._ph
    row = db._fetchone(conn, f"""
        SELECT 1 FROM entities
        WHERE id = {ph}
          AND COALESCE(status, '') NOT IN ('provisional', 'archived', 'deleted')
          AND (verified IS NULL OR verified != 0)
    """, (entity_id,))
    return bool(row)


def _row_item(row) -> dict:
    d = db._row_to_dict(row)
    snap = d.get("snapshot") or {}
    if isinstance(snap, str):
        try:
            snap = json.loads(snap)
        except (json.JSONDecodeError, TypeError):
            logger.warning("Corrupted snapshot JSON for entity %s", d.get("entity_id"))
            snap = {}
    if not isinstance(snap, dict):
        snap = {}
    kind = str(snap.get("kind") or snap.get("type") or "entity").lower()
    if str(d.get("entity_id") or "").startswith("itinerary-"):
        kind = "itinerary"
    return {"id": d["entity_id"], **snap, "kind": kind, "savedAt": str(d.get("created_at") or "")}


def _list(conn, uid: str) -> list[dict]:
    ph = db._ph
    rows = db._fetchall(conn, f"""
        SELECT entity_id, snapshot, created_at FROM saved_entities
        WHERE user_id = {ph}::uuid ORDER BY created_at DESC LIMIT 2000
    """, (uid,))
    return [_row_item(r) for r in rows]


def _fetch_public_entity_ids(conn, entity_ids: list[str]) -> set[str]:
    unique_ids = list({eid for eid in entity_ids if eid})
    if not unique_ids:
        return set()
    ph = db._ph
    placeholders = ", ".join(ph for _ in unique_ids)
    rows = db._fetchall(conn, f"""
        SELECT id FROM entities
        WHERE id IN ({placeholders})
          AND COALESCE(status, '') NOT IN ('provisional', 'archived', 'deleted')
          AND (verified IS NULL OR verified != 0)
    """, tuple(unique_ids))
    return {str(dict(r).get("id")) for r in rows if dict(r).get("id")}


def _upsert(
    conn,
    uid: str,
    item: SavedItem,
    *,
    skip_missing: bool = False,
    public_ids: set[str] | None = None,
) -> bool:
    ph = db._ph
    item.id = validate_path_id(item.id, "entity_id")
    item_kind = (item.kind or ("itinerary" if item.type == "itinerary" else "entity")).strip().lower()
    if item_kind not in {"entity", "itinerary"}:
        item_kind = "entity"
    item.kind = item_kind
    is_public = (
        (item.id in public_ids if public_ids is not None else _entity_is_public(conn, item.id))
        if item_kind == "entity"
        else True
    )
    if not is_public:
        if skip_missing:
            return False
        raise HTTPException(404, "Äá»‹a Ä‘iá»ƒm khÃ´ng tá»“n táº¡i hoáº·c chÆ°a cÃ´ng khai")
    snap = _snapshot(item)
    db._execute(conn, f"""
        INSERT INTO saved_entities (user_id, entity_id, snapshot)
        VALUES ({ph}::uuid, {ph}, {ph}::jsonb)
        ON CONFLICT (user_id, entity_id) DO UPDATE SET snapshot = EXCLUDED.snapshot
    """, (uid, item.id, json.dumps(snap, ensure_ascii=False)))
    return True


@router.get("",
            summary="List saved entities",
            description="Returns all entities saved by the authenticated user, ordered by most recently saved. Each item includes a snapshot with name, type, and image.")
async def list_saved(user=Depends(require_user)):
    """Trả về danh sách entity đã lưu của người dùng đăng nhập, mới nhất trước, tối đa 2000 mục.

    Mỗi mục gồm `id`, các trường trong snapshot đã lưu, `savedAt` và `kind` suy từ snapshot
    (id có tiền tố `itinerary-` luôn cho kind `itinerary`).
    """
    def _query():
        with db._conn() as conn:
            return {"items": _list(conn, str(user["id"]))}
    return await asyncio.to_thread(_query)


@router.post("", status_code=201,
             summary="Save an entity",
             description="Adds an entity to the user's saved list with a snapshot for offline display. Upserts on conflict. Limited to 2000 saved entities per user.")
async def add_saved(item: SavedItem, user=Depends(require_user), _csrf=Depends(require_csrf)):
    """Lưu một entity vào danh sách của người dùng; nếu đã lưu thì ghi đè snapshot (upsert).

    Giới hạn 60 lượt/300 giây trên khoá `saved:<user_id>` — DÙNG CHUNG với
    `DELETE /api/saved/{id}`, nên lưu và bỏ-lưu ăn chung một hạn mức. Đã lưu đủ 2000 mục
    → 400. Với kind `entity`, id không có trong bảng entities hoặc đang
    `provisional`/`verified = 0` → 404. Trả `{"saved": true}` với HTTP 201.
    """
    check_rate(f"saved:{user['id']}", 60, 300, "Thao tác lưu quá nhanh. Vui lòng thử lại sau.")
    def _query():
        with db._conn() as conn:
            ph = db._ph
            uid = str(user["id"])
            db._execute(conn, f"SELECT pg_advisory_xact_lock(hashtext({ph}))", (f"saved:{uid}",))
            cnt = db._fetchone(conn, f"SELECT COUNT(*) c FROM saved_entities WHERE user_id = {ph}::uuid",
                               (uid,))
            if cnt and int(db._row_to_dict(cnt)["c"]) >= MAX_SAVED:
                raise HTTPException(400, f"Tối đa {MAX_SAVED} địa điểm đã lưu. Hãy xoá bớt.")
            _upsert(conn, uid, item)
    await asyncio.to_thread(_query)
    return {"saved": True}


@router.delete("/{entity_id}",
               summary="Remove a saved entity",
               description="Removes an entity from the user's saved list by entity ID. Returns {saved: false} on success.")
async def remove_saved(entity_id: str, user=Depends(require_user), _csrf=Depends(require_csrf)):
    """Xoá một entity khỏi danh sách đã lưu của người dùng theo `entity_id`.

    `entity_id` phải qua validate_path_id (400 nếu sai định dạng); giới hạn 60 lượt/300 giây.
    Luôn trả `{"saved": false}`, kể cả khi không có dòng nào bị xoá.
    """
    entity_id = validate_path_id(entity_id, "entity_id")
    check_rate(f"saved:{user['id']}", 60, 300, "Thao tác lưu quá nhanh. Vui lòng thử lại sau.")
    def _query():
        ph = db._ph
        with db._conn() as conn:
            db._execute(conn, f"""
                DELETE FROM saved_entities WHERE user_id = {ph}::uuid AND entity_id = {ph}
            """, (str(user["id"]), entity_id))
    await asyncio.to_thread(_query)
    return {"saved": False}


@router.post("/merge",
             summary="Merge saved entities from device",
             description="Merges locally saved entities into the server list for cross-device sync. Trims oldest entries if the total exceeds 2000. Returns the full merged list.")
async def merge_saved(body: MergeBody, user=Depends(require_user), _csrf=Depends(require_csrf)):
    """Gộp danh sách lưu từ thiết bị vào tài khoản, rồi trả về toàn bộ danh sách sau khi gộp.

    Body quá 500 mục bị Pydantic chặn ở tầng validation (422), KHÔNG phải cắt bớt lặng lẽ.
    Mục kind `entity` trỏ tới entity không tồn tại/chưa công khai bị bỏ qua thay vì báo lỗi.
    Tổng vượt 2000 thì xoá bớt các mục `created_at` cũ nhất. Giới hạn 10 lượt/300 giây.
    """
    check_rate(f"saved-merge:{user['id']}", 10, 300, "Đồng bộ quá nhanh. Vui lòng thử lại sau.")
    uid = str(user["id"])
    items = [it for it in (body.items or [])[:500] if it.id]
    for it in items:
        it.id = validate_path_id(it.id, "entity_id")
    def _query():
        with db._conn() as conn:
            ph = db._ph
            db._execute(conn, f"SELECT pg_advisory_xact_lock(hashtext({ph}))", (f"saved:{uid}",))
            public_ids = _fetch_public_entity_ids(conn, list({it.id for it in items}))
            for it in items:
                _upsert(conn, uid, it, skip_missing=True, public_ids=public_ids)
            cnt_row = db._fetchone(conn, f"SELECT COUNT(*) c FROM saved_entities WHERE user_id = {ph}::uuid", (uid,))
            total = int(db._row_to_dict(cnt_row)["c"]) if cnt_row else 0
            if total > MAX_SAVED:
                db._execute(conn, f"""
                    DELETE FROM saved_entities WHERE (user_id, entity_id) IN (
                        SELECT user_id, entity_id FROM saved_entities
                        WHERE user_id = {ph}::uuid
                        ORDER BY created_at ASC
                        LIMIT {ph}
                    )
                """, (uid, total - MAX_SAVED))
            return {"items": _list(conn, uid)}
    return await asyncio.to_thread(_query)
