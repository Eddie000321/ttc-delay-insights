# ETL Flow – TTC Delay Project

This document outlines the Extract, Transform, Load (ETL) pipeline and the exact paths used in this repository.

## Extract

- Source: Toronto Open Data portal
- Files: Excel (older years, monthly sheets) and CSV (recent years)
- Services: bus, subway, streetcar
- Meta files handling: files containing `readme`, `sample` or `delay-codes` are ignored; `Code Descriptions.csv` is not ingested as data rows and is used only for code-to-description joining.

## Transform

- Scripts: `etl_scripts/etl.py`
- Read every sheet of a workbook: the 2014–2021 files keep one sheet per month
- Unify column names across modes, and across sheets that rename columns
- Parse date/time into consistent formats
- Normalize `bound` to `N/E/S/W` or NULL
- Coerce numeric fields; missing or invalid values remain NULL
- Join code descriptions when available (subway/streetcar) to add `description`
- Output: cleaned CSV files in `data/processed/`

## Load

- Target: PostgreSQL (via Docker Compose)
- Compose file: `docker-compose.yml` (host port `5433` → container `5432`)
- Mounts: host `./data/processed` → container `/import` (read-only)
- Primary schema (split by mode):
  - Tables: `ttc_delays_subway`, `ttc_delays_streetcar`, `ttc_delays_bus` (`db/init/006_schema_split.sql`)
  - Load: `COPY` from `/import/subway_delays.csv`, `/import/streetcar_delays.csv`, `/import/bus_delays.csv` (`db/init/007_import_split.sql`)
  - Dictionaries: `ttc_code_dictionary_subway|streetcar|bus` with `codes_*.csv` (`db/init/008/009_*.sql`)
- Legacy (optional) unified table remains available: `ttc_delays` + `ttc_code_dictionary` (`db/init/001`–`005`)
- Additional: materialized view `mv_monthly_counts` and refresh script are provided.
  - Create (first time): `psql -h localhost -p 5433 -U ttc -d ttc -f sql/materialized/mv_monthly_counts.sql`
  - Refresh: `psql -h localhost -p 5433 -U ttc -d ttc -f sql/materialized/refresh.sql`

## Tools

- Python (Pandas) for transformation
- psql / COPY command for loading
- Docker for environment reproducibility

## Validation

- Script: `etl_scripts/validate.py`
- Checks required columns, nulls, value ranges, categories, and duplicate candidates
- Lists every year of a mode that does not cover 12 months, the sign of a missing file or an unread sheet
- Database constraints will reject invalid rows on load; fix issues in ETL before loading.

## Code Dictionaries (per mode)

- ETL emits per-mode code dictionaries: `data/processed/codes_subway.csv`, `codes_streetcar.csv`, `codes_bus.csv` (when available). A unified `codes_all.csv` is also written for compatibility.
- Database loads per-mode dictionaries into `ttc_code_dictionary_*` via `db/init/009_import_code_dictionary_split.sql`.
- Use split views `vw_subway_with_desc`, `vw_streetcar_with_desc`, `vw_bus_with_desc` for resolved descriptions.
