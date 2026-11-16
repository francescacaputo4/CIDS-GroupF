import streamlit as st

st.set_page_config(page_title="Earthquake Explorer", layout="wide")

pg = st.navigation([
    st.Page("home.py", title="Home", icon="🏠", default=True),
    st.Page("dataset.py", title="Dataset", icon="📊"),
    st.Page("map.py", title="Map", icon="🗺️"),
])
pg.run()