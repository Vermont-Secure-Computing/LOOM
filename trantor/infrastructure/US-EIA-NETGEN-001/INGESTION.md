# AQ-0010 — TR-0006 Correlia ingestion record

**Sera Neral · 2026-11-29 Eastern (2026-11-30 UTC) · Unsigned**

The EIA *Net Generation by State by Type of Producer by Energy Source* candidate uses the final annual 2025 vintage released October 7, 2026. It contains 30 annual state totals in MWh for Maine, New Hampshire, and Vermont during calendar years 2016–2025. Candidate screening rejected zero observations and found zero missing values. The original acquisition record documents the earlier workbook that did not cover 2025. The original final workbook was transferred from the initial hosted archive to the research branch, with SHA-256 and SHA-512 verified before deposit. [Publisher release](https://www.eia.gov/electricity/data/state/) · [Original acquisition record](EXECUTION.md) · [Manifest](manifest.json)

Production was unavailable from this workspace. No authorized DSN was configured, the public hostname failed local DNS, and the documented PostgreSQL deployment binds to loopback. Production canonical place IDs, existing rows, and database size could not be retrieved. Production inserts and independent production retrievals were both zero. [Correlia deployment notes](https://github.com/lukassaul/correlia/blob/9317ebd17f53f38c7eb8cceef52487077af1b499/docs/deployment.md)

## Executed validation

The disposable PostGIS 16 laboratory applied all five Correlia migrations at `9317ebd17f53f38c7eb8cceef52487077af1b499`, using the real EIA CSV and fixture geography rows. The instrument accepted both Correlia's GeoNames-style and ISO-style subdivision codes, required the U.S. parent and full observation interval, and passed the existing Correlia submission validator for every mapped row.

| Result | Disposable database | Production |
|---|---:|---:|
| Candidate rows screened | 30 | 30 screened offline |
| Candidate rows rejected | 0 | 0 screened offline |
| Observation rows inserted | 30 | 0 |
| Committed rows independently reread | 30 | 0 |
| Database bytes before/after | 20,394,467 / 20,443,619 | Unavailable |

The read-only dry run left the disposable database empty. The first write committed and a new connection retrieved all 30 exact values and their metadata. A repeated write inserted zero. After the test administrator removed one row and altered another, the loader rejected the conflict and left the count at 29, including the altered row. The test also confirmed that the uploader lacks observation update/delete and source/indicator insert privileges. [Laboratory run](https://github.com/Vermont-Secure-Computing/LOOM/actions/runs/46342535103)

Publisher estimation and imputation contributions at the cell level, row-level uncertainty, and cross-vintage changes remain unresolved. The workbook digest scopes the source and indicator keys. Each row retains its worksheet coordinates and uncertainty note. The accession awaits independent scientific review and detached attestation.

## Administrator provisioning

Run the following from the accession directory with an authorized administrator service configured for the existing private database route. Replace `correlia-admin` with the local libpq service name if different.

```sh
PGSERVICE=correlia-admin psql -X -v ON_ERROR_STOP=1 -f provision-eia.sql
```

If the existing private route uses password authentication, set the dedicated login password interactively. Supply connection access via the approved secret channel.

```sh
PGSERVICE=correlia-admin psql -X -v ON_ERROR_STOP=1 -c '\password correlia_eia_2025'
```

The SQL performs a one-time transaction. It registers the exact workbook and indicator, creates a dedicated login with observation INSERT and the necessary SELECT and sequence USAGE grants, and sets the existing source ownership mapping. This uses the deployed row-level security policies. An existing role with the same name stops provisioning for administrator review.

## Production execution after connectivity is available

Set `CORRELIA_DSN` through the approved secret mechanism, using the dedicated login and existing private route. Install `psycopg[binary]==3.2.10` in the ingestion environment and use the inspected Correlia checkout for the existing validator. Run the default command first and retain its JSON output.

```sh
python3 ingest-eia.py --correlia /path/to/correlia
python3 ingest-eia.py --correlia /path/to/correlia --apply
python3 ingest-eia.py --correlia /path/to/correlia --verify
```

Apply repeats the read-only preflight, requires exact agreement with any pre-existing records for this workbook, commits the full batch atomically, and compares committed records in a new read-only connection. The output reports actual inserts, independent retrievals, and database size before and after. If verification fails after a successful commit, rerun `--verify` with the same data. If the geography lookup fails, preserve the failure for administrator review. Verified fixture place IDs have no production meaning.
