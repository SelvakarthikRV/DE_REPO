select
    try_to_number(product_id)    as product_id,
    trim(product_name)           as product_name,
    lower(trim(category))        as category,
    try_to_timestamp(updated_at) as updated_at
from {{ source('bronze', 'products') }}
where try_to_number(product_id) is not null
qualify row_number() over (
    partition by try_to_number(product_id)
    order by try_to_timestamp(updated_at) desc, _loaded_at desc) = 1
