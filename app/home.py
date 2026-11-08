import streamlit as st
from db import load_data

st.title("Earthquake Explorer")
df = load_data()
st.write(f"Italian seismic events from {df['time'].min():%Y-%m-%d} to {df['time'].max():%Y-%m-%d} (magnitude 2+), from the INGV web service.")
st.page_link("dataset.py", label="View the dataset", icon="➡️")

if st.button("Open dataset", type="primary"):
    st.switch_page("dataset.py")