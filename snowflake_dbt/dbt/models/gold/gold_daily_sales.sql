select
    f.order_date,
    p.category,
    count(*)            as orders,
    sum(f.quantity)     as units,
    sum(f.order_amount) as revenue
from {{ ref('fct_orders') }} f
join {{ ref('dim_products') }} p using (product_id)
group by 1, 2
