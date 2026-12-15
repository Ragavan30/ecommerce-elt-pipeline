# E-commerce ELT Pipeline: Python + DuckDB + dbt

An end-to-end, production-style ELT pipeline that runs daily on GitHub Actions and costs nothing.

```mermaid
flowchart LR
    A[Python: Faker orders data] --> C[Landing zone: dated CSV files]
    B[Frankfurter FX API] --> C
    C -->|idempotent load + audit columns| D[(DuckDB: raw schema)]
    D --> E[dbt staging: clean, cast, dedupe]
    E --> F[dbt intermediate: joins, FX conversion]
    F --> G[dbt marts: star schema]
    E --> H[Snapshot: SCD Type 2 customers]
    H --> G
    G --> I[Tests + freshness checks]
    J[GitHub Actions: daily schedule + PR CI] -.-> A
```

## What it demonstrates
| Concept | Where |
|---|---|
| ELT with an immutable RAW layer and audit columns (`_source_file`, `_loaded_at`) | `load/load_to_duckdb.py` |
| Idempotent loads: re-running a day does nothing | `raw._load_log` |
| Medallion layers: staging, intermediate, marts | `dbt_project/models/` |
| Incremental model (delete+insert) | `fct_orders` |
| SCD Type 2 history | `snapshots/snapshots.yml` |
| Star schema: facts and dimensions | `fct_orders`, `dim_customers`, `dim_products`, `dim_date` |
| Data quality: generic, singular and source freshness tests | `_marts.yml`, `tests/` |
| Dev / prod targets and schema naming macro | `profiles.yml`, `macros/` |
| Daily scheduled run + pull-request CI | `.github/workflows/` |

## Run it locally
```bash
python -m venv .venv
pip install -r requirements.txt
python pipeline.py --start 2026-12-01 --end 2026-12-14 --target dev
cd dbt_project && dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir .
```

## Design decisions
- **Why ELT:** raw data is loaded untouched, so transformations can be replayed without re-extracting.
- **Idempotency:** a load log skips files already loaded, and incremental models delete and re-insert on the key.
- **Late data:** the incremental filter uses `loaded_at`, so late-arriving records are still picked up.
- **Why DuckDB:** zero cost and no expiring trial. The dbt models port to Snowflake by changing the adapter and profile.

## Possible extensions
Snowflake target, Streamlit dashboard on `mart_daily_revenue`, `dbt-expectations`, data contracts, failure alerts.

## Screenshots
![Lineage](docs/lineage.png)
![Idempotent load](docs/idempotency.png)
![SCD2 history](docs/scd2.png)
![GitHub Actions](docs/actions.png)
