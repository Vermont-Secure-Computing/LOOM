-- Run once as the authorized administrator in the Correlia database.
-- Requires the deployed Correlia migrations, including its existing RLS policy.
\set ON_ERROR_STOP on
BEGIN;

CREATE ROLE correlia_eia_2025 LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
    NOREPLICATION NOBYPASSRLS;
SELECT format('GRANT CONNECT ON DATABASE %I TO correlia_eia_2025', current_database()) \gexec

GRANT USAGE ON SCHEMA analysis TO correlia_eia_2025;
GRANT SELECT (place_id, canonical_name, geo_level, parent_place_id, iso_alpha3,
              iso_3166_2, valid_from, valid_to)
    ON analysis.places TO correlia_eia_2025;
GRANT SELECT (source_id, datacite_identifier, creator, title, publisher, publication_year,
              version, rights_license, related_identifiers)
    ON analysis.sources TO correlia_eia_2025;
GRANT SELECT (indicator_id, code, unit, source_id)
    ON analysis.indicators TO correlia_eia_2025;
GRANT SELECT (source_id, owner_role) ON analysis.source_owners TO correlia_eia_2025;
GRANT SELECT (place_id, indicator_id, year, value, support_level, collection_method,
              aggregation_method, source_id, notes),
      INSERT (place_id, indicator_id, year, value, support_level, collection_method,
              aggregation_method, source_id, notes)
    ON analysis.observations TO correlia_eia_2025;
GRANT USAGE ON SEQUENCE analysis.observations_observation_id_seq TO correlia_eia_2025;

-- Correlia's datacite_identifier has no unique constraint. Serialize this
-- registration with other writes to the source table and reject ambiguous IDs.
LOCK TABLE analysis.sources IN SHARE ROW EXCLUSIVE MODE;
INSERT INTO analysis.sources
    (datacite_identifier, creator, title, publisher, publication_year, description,
     rights_license, version, language, geo_coverage, related_identifiers)
SELECT
    'EIA-TR-0006-NETGEN-2025-SHA256-678535c21b30c98bb1dc27632ec12db1beb3687f3bb524e4c8850f7d89fe71a1',
    'U.S. Energy Information Administration',
    'Net Generation by State by Type of Producer by Energy Source',
    'U.S. Energy Information Administration', 2026,
    'Final survey-derived annual state aggregates. Estimates or imputation may contribute. Selected-cell uncertainty is unknown.',
    'https://www.eia.gov/about/copyrights_reuse.php', 'Final annual data for 2025 (2026-10-07)',
    'en', 'Maine, New Hampshire, Vermont',
    '{"workbook":"https://www.eia.gov/electricity/data/state/annual_generation_state.xlsx","sha256":"678535c21b30c98bb1dc27632ec12db1beb3687f3bb524e4c8850f7d89fe71a1","manifest":"https://github.com/Vermont-Secure-Computing/LOOM/blob/0c740af44f59f114f32915c75c679a33fdf062fb/trantor/infrastructure/US-EIA-NETGEN-001/manifest.json"}'::jsonb
WHERE NOT EXISTS (
    SELECT 1 FROM analysis.sources
    WHERE datacite_identifier =
        'EIA-TR-0006-NETGEN-2025-SHA256-678535c21b30c98bb1dc27632ec12db1beb3687f3bb524e4c8850f7d89fe71a1'
);

DO $provision$
DECLARE
    eia_source_id bigint;
    eia_source analysis.sources%ROWTYPE;
BEGIN
    SELECT * INTO STRICT eia_source
    FROM analysis.sources
    WHERE datacite_identifier =
        'EIA-TR-0006-NETGEN-2025-SHA256-678535c21b30c98bb1dc27632ec12db1beb3687f3bb524e4c8850f7d89fe71a1';
    IF eia_source.version IS DISTINCT FROM 'Final annual data for 2025 (2026-10-07)'
        OR eia_source.creator <> 'U.S. Energy Information Administration'
        OR eia_source.title <> 'Net Generation by State by Type of Producer by Energy Source'
        OR eia_source.publisher <> 'U.S. Energy Information Administration'
        OR eia_source.publication_year <> 2026
        OR eia_source.rights_license IS DISTINCT FROM 'https://www.eia.gov/about/copyrights_reuse.php'
        OR eia_source.related_identifiers->>'sha256' IS DISTINCT FROM
            '678535c21b30c98bb1dc27632ec12db1beb3687f3bb524e4c8850f7d89fe71a1'
        OR eia_source.related_identifiers->>'workbook' IS DISTINCT FROM
            'https://www.eia.gov/electricity/data/state/annual_generation_state.xlsx' THEN
        RAISE EXCEPTION 'Existing EIA source metadata differs';
    END IF;
    eia_source_id := eia_source.source_id;

    INSERT INTO analysis.indicators (code, name, unit, description, source_id)
    VALUES ('EIA_NET_GENERATION_FINAL2025_678535C2', 'Annual net electricity generation', 'MWh',
            'Calendar-year state total for all producers and energy sources. Gross generation less station service and auxiliaries. Survey-derived and may contain imputation. Coverage and definitions follow the EIA workbook.',
            eia_source_id)
    ON CONFLICT (code) DO NOTHING;

    IF NOT EXISTS (
        SELECT 1 FROM analysis.indicators
        WHERE code = 'EIA_NET_GENERATION_FINAL2025_678535C2'
          AND source_id = eia_source_id AND unit = 'MWh'
          AND name = 'Annual net electricity generation'
          AND description =
              'Calendar-year state total for all producers and energy sources. Gross generation less station service and auxiliaries. Survey-derived and may contain imputation. Coverage and definitions follow the EIA workbook.'
    ) THEN
        RAISE EXCEPTION 'Existing EIA indicator metadata differs';
    END IF;

    INSERT INTO analysis.source_owners (source_id, owner_role)
    VALUES (eia_source_id, 'correlia_eia_2025')
    ON CONFLICT (source_id, owner_role) DO NOTHING;
END
$provision$;
COMMIT;

-- If using password authentication, issue \password correlia_eia_2025
-- interactively via psql. Transfer access through the approved secret channel.
