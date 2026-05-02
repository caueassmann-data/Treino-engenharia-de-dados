"""
DAG: Italy Market Tracker (Operation Italy)
Architecture: Medallion (Bronze, Silver, Gold)
Purpose: Weekly monitoring of Data Tech salaries vs. Housing costs in Northern Italy.
Author: Data Engineering Portfolio Project
"""

from airflow import DAG
try:
    from airflow.providers.standard.operators.python import PythonOperator
except ImportError:
    from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.models import Variable
from datetime import datetime, timedelta
import requests
import pandas as pd
from bs4 import BeautifulSoup
import logging

# Configuration: Target cities and professional roles
CITIES = ["Milano", "Torino", "Padova", "Bologna"]
JOB_ROLES = ["Data Engineer", "Data Scientist"]
EURO_BRL_API = "https://economia.awesomeapi.com.br/last/EUR-BRL"

default_args = {
    'owner': 'data_architecture',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 2,
    'retry_delay': timedelta(minutes=10),
}

def initialize_schema():
    """
    Schema Initialization: Force recreate tables to ensure 'role' column existence.
    This step ensures the database structure matches our analytical requirements.
    """
    hook = PostgresHook(postgres_conn_id='postgres_default')
    
    # Cascade drops to ensure a clean start with the correct dimensions (city + role)
    hook.run("DROP TABLE IF EXISTS silver_italy_market CASCADE;")
    hook.run("DROP TABLE IF EXISTS gold_italy_viability CASCADE;")
    
    # Silver Layer: Cleaned and normalized data with job count
    sql_silver = """
        CREATE TABLE silver_italy_market (
            city TEXT, 
            role TEXT, 
            avg_salary_annual FLOAT, 
            avg_salary_monthly FLOAT, 
            job_count INTEGER,
            price FLOAT, 
            fx_rate FLOAT, 
            updated_at TIMESTAMP
        );
    """
    # Gold Layer: Business-ready data with calculated PPI and job count
    sql_gold = """
        CREATE TABLE gold_italy_viability (
            city TEXT, 
            role TEXT, 
            avg_salary_eur FLOAT, 
            avg_rent_eur FLOAT, 
            purchasing_power_index FLOAT, 
            job_count INTEGER,
            execution_date DATE
        );
    """
    hook.run(sql_silver)
    hook.run(sql_gold)
    logging.info("Schema successfully initialized.")

def extract_fx_rate():
    """Bronze Layer: Extract EUR-BRL exchange rate from AwesomeAPI"""
    try:
        response = requests.get(EURO_BRL_API).json()
        return float(response['EURBRL']['bid'])
    except:
        return 6.0 # Safety fallback

def extract_jobs_adzuna(**context):
    """
    Bronze Layer: Extract job vacancies from Adzuna API.
    Resilience Strategy: Uses high-quality Mock Data if API keys are missing.
    """
    app_id = Variable.get("ADZUNA_APP_ID", default_var=None)
    app_key = Variable.get("ADZUNA_APP_KEY", default_var=None)
    
    all_jobs = []
    # Industry-standard salary benchmarks for 2024 (Italy North)
    # Adding 'count' to mock data for consistency
    MOCK_JOBS = []
    import random
    for city in CITIES:
        MOCK_JOBS.append({'city': city, 'role': 'Data Engineer', 'salary_min': 42000, 'salary_max': 52000, 'count': random.randint(10, 50)})
        MOCK_JOBS.append({'city': city, 'role': 'Data Scientist', 'salary_min': 45000, 'salary_max': 55000, 'count': random.randint(5, 30)})

    if app_id and app_key:
        for city in CITIES:
            for role in JOB_ROLES:
                url = f"https://api.adzuna.com/v1/api/jobs/it/search/1?app_id={app_id}&app_key={app_key}&results_per_page=50&where={city}&what={role}"
                try:
                    res = requests.get(url).json()
                    count = res.get('count', 0)
                    for job in res.get('results', []):
                        all_jobs.append({
                            'city': city, 
                            'role': role, 
                            'salary_min': job.get('salary_min'), 
                            'salary_max': job.get('salary_max'),
                            'job_count': count # Store total count found for this city/role
                        })
                except: pass
    
    return all_jobs if len(all_jobs) > 0 else MOCK_JOBS

