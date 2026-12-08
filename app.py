import json
import os
import streamlit as st
import pandas as pd
import plotly.express as px
from scripts.etl import load_and_transform, DISTRICT_ALIAS_MAP

st.set_page_config(
    page_title="Odisha Rural Development Analytics",
    page_icon="🌾",
    layout="wide"
)

# Prevent KPI metric text truncation
st.markdown("""
<style>
[data-testid="stMetricValue"] {
    font-size: 1.65rem;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def get_data():
    return load_and_transform()

@st.cache_data
def get_geojson():
    path = "assets/odisha_districts.geojson"
    if not os.path.exists(path):
        return None, None
    with open(path, "r", encoding="utf-8") as f:
        geo = json.load(f)
    # Detect district name key and normalize names to match ETL
    sample_props = geo["features"][0]["properties"]
    dist_key = next((k for k in ["district", "DISTRICT", "dtname", "NAME_2", "name"] if k in sample_props), None)
    if dist_key:
        for feat in geo["features"]:
            raw_name = str(feat["properties"][dist_key]).strip()
            feat["properties"]["Standard_District"] = DISTRICT_ALIAS_MAP.get(raw_name.lower(), raw_name.title())
    return geo, "properties.Standard_District"

df = get_data()
odisha_geo, feature_id_key = get_geojson()

# Sidebar Filters
st.sidebar.header("Dashboard Controls")
selected_fy = st.sidebar.selectbox("Financial Year", sorted(df["Financial_Year"].unique(), reverse=True))
divisions = ["All Divisions"] + sorted(df["Division"].unique().tolist())
selected_div = st.sidebar.selectbox("Revenue Division", divisions)

filtered_df = df[df["Financial_Year"] == selected_fy].copy()
if selected_div != "All Divisions":
    filtered_df = filtered_df[filtered_df["Division"] == selected_div]

# Header
st.title("Odisha Rural Development & Governance Dashboard")
st.caption(f"District-Level Performance Analytics • {selected_fy} • Scope: {selected_div}")

# Top KPI Row
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Funds Disbursed", f"₹ {filtered_df['Funds_Disbursed_Cr'].sum():,.0f} Cr")
k2.metric("Avg Rural Dev Index", f"{filtered_df['Rural_Dev_Index'].mean():.1f} / 100")
k3.metric("Piped Water Coverage", f"{filtered_df['Piped_Water_Coverage_Pct'].mean():.1f}%")
k4.metric("Houses Completed", f"{filtered_df['Houses_Completed'].sum():,}")
k5.metric("SHG Credit Mobilized", f"₹ {filtered_df['SHG_Credit_Mobilized_Cr'].sum():,.0f} Cr")

st.divider()

# Tabs
tab_map, tab1, tab2, tab3 = st.tabs([
    "Spatial Choropleth Map",
    "Efficiency & Disparities",
    "Divisional Comparison",
    "District Data Explorer"
])

with tab_map:
    st.subheader(f"District-Level Spatial Distribution ({selected_fy})")
    if odisha_geo and feature_id_key:
        metric_options = {
            "Composite Rural Dev Index (0-100)": "Rural_Dev_Index",
            "Piped Water Coverage (%)": "Piped_Water_Coverage_Pct",
            "Housing Completion (%)": "Housing_Completion_Pct",
            "Fund Utilization (%)": "Fund_Utilization_Pct",
            "SHG Credit Mobilized (₹ Cr)": "SHG_Credit_Mobilized_Cr"
        }
        chosen_label = st.selectbox("Select Indicator to Map", list(metric_options.keys()))
        chosen_col = metric_options[chosen_label]

        # Always pass full FY dataframe so all 30 districts render on map, or highlight filtered division
        map_df = df[df["Financial_Year"] == selected_fy] if selected_div == "All Divisions" else filtered_df

        fig_map = px.choropleth(
            map_df,
            geojson=odisha_geo,
            locations="District",
            featureidkey=feature_id_key,
            color=chosen_col,
            color_continuous_scale="Tealgrn",
            hover_name="District",
            hover_data={
                "Division": True,
                "Rural_Dev_Index": True,
                "Piped_Water_Coverage_Pct": True,
                "Housing_Completion_Pct": True,
                "Funds_Disbursed_Cr": True
            },
            labels={chosen_col: chosen_label},
            height=560
        )
        fig_map.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
        fig_map.update_layout(margin={"r": 0, "t": 10, "l": 0, "b": 0}, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.warning("GeoJSON boundary file not found at `assets/odisha_districts.geojson`. Run the curl command to download it.")

with tab1:
    c1, c2 = st.columns([1.15, 1])

    with c1:
        st.subheader("Budget Allocation vs. Infrastructure Delivery")
        fig_scatter = px.scatter(
            filtered_df,
            x="Budget_Allocated_Cr",
            y="Rural_Dev_Index",
            size="Rural_Pop_Lakhs",
            color="Division",
            hover_name="District",
            hover_data=["Piped_Water_Coverage_Pct", "Housing_Completion_Pct", "Fund_Utilization_Pct"],
            labels={
                "Budget_Allocated_Cr": "Budget Allocated (₹ Cr)",
                "Rural_Dev_Index": "Composite Rural Dev Index (0-100)"
            },
            height=460
        )
        fig_scatter.add_hline(y=filtered_df["Rural_Dev_Index"].mean(), line_dash="dash", line_color="gray")
        st.plotly_chart(fig_scatter, use_container_width=True)

    with c2:
        st.subheader("District Ranking (Composite RDI)")
        ranked = filtered_df.sort_values("Rural_Dev_Index", ascending=True)
        extremes = pd.concat([ranked.head(5), ranked.tail(5)]).drop_duplicates()
        fig_bar = px.bar(
            extremes,
            x="Rural_Dev_Index",
            y="District",
            color="Division",
            orientation="h",
            text="Rural_Dev_Index",
            range_x=[0, 112],  # Extra headroom so bar labels never clip
            labels={"Rural_Dev_Index": "Rural Development Index"},
            height=460
        )
        fig_bar.update_traces(textposition="outside")
        st.plotly_chart(fig_bar, use_container_width=True)

with tab2:
    st.subheader("Regional Benchmarking Across Revenue Divisions")
    div_summary = (
        df[df["Financial_Year"] == selected_fy]
        .groupby("Division", as_index=False)[
            ["Piped_Water_Coverage_Pct", "Housing_Completion_Pct", "Fund_Utilization_Pct", "DBT_Success_Rate_Pct"]
        ]
        .mean()
        .round(1)
        .rename(columns={
            "Piped_Water_Coverage_Pct": "Piped Water Coverage",
            "Housing_Completion_Pct": "Housing Completion",
            "Fund_Utilization_Pct": "Fund Utilization",
            "DBT_Success_Rate_Pct": "DBT Success Rate"
        })
    )
    melted = div_summary.melt(id_vars="Division", var_name="Indicator", value_name="Percentage")
    fig_grouped = px.bar(
        melted,
        x="Indicator",
        y="Percentage",
        color="Division",
        barmode="group",
        text="Percentage",
        range_y=[0, 108],
        height=460
    )
    fig_grouped.update_traces(textposition="outside")
    st.plotly_chart(fig_grouped, use_container_width=True)

with tab3:
    st.subheader("District Performance Table")
    display_cols = [
        "District", "Division", "Rural_Dev_Index", "Piped_Water_Coverage_Pct",
        "Housing_Completion_Pct", "Budget_Allocated_Cr", "Funds_Disbursed_Cr",
        "Fund_Utilization_Pct", "Active_SHGs", "SHG_Credit_Mobilized_Cr"
    ]
    sorted_table = filtered_df[display_cols].sort_values("Rural_Dev_Index", ascending=False)
    st.dataframe(sorted_table, use_container_width=True, hide_index=True)

    csv_export = sorted_table.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Data (CSV)",
        data=csv_export,
        file_name=f"odisha_rural_dev_{selected_fy.replace(' ', '_')}.csv",
        mime="text/csv"
    )
