select cast(d as date) as date_day, year(d) as year, month(d) as month,
       dayname(d) as day_name, isodow(d) in (6, 7) as is_weekend
from generate_series(date '2026-01-01', date '2027-12-31', interval 1 day) t(d)
