#!/usr/bin/env python3
"""AQ-0004 provisional accession validator; not a recovered Bureau standard."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

REQUIRED = ("record_id", "geography", "observation_start", "observation_end",
            "release_date", "retrieval_utc", "source_url", "license", "units",
            "sha256", "tags", "status", "sampling_frame", "boundary_flux")
COLUMNS = ("period", "population_start", "births", "deaths", "net_migration", "population_end")

def validate(manifest_path, csv_path):
    errors = []
    data = Path(csv_path).read_bytes()
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    for field in REQUIRED:
        if field not in manifest or manifest[field] in ("", None):
            errors.append("missing manifest field: " + field)
    digest = hashlib.sha256(data).hexdigest()
    if manifest.get("sha256") != digest:
        errors.append("sha256 mismatch: observed " + digest)
    tags = manifest.get("tags")
    for family in ("P", "R", "Q", "M", "E"):
        if not isinstance(tags, dict) or not tags.get(family):
            errors.append("missing/unknown tag family: " + family)
    if manifest.get("status") != "provisional":
        errors.append("status must be provisional")
    if manifest.get("units") != "persons":
        errors.append("units must be persons")
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    if not rows:
        errors.append("no observation rows")
    previous_end = None
    for index, row in enumerate(rows, 2):
        if any(not row.get(k) for k in COLUMNS):
            errors.append(f"row {index}: missing required field")
            continue
        try:
            p0, births, deaths, migration, p1 = [int(row[k]) for k in COLUMNS[1:]]
        except ValueError:
            errors.append(f"row {index}: nonintegral or nonnumeric person count")
            continue
        if min(p0, births, deaths, p1) < 0:
            errors.append(f"row {index}: negative stock/birth/death")
        if p1 != p0 + births - deaths + migration:
            errors.append(f"row {index}: population identity residual {p1 - (p0 + births - deaths + migration)} persons")
        if previous_end is not None and p0 != previous_end:
            errors.append(f"row {index}: inter-period stock discontinuity")
        previous_end = p1
    return {"status": "PASS" if not errors else "FAIL", "rows": len(rows),
            "observed_sha256": digest, "errors": errors,
            "admissibility": "not assessed; tag presence does not authorize point estimation"}

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: validate_accession.py manifest.json observations.csv")
    try:
        report = validate(sys.argv[1], sys.argv[2])
    except (OSError, ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        report = {"status": "FAIL", "errors": [str(exc)]}
    print(json.dumps(report, indent=2, sort_keys=True))
    sys.exit(report["status"] != "PASS")
