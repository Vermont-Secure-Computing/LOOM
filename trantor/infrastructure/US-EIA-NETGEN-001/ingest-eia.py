"""Dry-run, insert, or verify the fixed TR-0006 accession in Correlia."""

import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import psycopg

HERE = Path(__file__).resolve().parent
RAW_DIGEST = "678535c21b30c98bb1dc27632ec12db1beb3687f3bb524e4c8850f7d89fe71a1"
CSV_DIGEST = "3d8928dca8cc4edf135c723e70c6c4c08e4c1f11a45b62c3aedf826193a7d635"
SOURCE_KEY = f"EIA-TR-0006-NETGEN-2025-SHA256-{RAW_DIGEST}"
CODE = "EIA_NET_GENERATION_FINAL2025_678535C2"
ROLE = "correlia_eia_2025"
STATES = {"ME": "Maine", "NH": "New Hampshire", "VT": "Vermont"}
YEARS = range(2016, 2026)
PUBLISHER = "U.S. Energy Information Administration"
TITLE = "Net Generation by State by Type of Producer by Energy Source"
RELEASE = "Final annual data for 2025 (2026-10-07)"
WORKBOOK = "https://www.eia.gov/electricity/data/state/annual_generation_state.xlsx"
RIGHTS = "https://www.eia.gov/about/copyrights_reuse.php"
METHOD = "survey"
AGGREGATION = "sum"
LEVEL = "admin1"


def candidate():
    path = HERE / "net-generation.csv"
    manifest = json.loads((HERE / "manifest.json").read_text())
    if hashlib.sha256(path.read_bytes()).hexdigest() != CSV_DIGEST:
        raise ValueError("CSV differs from the accession")
    if (
        manifest["normalized"]["sha256"] != CSV_DIGEST
        or manifest["raw"]["sha256"] != RAW_DIGEST
        or manifest["transfer"]["final_url"] != WORKBOOK
        or manifest["scope"]["units"] != "megawatthours"
        or manifest["release_date"] != "2026-10-07"
        or manifest["rights"]["url"] != RIGHTS
    ):
        raise ValueError("Manifest differs from the accession")
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = {(state, year) for state in STATES for year in YEARS}
    actual = {(row["state_code"], int(row["calendar_year"])) for row in rows}
    if actual != expected or len(rows) != len(expected):
        raise ValueError("State-year coverage or uniqueness failed")
    for row in rows:
        if (
            row["state_name"] != STATES[row["state_code"]]
            or row["source_flag"]
            or not Decimal(row["net_generation_mwh"]).is_finite()
            or row["source_sheet"] != "Net_Generation_1990-2025 Final"
            or int(row["source_row"]) < 3
        ):
            raise ValueError("Invalid observation or worksheet coordinates")
    if len({row["source_row"] for row in rows}) != len(rows):
        raise ValueError("Repeated worksheet coordinates")
    return rows


def resolve(cur):
    cur.execute("SELECT current_user")
    if cur.fetchone()[0] != ROLE:
        raise ValueError(f"Use the dedicated {ROLE} database login")
    cur.execute(
        """
        SELECT source_id, creator, title, publisher, publication_year, version, rights_license,
               related_identifiers->>'sha256', related_identifiers->>'workbook'
        FROM analysis.sources WHERE datacite_identifier = %s
        """,
        (SOURCE_KEY,),
    )
    sources = cur.fetchall()
    if len(sources) != 1 or sources[0][1:] != (
        PUBLISHER, TITLE, PUBLISHER, 2026, RELEASE, RIGHTS, RAW_DIGEST, WORKBOOK
    ):
        raise ValueError("Expected one source with the exact workbook provenance")
    source_id = sources[0][0]
    cur.execute(
        "SELECT 1 FROM analysis.source_owners WHERE source_id = %s AND owner_role = current_user",
        (source_id,),
    )
    if cur.fetchone() is None:
        raise ValueError("The login lacks the existing RLS source ownership mapping")
    cur.execute("SELECT indicator_id, unit, source_id FROM analysis.indicators WHERE code = %s", (CODE,))
    indicator = cur.fetchone()
    if indicator is None or indicator[1:] != ("MWh", source_id):
        raise ValueError("The exact vintage indicator and MWh unit are required")

    places = {}
    for state, name in STATES.items():
        cur.execute(
            """
            SELECT p.place_id
            FROM analysis.places AS p
            JOIN analysis.places AS parent ON parent.place_id = p.parent_place_id
            WHERE p.geo_level = 'admin1' AND p.canonical_name = %s
              AND p.iso_3166_2 IN (%s, %s)
              AND parent.geo_level = 'country' AND parent.iso_alpha3 = 'USA'
              AND p.valid_from <= %s AND (p.valid_to IS NULL OR p.valid_to > %s)
              AND parent.valid_from <= %s AND (parent.valid_to IS NULL OR parent.valid_to > %s)
            """,
            (name, f"US.{state}", f"US-{state}", date(2016, 1, 1), date(2025, 12, 31),
             date(2016, 1, 1), date(2025, 12, 31)),
        )
        matches = cur.fetchall()
        if len(matches) != 1:
            raise ValueError(f"Expected one canonical U.S. admin1 geography for {state}; got {len(matches)}")
        places[state] = matches[0][0]
    if len(set(places.values())) != len(places):
        raise ValueError("Canonical state identifiers overlap")
    return source_id, indicator[0], places


