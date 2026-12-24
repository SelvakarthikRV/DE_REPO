{{ config(materialized='incremental', unique_key='order_id') }}

with new_rows as (
    select
        order_id,
        try_to_number(customer_id)          as customer_id,
        try_to_number(product_id)           as product_id,
        try_to_number(quantity)             as quantity,
        try_to_decimal(unit_price, 10, 2)   as unit_price,
        lower(trim(order_status))           as order_status,
        try_to_timestamp(order_ts)          as order_ts,
        try_to_timestamp(updated_at)        as updated_at,
        _loaded_at
    from {{ source('bronze', 'orders') }}
    {% if is_incremental() %}
    where _loaded_at > (select max(_loaded_at) from {{ this }})
    {% endif %}
),

latest as (
    select * from new_rows
    where order_id is not null and customer_id is not null and quantity > 0
    qualify row_number() over (
        partition by order_id order by updated_at desc, _loaded_at desc) = 1
)

select latest.* from latest
{% if is_incremental() %}
left join {{ this }} as existing on latest.order_id = existing.order_id
-- never let an older version overwrite a newer one
where existing.order_id is null or latest.updated_at >= existing.updated_at
{% endif %}
