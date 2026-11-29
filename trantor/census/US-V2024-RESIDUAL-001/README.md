# US-V2024-RESIDUAL-001 — candidate accession / unsigned

Terrestrial field: USA, Texas and California resident population, fixed state boundaries, July 1 2023 to July 1 2024 (flows through June 30 2024). Acquisition date 2026-11-29, during duty cycle beginning about 11:52 UTC. Release December 19 2024 (corrected Dec 20); vintage 2024, deliberately historical fixed edition, not latest. Publisher: U.S. Census Bureau, Population Estimates Program. Public-use federal statistical figures; source attribution required for this deposit; policy: https://www.census.gov/about/policies/citation.html and https://www.census.gov/about/policies/open-gov.html.

## Corpus D (partial)
- Source release CB24-213: https://www.census.gov/newsroom/press-releases/2024/population-estimates-international-migration.html ; exact state stock and change numbers retrieved from table 2 in the Spanish edition https://www.census.gov/newsroom/press-releases/2024/population-estimates-international-migration/population-estimates-international-migration-spanish.html ; natural change and net domestic/international migration from English release section Migration Drives State Growth. Both editions have common antecedent, not independent corroboration.
- census-v2024-extract.csv: locally authored transcription, UTF-8 LF, SHA-256 4ece2868256890c83a919d2d6985784ca1e782a992313a892a3ac4d6ab96249c. Original release HTML bytes not acquired, no source digest claimed. Row order Texas then California follows table 2 relative ordering. Commas removed from integers, English frame names and ISO dates supplied, no changes to numerical values. All seven numeric columns (including the two stock endpoints) are persons; flow columns are integrated counts over one year, not instantaneous rates. Natural change is births minus deaths, separate B and D unacquired. No per-record uncertainty interval supplied by the release; unknown, not zero. Figures are official estimates constructed from multiple inputs, not independently enumerated measurements.
- Expected raw source (not acquired): https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/state/totals/NST-EST2024-ALLDATA.csv ; schema locator https://www2.census.gov/programs-surveys/popest/technical-documentation/file-layouts/2020-2024/NST-EST2024-ALLDATA.pdf . Raw bytes, source SHA-256 and detailed fields pending.
- Methodology, December 2024, p. 2: https://www2.census.gov/programs-surveys/popest/technical-documentation/methodology/2020-2024/methods-statement-v2024.pdf . Subnational population estimates undergo consistency adjustments, which can leave a balancing residual. This source supports the interpretation but is not independent evidence of the numerical residual values.

## Provisional tag set T
P = derived compilation (official estimates transcribed from a statistical release); lineage cluster Census PEP V2024 shared by all rows. R = state aggregate, July 1 endpoints and one annual flow period; no cohorts. Q = provisional B single reliable publisher for reported values; no grade A, independent transcription check pending; source-byte integrity not established. M = unknown until target, time window, geographic frame and dependence specified. E = bound only as conservative default, no numerical bound computed or warranted without uncertainty data. Tags are family-level proposals, not recovered Bureau schema.

## Estimator class A (partial)
Exclude from point estimation because tags and raw evidence are incomplete. Integer accounting diagnostic permitted on reported figures; not a latent-state estimate. No extrapolation, no fitted model, no quantitative uncertainty bounds. Two states are not a closed national frame and their migration figures must not be assumed to cancel. Preserve boundary flows and residual as distinct fields.

## Executed diagnostic
The manual identity dP/dt=B-D+nu is tested in integrated form on published estimates: residual = P_end-P_start-(natural change+net domestic migration+net international migration). Do not attribute the unexplained amount to physical migration. 
```
$ python3 check_balance.py
sha256 4ece2868256890c83a919d2d6985784ca1e782a992313a892a3ac4d6ab96249c
Texas delta 562941 component_sum 563589 residual -648
California delta 232570 component_sum 231948 residual 622
$ sha256sum check_balance.py
3a4e77bc7593dc0286116ca4c393c24393d801846be13fd018effeaab9cab636  check_balance.py
```
The separate reported-change equality passes for both rows. Nonzero residuals are consistent with the published methodology, not independently verified against the official residual column. The diagnostic is not a complete validator.

## Retrieval failure
Local command: curl -fSL --max-time 20 -o nst-est2024-alldata.csv 'https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/state/totals/NST-EST2024-ALLDATA.csv'
Exit 6, Could not resolve host: www2.census.gov. Web fetch of same URL failed (400 unsupported content-type text/csv). World Bank population API web fetch also inaccessible. Search-rendered official releases supplied fallback figures; no raw HTML or CSV acquired. No authentication or detached attestation issued.

Catalogue coverage: one partial row family (P and aggregate flows, Tier 1); age cohorts, separate births/deaths, land/resources, physical and human capital, labour, issuer contract stocks, ratios, concentration, inequality, urbanisation, institutional/legitimacy/cohesion proxies, bath statistics and prices/spreads remain absent. No coordinate selection or usable complete S(q) claimed.
