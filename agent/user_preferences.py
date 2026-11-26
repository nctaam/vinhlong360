"""Preference normalization and persistence boundary for identity personalization."""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any, TypedDict
from uuid import uuid4

from database import db
from location_resolver import (
    MAX_REGION_ID_LENGTH,
    MAX_REGION_LABEL_LENGTH,
    LocationResolution,
    contains_raw_location_value,
    is_normalized_region_id,
    is_normalized_region_label,
)
if __package__:
    from .province_config import load_province_config
else:
    from province_config import load_province_config

_PROVINCE = load_province_config()


REGION_SCOPES = frozenset({"ward", "district", "province", "all", "unknown"})
LOCATION_SOURCES = frozenset({"manual", "gps", "ip", "default"})
LOCATION_ACCURACIES = frozenset({"ward", "district", "province", "unknown"})
LOCATION_CONSENT_STATES = frozenset({"unknown", "granted", "denied", "off", "expired"})
CONSENT_TYPES = frozenset({"location", "personalization"})
CONSENT_EVENT_STATES = frozenset({"granted", "denied", "off", "expired"})

MAX_INTERESTS = 12
MAX_INTEREST_LENGTH = 64
MAX_CONSENT_VERSION_LENGTH = 64
MAX_RECOMMENDATION_RESET_AT_LENGTH = 64
MAX_PREFERENCE_REVISION = 9_007_199_254_740_991
LOCATION_PROVENANCE_RESOLVER_V2 = "resolver-v2"

_SOURCE_PRIORITY = {"default": 0, "ip": 1, "gps": 2, "manual": 3}
_REGION_FIELDS = frozenset(
    {"region_id", "region_label", "region_scope", "location_source", "location_accuracy"}
)
_CANONICAL_REGION_ID = _PROVINCE.canonical_region_id
_CANONICAL_REGION_LABEL = _PROVINCE.province_name
_LEGACY_CURRENT_PROVINCES = _PROVINCE.legacy_region_ids
_LEGACY_MANUAL_REGION_LABELS = _PROVINCE.legacy_region_labels

_CANONICAL_MANUAL_REGIONS = {
    _CANONICAL_REGION_ID: {
        "region_id": _CANONICAL_REGION_ID,
        "region_label": _CANONICAL_REGION_LABEL,
        "region_scope": "province",
        "location_source": "manual",
        "location_accuracy": "province",
    },
    **{
        rid: {
            "region_id": rid,
            "region_label": label,
            "region_scope": "province",
            "location_source": "manual",
            "location_accuracy": "province",
        }
        for rid, label in _LEGACY_MANUAL_REGION_LABELS.items()
    },
    None: {
        "region_id": None,
        "region_label": None,
        "region_scope": "all",
        "location_source": "manual",
        "location_accuracy": "unknown",
    },
}


def _normalize_legacy_current_province(fields: dict[str, Any]) -> dict[str, Any]:
    """Collapse former province identifiers at the current-scope boundary."""
    if fields.get("region_id") not in _LEGACY_CURRENT_PROVINCES:
        return fields
    fields.update(
        {
            "region_id": _CANONICAL_REGION_ID,
            "region_label": _CANONICAL_REGION_LABEL,
            "region_scope": "province",
        }
    )
    return fields


def _is_legacy_manual_region_snapshot(fields: Mapping[str, Any]) -> bool:
    region_id = fields.get("region_id")
    return (
        region_id in _LEGACY_MANUAL_REGION_LABELS
        and fields.get("region_label") == _LEGACY_MANUAL_REGION_LABELS[region_id]
        and fields.get("region_scope") == "province"
        and fields.get("location_source") == "manual"
        and fields.get("location_accuracy") == "province"
        and fields.get("location_provenance_version") is None
    )
_PUBLIC_SNAPSHOT_FIELDS = (
    "region_id",
    "region_label",
    "region_scope",
    "location_source",
    "location_accuracy",
    "location_consent_state",
    "location_enabled",
    "personalization_enabled",
    "explicit_interests",
    "recommendation_reset_at",
    "consent_version",
    "location_reconfirm_required",
    "revision",
)
_PERSISTED_FIELDS = (*_PUBLIC_SNAPSHOT_FIELDS, "location_provenance_version")
_PREFERENCE_COLUMNS_SQL = ", ".join(_PERSISTED_FIELDS)
_PATCH_FIELDS = frozenset(
    field
    for field in _PUBLIC_SNAPSHOT_FIELDS
    if field not in {"location_reconfirm_required"}
)


class PreferenceSnapshot(TypedDict):
    region_id: str | None
    region_label: str | None
    region_scope: str
    location_source: str
    location_accuracy: str
    location_consent_state: str
    location_enabled: bool
    personalization_enabled: bool
    explicit_interests: list[str]
    recommendation_reset_at: datetime | str | None
    consent_version: str | None
    location_reconfirm_required: bool
    revision: int


class PersistedPreferenceSnapshot(PreferenceSnapshot):
    location_provenance_version: str | None


class PreferencePatch(TypedDict, total=False):
    region_id: str | None
    region_label: str | None
    region_scope: str
    location_source: str
    location_accuracy: str
    location_consent_state: str
    location_enabled: bool
    personalization_enabled: bool
    explicit_interests: list[str]
    recommendation_reset_at: datetime | str | None
    consent_version: str | None
    revision: int


