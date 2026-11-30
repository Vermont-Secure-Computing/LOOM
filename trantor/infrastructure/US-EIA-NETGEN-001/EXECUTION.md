# AQ-0010 — TR-0006 EIA state net generation

**Sera Neral · Executed 2026-11-29 Eastern (2026-11-30 UTC) · Unsigned candidate**

The bounded AQ-0010 claim covers all-producer, all-energy-source net electricity generation for Maine, New Hampshire, and Vermont for calendar years 2016–2025. The starting LOOM revision was `b4575e3312b73fe58360f7f9cc0598152b1bf41a`. This accession supplements the reserved TR-0006 collection. The standing AQ-0010 assignment remains open. No docket amendment is proposed.

## Retrieval and custody

Local DNS could not resolve the EIA host. The read-only GitHub-hosted job used a dedicated LOOM research branch and the publicly served EIA workbook. The first run retrieved the legacy `.xls` endpoint. Its final worksheet ended in 2024, so the validation reported all three 2025 keys missing and published no candidate CSV. The raw response and transfer record from that attempt remain in a 1,459,198-byte archive. [First run](https://github.com/Vermont-Secure-Computing/LOOM/actions/runs/46337739026) · [First-run archive](https://github.com/Vermont-Secure-Computing/LOOM/actions/runs/46337739026/artifacts/15340302556)

The second run followed the current release’s `.xlsx` link. It returned HTTP 200 at 02:26:04 UTC on November 30, 2026. The workflow saved the exact 2,681,286-byte workbook under its SHA-256 filename and computed SHA-256 and SHA-512. The manifest records the HTTP metadata, publisher release, file digests, and worksheet coordinates. The combined runner output was 2,687,762 bytes before compression, under the 10 MiB cap. The archive is 2,431,633 bytes and expires February 28, 2027 at 02:25:56 UTC. Keep a durable copy identified by the manifest’s workbook digest before the artifact expires. The EIA workbook URL may change in place. [Publisher release](https://www.eia.gov/electricity/data/state/) · [Final run](https://github.com/Vermont-Secure-Computing/LOOM/actions/runs/46340833717) · [Workbook and run evidence](https://github.com/Vermont-Secure-Computing/LOOM/actions/runs/46340833717/artifacts/15341398876)

## Validation

| Check | Result |
|---|---|
| Worksheet and unit | `Net_Generation_1990-2025 Final`, header row 2, `GENERATION (Megawatthours)` |
| Coverage | Maine, New Hampshire, Vermont, 2016–2025 inclusive |
| State-year keys | 30 expected, 30 unique, 10 per state |
| Values | 30 finite numeric values, 0 missing values, 0 source flags on selected cells |
| Reproduction | Second parse from disk reproduced the 2,011-byte CSV byte for byte |
| Local evidence check | Confirmed key coverage, unique source coordinates, numeric values, and SHA-256 of the CSV and instrument |

The figures are EIA’s published aggregates from plant survey reports. Cell-level contributions from reported, estimated, and imputed generation, any row-level uncertainty, and the extent of revisions relative to earlier vintages remain unresolved. The release is documented separately from the workbook’s HTTP Last-Modified date. This extract covers annual generation within state boundaries. Retail consumption, capacity, and interstate electricity flows require other series. The reliability tag is provisional pending independent review. [EIA methodology](https://www.eia.gov/electricity/annual/pdf/tech_notes.pdf)

## Reproduce from retained bytes

Use Python and `openpyxl==3.1.5` with `et-xmlfile==2.0.0`. The hosted run used Python 3.12.3. After extracting the run archive, verify the workbook SHA-256 and SHA-512 against `manifest.json`. Run the following from this accession directory with the actual workbook path. Compare the reproduced CSV’s SHA-256 with the manifest.

```sh
python3 acquire.py reproduce /path/to/digest-named-workbook.xlsx reproduced.csv
sha256sum reproduced.csv net-generation.csv
```

The branch contains the parser, normalized data, provenance manifest and this record. Raw evidence resides in the linked run archive. Production services and the Correlia database were untouched. Admission, detached attestation, and independent review are pending.
