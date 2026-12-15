import argparse, csv, logging, requests
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("fx")

# Last-resort rates, only used if the API is down and no earlier file exists
FALLBACK = {"EUR": 0.85, "GBP": 0.75, "INR": 85.0}

def _fetch(run_date):
    s = requests.Session()
    s.mount("https://", HTTPAdapter(max_retries=Retry(
        total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])))
    r = s.get(f"https://api.frankfurter.dev/v1/{run_date}",
              params={"base": "USD", "symbols": "EUR,GBP,INR"}, timeout=(5, 15))
    r.raise_for_status()
    return r.json()["rates"]

def _previous_rates(run_date, out_dir):
    base = Path(out_dir)
    for d in sorted((p for p in base.iterdir() if p.is_dir() and p.name < run_date), reverse=True):
        f = d / "fx_rates.csv"
        if f.exists():
            with open(f) as fh:
                return {r["currency"]: float(r["rate_vs_usd"])
                        for r in csv.DictReader(fh) if r["currency"] != "USD"}
    return None

def run(run_date: str, out_dir: str = "data/landing"):
    out = Path(out_dir) / run_date
    out.mkdir(parents=True, exist_ok=True)
    target = out / "fx_rates.csv"
    if target.exists():
        log.info("SKIP fx %s (already extracted)", run_date)
        return
    try:
        rates = _fetch(run_date)
    except requests.RequestException as e:
        rates = _previous_rates(run_date, out_dir)
        if rates:
            log.warning("FX API failed (%s). Carrying forward last known rates for %s", e, run_date)
        else:
            log.warning("FX API failed (%s) and no earlier file exists. Using static fallback for %s", e, run_date)
            rates = FALLBACK
    with open(target, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rate_date", "currency", "rate_vs_usd"])
        w.writerow([run_date, "USD", 1.0])
        for cur, rate in rates.items():
            w.writerow([run_date, cur, rate])

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--date", required=True)
    run(p.parse_args().date)