class PreferenceConsentEntry(TypedDict):
    consent_type: str
    state: str
    version: str
    created_at: datetime | str


class PreferenceError(ValueError):
    """Base error for invalid or conflicting preference mutations."""


class PreferenceValidationError(PreferenceError):
    """Raised when preference input is outside the bounded contract."""


class PreferenceRevisionConflict(PreferenceError):
    """Raised when optimistic preference revision does not match current state."""

    def __init__(self, expected_revision: int, current_revision: int):
        self.expected_revision = expected_revision
        self.current_revision = current_revision
        super().__init__(
            f"Preference revision conflict: expected {expected_revision}, current {current_revision}"
        )


def _default_persisted_snapshot() -> PersistedPreferenceSnapshot:
    return {
        "region_id": None,
        "region_label": None,
        "region_scope": "unknown",
        "location_source": "default",
        "location_accuracy": "unknown",
        "location_consent_state": "unknown",
        "location_enabled": False,
        "personalization_enabled": False,
        "explicit_interests": [],
        "recommendation_reset_at": None,
        "consent_version": None,
        "location_reconfirm_required": False,
        "revision": 0,
        "location_provenance_version": None,
    }


def _default_snapshot() -> PreferenceSnapshot:
    return _public_snapshot(_default_persisted_snapshot())


def _public_snapshot(snapshot: Mapping[str, Any]) -> PreferenceSnapshot:
    return {field: snapshot[field] for field in _PUBLIC_SNAPSHOT_FIELDS}


def _bounded_optional_text(value: Any, field: str, maximum: int) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise PreferenceValidationError(f"{field} must be text or null")
    normalized = value.strip()
    if not normalized:
        return None
    if len(normalized) > maximum:
        raise PreferenceValidationError(f"{field} exceeds {maximum} characters")
    return normalized


def _enum_value(value: Any, field: str, allowed: frozenset[str]) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise PreferenceValidationError(f"Unknown {field}: {value!r}")
    return value


def _boolean_value(value: Any, field: str) -> bool:
    if not isinstance(value, bool):
        raise PreferenceValidationError(f"{field} must be a boolean")
    return value


def _revision_value(value: Any) -> int:
    if isinstance(value, bool):
        raise PreferenceValidationError("revision must be a non-negative integer")
    try:
        revision = int(value)
    except (TypeError, ValueError) as exc:
        raise PreferenceValidationError("revision must be a non-negative integer") from exc
    if isinstance(value, float) and not value.is_integer():
        raise PreferenceValidationError("revision must be a non-negative integer")
    if isinstance(value, str) and str(revision) != value.strip():
        raise PreferenceValidationError("revision must be a non-negative integer")
    if revision < 0 or revision > MAX_PREFERENCE_REVISION:
        raise PreferenceValidationError("revision must be a non-negative integer")
    return revision


def _normalize_interests(value: Any) -> list[str]:
    if not isinstance(value, (list, tuple)):
        raise PreferenceValidationError("explicit_interests must be an array")
    normalized: list[str] = []
    seen: set[str] = set()
    for raw in value:
        if not isinstance(raw, str):
            raise PreferenceValidationError("explicit_interests must contain only text labels")
        label = raw.strip()
        if not label or len(label) > MAX_INTEREST_LENGTH or label in seen:
            continue
        seen.add(label)
        normalized.append(label)
        if len(normalized) == MAX_INTERESTS:
            break
    return normalized


def parse_utc_timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        if len(value) > MAX_RECOMMENDATION_RESET_AT_LENGTH:
            raise PreferenceValidationError("Invalid UTC timestamp")
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise PreferenceValidationError("Invalid UTC timestamp") from exc
    else:
        raise PreferenceValidationError("Invalid UTC timestamp")
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


_REGION_TEXT_LIMITS = {
    "region_id": MAX_REGION_ID_LENGTH,
    "region_label": MAX_REGION_LABEL_LENGTH,
}
_PATCH_ENUM_DOMAINS = {
    "region_scope": REGION_SCOPES,
    "location_source": LOCATION_SOURCES,
    "location_accuracy": LOCATION_ACCURACIES,
    "location_consent_state": LOCATION_CONSENT_STATES,
}


def _normalized_patch_value(field: str, value: Any) -> Any:
    if field in _REGION_TEXT_LIMITS:
        text = _bounded_optional_text(value, field, _REGION_TEXT_LIMITS[field])
        if contains_raw_location_value(text):
            raise PreferenceValidationError("Invalid region value")
        return text
    if field in _PATCH_ENUM_DOMAINS:
        return _enum_value(value, field, _PATCH_ENUM_DOMAINS[field])
    if field in {"location_enabled", "personalization_enabled"}:
        return _boolean_value(value, field)
    if field == "explicit_interests":
        return _normalize_interests(value)
    if field == "recommendation_reset_at":
        return None if value is None else parse_utc_timestamp(value)
    if field == "consent_version":
        return _bounded_optional_text(value, field, MAX_CONSENT_VERSION_LENGTH)
    if field == "revision":
        return _revision_value(value)
    # Không thể tới: mọi field lạ đã bị chặn ở normalize_preference_patch.
    raise PreferenceValidationError(f"Unknown preference fields: {field}")


