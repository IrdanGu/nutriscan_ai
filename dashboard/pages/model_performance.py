import streamlit as st
import plotly.express as px
import pandas as pd
from data.db_connector import get_all_scans


def render():
    st.header("Model Performance")

    df = get_all_scans()
    if df.empty:
        st.info("No scan data available.")
        return

    # Confidence distribution
    st.subheader("Confidence Distribution")
    fig1 = px.histogram(
        df, x="confidence", nbins=30,
        labels={"confidence": "Confidence Score"},
        title="Distribution of prediction confidence scores",
        color_discrete_sequence=["#22c55e"],
    )
    fig1.add_vline(x=0.85, line_dash="dash", line_color="orange",
                   annotation_text="85% threshold", annotation_position="top right")
    st.plotly_chart(fig1, use_container_width=True)

    # Confidence stats
    col1, col2, col3 = st.columns(3)
    col1.metric("Mean Confidence",   f"{df['confidence'].mean():.1%}")
    col2.metric("Median Confidence", f"{df['confidence'].median():.1%}")
    col3.metric("≥85% Scans",        f"{(df['confidence'] >= 0.85).mean():.1%}")

    # Confidence by food class (top 15)
    st.subheader("Average Confidence by Food (top 15)")
    avg_conf = (
        df.groupby("food_class")["confidence"]
        .agg(["mean", "count"])
        .reset_index()
        .sort_values("mean", ascending=False)
        .head(15)
    )
    avg_conf["food_label"] = avg_conf["food_class"].str.replace("_", " ").str.title()
    fig2 = px.bar(
        avg_conf,
        x="mean",
        y="food_label",
        orientation="h",
        labels={"mean": "Avg Confidence", "food_label": "Food"},
        color="mean",
        color_continuous_scale="Blues",
        range_x=[0, 1],
    )
    fig2.update_layout(coloraxis_showscale=False, height=420)
    st.plotly_chart(fig2, use_container_width=True)
