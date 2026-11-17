import altair as alt
import pandas as pd
import streamlit as st
from db import load_data

st.title("Earthquake Explorer")
df = load_data()

st.write(f"Italian seismic events from {df['time'].min():%Y-%m-%d} to {df['time'].max():%Y-%m-%d} (magnitude 2+), from the INGV web service.")

c1, c2 = st.columns(2)
c1.page_link("dataset.py", label="View the dataset", icon="📊")
c2.page_link("map.py", label="See the earthquakes on a map", icon="🗺️")

# 1. Earthquakes per month
st.subheader("Earthquakes per month")
per_month = df.groupby(df["time"].dt.to_period("M")).size()
per_month.index = per_month.index.to_timestamp()
st.bar_chart(per_month, x_label="Month", y_label="Number of earthquakes")

# 2. Earthquakes per magnitude band
st.subheader("Earthquakes per magnitude band")
bands = pd.cut(
    df["magnitude"],
    bins=[2, 3, 4, 5, 10],
    labels=["2–3", "3–4", "4–5", "5 or more"],
    right=False,
)
per_band = bands.value_counts().sort_index().reset_index()
per_band.columns = ["Magnitude", "Number of earthquakes"]

chart = alt.Chart(per_band).mark_bar().encode(
    x=alt.X("Magnitude:N", sort=None, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("Number of earthquakes:Q")
)

st.altair_chart(chart, use_container_width=True)
st.caption("Most earthquakes are small: strong ones (magnitude 4 or more) are rare.")
