select customer_id, name, email, city, country, updated_at, _loaded_at as loaded_at
from {{ source('ecommerce', 'customers') }}
qualify row_number() over (partition by customer_id order by updated_at desc, _loaded_at desc) = 1
