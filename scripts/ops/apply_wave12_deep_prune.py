#!/usr/bin/env python3
"""Wave 12: deep prune duplicate/unverified entities, sync itineraries/GT/redirects, and archive orphan images."""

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

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "agent"))

from entity_details import DETAIL_TABLES  # noqa: E402

DB_PATH = REPO_ROOT / "agent" / "data" / "vinhlong360.db"
GT_PATH = REPO_ROOT / "outputs" / "ground-truth-9router-verification-2026-10-21.json"
REDIRECTS_PATH = REPO_ROOT / "web-nuxt" / "data" / "entity-redirects.json"
CONTEXTUAL_PATH = REPO_ROOT / "agent" / "data" / "contextual_texts.json"
BATCH_21_PATH = REPO_ROOT / "docs" / "standards" / "batch-21-media-truth.json"
ENTITY_IMG_DIR = REPO_ROOT / "web-nuxt" / "public" / "img" / "entities"
ORPHAN_ARCHIVE_DIR = REPO_ROOT / "scratch" / "archive" / "orphan-entity-images-wave12"

FLAGSHIP: frozenset[str] = frozenset({
    "ben-xe-mien-tay-hcm", "chua-ang", "chua-vam-ray", "van-thanh-mieu", "cho-noi-tra-on",
    "chua-tien-chau-tien-chau-tu", "bun-nuoc-leo-tra-vinh", "ca-tai-tuong-chien-xu",
    "banh-canh-bot-xat-ben-tre", "ca-loc-nuong-trui", "homestay-ut-trinh",
    "homestay-ut-trinh-con-tam-hiep", "mekong-riverside-homestay", "nha-dua-cocohome",
    "cu-lao-an-binh", "chua-shanghamangala-khmer-vung-liem", "lang-nghe-gom-do-mang-thit",
    "lo-gach-mang-thit", "tau-nha-hang-sai-gon-vinh-long", "nha-hang-noi-ben-tre",
    "forever-green-resort", "diamond-stars-ben-tre-hotel", "mekong-home",
    "ba-dong-beach-resort", "khu-du-lich-sinh-thai-deja-vu-huynh-kha",
    "chua-hang-kompong-chray", "ao-ba-om", "cheo-xuong-rach-an-binh", "dap-xe-miet-vuon",
    "le-chol-chhnam-thmay", "sen-dolta", "le-hoi-ok-om-bok", "lau-tai-co",
    "vung-di-san-duong-dai-mang-thit-vuong-quoc-lo-gach", "bao-tang-ben-tre",
    "khu-du-lich-sinh-thai-sala", "bun-mam-vinh-long", "banh-tet-tra-cuon",
    "dua-sap-cau-ke", "buoi-nam-roi-binh-minh", "sau-rieng-ri6",
    "saigon-vinh-long-hotel", "khach-san-cuu-long", "nha-hang-phuong-thuy",
    "ho-truc-giang", "chua-phat-ngoc-xa-loi", "con-phung-con-ong-dao-dua",
    "con-chim", "cho-vinh-long", "cho-ben-tre", "cho-tra-vinh-cho-trung-tam-tra-vinh",
    "che-buoi-vinh-long", "lau-mam-mien-tay", "tom-cang-xanh-nuong", "homestay-bay-thoi",
    "bun-nuoc-leo-huong-tra-tra-vinh", "bun-nuoc-leo-cay-sung-tra-vinh", "bun-suong-du-van-tra-vinh",
    "com-chay-thanh-dam-vinh-long", "banh-xeo-muoi-xinh-ben-tre", "nha-hang-ham-luong-ben-tre",
    "nha-hang-nam-son-ben-tre", "am-thuc-chay-hoa-sen-vinh-long",
})

DERIVATIVE_AND_DUPS: dict[str, str] = {
    "tham-lo-gach-mang-thit": "lo-gach-mang-thit",
    "lam-gom-mang-thit": "lang-nghe-gom-do-mang-thit",
    "lam-keo-dua-mo-cay": "lang-keo-dua-mo-cay",
    "hai-chom-chom-an-binh": "cu-lao-an-binh",
    "hoc-lam-banh-trang": "lang-nghe-banh-trang-nem-cu-lao-may",
    "tham-quan-vuon-cam-tra-on": "vung-cam-sanh-tra-on",
    "thu-hoach-dua-mo-cay": "lang-keo-dua-mo-cay",
    "lam-banh-dan-gian": "cu-lao-an-binh",
    "vuot-song-co-chien": "cu-lao-an-binh",
    "nuoc-cot-dua-ben-tre": "nuoc-cot-dua-va-san-pham-dua-ocop-beinco",
    "cho-dem-ben-tre": "cho-ben-tre",
    "banh-xeo-oc-gao-phu-da": "oc-gao-phu-da",
    "canh-chua-ca-linh-bong-so-dua": "canh-chua-ca-linh",
    "tau-hu-ky-my-hoa-chien-gion": "tau-hu-ky-my-hoa",
    "mut-dua-sap-cau-ke": "dua-sap-cau-ke",
}

