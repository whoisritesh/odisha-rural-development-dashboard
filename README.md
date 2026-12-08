# Odisha Rural Development & Governance Analytics Dashboard

An interactive spatial and statistical analytics dashboard evaluating rural infrastructure, financial governance, and livelihood mobilization across Odisha's **30 districts** and **3 revenue divisions** (Central, Northern, Southern).

## Key Features
- **Spatial Choropleth Mapping:** District-level geospatial visualization using Plotly and Odisha GeoJSON boundaries.
- **Composite Rural Development Index (RDI):** Weighted scoring model combining Piped Water Coverage (35%), Housing Completion (30%), Fund Utilization (20%), and DBT Success Rate (15%).
- **Disparity & Efficiency Quadrant:** Scatter analysis comparing budget allocation against composite delivery outcomes weighted by rural population.
- **Automated ETL Pipeline:** Standardizes district naming variations across government portals and generates clean analytical datasets.

## Run Locally
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python3 scripts/generate_data.py
    python3 scripts/etl.py
    streamlit run app.py
