import pandas as pd
from sqlalchemy import create_engine
import json

engine = create_engine('postgresql://postgres:postgres@localhost:5432/postgres')

print("\n--- TECHNICAL XCOM INSPECTION ---")
query = """
    SELECT task_id, value 
    FROM xcom 
    WHERE dag_id = 'ital_market_tracker' 
    AND task_id IN ('extract_jobs', 'extract_housing', 'extract_fx')
    ORDER BY timestamp DESC 
    LIMIT 10
"""

try:
    df = pd.read_sql(query, engine)
    if df.empty:
        print("XComs not found in the database. The DAG might be running in an isolated scope or failing before persistence.")
    else:
        for index, row in df.iterrows():
            print(f"\n>> Task: {row['task_id']}")
            try:
                # Airflow database persistence formats may vary
                val = row['value']
                print(f"DB Data Type: {type(val)}")
                print(f"Content (truncated): {str(val)[:200]}")
            except Exception as e:
                print(f"Error reading value: {e}")
except Exception as e:
    print(f"Query Error: {e}")
