# TTC Delay Insights

**A deterministic ETL, PostgreSQL, FastAPI, and React project for exploring
public TTC bus, subway, and streetcar delay records.**

[![Quality](https://github.com/Eddie000321/ttc-delay-insights/actions/workflows/quality.yml/badge.svg)](https://github.com/Eddie000321/ttc-delay-insights/actions/workflows/quality.yml)
[![Portfolio entry](https://img.shields.io/badge/Portfolio-Project_Entry-006f9c)](https://eddie000321.github.io/#project-ttc-delay-insights)
![Python](https://img.shields.io/badge/Python-ETL-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-087EA4?logo=react&logoColor=white)

## At a glance

| Area | Evidence |
| --- | --- |
| Dataset | About 1.01 million public bus, subway, and streetcar delay records, 2014 to July 2025 |
| Pipeline | Deterministic Excel/CSV normalization with source provenance and validation |
| Verification | Network-free ETL tests plus frontend typecheck and production build |
| Delivery | PostgreSQL reporting, FastAPI analytics endpoints, and React/Chart.js views |
| Boundary | Descriptive public-data analysis; no service prediction or operational control claim |

## Analysis preview

| Monthly events by mode | Top subway stations, 2025 |
| --- | --- |
| ![Monthly TTC delay events split by mode](reports/figures/monthly_by_mode.png) | ![Top subway stations by delay events in 2025](reports/figures/top_stations_subway_2025.png) |

## System flow

```mermaid
flowchart LR
    Source[Toronto Open Data files] --> ETL[Deterministic Python ETL]
    ETL --> Validate[Schema and quality checks]
    Validate --> CSV[Normalized CSV]
    CSV --> PostgreSQL[(PostgreSQL 16)]
    PostgreSQL --> API[FastAPI analytics]
    API --> UI[React + Chart.js]
    PostgreSQL --> SQL[Parameterized SQL reports]
```

## Goal

- Collect, clean, and load TTC Subway, Streetcar, and Bus delay data (2014–present) to explore “Why does the TTC experience frequent delays?” using a database- and SQL‑first workflow.
- Scope: BI tools (e.g., Power BI / Looker Studio) are intentionally out of scope; this project focuses on ETL, PostgreSQL, and SQL analysis.

## Data Sources

- Official: Toronto Open Data Portal (TTC delays datasets)
- Formats: historical Excel (monthly sheets) and newer CSV files
- Periods included: bus 2014 to July 2025 without 2021, streetcar 2014 to July 2025, subway 2018 to July 2025
- Modes: Subway, Streetcar, Bus
- Scale characteristics: Bus > Subway > Streetcar
- Typical columns: Date, Time, Day, Station, Line, Code, Min Delay, Min Gap, Bound, Vehicle

## Stack

- Python + Pandas: convert and standardize raw Excel/CSV into cleaned CSV
- Docker + PostgreSQL 16: load and manage the database
- FastAPI + SQLAlchemy: lightweight analytics API over Postgres
- Vite + React + Chart.js: interactive frontend consuming the API
- psql / DataGrip / pgAdmin: DB access and query execution
- Default connection (docker-compose): host `localhost:5433`, DB/USER/PASS `ttc`

## Quickstart

- Prerequisites:
  - Docker + Docker Compose
  - Python 3.10+ with pip packages: `pandas`, `openpyxl`
  - Node.js `^20.19.0 || >=22.12.0` for frontend (Vite 8 + React)
- Setup:
  - Create venv and install deps:
    - `python -m venv .venv && source .venv/bin/activate`
    - `python -m pip install -U pip pandas openpyxl`
  - Place raw files:
    - Subway: `data/raw/raw_subway`
    - Streetcar: `data/raw/raw_streetcar`
    - Bus: `data/raw/raw_bus`
    - Optional: `Code Descriptions.csv` inside subway/streetcar folders for cause descriptions
- Run ETL:
  - `python etl_scripts/etl.py`
  - Outputs: `data/processed/subway_delays.csv`, `data/processed/streetcar_delays.csv`, `data/processed/bus_delays.csv`, `data/processed/ttc_delays.csv` (about 280 MB in total, so they are not tracked in Git)
- Start DB:
  - `docker-compose up -d`
  - Initializes schema, imports CSV, and creates indexes automatically
  - Mounts: host `./data/processed` → container `/import`; `COPY` reads `/import/ttc_delays.csv`
- Connect and explore:
  - `psql -h localhost -p 5433 -U ttc -d ttc`
  - Example report: `psql -h localhost -p 5433 -U ttc -d ttc -v source='subway' -v from='2024-01-01' -v to='2024-12-31' -f sql/reporting/top_stations.sql`

## Frontend + API (Local)

- API (FastAPI):
  - `python -m venv .venv && source .venv/bin/activate`
  - `pip install -r api/requirements.txt`
  - `uvicorn api.main:app --reload --port 8000`
- Frontend (Vite + React):
  - `cd web && cp .env.example .env`  # optional; Vite dev proxy handles `/api`
  - `npm install`
  - `npm run dev`
- Notes:
  - Vite dev server proxies `/api` to `http://localhost:8000` by default; or set `VITE_API_URL` in `web/.env`.
  - See `docs/frontend.md` for endpoint list and details.

## Quality Checks

- ETL smoke/unit tests (uses Python's standard-library test runner plus the project runtime dependency `pandas`):
  - `python -m unittest discover -s tests -v`
- Frontend production build and TypeScript check:
  - `cd web && npm ci && npm run build`

## ETL Pipeline

- Extract:
  - Download yearly/monthly TTC delay files from Toronto Open Data (Excel/CSV) for Subway, Streetcar, Bus.
- Transform:
  - Read every monthly sheet of the 2014–2021 workbooks and merge them
  - Standardize columns and date/time formats
  - Normalize direction to N/E/S/W (or NULL)
  - Add `source` column (subway/streetcar/bus)
  - Join `Code Descriptions.csv` (if available) to add `description`
- Load:
  - COPY the unified CSV into PostgreSQL (Docker container mount)
  - Single fact table `ttc_delays` with indexing and constraints
- Validation:
  - `etl_scripts/validate.py` checks required columns, nulls, ranges, categories, month coverage, and duplicate candidates

## Files

- ETL: `etl_scripts/etl.py`
- Validation: `etl_scripts/validate.py`
- Flow & rules: `docs/etl_flow.md`, `docs/mapping_rules.md`
- Data dictionary: `docs/data_dictionary.md`
- Frontend + API: `docs/frontend.md`
- Docker: `docker-compose.yml`

## Data Model

- Primary (split by mode):
  - Tables: `ttc_delays_subway`, `ttc_delays_streetcar`, `ttc_delays_bus`
  - Columns (each): `date`, `time`, `day`, `station`, `line`, `bound` (N/E/S/W), `code`, `min_delay`, `min_gap`, `vehicle`, `raw_file`
  - Indexes: `(date)`, `(line)`, `(station)`
  - SQL: `db/init/006_schema_split.sql`, `db/init/007_import_split.sql`
- Code dictionaries (per mode):
  - Tables: `ttc_code_dictionary_subway`, `ttc_code_dictionary_streetcar`, `ttc_code_dictionary_bus`
  - SQL: `db/init/008_code_dictionary_split.sql`, `db/init/009_import_code_dictionary_split.sql`
- Views (with descriptions):
  - `sql/views/vw_split_with_desc.sql` → `vw_subway_with_desc`, `vw_streetcar_with_desc`, `vw_bus_with_desc`, and optional `vw_delays_all_with_desc`
- Legacy/optional unified table remains available for compatibility:
  - `ttc_delays` + `ttc_code_dictionary` (see `db/init/001_schema.sql`…`005_import_code_dictionary.sql`)

## SQL Usage

- Exploration: `sql/exploration/sample_queries.sql`
- Reporting:
  - Top stations with parameters: `sql/reporting/top_stations.sql`
  - Monthly by mode: `sql/reporting/monthly_by_mode.sql`
- Views / Materialized views:
  - Split views with description: `sql/views/vw_split_with_desc.sql`
  - Daily counts (legacy unified): `sql/views/vw_daily_counts.sql`
  - Materialized monthly counts (+ refresh): `sql/materialized/mv_monthly_counts.sql`, `sql/materialized/refresh.sql`
- Common psql params include: `sql/snippets/date_params.psql`
- Folder overview: `sql/README.md`

## Repository Structure

- `etl_scripts/`: ETL and validation scripts
- `data/raw/`: user‑provided raw inputs
- `data/processed/`: cleaned CSV outputs
- `db/init/`: schema, import, indexes for Postgres init
- `sql/`: exploration, reporting, views, materialized views, snippets
- `docs/`: data dictionary, ETL flow, mapping rules, findings
- `api/`: FastAPI app exposing analytics endpoints
- `web/`: Vite + React frontend consuming the API
- `docker-compose.yml`: Postgres service (port 5433)

## Findings (Early)

- Bus: the most records (about 58,000 a year) and the longest delays (median 10 minutes)
- Streetcar: about 14,000 records a year with a median of 8 minutes
- Subway: about 21,000 records a year, of which 61% list zero minutes
- Common causes: mechanical problems on buses and streetcars; disorderly patrons and ill customers on the subway
- Details: `docs/findings.md`

## Roadmap

- Orchestration: schedule ETL with Airflow or Prefect
- API: implemented (FastAPI + SQLAlchemy). Next: deploy and add caching/MTV refresh schedules
- Forecasting: ML for route‑level delay probability

## Future: Python Visualizations (Matplotlib/Pandas)

- Intent: Code‑centric visuals (no BI tools), suitable for quick EDA or lightweight reporting.
- Data sources:
  - From CSV: `data/processed/ttc_delays.csv`
  - From DB: SQLAlchemy/psycopg with URL `postgresql+psycopg://ttc:ttc@localhost:5433/ttc`
- Example from cleaned CSV:
  ```python
  import pandas as pd
  import matplotlib.pyplot as plt

  df = pd.read_csv('data/processed/ttc_delays.csv', parse_dates=['date'])
  monthly = df.groupby([df['date'].dt.to_period('M'), 'source']).size().unstack(fill_value=0)
  monthly.index = monthly.index.to_timestamp()
  monthly.plot(kind='line', figsize=(10, 4))
  plt.title('Monthly Delay Events by Mode')
  plt.ylabel('Count')
  plt.xlabel('Month')
  plt.tight_layout()
  plt.show()
  ```
- Potential charts: monthly counts by mode; top stations bar chart; cause distribution; peak‑hour histograms

## Generate Figures

- Run (all modes): `python analysis/visualize.py`
- Run (specific mode/year): `python analysis/visualize.py --mode subway --year 2024`
- Run (aggregate all years):
  - All modes: `python analysis/visualize.py --mode all --all-years`
  - Single mode: `python analysis/visualize.py --mode subway --all-years`
- Defaults: reads `data/processed/ttc_delays.csv`, code dictionary from `data/processed/codes_all.csv`, writes PNGs to `reports/figures/`
- Outputs:
  - `monthly_by_mode.png`
  - `top_stations_<mode>_<year>.png` (or `<mode>_all.png` when `--all-years`)
  - `causes_<mode>_<year>.png` (uses per‑mode descriptions; `<mode>_all.png` when `--all-years`)
  - `peak_hour_<mode>_<year>.png` (or `<mode>_all.png` when `--all-years`)
  - `delay_hist_<mode>_<year>.png` (or `<mode>_all.png` when `--all-years`)

## License & Attribution

- Data: Toronto Open Data Portal (TTC delays).

<!--
Portfolio Roles (hidden for portfolio use):
- Data Analyst: aggregation and SQL-based analysis
- SQL Developer: schema design and query authoring
- (Light) Data Engineer: ETL pipeline, Docker/Postgres operations
- Junior DBA: indexing, performance/capacity considerations
-->
