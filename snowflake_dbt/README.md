# snowflake_dbt: medallion pipeline with Snowflake + dbt + Airflow (no AWS)

```
Python generator -> CSV -> Snowflake internal stage -> BRONZE -> SILVER -> GOLD
                  \________________ orchestrated by Airflow ________________/
```

| Layer  | Purpose                  | Built by  | Objects |
|--------|--------------------------|-----------|---------|
| Bronze | Raw text, append-only    | COPY INTO | customers, products, orders |
| Silver | Typed, cleaned, deduped  | dbt       | silver_* (plus a rejects view) |
| Gold   | Business-ready star model| dbt       | dim_*, fct_orders, gold_daily_sales |

The internal stage replaces S3, so no cloud account besides Snowflake is needed.

## The LANDING stage
`LANDING` is a Snowflake internal stage in `SNOWFLAKE_DBT.BRONZE`, created by
`setup/snowflake_setup.sql`. It holds files, not tables.

`scripts/load_bronze.py` uploads each CSV with `PUT` (compressed to `.csv.gz`) into
`LANDING/<table>/<date>/`, then loads it into the bronze table with `COPY INTO`.

    USE ROLE TRANSFORMER;
    LIST @SNOWFLAKE_DBT.BRONZE.LANDING;

## You need
- Docker Desktop (give it at least 4 GB of memory)
- A Snowflake account (the free trial is enough)
- OpenSSL (included on macOS/Linux; on Windows use Git Bash)

## Step 1: Create a key pair
Run in the project folder:

    openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -nocrypt -out keys/rsa_key.p8
    openssl rsa -in keys/rsa_key.p8 -pubout -out keys/rsa_key.pub
    chmod 644 keys/rsa_key.p8

The key is unencrypted and readable so the container can use it. That is acceptable
for a practice project only. In real work, encrypt it and use a secrets manager.

## Step 2: Set up Snowflake
Open `setup/snowflake_setup.sql` in a Snowsight worksheet. Replace
`<PASTE_PUBLIC_KEY_HERE>` with the contents of `keys/rsa_key.pub`, without the
BEGIN/END lines and joined into one line. Run all.

Get your account identifier:

    SELECT CURRENT_ORGANIZATION_NAME() || '-' || CURRENT_ACCOUNT_NAME();

## Step 3: Configure and start

    cp .env.example .env      # then put your account identifier in it
    docker compose up -d --build

Test the connection:

    docker compose exec airflow bash -c "/home/airflow/dbt_venv/bin/dbt debug --project-dir /opt/project/dbt"

## Step 4: Run the pipeline
Open http://localhost:8080, find `medallion_pipeline`, unpause it and trigger it.
The four tasks should turn green:
`generate_data -> load_bronze -> dbt_silver -> dbt_gold`

## Step 5: Explore the layers

    USE ROLE TRANSFORMER;
    USE WAREHOUSE SNOWFLAKE_DBT_WH;
    SELECT COUNT(*) FROM SNOWFLAKE_DBT.BRONZE.ORDERS;
    SELECT COUNT(*) FROM SNOWFLAKE_DBT.SILVER.SILVER_ORDERS;
    SELECT reject_reason, COUNT(*) FROM SNOWFLAKE_DBT.SILVER.SILVER_ORDERS_REJECTED GROUP BY 1;
    SELECT * FROM SNOWFLAKE_DBT.GOLD.GOLD_DAILY_SALES ORDER BY order_date, category;

## What to study
1. **Bronze** (`scripts/load_bronze.py`): every column is a string, so bad data
   never blocks ingestion. `_file_name` and `_loaded_at` give you lineage.
2. **Silver** (`dbt/models/silver`): `try_to_*` casts, trimming and casing,
   `qualify row_number()` to deduplicate, and an incremental merge for orders.
3. **Gold** (`dbt/models/gold`): dimensions, a fact table and one aggregate.
4. **Tests** (`schema.yml`): `dbt build` stops downstream work when a test fails.
5. **Airflow** (`dags/medallion_dag.py`): order, retries and one run at a time.

The generator deliberately adds a duplicate order, a missing customer, a negative
quantity and late "shipped" updates, so you can watch silver handle each one.
The updates cover yesterday's orders; on your first run those orders are new.

## Troubleshooting
| Symptom | Fix |
|---|---|
| `JWT token is invalid` | Public key or account identifier is wrong; check `DESC USER DBT_SVC` |
| `Permission denied` on the key | `chmod 644 keys/rsa_key.p8` |
| DAG missing | `docker compose exec airflow airflow dags list-import-errors` |
| Network policy error | Your account restricts IPs; ask the admin to allow yours |

Stop with `docker compose down`.

## Next exercises
- Add an SCD Type 2 dimension with a dbt snapshot
- Add `dbt source freshness`
- Run `dbt build` in GitHub Actions on pull requests
- Split models into individual Airflow tasks with Astronomer Cosmos
