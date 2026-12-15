select rate_date, upper(currency) as currency, rate_vs_usd
from {{ source('ecommerce', 'fx_rates') }}
qualify row_number() over (partition by rate_date, currency order by _loaded_at desc) = 1
