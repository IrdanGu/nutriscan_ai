import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from data.db_connector import get_all_scans, get_daily_scans


def render():
    st.header("Nutrition Trends")

    df = get_all_scans()
    if df.empty:
        st.info("No scan data available.")
        return

    # Daily scan counts
    st.subheader("Daily Scan Volume")
    daily = get_daily_scans(days=30)
    if not daily.empty:
        fig1 = px.area(
            daily, x="date", y="count",
            labels={"date": "Date", "count": "Scans"},
            title="Scans per day (last 30 days)",
            color_discrete_sequence=["#22c55e"],
        )
        fig1.update_traces(line_color="#16a34a")
        st.plotly_chart(fig1, use_container_width=True)

    # Average macros across all scans
    st.subheader("Average Macronutrients Across All Scans")
    macro_cols = ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g"]
    avg_macros = df[macro_cols].mean().reset_index()
    avg_macros.columns = ["nutrient", "value"]
    avg_macros["nutrient"] = avg_macros["nutrient"].str.replace("_g", "").str.title()

    fig2 = px.bar(
        avg_macros, x="nutrient", y="value",
        labels={"nutrient": "Nutrient", "value": "Average (per 100g)"},
        color="nutrient",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig2.update_layout(showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

    # Nutrition table
    st.subheader("Detailed Nutrition Stats")
    stats = df[macro_cols].describe().round(2)
    st.dataframe(stats, use_container_width=True)

    # Calorie distribution
    st.subheader("Calorie Distribution")
    fig3 = px.histogram(
        df, x="calories", nbins=30,
        labels={"calories": "Calories (kcal/100g)"},
        color_discrete_sequence=["#f59e0b"],
    )
    st.plotly_chart(fig3, use_container_width=True)
