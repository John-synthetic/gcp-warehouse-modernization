from __future__ import annotations

from datetime import datetime, timedelta

try:
    from airflow import DAG
    from airflow.operators.bash import BashOperator
    from airflow.operators.python import PythonOperator
    from airflow.exceptions import AirflowException
except ImportError:  # Keeps local unit tests lightweight.
    DAG = None


def enforce_cutover_gate(**context):
    report = context["ti"].xcom_pull(task_ids="reconcile")
    if not report or not report.get("cutover_ready"):
        raise AirflowException("Migration cutover gate failed")


if DAG:
    with DAG(
        dag_id="warehouse_modernization",
        start_date=datetime(2026, 1, 1),
        schedule="0 5 * * *",
        catchup=False,
        default_args={
            "retries": 2,
            "retry_delay": timedelta(minutes=10),
            "execution_timeout": timedelta(hours=2),
        },
        tags=["gcp", "migration", "quality-gate"],
    ) as dag:
        extract_legacy = BashOperator(
            task_id="extract_legacy",
            bash_command="python jobs/extract_legacy.py --run-date {{ ds }}",
        )

        load_bigquery = BashOperator(
            task_id="load_bigquery",
            bash_command="python jobs/load_bigquery.py --run-date {{ ds }}",
        )

        dbt_build = BashOperator(
            task_id="dbt_build",
            bash_command="cd /opt/airflow/dbt && dbt build --select +fct_activity",
        )

        reconcile = BashOperator(
            task_id="reconcile",
            bash_command="python jobs/reconcile.py --run-date {{ ds }}",
            do_xcom_push=True,
        )

        cutover_gate = PythonOperator(
            task_id="cutover_gate",
            python_callable=enforce_cutover_gate,
        )

        publish_clickhouse = BashOperator(
            task_id="publish_clickhouse",
            bash_command="python jobs/publish_clickhouse.py --run-date {{ ds }}",
        )

        extract_legacy >> load_bigquery >> dbt_build >> reconcile
        reconcile >> cutover_gate >> publish_clickhouse
