import pandas as pd
from sqlalchemy import create_engine
import json

engine = create_engine('postgresql://postgres:postgres@localhost:5432/postgres')

print("\n--- XCOM VERIFICATION (RAW DATA) ---")
query = "SELECT task_id, value FROM xcom WHERE dag_id = 'ital_market_tracker' AND task_id IN ('extract_jobs', 'extract_housing') ORDER BY timestamp DESC LIMIT 2"

try:
    df = pd.read_sql(query, engine)
    for index, row in df.iterrows():
        task = row['task_id']
        # In Airflow, XCom values are saved as bytes/pickle or JSON depending on the version
        try:
            # Attempt to read as JSON (Astro/Airflow 2.x+)
            val = row['value']
            # Value can be a JSON string or bytes
            if isinstance(val, bytes):
                val = val.decode('utf-8')
            
            data = json.loads(val)
            print(f"\nTask: {task}")
            print(f"Status: Success (Found {len(data)} records)")
            if len(data) > 0:
                print(f"Sample: {data[0]}")
        except Exception as e:
            print(f"\nTask: {task}")
            print(f"Status: Error decoding or empty. ({e})")
            
except Exception as e:
    print(f"Error querying XCom: {e}")
