import streamlit as st
import plotly.express as px
from data.db_connector import get_food_distribution


def render():
    st.header("Food Distribution")

    limit = st.slider("Top N foods", min_value=5, max_value=50, value=20, step=5)
    df = get_food_distribution(limit=limit)

    if df.empty:
        st.info("No data yet.")
        return

    df["food_label"] = df["food_class"].str.replace("_", " ").str.title()

    fig = px.bar(
        df.sort_values("count"),
        x="count",
        y="food_label",
        orientation="h",
        labels={"count": "Scan Count", "food_label": "Food"},
        color="count",
        color_continuous_scale="Greens",
        title=f"Top {limit} Most Scanned Foods",
    )
    fig.update_layout(showlegend=False, coloraxis_showscale=False, height=max(400, limit * 22))
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        df[["food_label", "count"]].rename(columns={"food_label": "Food", "count": "Scans"}),
        use_container_width=True,
        hide_index=True,
    )
