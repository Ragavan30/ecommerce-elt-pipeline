import argparse, csv, random, uuid
from datetime import datetime, timedelta
from pathlib import Path
from faker import Faker

fake = Faker()

def run(run_date: str, out_dir: str = "data/landing", initial: bool = False):
    random.seed(run_date); Faker.seed(run_date)      # same date -> same data
    day = datetime.strptime(run_date, "%Y-%m-%d")
    out = Path(out_dir) / run_date
    out.mkdir(parents=True, exist_ok=True)

    # Day 1 loads the whole customer base; later days send ~80 changed customers (updates -> SCD2)
    n = 2000 if initial else 80
    with open(out / "customers.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["customer_id", "name", "email", "city", "country", "updated_at"])
        for cid in random.sample(range(1, 2001), n):
            w.writerow([cid, fake.name(), fake.email(), fake.city(), fake.country(),
                        day + timedelta(hours=random.randint(0, 23))])

    orders, items = [], []
    for _ in range(random.randint(300, 500)):
        oid = str(uuid.UUID(int=random.getrandbits(128)))
        ts = day + timedelta(seconds=random.randint(0, 86399))
        orders.append([oid, random.randint(1, 2000), ts,
                       random.choice(["placed", "shipped", "delivered", "returned"]),
                       random.choice(["USD", "EUR", "GBP", "INR"])])
        for _ in range(random.randint(1, 4)):
            items.append([oid, random.randint(1, 20), random.randint(1, 5),
                          round(random.uniform(5, 200), 2)])

    for name, header, rows in [
        ("orders.csv", ["order_id", "customer_id", "order_ts", "status", "currency"], orders),
        ("order_items.csv", ["order_id", "product_id", "quantity", "unit_price"], items)]:
        with open(out / name, "w", newline="") as f:
            w = csv.writer(f); w.writerow(header); w.writerows(rows)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True); p.add_argument("--initial", action="store_true")
    a = p.parse_args(); run(a.date, initial=a.initial)
