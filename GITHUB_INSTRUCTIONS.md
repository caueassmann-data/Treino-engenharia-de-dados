# Operation Italy: Data Engineering Portfolio
# Documentation for Deployment

## Environment Variables (.env)
Copy these into your `.env` file (root folder). 
These are automatically picked up by Astro CLI.

```bash
# Adzuna API Credentials (Get yours at: https://developer.adzuna.com/)
AIRFLOW_VAR_ADZUNA_APP_ID=your_app_id
AIRFLOW_VAR_ADZUNA_APP_KEY=your_app_key

# Internal Postgres Connection (Astro Default)
AIRFLOW_CONN_POSTGRES_DEFAULT=postgres://postgres:postgres@postgres:5432/postgres
```

## How to Run locally

1. **Initialize Astro CLI:**
   `astro dev start`

2. **Trigger the Pipeline:**
   Access `localhost:8080` (admin/admin) and trigger `ital_market_tracker`.

3. **Launch the Dashboard:**
   `streamlit run include/dashboard.py`

## Project Structure
- `dags/`: Airflow DAGs (Pipeline Orchestration).
- `include/`: Helper scripts and Streamlit Dashboard.
- `requirements.txt`: Python dependencies.
```
