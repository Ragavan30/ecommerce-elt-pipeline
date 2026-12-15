select customer_id, name, email, city, country, dbt_valid_from as valid_from
from {{ ref('snap_customers') }}
where dbt_valid_to is null
