import argparse, subprocess
from datetime import date, timedelta
from pathlib import Path
from extract.generate_data import run as gen
from extract.fetch_fx import run as fx
from load.load_to_duckdb import load_day, DB

def dbt(*args):
    subprocess.run(["dbt", *args, "--profiles-dir", "."], cwd="dbt_project", check=True)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--start", required=True); p.add_argument("--end", required=True)
    p.add_argument("--target", default="dev"); p.add_argument("--skip-dbt", action="store_true")
    a = p.parse_args()

    first = not Path(DB).exists()          # brand-new warehouse -> load full customer base
    if not a.skip_dbt: dbt("deps")
    d, end = date.fromisoformat(a.start), date.fromisoformat(a.end)
    while d <= end:
        ds = d.isoformat()
        gen(ds, initial=first); first = False
        fx(ds); load_day(ds)
        if not a.skip_dbt:
            dbt("build", "--target", a.target)   # per day, so snapshots capture each day's history
        d += timedelta(days=1)
    if not a.skip_dbt:
        dbt("source", "freshness", "--target", a.target)