def normalize_preference_patch(patch: Mapping[str, Any]) -> PreferencePatch:
    if not isinstance(patch, Mapping):
        raise PreferenceValidationError("Preference patch must be an object")
    unknown = set(patch) - _PATCH_FIELDS
    if unknown:
        raise PreferenceValidationError(f"Unknown preference fields: {', '.join(sorted(unknown))}")

    normalized: PreferencePatch = {}
    for field, value in patch.items():
        normalized[field] = _normalized_patch_value(field, value)
    return normalized


def _authorize_region_patch(
    patch: Mapping[str, Any],
    *,
    confirmed_location: LocationResolution | None,
) -> dict[str, Any]:
    authorized = dict(patch)
    client_region_fields = _REGION_FIELDS.intersection(authorized)
    if confirmed_location is not None:
        if client_region_fields:
            raise PreferenceValidationError(
                "Resolver confirmation cannot include client region fields"
            )
        authorized.update(
            {
                "region_id": confirmed_location.region_id,
                "region_label": confirmed_location.region_label,
                "region_scope": confirmed_location.region_scope,
                "location_source": confirmed_location.location_source,
                "location_accuracy": confirmed_location.location_accuracy,
            }
        )
        _normalize_legacy_current_province(authorized)
        return authorized
    if not client_region_fields:
        return authorized

    source = authorized.get("location_source")
    if source == "manual":
        _normalize_legacy_current_province(authorized)
        _require_canonical_manual_region(authorized)
        return authorized
    if source == "default":
        _require_cleared_default_region(authorized, client_region_fields)
        return authorized
    raise PreferenceValidationError("Resolver region confirmation is required")


def _require_canonical_manual_region(authorized: Mapping[str, Any]) -> None:
    canonical = _CANONICAL_MANUAL_REGIONS.get(authorized.get("region_id"))
    if canonical is None or any(
        field not in authorized or authorized[field] != value
        for field, value in canonical.items()
    ):
        raise PreferenceValidationError("Invalid manual region selection")


def _require_cleared_default_region(
    authorized: Mapping[str, Any],
    client_region_fields: set[str],
) -> None:
    allowed = {
        "region_id": None,
        "region_label": None,
        "region_scope": "unknown",
        "location_source": "default",
        "location_accuracy": "unknown",
    }
    if any(
        field != "location_source" and authorized.get(field) != allowed[field]
        for field in client_region_fields
    ):
        raise PreferenceValidationError("Invalid default region selection")


def _snapshot_from_mapping(value: Mapping[str, Any]) -> PersistedPreferenceSnapshot:
    snapshot = _default_persisted_snapshot()
    for field in _PERSISTED_FIELDS:
        if field in value:
            snapshot[field] = value[field]
    _normalize_legacy_current_province(snapshot)
    snapshot["revision"] = _revision_value(snapshot["revision"])
    snapshot["location_enabled"] = bool(snapshot["location_enabled"])
    snapshot["personalization_enabled"] = bool(snapshot["personalization_enabled"])
    snapshot["location_reconfirm_required"] = bool(
        snapshot["location_reconfirm_required"]
    )
    interests = snapshot["explicit_interests"]
    if isinstance(interests, str):
        try:
            interests = json.loads(interests)
        except json.JSONDecodeError:
            interests = []
    snapshot["explicit_interests"] = _normalize_interests(interests)
    reset_at = snapshot["recommendation_reset_at"]
    if reset_at is not None:
        snapshot["recommendation_reset_at"] = parse_utc_timestamp(reset_at)
    return snapshot


def _manual_region_tuple(snapshot: Mapping[str, Any]) -> bool:
    region_id = snapshot.get("region_id")
    if region_id is not None and not isinstance(region_id, str):
        return False
    canonical = _CANONICAL_MANUAL_REGIONS.get(region_id)
    return (
        snapshot.get("location_source") == "manual"
        and snapshot.get("location_provenance_version") is None
        and canonical is not None
        and all(snapshot.get(field) == value for field, value in canonical.items())
    )


def _default_region_tuple(snapshot: Mapping[str, Any]) -> bool:
    return (
        snapshot.get("location_source") == "default"
        and snapshot.get("region_id") is None
        and snapshot.get("region_label") is None
        and snapshot.get("region_scope") == "unknown"
        and snapshot.get("location_accuracy") == "unknown"
        and snapshot.get("location_provenance_version") is None
    )


def _quarantine_region_tuple(snapshot: Mapping[str, Any]) -> bool:
    return (
        _default_region_tuple(snapshot)
        and snapshot.get("location_consent_state") == "off"
        and snapshot.get("location_enabled") is False
        and snapshot.get("location_reconfirm_required") is True
    )


def _resolver_region_tuple(snapshot: Mapping[str, Any]) -> bool:
    source = snapshot.get("location_source")
    region_id = snapshot.get("region_id")
    region_label = snapshot.get("region_label")
    region_scope = snapshot.get("region_scope")
    location_accuracy = snapshot.get("location_accuracy")
    return (
        isinstance(source, str)
        and source in {"gps", "ip"}
        and is_normalized_region_id(region_id)
        and is_normalized_region_label(region_label)
        and isinstance(region_scope, str)
        and region_scope in {"ward", "district", "province"}
        and isinstance(location_accuracy, str)
        and location_accuracy in LOCATION_ACCURACIES
        and snapshot.get("location_enabled") is True
        and snapshot.get("location_consent_state") == "granted"
    )


