import streamlit as st
from db import load_data, TABLE

st.title("Dataset")
st.page_link("home.py", label="Back to home", icon="⬅️")

try:
    df = load_data()
except Exception as e:
    st.error(f"Could not load data from table '{TABLE}': {e}")
    st.stop()



HIDE_COL = ["catalog", "contributor", "contributorid", "magauthor", "eventtype"]

st.caption(f"{len(df):,} rows")
st.dataframe(df.drop(columns=HIDE_COL), use_container_width=True)