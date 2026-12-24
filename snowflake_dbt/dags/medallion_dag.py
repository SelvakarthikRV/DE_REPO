from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PY = "/home/airflow/dbt_venv/bin/python"
DBT = "/home/airflow/dbt_venv/bin/dbt"

with DAG(
    dag_id="medallion_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=1)},
) as dag:
    generate = BashOperator(task_id="generate_data",
                            bash_command=f"{PY} /opt/project/scripts/generate_data.py")
    bronze = BashOperator(task_id="load_bronze",
                          bash_command=f"{PY} /opt/project/scripts/load_bronze.py")
    silver = BashOperator(task_id="dbt_silver",
                          bash_command=f"{DBT} build --project-dir /opt/project/dbt --select silver")
    gold = BashOperator(task_id="dbt_gold",
                        bash_command=f"{DBT} build --project-dir /opt/project/dbt --select gold")

    generate >> bronze >> silver >> gold
