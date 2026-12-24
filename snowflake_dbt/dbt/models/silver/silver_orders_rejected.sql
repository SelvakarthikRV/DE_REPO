{{ config(materialized='view') }}

select *,
    case
        when order_id is null then 'missing order_id'
        when try_to_number(customer_id) is null then 'missing customer_id'
        else 'invalid quantity'
    end as reject_reason
from {{ source('bronze', 'orders') }}
where order_id is null
   or try_to_number(customer_id) is null
   or coalesce(try_to_number(quantity), 0) <= 0
