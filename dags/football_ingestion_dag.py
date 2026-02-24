from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# În loc de sys.path.append, folosim o metodă mai robustă de import 
# sau ne asigurăm că PYTHONPATH include /opt/airflow
import importlib.util

def _run_ingestion_wrapper():
    spec = importlib.util.spec_from_file_location("ingest_liga1", "/opt/airflow/scripts/ingest_liga1.py")
    module = importlib.util.module_factory(spec)
    spec.loader.exec_module(module)
    # Aici apelezi funcția ta principală din script
    module.ingest_data("teams", "teams", {"league": 283, "season": 2025})

    
# Adăugăm folderul scripts în path-ul Python al Airflow
# sys.path.append('/opt/airflow/scripts')

# from ingest_leagues import ingest_leagues

default_args = {
    'owner': 'gicu',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='football_data_ingestion_v1',
    default_args=default_args,
    start_date=datetime(2023, 1, 1),
    schedule_interval='@daily',
    catchup=False
) as dag:

    task_ingest_leagues = PythonOperator(
        task_id='ingest_leagues_from_api',
        python_callable=ingest_leagues
    )