def submission(rows, places, validator):
    fields = sorted(validator.REQUIRED_COLUMNS) + ["collection_method", "aggregation_method", "notes"]
    errors = validator.ValidationErrors()
    validator.check_columns(fields, errors)
    seen = set()
    result = {}
    for line, row in enumerate(rows, start=2):
        place = places[row["state_code"]]
        year = int(row["calendar_year"])
        value = row["net_generation_mwh"]
        notes = (
            f"TR-0006; {row['source_sheet']} row {row['source_row']}; "
            "EIA survey-derived aggregate; estimates or imputation may contribute; "
            "selected-cell uncertainty unknown."
        )
        validator.check_row({
            "place_id": str(place), "indicator_code": CODE, "year": str(year), "value": value,
            "support_level": LEVEL, "source_identifier": SOURCE_KEY, "collection_method": METHOD,
            "aggregation_method": AGGREGATION, "notes": notes,
        }, line, errors, seen)
        result[place, year] = (Decimal(value), LEVEL, METHOD, AGGREGATION, notes)
    if errors.errors:
        raise ValueError(f"Correlia submission validator rejected the projection: {errors.errors}")
    return result


def database_bytes(cur):
    cur.execute("SELECT pg_database_size(current_database())")
    return cur.fetchone()[0]


def read_candidate(cur, source_id, indicator_id, expected):
    cur.execute(
        """
        SELECT place_id, year, value, support_level, collection_method, aggregation_method, notes
        FROM analysis.observations
        WHERE source_id = %s AND indicator_id = %s
          AND place_id = ANY(%s) AND year BETWEEN %s AND %s
        """,
        (source_id, indicator_id, sorted({place for place, _ in expected}), min(YEARS), max(YEARS)),
    )
    actual = {(place, year): tuple(fields) for place, year, *fields in cur.fetchall()}
    conflicts = sorted(key for key, fields in actual.items() if expected.get(key) != fields)
    if conflicts:
        raise ValueError(f"Existing records differ from the candidate at {conflicts}")
    return actual


def operate(dsn, mode, rows, validator):
    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        if mode != "apply":
            cur.execute("SET TRANSACTION READ ONLY")
        source_id, indicator_id, places = resolve(cur)
        expected = submission(rows, places, validator)
        before = database_bytes(cur)
        actual = read_candidate(cur, source_id, indicator_id, expected)
        if mode == "dry-run":
            return {
                "mode": mode, "database_bytes": before, "eligible": len(expected),
                "already_present": len(actual), "would_insert": len(expected) - len(actual),
                "inserted": 0, "canonical_places": places,
            }
        if mode == "verify":
            if actual != expected:
                raise ValueError(f"Independent read found {len(actual)} of {len(expected)} expected records")
            return {"mode": mode, "database_bytes": before, "independently_retrieved": len(actual)}

        inserted = 0
        for (place, year), values in expected.items():
            if (place, year) in actual:
                continue
            cur.execute(
                """
                INSERT INTO analysis.observations
                    (place_id, indicator_id, year, source_id, value, support_level,
                     collection_method, aggregation_method, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (place_id, indicator_id, year, source_id) DO NOTHING
                """,
                (place, indicator_id, year, source_id, *values),
            )
            inserted += cur.rowcount
        if read_candidate(cur, source_id, indicator_id, expected) != expected:
            raise ValueError("In-transaction row comparison failed")
    # The original connection has committed and closed. Verify via a new,
    # read-only session so this check observes committed rows.
    try:
        verified = operate(dsn, "verify", rows, validator)
    except (ValueError, psycopg.Error) as error:
        print(json.dumps({"mode": mode, "committed": True, "inserted": inserted,
                          "database_bytes_before": before, "verification": "failed"}), flush=True)
        raise ValueError("Commit succeeded. Retry the read-only verification.") from error
    return {
        "mode": mode, "committed": True, "database_bytes_before": before,
        "database_bytes_after": verified["database_bytes"], "inserted": inserted,
        "independently_retrieved": verified["independently_retrieved"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--correlia", type=Path, required=True, help="Path to the inspected Correlia checkout")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_const", dest="mode", const="apply")
    mode.add_argument("--verify", action="store_const", dest="mode", const="verify")
    parser.set_defaults(mode="dry-run")
    args = parser.parse_args()
    sys.path.insert(0, str(args.correlia.resolve() / "scripts"))
    import validate_submission

    dsn = os.environ.get("CORRELIA_DSN")
    if not dsn:
        parser.error("CORRELIA_DSN must identify the authorized uploader login")
    rows = candidate()
    if args.mode == "apply":
        checked = operate(dsn, "dry-run", rows, validate_submission)
        print(json.dumps(checked, sort_keys=True), file=sys.stderr, flush=True)
    print(json.dumps(operate(dsn, args.mode, rows, validate_submission), sort_keys=True))


if __name__ == "__main__":
    main()
