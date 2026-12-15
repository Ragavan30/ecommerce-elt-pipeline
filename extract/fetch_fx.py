import argparse, csv, requests
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def run(run_date: str, out_dir: str = "data/landing"):
    s = requests.Session()
    s.mount("https://", HTTPAdapter(max_retries=Retry(
        total=5, backoff_factor=2, status_forcelist=[429, 500, 502, 503])))
    # If this URL ever changes, check the Frankfurter docs
    r = s.get(f"https://api.frankfurter.dev/v1/{run_date}",
              params={"base": "USD", "symbols": "EUR,GBP,INR"}, timeout=30)
    r.raise_for_status()
    data = r.json()
    out = Path(out_dir) / run_date; out.mkdir(parents=True, exist_ok=True)
    with open(out / "fx_rates.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["rate_date", "currency", "rate_vs_usd"])
        w.writerow([run_date, "USD", 1.0])
        for cur, rate in data["rates"].items():   # weekends return Friday's rate, stamped with run_date
            w.writerow([run_date, cur, rate])

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--date", required=True)
    run(p.parse_args().date)
