"""Retrieve and reproduce the bounded AQ-0010 EIA state-generation accession."""

import argparse
import csv
import hashlib
import io
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

STATES = {"ME": "Maine", "NH": "New Hampshire", "VT": "Vermont"}
YEARS = range(2016, 2026)
KEYS = {(state, year) for state in STATES for year in YEARS}
URL = "https://www.eia.gov/electricity/data/state/annual_generation_state.xls"
RELEASE = "https://www.eia.gov/electricity/data/state/"
RIGHTS = "https://www.eia.gov/about/copyrights_reuse.php"
METHODS = "https://www.eia.gov/electricity/annual/pdf/tech_notes.pdf"
CAP = 10 * 1024 * 1024
RAW_CAP = CAP - 64 * 1024


def digest(data, algorithm="sha256"):
    return hashlib.new(algorithm, data).hexdigest()


def label(value):
    return " ".join(re.findall(r"[a-z0-9]+", str(value).lower()))


def header_columns(row):
    names = [label(cell) for cell in row]
    required = {
        "year": {"year"},
        "state": {"state", "state code"},
        "producer": {"type of producer", "producer type"},
        "energy": {"energy source"},
        "value": {
            "generation megawatthours", "net generation megawatthours",
            "generation megawatt hours", "net generation megawatt hours",
            "generation mwh", "net generation mwh",
        },
    }
    matches = {
        field: [i for i, name in enumerate(names) if name in aliases]
        for field, aliases in required.items()
    }
    if all(len(indices) == 1 for indices in matches.values()):
        return {field: indices[0] for field, indices in matches.items()}
    return None


def extract(raw):
    import xlrd

    if not raw.startswith(bytes.fromhex("D0CF11E0A1B11AE1")):
        raise ValueError("Source is not an OLE Excel workbook")
    workbook = xlrd.open_workbook(file_contents=raw, on_demand=True)
    results = {}
    recognized_sheets = []
    try:
        for sheet in workbook.sheets():
            columns = next(
                ((i, cols) for i in range(min(30, sheet.nrows))
                 if (cols := header_columns(sheet.row_values(i))) is not None),
                None,
            )
            if columns is None:
                continue
            header_index, fields = columns
            recognized_sheets.append({
                "name": sheet.name,
                "header_row": header_index + 1,
                "columns": {k: sheet.cell_value(header_index, v) for k, v in fields.items()},
            })
            for row_index in range(header_index + 1, sheet.nrows):
                row = sheet.row_values(row_index)
                producer = row[fields["producer"]]
                energy = row[fields["energy"]]
                if label(producer) not in {"total electric power industry", "all producers"}:
                    continue
                if label(energy) not in {"total", "all energy sources"}:
                    continue
                state = str(row[fields["state"]]).strip().upper()
                if state not in STATES:
                    continue
                source_year = row[fields["year"]]
                if not re.fullmatch(r"[0-9]{4}(?:\.0)?", str(source_year).strip()):
                    raise ValueError(f"Invalid year in {sheet.name} row {row_index + 1}")
                year = int(float(source_year))
                if year not in YEARS:
                    continue
                key = state, year
                if key in results:
                    raise ValueError(f"Duplicate state-year key: {key}")
                cell = sheet.cell(row_index, fields["value"])
                if cell.ctype == xlrd.XL_CELL_NUMBER:
                    if not math.isfinite(cell.value):
                        raise ValueError(f"Nonfinite generation for {key}")
                    value = str(int(cell.value)) if cell.value.is_integer() else str(cell.value)
                    flag = ""
                elif cell.ctype in {xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK}:
                    value, flag = "", "blank"
                elif cell.ctype == xlrd.XL_CELL_TEXT and cell.value.strip().upper() in {
                    "", "-", "--", "NA", "N/A", "NM", "W", "D", "*", ".",
                }:
                    value, flag = "", cell.value or "blank"
                else:
                    raise ValueError(f"Unexpected generation cell for {key}: {cell.value!r}")
                results[key] = {
                    "state_code": state, "state_name": STATES[state], "calendar_year": year,
                    "net_generation_mwh": value, "source_flag": flag, "source_sheet": sheet.name,
                    "source_row": row_index + 1,
                }
    finally:
        workbook.release_resources()
    if set(results) != KEYS:
        raise ValueError(f"Missing state-year keys: {sorted(KEYS - results.keys())}; "
                         f"recognized sheets: {recognized_sheets}")
    return [results[key] for key in sorted(results)], recognized_sheets, xlrd.__version__


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def download():
    request = Request(URL, headers={"Accept-Encoding": "identity", "User-Agent": "Streeling-AQ-0010/1.0"})
    with urlopen(request, timeout=30) as response:
        if response.status != 200 or urlsplit(response.url).hostname != "www.eia.gov":
            raise ValueError("Expected HTTP 200 from www.eia.gov")
        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("Unexpected content encoding")
        raw = response.read(RAW_CAP + 1)
        if len(raw) > RAW_CAP:
            raise ValueError("Workbook exceeds the retained-artifact budget")
        content_length = response.headers.get("Content-Length")
        if content_length is not None and len(raw) != int(content_length):
            raise ValueError("Downloaded length disagrees with Content-Length")
        return raw, {
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "requested_url": URL,
            "final_url": response.url,
            "status": response.status,
            "headers": {name: response.headers.get(name) for name in (
                "Content-Type", "Content-Length", "Last-Modified", "ETag", "Date"
            )},
        }