def invalid_region_reason(snapshot: Mapping[str, Any]) -> str | None:
    """Return the bounded remediation reason for a persisted location tuple."""
    if contains_raw_location_value(
        snapshot.get("region_id")
    ) or contains_raw_location_value(snapshot.get("region_label")):
        return "raw_shape"

    source = snapshot.get("location_source")
    if not isinstance(source, str):
        return "default_tuple"
    reason = _source_tuple_reason(source, snapshot)
    if reason is not None:
        return reason

    if snapshot.get("location_reconfirm_required") and not _quarantine_region_tuple(
        snapshot
    ):
        return "state_mismatch"
    return None


def _source_tuple_reason(source: str, snapshot: Mapping[str, Any]) -> str | None:
    if source == "manual":
        if not _manual_region_tuple(snapshot):
            return "manual_tuple"
        return None
    if source in {"gps", "ip"}:
        if not _resolver_region_tuple(snapshot):
            return "resolver_tuple"
        if (
            snapshot.get("location_provenance_version")
            != LOCATION_PROVENANCE_RESOLVER_V2
        ):
            return "provenance"
        return None
    if source == "default":
        if not _default_region_tuple(snapshot):
            return "default_tuple"
        return None
    return "default_tuple"


LOCATION_REMEDIATION_REASONS = frozenset(
    {"raw_shape", "manual_tuple", "resolver_tuple", "provenance", "default_tuple", "state_mismatch"}
)

_WORKER_NUMBER_PATTERN_SQL = (
    r"(?<![A-Za-z0-9_.])"
    r"([+-]?([[:digit:]]+([.][[:digit:]]*)?|[.][[:digit:]]+)([eE][+-]?[[:digit:]]+)?)"
    r"(?![A-Za-z0-9_.])"
)
_WORKER_COORDINATE_PAIR_PATTERN_SQL = (
    r"(?<![A-Za-z0-9_.])"
    r"([+-]?([[:digit:]]+([.][[:digit:]]*)?|[.][[:digit:]]+)([eE][+-]?[[:digit:]]+)?)"
    r"(?![A-Za-z0-9_.])[[:space:]]*(,|;|/|\m(and|va|và)\M)[[:space:]]*"
    r"(?<![A-Za-z0-9_.])"
    r"([+-]?([[:digit:]]+([.][[:digit:]]*)?|[.][[:digit:]]+)([eE][+-]?[[:digit:]]+)?)"
    r"(?![A-Za-z0-9_.])"
)
_WORKER_DMS_PATTERN_SQL = (
    r"(?<![A-Za-z0-9_.])[+-]?[[:digit:]]{1,3}[[:space:]]*[°º]"
    r"[[:space:]]*[[:digit:]]{1,2}([.][[:digit:]]+)?[[:space:]]*['′]"
)
_WORKER_HEMISPHERE_PATTERN_SQL = (
    r"(?<![A-Za-z0-9_.])"
    r"[+-]?([[:digit:]]+([.][[:digit:]]*)?|[.][[:digit:]]+)"
    r"([eE][+-]?[[:digit:]]+)?[[:space:]]*[NSEW](?![A-Za-z])"
)
_WORKER_UNICODE_DIGITS_SQL = "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹０１２３４５６７８９"
_WORKER_ASCII_DIGITS_SQL = "0123456789" * 3


def _worker_sql_regex_literal(pattern: str) -> str:
    return pattern.replace("'", "''")


def _worker_numeric_sql(expression: str) -> str:
    return (
        f"translate({expression}, '{_WORKER_UNICODE_DIGITS_SQL}', "
        f"'{_WORKER_ASCII_DIGITS_SQL}')"
    )