LOCATION_LABEL_RE = re.compile(
    r"(?:\(chợ |chợ |gần chùa |đường |khu vực |bờ sông|gần cột cầu|Chùa Phật Học|Tịnh Xá|hàng góc)",
    re.IGNORECASE,
)
IMG_REF_RE = re.compile(r"/img/entities/([a-z0-9\-_]+)\.webp")
GENERAL_PRUNE_TYPES = frozenset({
    "attraction", "product", "dish", "nature", "craft_village", "history", "person",
})


def _parse_json(raw: Any, default: Any) -> Any:
    if not raw:
        return default
    if isinstance(raw, type(default)):
        return raw
    try:
        return json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return default


def _is_self_src(raw_src: Any) -> bool:
    srcs = _parse_json(raw_src, [])
    urls = [((s.get("url") or "").strip().rstrip("/")) for s in srcs if isinstance(s, dict)]
    urls = [u for u in urls if u]
    return (not urls) or all(u in ("https://vinhlong360.vn", "http://vinhlong360.vn") for u in urls)


def _iter_active_source_files() -> list[Path]:
    roots = (
        "web-nuxt/pages", "web-nuxt/components", "web-nuxt/utils",
        "web-nuxt/composables", "web-nuxt/server", "web-nuxt/tests",
        "agent", "tests",
    )
    skip = ("node_modules", "__pycache__", "fixtures", "contextual_texts.json", "agent/crawled")
    files: list[Path] = []
    for rel in roots:
        base = REPO_ROOT / rel
        if not base.exists():
            continue
        for p in base.rglob("*"):
            s = str(p).replace("\\", "/")
            if any(x in s for x in skip) or (rel == "tests" and p.suffix == ".ts"):
                continue
            if p.suffix in {".vue", ".ts", ".js", ".mjs", ".py"}:
                files.append(p)
    return files


def _collect_active_refs(entity_ids: set[str]) -> set[str]:
    refs: set[str] = set()
    for p in _iter_active_source_files():
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for eid in entity_ids:
            if f"'{eid}'" in txt or f'"{eid}"' in txt:
                refs.add(eid)
    return refs


def _select_top_cafes(non_places: list[dict[str, Any]], count: int = 5) -> set[str]:
    cafes = [e for e in non_places if e["type"] == "cafe"]
    ranked = sorted(
        cafes,
        key=lambda e: (
            not bool(LOCATION_LABEL_RE.search(e["name"])),
            bool(_parse_json(e.get("attributes"), {}).get("phone") or e.get("phone")),
            not _is_self_src(e.get("source")),
            e.get("confidence") or 0,
            len((e.get("description") or "").split()),
        ),
        reverse=True,
    )
    return {c["id"] for c in ranked[:count]}


def _has_external_evidence(e: dict[str, Any], attrs: dict[str, Any]) -> bool:
    has_phone = bool(attrs.get("phone") or e.get("phone"))
    has_web = bool(attrs.get("website") or e.get("website"))
    return (not _is_self_src(e.get("source"))) or has_phone or has_web


def _should_prune_restaurant(name: str, approx: bool, words: int, conf: float) -> bool:
    is_loc = bool(LOCATION_LABEL_RE.search(name))
    if not (is_loc or approx):
        return False
    return is_loc or words < 100 or conf < 0.91


def _should_prune_non_place(e: dict[str, Any]) -> bool:
    attrs = _parse_json(e.get("attributes"), {})
    if _has_external_evidence(e, attrs):
        return False
    approx = bool(attrs.get("coords_approximate"))
    words = len((e.get("description") or "").split())
    conf = e.get("confidence") or 0
    etype = e["type"]
    if etype == "cafe":
        return True
    if etype == "restaurant":
        return _should_prune_restaurant(e["name"], approx, words, conf)
    if etype in {"accommodation", "experience"}:
        return approx
    if etype in GENERAL_PRUNE_TYPES:
        return approx and (words < 85 or conf <= 0.84)
    return False


def _apply_ward_coverage_exemptions(
    non_places: list[dict[str, Any]], prune_map: dict[str, str | None]
) -> set[str]:
    by_ward: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for e in non_places:
        if e.get("placeId"):
            by_ward[e["placeId"]].append(e)
    exempted: set[str] = set()
    for members in by_ward.values():
        if any(m["id"] not in prune_map for m in members):
            continue
        best = max(
            members,
            key=lambda m: (
                m["type"] not in ("restaurant", "cafe", "accommodation"),
                m.get("confidence") or 0,
                len((m.get("description") or "").split()),
            ),
        )
        exempted.add(best["id"])
        prune_map.pop(best["id"], None)
    return exempted


