FROM apache/airflow:2.10.0

RUN python -m venv /home/airflow/dbt_venv && \
    /home/airflow/dbt_venv/bin/pip install --no-cache-dir dbt-duckdb duckdb==1.5.5