def _worker_python_raw_text_sql(column: str) -> str:
    pair_pattern = _worker_sql_regex_literal(_WORKER_COORDINATE_PAIR_PATTERN_SQL)
    number_pattern = _worker_sql_regex_literal(_WORKER_NUMBER_PATTERN_SQL)
    dms_pattern = _worker_sql_regex_literal(_WORKER_DMS_PATTERN_SQL)
    hemisphere_pattern = _worker_sql_regex_literal(_WORKER_HEMISPHERE_PATTERN_SQL)
    first_number = _worker_numeric_sql("pair_match[1]")
    second_number = _worker_numeric_sql("pair_match[7]")
    single_number = _worker_numeric_sql("number_match[1]")
    # [[:digit:]] trên provider libc (prod alpine) KHÔNG khớp chữ số
    # Ả-Rập-Ấn/fullwidth: dịch toàn cột về chữ số ASCII TRƯỚC khi so regex
    # để hàng toạ-độ-thô unicode không thoát vòng tự-chữa (parity với
    # contains_raw_location_value phía Python).
    translated_column = _worker_numeric_sql(f"COALESCE({column}, '')")
    return f"""
        (
            EXISTS (
                SELECT 1
                FROM regexp_matches(
                    {translated_column},
                    '{pair_pattern}',
                    'gi'
                ) AS pair_match
                WHERE CASE
                    WHEN pg_input_is_valid({first_number}, 'double precision')
                     AND pg_input_is_valid({second_number}, 'double precision')
                    THEN (
                        (
                            {first_number}::double precision BETWEEN -90 AND 90
                            AND {second_number}::double precision BETWEEN -180 AND 180
                        )
                        OR (
                            {second_number}::double precision BETWEEN -90 AND 90
                            AND {first_number}::double precision BETWEEN -180 AND 180
                        )
                    )
                    ELSE FALSE
                END
            )
            OR EXISTS (
                SELECT 1
                FROM regexp_matches(
                    {translated_column},
                    '{number_pattern}',
                    'gi'
                ) AS number_match
                WHERE (
                    position('.' IN number_match[1]) > 0
                    OR position('e' IN lower(number_match[1])) > 0
                    OR left(number_match[1], 1) IN ('+', '-')
                )
                AND CASE
                    WHEN pg_input_is_valid({single_number}, 'double precision')
                    THEN {single_number}::double precision BETWEEN -180 AND 180
                    ELSE FALSE
                END
            )
            OR EXISTS (
                SELECT 1
                FROM regexp_matches(
                    {translated_column},
                    '{dms_pattern}',
                    'gi'
                )
            )
            OR EXISTS (
                SELECT 1
                FROM regexp_matches(
                    {translated_column},
                    '{hemisphere_pattern}',
                    'gi'
                )
            )
        )
    """


_WORKER_REGION_TEXT_INVALID_SQL = f"""
    (
        NOT vl360_region_text_is_safe(region_id)
        OR NOT vl360_region_text_is_safe(region_label)
        OR {_worker_python_raw_text_sql("region_id")}
        OR {_worker_python_raw_text_sql("region_label")}
    )
"""


def quarantine_invalid_preferences_batch(limit: int = 100) -> dict[str, int]:
    """Quarantine a bounded batch of invalid PostgreSQL preference rows."""
    bounded_limit = max(1, min(int(limit), 100))
    if not db._use_pg:
        return {}

    # Keep candidate selection aligned with migration 073 while Python owns the
    # allowlisted reason classification and compare-update boundary.
    invalid_tuple_where = """
        (
            NOT COALESCE((
                (
                    location_source = 'manual'
                    AND location_provenance_version IS NULL
                    AND (
                        (region_id ~ '^province-[a-z0-9-]+$' AND region_label IS NOT NULL AND btrim(region_label) <> '' AND region_scope = 'province' AND location_accuracy = 'province')
                        OR (region_id IS NULL AND region_label IS NULL AND region_scope = 'all' AND location_accuracy = 'unknown')
                    )
                )
                OR (
                    location_source = 'default'
                    AND region_id IS NULL
                    AND region_label IS NULL
                    AND region_scope = 'unknown'
                    AND location_accuracy = 'unknown'
                    AND location_provenance_version IS NULL
                )
                OR (
                    location_source IN ('gps', 'ip')
                    AND vl360_resolver_region_is_normalized(region_id, region_label)
                    AND region_scope IN ('ward', 'district', 'province')
                    AND location_accuracy IN ('ward', 'district', 'province', 'unknown')
                    AND location_enabled = TRUE
                    AND location_consent_state = 'granted'
                    AND location_provenance_version = 'resolver-v2'
                )
            ), FALSE)
            OR (
                location_reconfirm_required = TRUE
                AND NOT (
                    location_source = 'default'
                    AND region_id IS NULL
                    AND region_label IS NULL
                    AND region_scope = 'unknown'
                    AND location_accuracy = 'unknown'
                    AND location_enabled = FALSE
                    AND location_consent_state = 'off'
                    AND location_provenance_version IS NULL
                )
            )
        )
    """
    counts: dict[str, int] = {}
    with db._conn() as conn:
        rows = db._fetchall(
            conn,
            f"SELECT user_id, {_preference_columns()}, "
            f"{_WORKER_REGION_TEXT_INVALID_SQL} AS worker_region_text_invalid "
            f"FROM user_preferences "
            f"WHERE {_WORKER_REGION_TEXT_INVALID_SQL} OR {invalid_tuple_where} "
            f"ORDER BY updated_at, user_id "
            f"LIMIT {db._ph} FOR UPDATE SKIP LOCKED",
            (bounded_limit,),
        )
        for row in rows:
            row_data = db._row_to_dict(row)
            persisted = _row_snapshot(row_data)
            reason = invalid_region_reason(persisted)
            if reason is None and row_data["worker_region_text_invalid"]:
                reason = "raw_shape"
            if reason is None or reason not in LOCATION_REMEDIATION_REASONS:
                continue
            owner = str(row_data["user_id"])
            healed = _quarantine_persisted_snapshot_in_connection(conn, owner, persisted)
            if healed is not None:
                counts[reason] = counts.get(reason, 0) + 1
    return counts