def _load_batch21_ids() -> frozenset[str]:
    if not BATCH_21_PATH.exists():
        return frozenset()
    data = json.loads(BATCH_21_PATH.read_text(encoding="utf-8"))
    return frozenset(data.get("delete", []) + data.get("ai_generated", []) + data.get("generated_placeholder", []))


def _build_prune_map(
    entities: dict[str, dict[str, Any]], gt: dict[str, Any]
) -> tuple[dict[str, str | None], set[str]]:
    non_places = [e for e in entities.values() if e["type"] != "place"]
    verified_ids = {item["entityId"] for item in gt.get("verifiedDossiers", []) if item.get("entityId")}
    protected = (
        FLAGSHIP
        | verified_ids
        | _load_batch21_ids()
        | _collect_active_refs(set(entities))
        | _select_top_cafes(non_places)
    )

    prune_map: dict[str, str | None] = {}
    for src, dst in DERIVATIVE_AND_DUPS.items():
        if src in entities and dst in entities and src not in protected:
            prune_map[src] = dst

    for e in non_places:
        eid = e["id"]
        if eid not in prune_map and eid not in protected and _should_prune_non_place(e):
            prune_map[eid] = None

    exempted = _apply_ward_coverage_exemptions(non_places, prune_map)
    return prune_map, exempted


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
    if target_ent.get("area"):
        out["area"] = target_ent["area"]
    if target_ent.get("summary"):
        out["summary"] = target_ent["summary"]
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


def _plan_relationships(
    conn: sqlite3.Connection, entities: dict[str, dict[str, Any]], surviving: set[str]
) -> list[tuple[str, str, str]]:
    rels = conn.execute("SELECT from_id, to_id, type FROM relationships").fetchall()
    kept = {(r["from_id"], r["to_id"], r["type"]) for r in rels if r["from_id"] in surviving and r["to_id"] in surviving}
    for eid in surviving:
        ent = entities[eid]
        pid = ent.get("placeId")
        if ent["type"] != "place" and pid and pid in surviving:
            kept.add((eid, pid, "located_in"))
    _assert_connected(surviving, kept)
    return sorted(kept)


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
        "web-nuxt/pages", "web-nuxt/components", "web-nuxt/utils",
        "web-nuxt/composables", "web-nuxt/server", "web-nuxt/tests",
        "config", "docs/standards",
    )
    for rel in scan_dirs:
        base = REPO_ROOT / rel
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.suffix in {".vue", ".ts", ".js", ".mjs", ".json", ".css", ".md"}:
                refs.update(IMG_REF_RE.findall(p.read_text(encoding="utf-8", errors="ignore")))
    return refs


def _clean_orphan_images(surviving: set[str], apply: bool) -> tuple[int, float]:
    static_refs = _collect_static_image_refs()
    orphans = [p for p in ENTITY_IMG_DIR.glob("*.webp") if p.stem not in surviving and p.stem not in static_refs]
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


def run_wave12(db_path: Path, apply: bool) -> dict[str, Any]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        entities = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM entities").fetchall()}
        gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
        prune_map, ward_exempted = _build_prune_map(entities, gt)
        pruned_ids = set(prune_map)
        surviving = set(entities) - pruned_ids

        itin_updates = _plan_itineraries(conn, entities, prune_map, surviving)
        rel_rows = _plan_relationships(conn, entities, surviving)
        gt_counts = _sync_ground_truth(gt, surviving, apply)
        redir_before, redir_after = _clean_stale_redirects(surviving, apply)
        ctx_removed = _clean_contextual_texts(pruned_ids, apply)
        orphan_imgs, orphan_mb = _clean_orphan_images(surviving, apply)
        if apply:
            _apply_sqlite(conn, itin_updates, rel_rows, pruned_ids)

        return {
            "entities_before": len(entities),
            "entities_after": len(surviving),
            "pruned_total": len(pruned_ids),
            "pruned_by_type": dict(Counter(entities[k]["type"] for k in pruned_ids).most_common()),
            "ward_exempted": len(ward_exempted),
            "itineraries_updated": len(itin_updates),
            "relationships_after": len(rel_rows),
            "gt_counts": gt_counts,
            "redirects_before_after": [redir_before, redir_after],
            "contextual_removed": ctx_removed,
            "orphan_images_archived": orphan_imgs,
            "orphan_images_mb": orphan_mb,
        }
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Wave 12 deep prune of duplicate and unverified entities.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--apply", action="store_true", help="Apply pruning cleanly to SQLite and synced assets.")
    args = parser.parse_args()
    stats = run_wave12(args.db, apply=args.apply)
    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"[{mode}] {json.dumps(stats, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
