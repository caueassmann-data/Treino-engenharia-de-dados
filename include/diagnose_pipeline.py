import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('postgresql://postgres:postgres@localhost:5432/postgres')

print("\n--- PIPELINE LAYERS DIAGNOSIS ---")
try:
    silver_count = pd.read_sql("SELECT count(*) FROM silver_italy_market", engine).iloc[0,0]
    print(f"Silver Layer Rows: {silver_count}")
    
    if silver_count > 0:
        print("\nSilver Layer Data Sample:")
        print(pd.read_sql("SELECT * FROM silver_italy_market LIMIT 3", engine).to_string(index=False))
    else:
        print("\n[!] Silver layer is empty. Extraction or scraping failure detected.")
        
except Exception as e:
    print(f"Error accessing Silver Layer: {e}")