def run(output):
    output.mkdir()
    raw, transfer = download()
    raw_name = f"{digest(raw)}.xls"
    raw_path = output / raw_name
    raw_path.write_bytes(raw)
    (output / "transfer.json").write_text(json.dumps(transfer, indent=2) + "\n", encoding="utf-8")
    rows, sheets, xlrd_version = extract(raw_path.read_bytes())
    normalized = csv_bytes(rows)
    csv_path = output / "net-generation.csv"
    csv_path.write_bytes(normalized)
    reproduced, _, _ = extract(raw_path.read_bytes())
    if csv_bytes(reproduced) != csv_path.read_bytes():
        raise ValueError("Offline reproduction differs")
    missing = [f"{r['state_code']}-{r['calendar_year']}" for r in rows if r["source_flag"]]
    manifest = {
        "assignment": "AQ-0010", "collection": "TR-0006", "depositor": "Sera Neral",
        "status": "unsigned candidate, pending independent review",
        "starting_loom_revision": "b4575e3312b73fe58360f7f9cc0598152b1bf41a",
        "publisher": "U.S. Energy Information Administration",
        "title": "Net Generation by State by Type of Producer by Energy Source",
        "vintage": "Final annual data for 2025 (historical state workbook)",
        "release_date": "2026-10-07", "release_url": RELEASE, "transfer": transfer,
        "rights": {"status": "Public domain per publisher", "url": RIGHTS},
        "methodology_url": METHODS,
        "scope": {
            "year_start": min(YEARS), "year_end": max(YEARS), "states": STATES,
            "observation_interval": "calendar year", "units": "megawatthours",
            "support": "plants in each named state covered by the publisher's series",
            "definition": "Net electrical energy generated, after power used for station service and auxiliaries",
            "aggregation": "publisher's total electric power industry and total energy source",
            "boundary_flows": "Interstate transactions and retail consumption are outside this series",
        },
        "raw": {"name": raw_name, "bytes": len(raw), "sha256": digest(raw), "sha512": digest(raw, "sha512")},
        "normalized": {"name": csv_path.name, "bytes": len(normalized), "sha256": digest(normalized)},
        "instrument": {
            "file": "acquire.py", "sha256": digest(Path(__file__).read_bytes()),
            "python": sys.version.split()[0], "xlrd": xlrd_version, "workbook_headers": sheets,
            "reproduce": "python3 acquire.py reproduce <workbook> <output.csv>",
        },
        "results": {
            "expected_records": len(KEYS), "records": len(rows),
            "numeric_values": len(rows) - len(missing), "missing_values": len(missing),
            "missing_keys": missing, "unique_complete_state_year_keys": True,
            "mwh_header_verified": True, "offline_reproduction_byte_identical": True,
        },
        "tags": {
            "P": "Derived compilation from plant survey reports; may include estimates or imputation",
            "R": "Annual, state aggregate",
            "Q": "Provisional B (single official publisher); independent corroboration pending",
            "M": "Publisher's annual and spatial aggregation",
            "E": "Bound only pending admissibility review",
        },
        "open_provenance": [
            "Selected cell-level shares of measured, estimated and imputed generation are unknown.",
            "The workbook URL is mutable; the digest identifies only the bytes captured at retrieval.",
            "Historical revisions across release vintages and any row-level uncertainty intervals were not established.",
        ],
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    total = sum(file.stat().st_size for file in output.iterdir())
    if total > CAP:
        raise ValueError("Retained artifacts exceed budget")
    print("MANIFEST " + json.dumps(manifest, sort_keys=True))
    for row in normalized.decode().splitlines():
        print(f"CSV {row}")
    print(f"STORAGE {total} bytes including workbook, transfer record, CSV, and manifest")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fetch = commands.add_parser("acquire")
    fetch.add_argument("output", type=Path)
    reproduce = commands.add_parser("reproduce")
    reproduce.add_argument("workbook", type=Path)
    reproduce.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "acquire":
        run(args.output)
    else:
        rows, _, _ = extract(args.workbook.read_bytes())
        with args.output.open("xb") as output:
            output.write(csv_bytes(rows))


if __name__ == "__main__":
    main()
