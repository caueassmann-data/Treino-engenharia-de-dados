from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Add include folder to path for script imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../include')))

from test_setup import test_setup

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'astro_environment_test',
    default_args=default_args,
    description='A simple DAG to test the Astro environment and libraries',
    schedule=None,  # Manual execution
    catchup=False,
    tags=['setup', 'test'],
) as dag:

    t1 = PythonOperator(
        task_id='validate_libraries',
        python_callable=test_setup,
    )

    t1
