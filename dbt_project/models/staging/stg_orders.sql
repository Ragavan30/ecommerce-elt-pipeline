select order_id, customer_id, order_ts, lower(status) as status,
       upper(currency) as currency, _loaded_at as loaded_at
from {{ source('ecommerce', 'orders') }}
qualify row_number() over (partition by order_id order by _loaded_at desc) = 1
