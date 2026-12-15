select order_id, product_id, quantity, unit_price,
       quantity * unit_price as line_amount, _loaded_at as loaded_at
from {{ source('ecommerce', 'order_items') }}
