import logging
from datetime import datetime, timezone
from pathlib import Path
import duckdb

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("load")
DB = "warehouse.duckdb"

SCHEMAS = {
    "customers": {"customer_id": "INTEGER", "name": "VARCHAR", "email": "VARCHAR",
                  "city": "VARCHAR", "country": "VARCHAR", "updated_at": "TIMESTAMP"},
    "orders": {"order_id": "VARCHAR", "customer_id": "INTEGER", "order_ts": "TIMESTAMP",
               "status": "VARCHAR", "currency": "VARCHAR"},
    "order_items": {"order_id": "VARCHAR", "product_id": "INTEGER", "quantity": "INTEGER",
                    "unit_price": "DECIMAL(10,2)"},
    "fx_rates": {"rate_date": "DATE", "currency": "VARCHAR", "rate_vs_usd": "DECIMAL(12,6)"},
}

def load_day(run_date: str, landing: str = "data/landing", db: str = DB):
    loaded_at = datetime.now(timezone.utc).replace(tzinfo=None)   # one timestamp per run
    con = duckdb.connect(db)
    con.execute("create schema if not exists raw")
    con.execute("""create table if not exists raw._load_log (
        source_file varchar primary key, table_name varchar,
        rows_loaded bigint, loaded_at timestamp)""")
    try:
        con.execute("begin")
        for table, cols in SCHEMAS.items():
            path = Path(landing) / run_date / f"{table}.csv"
            if not path.exists():
                raise FileNotFoundError(path)
            src = f"{run_date}/{table}.csv"
            ddl = ", ".join(f"{c} {t}" for c, t in cols.items())
            con.execute(f"create table if not exists raw.{table} "
                        f"({ddl}, _source_file varchar, _loaded_at timestamp)")
            if con.execute("select count(*) from raw._load_log where source_file = ?",
                           [src]).fetchone()[0]:
                log.info("SKIP %s (already loaded)", src); continue
            con.execute(f"""insert into raw.{table}
                select *, ?::varchar, ?::timestamp
                from read_csv('{path.as_posix()}', header=true, columns={cols})""",
                        [src, loaded_at])
            n = con.execute(f"select count(*) from raw.{table} where _source_file = ?",
                            [src]).fetchone()[0]
            con.execute("insert into raw._load_log values (?, ?, ?, ?)", [src, table, n, loaded_at])
            log.info("LOADED %s: %s rows", src, n)
        con.execute("commit")
    except Exception:
        con.execute("rollback"); raise
    finally:
        con.close()
