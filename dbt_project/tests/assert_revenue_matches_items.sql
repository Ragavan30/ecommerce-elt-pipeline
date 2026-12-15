select f.order_id
from {{ ref('fct_orders') }} f
join (select order_id, sum(line_amount) as amt from {{ ref('stg_order_items') }} group by 1) i
  on i.order_id = f.order_id
where abs(f.order_amount_local - i.amt) > 0.01
