from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Adiciona a pasta include ao path para podermos importar os scripts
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
    'teste_ambiente_astro',
    default_args=default_args,
    description='Uma DAG simples para testar o ambiente Astro e bibliotecas',
    schedule_interval=None,  # Execução manual
    catchup=False,
    tags=['setup', 'teste'],
) as dag:

    t1 = PythonOperator(
        task_id='validar_bibliotecas',
        python_callable=test_setup,
    )

    t1
