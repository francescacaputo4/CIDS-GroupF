import streamlit as st

st.title("INGV Earthquake Monitoring Dashboard")
st.write("Welcome! This dashboard will display seismic data fetched from the PostgreSQL database.")


st.set_page_config(page_title="Earthquake Explorer", layout="wide")

pg = st.navigation([
    st.Page("home.py", title="Home", icon="🏠", default=True),
    st.Page("dataset.py", title="Dataset", icon="📊"),
])
pg.run()