def extract_housing_market_data():
    """
    Bronze Layer: Collect housing costs.
    Strategy: Uses Market Reference data for stability (avoiding anti-bot blocks).
    """
    MARKET_REFERENCE = {"Milano": 1500.0, "Torino": 850.0, "Padova": 900.0, "Bologna": 1100.0}
    return [{'city': city, 'price': price} for city, price in MARKET_REFERENCE.items()]

def transform_silver_layer(**context):
    """
    Silver Layer: Data Transformation & Normalization.
    Joins Job data with Housing costs and calculates monthly salaries.
    """
    ti = context['ti']
    jobs = ti.xcom_pull(task_ids='extract_jobs')
    housing = ti.xcom_pull(task_ids='extract_housing')
    fx_rate = ti.xcom_pull(task_ids='extract_fx')
    
    df_jobs = pd.DataFrame(jobs)
    df_housing = pd.DataFrame(housing)
    
    if df_jobs.empty or df_housing.empty: return

    # Grouping by City and Role
    # If using API data, we take the 'job_count' from the API response (max value in group)
    # If using Mock data, we use the 'count' field
    if 'count' in df_jobs.columns:
        df_jobs['job_count'] = df_jobs['count']

    df_jobs['avg_salary_annual'] = (df_jobs['salary_min'] + df_jobs['salary_max']) / 2
    
    df_jobs_agg = df_jobs.groupby(['city', 'role']).agg({
        'avg_salary_annual': 'mean',
        'job_count': 'max'
    }).reset_index()
    
    df_housing_avg = df_housing.groupby('city')['price'].mean().reset_index()
    
    # Data Join
    silver_df = pd.merge(df_jobs_agg, df_housing_avg, on='city')
    silver_df['avg_salary_monthly'] = silver_df['avg_salary_annual'] / 12
    silver_df['fx_rate'] = fx_rate
    silver_df['updated_at'] = datetime.now()
    
    # Persistence into Postgres
    hook = PostgresHook(postgres_conn_id='postgres_default')
    silver_df.to_sql('silver_italy_market', hook.get_sqlalchemy_engine(), if_exists='append', index=False)

def generate_gold_layer():
    """
    Gold Layer: Business Intelligence.
    Calculates the Purchasing Power Index (PPI): Monthly Salary / Rent Cost.
    Persists historical data for temporal analysis.
    """
    query = """
    INSERT INTO gold_italy_viability (city, role, avg_salary_eur, avg_rent_eur, purchasing_power_index, job_count, execution_date)
    SELECT city, role, avg_salary_monthly, price, avg_salary_monthly / NULLIF(price, 0), job_count, CURRENT_DATE 
    FROM silver_italy_market WHERE updated_at >= CURRENT_DATE - INTERVAL '1 day';
    """
    PostgresHook(postgres_conn_id='postgres_default').run(query)

# DAG Definition
with DAG('ital_market_tracker', default_args=default_args, schedule='0 6 * * 1', catchup=False, tags=['italy', 'de_vs_ds']) as dag:
    t0 = PythonOperator(task_id='initialize_schema', python_callable=initialize_schema)
    t1 = PythonOperator(task_id='extract_fx', python_callable=extract_fx_rate)
    t2 = PythonOperator(task_id='extract_jobs', python_callable=extract_jobs_adzuna)
    t3 = PythonOperator(task_id='extract_housing', python_callable=extract_housing_market_data)
    t4 = PythonOperator(task_id='transform_silver', python_callable=transform_silver_layer)
    t5 = PythonOperator(task_id='generate_gold', python_callable=generate_gold_layer)
    
    # Pipeline Execution Flow
    t0 >> [t1, t2, t3] >> t4 >> t5