def quarantine_location_snapshot(
    snapshot: Mapping[str, Any],
) -> PersistedPreferenceSnapshot:
    """Drop all location fields while preserving non-location preferences."""
    current = _snapshot_from_mapping(snapshot)
    current.update(
        {
            "region_id": None,
            "region_label": None,
            "region_scope": "unknown",
            "location_source": "default",
            "location_accuracy": "unknown",
            "location_consent_state": "off",
            "location_enabled": False,
            "location_reconfirm_required": True,
            "location_provenance_version": None,
        }
    )
    return current


def _apply_region_precedence(
    current_snapshot: Mapping[str, Any],
    normalized: PreferencePatch,
) -> None:
    patch_source = normalized.get("location_source", current_snapshot["location_source"])
    current_source = current_snapshot["location_source"]
    region_change = bool(_REGION_FIELDS.intersection(normalized))
    lower_quality = _SOURCE_PRIORITY[patch_source] < _SOURCE_PRIORITY[current_source]
    location_enabled = normalized.get(
        "location_enabled", current_snapshot["location_enabled"]
    )
    resolver_disabled = not location_enabled and patch_source in {"gps", "ip"}
    disabling_existing_resolver = (
        normalized.get("location_enabled") is False
        and current_source in {"gps", "ip"}
        and not (
            patch_source == "manual"
            and "region_id" in normalized
        )
    )
    if disabling_existing_resolver:
        normalized.update(
            {
                "region_id": None,
                "region_label": None,
                "region_scope": "unknown",
                "location_source": "default",
                "location_accuracy": "unknown",
            }
        )
    elif region_change and (resolver_disabled or lower_quality):
        for field in _REGION_FIELDS:
            normalized.pop(field, None)


def merge_preference_patch(
    current: Mapping[str, Any], patch: Mapping[str, Any], expected_revision: int
) -> PersistedPreferenceSnapshot:
    expected = _revision_value(expected_revision)
    current_snapshot = _snapshot_from_mapping(current)
    if current_snapshot["revision"] != expected:
        raise PreferenceRevisionConflict(expected, current_snapshot["revision"])

    normalized = normalize_preference_patch(patch)
    normalized.pop("revision", None)
    _apply_region_precedence(current_snapshot, normalized)

    merged = dict(current_snapshot)
    merged.update(normalized)
    if current_snapshot["revision"] == MAX_PREFERENCE_REVISION:
        raise PreferenceValidationError("Preference revision limit reached")
    merged["revision"] = current_snapshot["revision"] + 1
    return merged


def _apply_internal_location_metadata(
    merged: PersistedPreferenceSnapshot,
    *,
    authorized_patch: Mapping[str, Any],
    confirmed_location: LocationResolution | None,
) -> None:
    """Finalize remediation metadata after the public patch has been merged."""
    if merged["location_source"] == "manual":
        merged["location_provenance_version"] = None
        if authorized_patch.get("location_source") == "manual":
            merged["location_reconfirm_required"] = False
        return
    if merged["location_source"] in {"gps", "ip"} and confirmed_location is not None:
        merged["location_provenance_version"] = LOCATION_PROVENANCE_RESOLVER_V2
        merged["location_reconfirm_required"] = False
        return
    if merged["location_source"] == "default":
        merged["location_provenance_version"] = None


def recommendation_cutoff(snapshot: Mapping[str, Any]) -> datetime | None:
    raw = snapshot.get("recommendation_reset_at")
    return parse_utc_timestamp(raw) if raw else None


def _user_id(value: Any) -> str:
    normalized = _bounded_optional_text(value, "user_id", 128)
    if normalized is None:
        raise PreferenceValidationError("user_id is required")
    return normalized


def _user_param() -> str:
    return f"{db._ph}::uuid" if db._use_pg else db._ph


def _preference_columns() -> str:
    return _PREFERENCE_COLUMNS_SQL


def _select_preferences(conn, user_id: str, *, for_update: bool = False):
    lock = " FOR UPDATE" if for_update and db._use_pg else ""
    return db._fetchone(
        conn,
        f"SELECT {_preference_columns()} FROM user_preferences "
        f"WHERE user_id = {_user_param()}{lock}",
        (user_id,),
    )


def _row_snapshot(row) -> PersistedPreferenceSnapshot:
    return _snapshot_from_mapping(db._row_to_dict(row))


def _update_persisted_snapshot_in_connection(
    conn,
    owner: str,
    snapshot: PersistedPreferenceSnapshot,
    expected_revision: int,
) -> PersistedPreferenceSnapshot | None:
    """Write one complete, validated preference snapshot with revision fencing."""
    values, _ = _write_values(snapshot)
    assignments = []
    for field in _PERSISTED_FIELDS:
        placeholder = db._ph
        if field == "explicit_interests" and db._use_pg:
            placeholder += "::jsonb"
        assignments.append(f"{field} = {placeholder}")
    assignments.append("updated_at = NOW()" if db._use_pg else "updated_at = CURRENT_TIMESTAMP")
    updated = db._fetchone(
        conn,
        f"UPDATE user_preferences SET {', '.join(assignments)} "
        f"WHERE user_id = {_user_param()} AND revision = {db._ph} "
        f"RETURNING {_preference_columns()}",
        [*values, owner, expected_revision],
    )
    return _row_snapshot(updated) if updated is not None else None


