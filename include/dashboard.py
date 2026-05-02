"""
Streamlit Dashboard: Operation Italy
Visualizes the Purchasing Power Index (PPI) comparing Data Careers across Northern Italy.
Connects to Postgres (Gold Layer) to provide business insights.
"""

import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px
from datetime import datetime

# Page Configuration
st.set_page_config(page_title="Italy Tech Market - Dashboard", layout="wide", page_icon="🇮🇹")

# Database Connection (Postgres internal to Astro/Docker)
@st.cache_resource
def get_engine():
    return create_engine('postgresql://postgres:postgres@localhost:5432/postgres')

# Data Loading Logic
@st.cache_data(ttl=60)
def load_data():
    engine = get_engine()
    # SQL Query: Gets the most recent execution for each City/Role combination
    query = """
    SELECT DISTINCT ON (city, role) 
        city as "City", 
        role as "Role",
        avg_salary_eur as "Monthly Salary (€)", 
        avg_rent_eur as "Monthly Rent (€)", 
        purchasing_power_index as "PPI",
        job_count as "Job Openings",
        execution_date as "Date"
    FROM gold_italy_viability 
    ORDER BY city, role, execution_date DESC;
    """
    return pd.read_sql(query, engine)

# --- UI Layout ---
st.title("🇮🇹 Operation Italy: Data Engineering vs Data Science")
st.markdown("Analyzing relocation feasibility based on real market trends in Northern Italy.")

try:
    df = load_data()

    if df.empty:
        st.warning("No data found. Please trigger the Airflow DAG to populate the database.")
    else:
        # 1. Quick Insights (KPIs)
        # Identifies the best cities based on the highest PPI for each role
        best_de = df[df['Role'] == 'Data Engineer'].sort_values('PPI', ascending=False).iloc[0]
        best_ds = df[df['Role'] == 'Data Scientist'].sort_values('PPI', ascending=False).iloc[0]
        
        col1, col2 = st.columns(2)
        col1.success(f"📍 Best for Data Engineering: **{best_de['City']}** (PPI: {best_de['PPI']:.2f})")
        col2.info(f"📍 Best for Data Science: **{best_ds['City']}** (PPI: {best_ds['PPI']:.2f})")

        st.divider()

        # 2. Purchasing Power Analysis (Grouped Bar Chart)
        st.subheader("Purchasing Power Index (PPI) by Role")
        st.caption("PPI = Monthly Salary / Rent Cost. Higher is better.")
        fig_ppi = px.bar(
            df, x="City", y="PPI", 
            color="Role", barmode="group",
            color_discrete_map={'Data Engineer': '#00FFAA', 'Data Scientist': '#00A8FF'},
            text_auto='.2f'
        )
        st.plotly_chart(fig_ppi, use_container_width=True)

        st.divider()

        # 3. Job Market Comparison (Line Chart)
        st.subheader("Market Demand: Job Openings by City")
        st.caption("Comparison of the number of vacancies found for each professional role.")
        fig_jobs = px.line(
            df, x="City", y="Job Openings", 
            color="Role", markers=True,
            line_shape="linear",
            color_discrete_map={'Data Engineer': '#00FFAA', 'Data Scientist': '#00A8FF'},
            labels={"Job Openings": "Number of Vacancies"}
        )
        st.plotly_chart(fig_jobs, use_container_width=True)

        # 4. Raw Data Inspection
        with st.expander("View Detailed Gold Layer Table"):
            st.table(df)

except Exception as e:
    st.error(f"Dashboard Error: {e}")
    st.info("Ensure the Astro CLI is running (`astro dev start`).")

# Footer Sidebar
st.sidebar.markdown(f"**Database Status:** Online ✅")
st.sidebar.markdown(f"**Last Data Fetch:** {datetime.now().strftime('%H:%M')}")
st.sidebar.markdown("---")
st.sidebar.write("Developed as a Data Engineering Portfolio Project.")
