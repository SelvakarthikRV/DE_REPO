select customer_id, full_name, email, country from {{ ref('silver_customers') }}
