"""
NutriScan Streamlit Analytics Dashboard
"""
import sys
import pathlib

# Ensure pages/ and data/ are importable
sys.path.insert(0, str(pathlib.Path(__file__).parent))

import streamlit as st

st.set_page_config(
    page_title="NutriScan Dashboard",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

from pages import overview, food_distribution, model_performance, nutrition_trends

PAGES = {
    "📊 Overview":           overview,
    "🍕 Food Distribution":  food_distribution,
    "🤖 Model Performance":  model_performance,
    "📈 Nutrition Trends":   nutrition_trends,
}

st.sidebar.title("🥗 NutriScan")
st.sidebar.caption("Analytics Dashboard")
st.sidebar.divider()

selection = st.sidebar.radio("Navigate", list(PAGES.keys()), label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.caption("NutriScan · Coding Camp 2026")

PAGES[selection].render()
