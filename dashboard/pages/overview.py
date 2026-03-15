import streamlit as st
from data.db_connector import get_summary


def render():
    st.header("Overview")

    summary = get_summary()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Scans",      summary["total_scans"])
    col2.metric("Unique Foods",     summary["unique_foods"])
    col3.metric("Scans Today",      summary["today_scans"])
    col4.metric("Top Food",         summary["most_scanned"].replace("_", " ").title())
