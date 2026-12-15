with items as (
    select order_id,
           sum(line_amount) as order_amount_local,
           sum(quantity)    as total_units
    from {{ ref('stg_order_items') }}
    group by 1
)
select o.order_id, o.customer_id, o.order_ts, cast(o.order_ts as date) as order_date,
       o.status, o.currency, i.total_units, i.order_amount_local,
       round(i.order_amount_local / fx.rate_vs_usd, 2) as order_amount_usd,
       o.loaded_at
from {{ ref('stg_orders') }} o
join items i on i.order_id = o.order_id
left join {{ ref('stg_fx_rates') }} fx
       on fx.rate_date = cast(o.order_ts as date) and fx.currency = o.currency
