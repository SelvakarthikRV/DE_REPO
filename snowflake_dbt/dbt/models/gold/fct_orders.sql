select
    order_id, customer_id, product_id,
    order_ts::date        as order_date,
    order_status, quantity, unit_price,
    quantity * unit_price as order_amount
from {{ ref('silver_orders') }}
