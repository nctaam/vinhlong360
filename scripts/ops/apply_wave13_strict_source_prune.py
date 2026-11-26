#!/usr/bin/env python3
"""Wave 13: strict source-hygiene deep prune, itinerary/GT/redirect sync, and orphan image cleanup."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "agent"))

from entity_details import DETAIL_TABLES  # noqa: E402

DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
GT_PATH = REPO_ROOT / "outputs" / "ground-truth-9router-verification-2026-10-21.json"
REDIRECTS_PATH = REPO_ROOT / "web-nuxt" / "data" / "entity-redirects.json"
CONTEXTUAL_PATH = REPO_ROOT / "agent" / "data" / "contextual_texts.json"
ENTITY_IMG_DIR = REPO_ROOT / "web-nuxt" / "public" / "img" / "entities"
ORPHAN_ARCHIVE_DIR = REPO_ROOT / "scratch" / "archive" / "orphan-entity-images-wave13"

WEAK_DOMAINS: frozenset[str] = frozenset({
    "vinhlong360.vn",
    "facebook.com",
    "m.facebook.com",
    "viettopreview.vn",
    "bluepillow.co.uk",
    "foody.vn",
    "mytour.vn",
    "bazantravel.com",
    "mia.vn",
    "ivivu.com",
})

CORE_FLAGSHIP: frozenset[str] = frozenset({
    "ben-xe-mien-tay-hcm",
    "chua-ang",
    "chua-vam-ray",
    "van-thanh-mieu",
    "cho-noi-tra-on",
    "chua-tien-chau-tien-chau-tu",
    "bun-nuoc-leo-tra-vinh",
    "ca-tai-tuong-chien-xu",
    "banh-canh-bot-xat-ben-tre",
    "ca-loc-nuong-trui",
    "cu-lao-an-binh",
    "lang-nghe-gom-do-mang-thit",
    "lo-gach-mang-thit",
    "chua-hang-kompong-chray",
    "ao-ba-om",
    "le-chol-chhnam-thmay",
    "sen-dolta",
    "le-hoi-ok-om-bok",
    "bao-tang-ben-tre",
    "khu-du-lich-sinh-thai-sala",
    "bun-mam-vinh-long",
    "banh-tet-tra-cuon",
    "dua-sap-cau-ke",
    "buoi-nam-roi-binh-minh",
    "sau-rieng-ri6",
    "ho-truc-giang",
    "chua-phat-ngoc-xa-loi",
    "con-phung-con-ong-dao-dua",
    "con-chim",
    "cho-vinh-long",
    "cho-ben-tre",
    "cho-tra-vinh-cho-trung-tam-tra-vinh",
    "lau-tai-co",
    "vung-di-san-duong-dai-mang-thit-vuong-quoc-lo-gach",
    "mekong-riverside-homestay",
})

ITINERARY_REMAP: dict[str, str] = {
    "lang-keo-dua-mo-cay": "lang-nghe-san-xuat-chi-xo-dua-an-thanh",
    "mat-hoa-dua": "con-phung-con-ong-dao-dua",
    "cheo-xuong-rach-an-binh": "cu-lao-an-binh",
    "dap-xe-miet-vuon": "cu-lao-an-binh",
    "homestay-dua-ben-tre": "maison-du-pays-de-ben-tre",
    "homestay-bay-thoi": "homestay-ut-trinh",
    "cau-my-thuan": "chua-phat-ngoc-xa-loi",
    "nha-hang-noi-ben-tre": "bao-tang-ben-tre",
    "am-thuc-chay-hoa-sen-vinh-long": "van-thanh-mieu",
}

IMG_REF_RE = re.compile(r"/img/entities/([a-z0-9\-_]+)\.webp")


def _parse_json(raw: Any, default: Any) -> Any:
    if not raw:
        return default
    if isinstance(raw, type(default)):
        return raw
    try:
        return json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return default


def _extract_domain(url: str) -> str:
    host = (urlparse(url.strip()).hostname or "").lower()
    return host.removeprefix("www.")


def _has_strong_source(raw_src: Any) -> bool:
    for item in _parse_json(raw_src, []):
        url = item.get("url", "") if isinstance(item, dict) else (item if isinstance(item, str) else "")
        domain = _extract_domain(str(url))
        if domain and domain not in WEAK_DOMAINS:
            return True
    return False


def _has_contact(ent: dict[str, Any]) -> bool:
    attrs = _parse_json(ent.get("attributes"), {})
    phone = str(ent.get("phone") or attrs.get("phone") or "").strip()
    website = str(ent.get("website") or attrs.get("website") or "").strip()
    return bool(phone or website)


def _build_prune_map(entities: dict[str, dict[str, Any]], gt: dict[str, Any]) -> dict[str, str | None]:
    verified_ids = {item["entityId"] for item in gt.get("verifiedDossiers", []) if item.get("entityId")}
    protected = CORE_FLAGSHIP | verified_ids
    prune_map: dict[str, str | None] = {}
    for eid, ent in entities.items():
        if ent["type"] == "place" or eid in protected:
            continue
        if not _has_strong_source(ent.get("source")) and not _has_contact(ent):
            prune_map[eid] = ITINERARY_REMAP.get(eid)
    return prune_map


def _remap_single_stop(
    stop: dict[str, Any], target_id: str, target_ent: dict[str, Any], place_names: dict[str, str]
) -> dict[str, Any]:
    out = dict(stop)
    for key in ("entityId", "entity_id", "id"):
        if key in out:
            out[key] = target_id
    out["name"] = target_ent["name"]
    out["type"] = target_ent["type"]
    if target_ent.get("placeId"):
        out["placeId"] = target_ent["placeId"]
        out["place_name"] = place_names.get(target_ent["placeId"], out.get("place_name", ""))
    for field in ("area", "summary"):
        if target_ent.get(field):
            out[field] = target_ent[field]
    coords = _parse_json(target_ent.get("coordinates"), None)
    if coords is not None:
        out["coordinates"] = coords
    return out


def _rebuild_itinerary_stops(
    stops: list[dict[str, Any]],
    entities: dict[str, dict[str, Any]],
    prune_map: dict[str, str | None],
    surviving: set[str],
    place_names: dict[str, str],
) -> list[dict[str, Any]]:
    new_stops: list[dict[str, Any]] = []
    seen: set[str] = set()
    for st in stops:
        sid = st.get("entityId") or st.get("entity_id") or st.get("id")
        resolved = prune_map.get(sid, sid) if sid else None
        if not resolved or resolved not in surviving or resolved in seen:
            continue
        seen.add(resolved)
        updated = _remap_single_stop(st, resolved, entities[resolved], place_names) if sid in prune_map else st
        new_stops.append(updated)
    return new_stops


def _plan_itineraries(
    conn: sqlite3.Connection,
    entities: dict[str, dict[str, Any]],
    prune_map: dict[str, str | None],
    surviving: set[str],
) -> list[tuple[str, str]]:
    place_names = {eid: e["name"] for eid, e in entities.items() if e["type"] == "place"}
    updates: list[tuple[str, str]] = []
    for it in conn.execute("SELECT id, stops FROM itineraries").fetchall():
        stops = _parse_json(it["stops"], [])
        new_stops = _rebuild_itinerary_stops(stops, entities, prune_map, surviving, place_names)
        assert len(new_stops) >= 2, f"Itinerary {it['id']} fell below 2 stops ({len(new_stops)})"
        if new_stops != stops:
            updates.append((json.dumps(new_stops, ensure_ascii=False), it["id"]))
    return updates


def _assert_connected(surviving: set[str], edges: set[tuple[str, str, str]]) -> None:
    adj: dict[str, set[str]] = defaultdict(set)
    for u, v, _ in edges:
        adj[u].add(v)
        adj[v].add(u)
    start = next(iter(surviving))
    visited = {start}
    q = deque([start])
    while q:
        for nb in adj[q.popleft()]:
            if nb not in visited:
                visited.add(nb)
                q.append(nb)
    assert len(visited) == len(surviving), f"Disconnected graph: {len(visited)}/{len(surviving)}"


def _plan_relationships(
    conn: sqlite3.Connection, entities: dict[str, dict[str, Any]], surviving: set[str]
) -> list[tuple[str, str, str]]:
    rels = conn.execute("SELECT from_id, to_id, type FROM relationships").fetchall()
    kept = {(r["from_id"], r["to_id"], r["type"]) for r in rels if r["from_id"] in surviving and r["to_id"] in surviving}
    for eid in surviving:
        ent = entities[eid]
        target = ent.get("parentId") if ent["type"] == "place" else ent.get("placeId")
        if target and target != eid and target in surviving:
            kept.add((eid, target, "located_in"))
    _assert_connected(surviving, kept)
    return sorted(kept)


def _sync_ground_truth(gt: dict[str, Any], surviving: set[str], apply: bool) -> dict[str, int]:
    synced = json.loads(json.dumps(gt))
    for key in ("ruralPlaceIdCorrections", "mistypedEntities", "truncatedSummaryFixes"):
        synced[key] = [item for item in synced.get(key, []) if item.get("entityId") in surviving]
    assert len(synced.get("verifiedDossiers", [])) == 18, "verifiedDossiers must remain 18"
    assert len(synced.get("placeSelfIdFixes", [])) == 37, "placeSelfIdFixes must remain 37"
    if apply:
        GT_PATH.write_text(json.dumps(synced, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "verifiedDossiers": len(synced["verifiedDossiers"]),
        "ruralPlaceIdCorrections": len(synced["ruralPlaceIdCorrections"]),
        "mistypedEntities": len(synced["mistypedEntities"]),
        "truncatedSummaryFixes": len(synced["truncatedSummaryFixes"]),
        "placeSelfIdFixes": len(synced["placeSelfIdFixes"]),
    }


def _clean_stale_redirects(surviving: set[str], apply: bool) -> tuple[int, int]:
    existing = json.loads(REDIRECTS_PATH.read_text(encoding="utf-8"))
    cleaned = {k: v for k, v in existing.items() if v in surviving and k not in surviving and v != k}
    for src, dst in cleaned.items():
        assert dst in surviving and src not in surviving and dst not in cleaned, f"Invalid redirect {src}->{dst}"
    assert len(cleaned) >= 115, f"Redirect count dropped below 115: {len(cleaned)}"
    if apply:
        REDIRECTS_PATH.write_text(json.dumps(dict(sorted(cleaned.items())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(existing), len(cleaned)


def _clean_contextual_texts(pruned_ids: set[str], apply: bool) -> int:
    data = json.loads(CONTEXTUAL_PATH.read_text(encoding="utf-8"))
    texts = data.get("texts") or {}
    removed = [eid for eid in pruned_ids if eid in texts]
    if apply and removed:
        for eid in removed:
            texts.pop(eid, None)
        data["count"] = len(texts)
        CONTEXTUAL_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(removed)


def _collect_static_image_refs() -> set[str]:
    refs: set[str] = set()
    scan_dirs = (
        "web-nuxt/pages",
        "web-nuxt/components",
        "web-nuxt/utils",
        "web-nuxt/composables",
        "web-nuxt/server",
        "web-nuxt/tests",
        "config",
        "docs/standards",
    )
    for rel in scan_dirs:
        base = REPO_ROOT / rel
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.suffix in {".vue", ".ts", ".js", ".mjs", ".json", ".css", ".md"}:
                refs.update(IMG_REF_RE.findall(p.read_text(encoding="utf-8", errors="ignore")))
    return refs


def _collect_entity_image_refs(entities: dict[str, dict[str, Any]], surviving: set[str]) -> set[str]:
    refs: set[str] = set()
    for eid in surviving:
        ent = entities[eid]
        for key in ("image", "gallery", "media"):
            val = ent.get(key)
            if val:
                refs.update(IMG_REF_RE.findall(str(val)))
    return refs


def _count_missing_surviving_images(entities: dict[str, dict[str, Any]], surviving: set[str]) -> int:
    missing = 0
    for eid in surviving:
        ent = entities[eid]
        if ent["type"] == "place":
            continue
        img = str(ent.get("image") or "")
        match = IMG_REF_RE.search(img)
        if match and not (ENTITY_IMG_DIR / f"{match.group(1)}.webp").exists():
            missing += 1
    return missing


def _clean_orphan_images(entities: dict[str, dict[str, Any]], surviving: set[str], apply: bool) -> tuple[int, float]:
    kept_stems = surviving | _collect_static_image_refs() | _collect_entity_image_refs(entities, surviving)
    orphans = [p for p in ENTITY_IMG_DIR.glob("*.webp") if p.stem not in kept_stems]
    mb = sum(p.stat().st_size for p in orphans) / (1024 * 1024)
    if apply and orphans:
        ORPHAN_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
        for p in orphans:
            shutil.copy2(p, ORPHAN_ARCHIVE_DIR / p.name)
            p.unlink()
    return len(orphans), round(mb, 2)


def _apply_sqlite(
    conn: sqlite3.Connection,
    itin_updates: list[tuple[str, str]],
    rel_rows: list[tuple[str, str, str]],
    pruned_ids: set[str],
) -> None:
    removed = sorted(pruned_ids)
    ph = ",".join("?" for _ in removed)
    conn.execute("BEGIN IMMEDIATE")
    for stops_json, it_id in itin_updates:
        conn.execute("UPDATE itineraries SET stops = ? WHERE id = ?", (stops_json, it_id))
    conn.execute("DELETE FROM relationships")
    conn.executemany("INSERT OR IGNORE INTO relationships (from_id, to_id, type) VALUES (?, ?, ?)", rel_rows)
    for tbl in (*DETAIL_TABLES, "image_suggestions", "entity_snapshot_generation", "entity_changes"):
        conn.execute(f"DELETE FROM {tbl} WHERE entity_id IN ({ph})", removed)
    conn.execute(f"DELETE FROM reports WHERE target_type = 'entity' AND target_id IN ({ph})", removed)
    conn.execute(f"DELETE FROM entities WHERE id IN ({ph})", removed)
    conn.execute("INSERT INTO entities_fts(entities_fts) VALUES('rebuild')")
    conn.commit()
    conn.execute("VACUUM")
    conn.execute("ANALYZE")


def _count_rural_wards_zero(entities: dict[str, dict[str, Any]], surviving: set[str]) -> int:
    wards = {eid for eid in surviving if entities[eid]["type"] == "place" and entities[eid].get("parentId") == "vinh-long"}
    covered = {entities[eid].get("placeId") for eid in surviving if entities[eid]["type"] != "place"}
    return len(wards - covered)


def run_wave13(db_path: Path, apply: bool) -> dict[str, Any]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities").fetchall()}
        gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
        prune_map = _build_prune_map(entities, gt)
        pruned_ids = set(prune_map)
        surviving = set(entities) - pruned_ids

        itin_updates = _plan_itineraries(conn, entities, prune_map, surviving)
        rel_rows = _plan_relationships(conn, entities, surviving)
        gt_counts = _sync_ground_truth(gt, surviving, apply)
        redir_before, redir_after = _clean_stale_redirects(surviving, apply)
        ctx_removed = _clean_contextual_texts(pruned_ids, apply)
        orphan_imgs, orphan_mb = _clean_orphan_images(entities, surviving, apply)
        missing_imgs = _count_missing_surviving_images(entities, surviving)
        if apply:
            _apply_sqlite(conn, itin_updates, rel_rows, pruned_ids)

        return {
            "entities_before": len(entities),
            "entities_after": len(surviving),
            "non_places_after": sum(1 for eid in surviving if entities[eid]["type"] != "place"),
            "pruned_total": len(pruned_ids),
            "pruned_by_type": dict(Counter(entities[k]["type"] for k in pruned_ids).most_common()),
            "surviving_by_type": dict(Counter(entities[k]["type"] for k in surviving).most_common()),
            "wards_zero_non_place": _count_rural_wards_zero(entities, surviving),
            "itineraries_updated": len(itin_updates),
            "relationships_after": len(rel_rows),
            "gt_counts": gt_counts,
            "redirects_before_after": [redir_before, redir_after],
            "contextual_removed": ctx_removed,
            "orphan_images_archived": orphan_imgs,
            "orphan_images_mb": orphan_mb,
            "missing_surviving_images": missing_imgs,
        }
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Wave 13 strict source-hygiene deep prune.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--apply", action="store_true", help="Apply pruning cleanly to SQLite and synced assets.")
    args = parser.parse_args()
    stats = run_wave13(args.db, apply=args.apply)
    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"[{mode}] {json.dumps(stats, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
