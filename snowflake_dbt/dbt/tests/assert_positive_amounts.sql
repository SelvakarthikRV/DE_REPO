-- tag the test so it runs with the gold step
{{ config(tags=['gold']) }}
select * from {{ ref('fct_orders') }} where order_amount <= 0
