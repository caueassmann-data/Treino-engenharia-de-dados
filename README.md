# Operation Italy: Data Engineering Portfolio

This project monitors and analyzes the job market for Data professionals in Northern Italy, comparing salaries with housing costs to determine the Purchasing Power Index (PPI) across different cities.

## Architecture
The project follows the **Medallion Architecture**:
- **Bronze Layer:** Raw data extraction from the Adzuna API and housing cost references.
- **Silver Layer:** Cleaned, normalized, and joined data.
- **Gold Layer:** Business-ready metrics (PPI) for final analysis.

## Tech Stack
- **Orchestration:** Apache Airflow (via Astro CLI)
- **Database:** PostgreSQL
- **Visualization:** Streamlit & Plotly
- **Language:** Python (Pandas, BeautifulSoup, SQLAlchemy)

## Setup & Deployment

### 1. Environment Variables (.env)
Create a `.env` file in the root folder with your Adzuna API credentials:

```bash
AIRFLOW_VAR_ADZUNA_APP_ID=your_app_id
AIRFLOW_VAR_ADZUNA_APP_KEY=your_app_key
AIRFLOW_CONN_POSTGRES_DEFAULT=postgres://postgres:postgres@postgres:5432/postgres
```

### 2. Run Locally
1. **Start Airflow:** `astro dev start`
2. **Access Airflow UI:** Go to `localhost:12304` (admin/admin) and trigger the `ital_market_tracker` DAG.
3. **Launch Dashboard:** `streamlit run include/dashboard.py`

## Project Structure
- `dags/`: Airflow DAGs (Pipeline Orchestration).
- `include/`: Helper scripts, diagnostic tools, and Streamlit Dashboard.
- `plugins/`: Custom Airflow plugins.
- `tests/`: Integrity and unit tests.
