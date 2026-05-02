import pandas as pd
from sqlalchemy import create_engine

# Connection to Astro's local Postgres
# Astro maps the database to localhost:5432 by default
engine = create_engine('postgresql://postgres:postgres@localhost:5432/postgres')

query = """
SELECT 
    city as "City", 
    ROUND(avg_salary_eur::numeric, 2) as "Avg Salary (€)", 
    ROUND(avg_rent_eur::numeric, 2) as "Avg Rent (€)", 
    ROUND(purchasing_power_index::numeric, 2) as "PPI (Purchasing Power)",
    execution_date as "Date"
FROM gold_italy_viability 
ORDER BY purchasing_power_index DESC;
"""

try:
    df = pd.read_sql(query, engine)
    if df.empty:
        print("\n[WARNING] Table is empty. Check if the DAG ran successfully.")
    else:
        print("\n=== RESULTS: OPERATION ITALY ===")
        print(df.to_string(index=False))
        print("===================================\n")
        print("Tip: PPI > 3.0 is excellent. PPI < 2.0 indicates high cost of living.")
except Exception as e:
    print(f"\n[ERROR] Could not query the database: {e}")
