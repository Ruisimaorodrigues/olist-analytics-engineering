from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

REPO = "/opt/airflow/olist"
DBT_DIR = f"{REPO}/transform"
PY = "/home/airflow/dbt_venv/bin/python"
DBT = "/home/airflow/dbt_venv/bin/dbt"


def notify_failure(context):
    ti = context["task_instance"]
    print(f"ALERT: task {ti.task_id} in DAG {ti.dag_id} failed (run {context['run_id']})")


default_args = {
    "owner": "rui",
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
    "on_failure_callback": notify_failure,
}

with DAG(
    dag_id="olist_pipeline",
    schedule="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
) as dag:
    extract_raw = BashOperator(
        task_id="extract_raw",
        bash_command=f"cd {REPO} && {PY} extract/load_olist.py",
    )
    dbt_deps = BashOperator(task_id="dbt_deps", bash_command=f"cd {DBT_DIR} && {DBT} deps")
    dbt_run = BashOperator(task_id="dbt_run", bash_command=f"cd {DBT_DIR} && {DBT} run")
    dbt_snapshot = BashOperator(task_id="dbt_snapshot", bash_command=f"cd {DBT_DIR} && {DBT} snapshot")
    dbt_test = BashOperator(task_id="dbt_test", bash_command=f"cd {DBT_DIR} && {DBT} test")

    extract_raw >> dbt_deps >> dbt_run >> dbt_snapshot >> dbt_test