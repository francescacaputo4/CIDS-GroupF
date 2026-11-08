import streamlit as st
from db import load_data, TABLE

st.title("Dataset")
st.page_link("home.py", label="Back to home", icon="⬅️")

try:
    df = load_data()
except Exception as e:
    st.error(f"Could not load data from table '{TABLE}': {e}")
    st.stop()

st.caption(f"{len(df):,} rows")
st.dataframe(df, use_container_width=True)