def _quarantine_persisted_snapshot_in_connection(
    conn,
    owner: str,
    snapshot: PersistedPreferenceSnapshot,
) -> PersistedPreferenceSnapshot | None:
    """Replace only the unsafe location boundary, advancing revision once."""
    if snapshot["revision"] >= MAX_PREFERENCE_REVISION:
        return None
    sanitized = quarantine_location_snapshot(snapshot)
    sanitized["revision"] = snapshot["revision"] + 1
    fields = (
        "region_id",
        "region_label",
        "region_scope",
        "location_source",
        "location_accuracy",
        "location_consent_state",
        "location_enabled",
        "location_reconfirm_required",
        "location_provenance_version",
        "revision",
    )
    values = [sanitized[field] for field in fields]
    placeholders = [db._ph] * len(values)
    updated_at = "NOW()" if db._use_pg else "CURRENT_TIMESTAMP"
    updated = db._fetchone(
        conn,
        "UPDATE user_preferences SET "
        + ", ".join(f"{field} = {placeholder}" for field, placeholder in zip(fields, placeholders))
        + f", updated_at = {updated_at} "
        + f"WHERE user_id = {_user_param()} AND revision = {db._ph} "
        + f"RETURNING {_preference_columns()}",
        [*values, owner, snapshot["revision"]],
    )
    return _row_snapshot(updated) if updated is not None else None


def _load_persisted_preferences_in_connection(
    conn,
    owner: str,
    *,
    for_update: bool,
    heal: bool,
) -> PersistedPreferenceSnapshot:
    """Load a persisted row and optionally self-heal an invalid location tuple."""
    row = _select_preferences(conn, owner, for_update=for_update)
    if row is None:
        return _default_persisted_snapshot()

    row_data = db._row_to_dict(row)
    snapshot = _row_snapshot(row_data)
    if heal and _is_legacy_manual_region_snapshot(row_data):
        if snapshot["revision"] < MAX_PREFERENCE_REVISION:
            expected_revision = snapshot["revision"]
            snapshot["revision"] = expected_revision + 1
            healed = _update_persisted_snapshot_in_connection(
                conn, owner, snapshot, expected_revision
            )
            if healed is not None:
                return healed
    if not heal or invalid_region_reason(snapshot) is None:
        return snapshot

    healed = _quarantine_persisted_snapshot_in_connection(conn, owner, snapshot)
    if healed is not None:
        return healed

    # A concurrent writer may have won the compare-update. Reload once and never
    # expose the raw row if it is still invalid; bounded remediation can retry it.
    latest_row = _select_preferences(conn, owner, for_update=for_update)
    if latest_row is None:
        return _default_persisted_snapshot()
    latest = _row_snapshot(latest_row)
    if invalid_region_reason(latest) is not None:
        return quarantine_location_snapshot(latest)
    return latest


def load_preferences(user_id: str) -> PreferenceSnapshot:
    owner = _user_id(user_id)
    with db._conn() as conn:
        snapshot = _load_persisted_preferences_in_connection(
            conn, owner, for_update=False, heal=True
        )
    return _public_snapshot(snapshot)


def _write_values(snapshot: PersistedPreferenceSnapshot) -> tuple[list[Any], str]:
    values = []
    for field in _PERSISTED_FIELDS:
        value = snapshot[field]
        if field == "explicit_interests":
            value = json.dumps(value, ensure_ascii=True)
        elif field == "recommendation_reset_at" and isinstance(value, datetime):
            value = value.isoformat()
        values.append(value)
    placeholders = [db._ph] * len(values)
    if db._use_pg:
        placeholders[_PERSISTED_FIELDS.index("explicit_interests")] += "::jsonb"
    return values, ", ".join(placeholders)


def _consent_policy_version() -> str:
    # Lazy import keeps the persistence module independent during auth startup.
    from identity.api import CONSENT_VERSION

    version = _bounded_optional_text(
        CONSENT_VERSION, "consent version", MAX_CONSENT_VERSION_LENGTH
    )
    if version is None:
        raise PreferenceValidationError("consent version is required")
    return version


def _requested_consent_changes(
    current: PreferenceSnapshot,
    snapshot: PreferenceSnapshot,
    authorized_patch: Mapping[str, Any],
    *,
    confirmed_location: LocationResolution | None,
) -> list[tuple[str, str]]:
    """Record only consent changes explicitly requested by the user."""
    changes: list[tuple[str, str]] = []
    if "location_consent_state" in authorized_patch or confirmed_location is not None:
        if current["location_consent_state"] != snapshot["location_consent_state"]:
            changes.append(("location", snapshot["location_consent_state"]))
    if "personalization_enabled" in authorized_patch:
        if current["personalization_enabled"] != snapshot["personalization_enabled"]:
            changes.append(
                (
                    "personalization",
                    "granted" if snapshot["personalization_enabled"] else "off",
                )
            )
    return changes


