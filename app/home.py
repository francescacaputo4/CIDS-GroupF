import streamlit as st

st.title("Earthquake Explorer")
st.write("Italian seismic events (2020-2024, magnitude 2+) from the INGV web service.")

st.page_link("dataset.py", label="View the dataset", icon="➡️")

if st.button("Open dataset", type="primary"):
    st.switch_page("dataset.py")