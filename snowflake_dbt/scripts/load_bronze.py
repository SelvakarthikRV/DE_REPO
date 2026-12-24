"""PUT local CSVs into a Snowflake internal stage, then COPY INTO bronze."""
import os
from datetime import date

import snowflake.connector

COLUMNS = {"customers": 5, "products": 4, "orders": 8}

with snowflake.connector.connect(
    account=os.environ["SNOWFLAKE_ACCOUNT"],
    user=os.environ["SNOWFLAKE_USER"],
    private_key_file=os.environ["SNOWFLAKE_PRIVATE_KEY_PATH"],
    role="TRANSFORMER", warehouse="snowflake_dbt_WH",
    database="snowflake_dbt", schema="BRONZE",
) as conn, conn.cursor() as cur:
    for table, n in COLUMNS.items():
        path = f"@LANDING/{table}/{date.today()}/"
        cur.execute(f"PUT file:///tmp/landing/{table}.csv {path} OVERWRITE=TRUE")
        cols = ", ".join(f"${i}" for i in range(1, n + 1))
        cur.execute(f"""
            COPY INTO {table}
            FROM (SELECT {cols}, METADATA$FILENAME, METADATA$START_SCAN_TIME FROM {path})
            FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1 FIELD_OPTIONALLY_ENCLOSED_BY = '"')
            ON_ERROR = ABORT_STATEMENT
        """)
        print(table, cur.fetchall())
