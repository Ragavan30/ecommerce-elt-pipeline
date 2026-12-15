select order_date, currency,
       count(*)                        as orders,
       sum(total_units)                as units,
       sum(order_amount_usd)           as revenue_usd,
       round(avg(order_amount_usd), 2) as avg_order_value_usd
from {{ ref('fct_orders') }}
where status <> 'returned'
group by 1, 2
