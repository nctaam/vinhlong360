-- 091_province_agnostic_region_preferences.sql
--
-- Purpose: Widen manual province preference tuple validation in user_preferences
-- beyond the hardcoded ('province-vl', 'province-bt', 'province-tv') values
-- while preserving 078_location_preference_remediation.sql immutably, preserving
-- exact safety checks (vl360_region_text_is_safe), and keeping the established
-- constraint name ck_user_preferences_region_tuple_v2.

ALTER TABLE user_preferences
    DROP CONSTRAINT IF EXISTS ck_user_preferences_region_tuple_v2;

ALTER TABLE user_preferences
    ADD CONSTRAINT ck_user_preferences_region_tuple_v2
    CHECK (COALESCE((
        (
            location_source = 'manual'
            AND location_provenance_version IS NULL
            AND (
                (
                    region_id ~ '^province-[a-z0-9-]+$'
                    AND region_label IS NOT NULL
                    AND btrim(region_label) <> ''
                    AND region_scope = 'province'
                    AND location_accuracy = 'province'
                )
                OR (
                    region_id IS NULL
                    AND region_label IS NULL
                    AND region_scope = 'all'
                    AND location_accuracy = 'unknown'
                )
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
    ), FALSE));

INSERT INTO schema_version(component, version, migration, updated_at)
VALUES ('agent', 91, '091_province_agnostic_region_preferences', NOW())
ON CONFLICT (component) DO UPDATE
    SET version = EXCLUDED.version,
        migration = EXCLUDED.migration,
        updated_at = NOW();