def _patch_preferences_in_connection(
    conn,
    owner: str,
    patch: Mapping[str, Any],
    expected: int,
    *,
    consent_version_fallback: str | None = None,
    confirmed_location: LocationResolution | None = None,
) -> tuple[PersistedPreferenceSnapshot, PersistedPreferenceSnapshot]:
    if not patch:
        raise PreferenceValidationError("Preference patch must not be empty")

    authorized_patch = _authorize_region_patch(
        patch, confirmed_location=confirmed_location
    )
    persisted = _load_persisted_preferences_in_connection(
        conn, owner, for_update=True, heal=False
    )
    current = persisted
    if invalid_region_reason(current) is not None:
        current = quarantine_location_snapshot(current)
    merged = merge_preference_patch(current, authorized_patch, expected)
    _apply_internal_location_metadata(
        merged,
        authorized_patch=authorized_patch,
        confirmed_location=confirmed_location,
    )
    if (
        consent_version_fallback is not None
        and _requested_consent_changes(
            _public_snapshot(current),
            _public_snapshot(merged),
            authorized_patch,
            confirmed_location=confirmed_location,
        )
        and merged["consent_version"] is None
    ):
        merged["consent_version"] = consent_version_fallback
    if invalid_region_reason(merged) is not None:
        raise PreferenceValidationError("Invalid location preference state")
    if persisted["revision"] == 0 and _select_preferences(conn, owner) is None:
        return current, _insert_fresh_preferences(conn, owner, merged, expected)

    updated_snapshot = _update_persisted_snapshot_in_connection(
        conn, owner, merged, expected
    )
    if updated_snapshot is None:
        _raise_revision_conflict(conn, owner, expected)
    return current, updated_snapshot


def _raise_revision_conflict(conn, owner: str, expected: int) -> None:
    latest = _select_preferences(conn, owner)
    current_revision = _row_snapshot(latest)["revision"] if latest else 0
    raise PreferenceRevisionConflict(expected, current_revision)


def _insert_fresh_preferences(
    conn, owner: str, merged: PersistedPreferenceSnapshot, expected: int
) -> PersistedPreferenceSnapshot:
    values, value_placeholders = _write_values(merged)
    inserted = db._fetchone(
        conn,
        f"INSERT INTO user_preferences (user_id, {_preference_columns()}) "
        f"VALUES ({_user_param()}, {value_placeholders}) "
        f"ON CONFLICT (user_id) DO NOTHING RETURNING {_preference_columns()}",
        [owner, *values],
    )
    if inserted is None:
        _raise_revision_conflict(conn, owner, expected)
    return _row_snapshot(inserted)


def patch_preferences(
    user_id: str, patch: Mapping[str, Any], expected_revision: int
) -> PreferenceSnapshot:
    owner = _user_id(user_id)
    expected = _revision_value(expected_revision)
    with db._conn() as conn:
        _, snapshot = _patch_preferences_in_connection(conn, owner, patch, expected)
    return _public_snapshot(snapshot)


def _insert_preference_consent(
    conn, owner: str, consent_type: str, state: str, version: str
) -> None:
    normalized_type = _enum_value(consent_type, "consent_type", CONSENT_TYPES)
    normalized_state = _enum_value(state, "consent state", CONSENT_EVENT_STATES)
    normalized_version = _bounded_optional_text(
        version, "consent version", MAX_CONSENT_VERSION_LENGTH
    )
    if normalized_version is None:
        raise PreferenceValidationError("consent version is required")
    db._execute(
        conn,
        "INSERT INTO user_preference_consents "
        f"(id, user_id, consent_type, state, version) VALUES ({db._ph}, {_user_param()}, "
        f"{db._ph}, {db._ph}, {db._ph})",
        (str(uuid4()), owner, normalized_type, normalized_state, normalized_version),
    )


def patch_preferences_with_consents(
    user_id: str,
    patch: Mapping[str, Any],
    expected_revision: int,
    *,
    confirmed_location: LocationResolution | None = None,
) -> PreferenceSnapshot:
    owner = _user_id(user_id)
    expected = _revision_value(expected_revision)
    normalized_patch = normalize_preference_patch(patch) if patch else patch
    needs_consent_check = (
        "location_consent_state" in normalized_patch
        or "personalization_enabled" in normalized_patch
        or confirmed_location is not None
    )
    fallback_version = _consent_policy_version() if needs_consent_check else None
    with db._conn() as conn:
        current, snapshot = _patch_preferences_in_connection(
            conn,
            owner,
            normalized_patch,
            expected,
            consent_version_fallback=fallback_version,
            confirmed_location=confirmed_location,
        )
        if needs_consent_check:
            for consent_type, state in _requested_consent_changes(
                _public_snapshot(current),
                _public_snapshot(snapshot),
                normalized_patch,
                confirmed_location=confirmed_location,
            ):
                _insert_preference_consent(
                    conn,
                    owner,
                    consent_type,
                    state,
                    snapshot["consent_version"],
                )
    return _public_snapshot(snapshot)


def record_preference_consent(
    user_id: str, consent_type: str, state: str, version: str
) -> None:
    owner = _user_id(user_id)
    with db._conn() as conn:
        _insert_preference_consent(
            conn, owner, consent_type, state, version
        )


def load_preference_consents(user_id: str) -> list[PreferenceConsentEntry]:
    owner = _user_id(user_id)
    with db._conn(commit_on_success=False) as conn:
        rows = db._fetchall(
            conn,
            "SELECT consent_type, state, version, created_at "
            "FROM user_preference_consents "
            f"WHERE user_id = {_user_param()} "
            "ORDER BY created_at DESC, id DESC LIMIT 100",
            (owner,),
        )
    return [db._row_to_dict(row) for row in rows]
