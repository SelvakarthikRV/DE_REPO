select
    try_to_number(customer_id)  as customer_id,
    initcap(trim(full_name))    as full_name,
    lower(trim(email))          as email,
    upper(trim(country))        as country,
    try_to_timestamp(updated_at) as updated_at
from {{ source('bronze', 'customers') }}
where try_to_number(customer_id) is not null
qualify row_number() over (
    partition by try_to_number(customer_id)
    order by try_to_timestamp(updated_at) desc, _loaded_at desc) = 1
