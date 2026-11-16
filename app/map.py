import pandas as pd
import streamlit as st
from db import load_data, TABLE

st.title("Earthquake map")
st.page_link("home.py", label="Back to home", icon="⬅️")

# 1. Load the earthquakes from PostgreSQL (same function as the Dataset page)
try:
    df = load_data()
except Exception as e:
    st.error(f"Could not load data from table '{TABLE}': {e}")
    st.stop()

# 2. Filters chosen by the user
min_mag = st.slider("Minimum magnitude", min_value=2.0, max_value=6.0, value=3.0, step=0.5)

years = sorted(df["time"].dt.year.unique())
year = st.selectbox("Year", ["All years"] + years)

shown = df[df["magnitude"] >= min_mag]
if year != "All years":
    shown = shown[shown["time"].dt.year == year]

# 3. Three numbers at the top of the page
c1, c2, c3 = st.columns(3)
c1.metric("Earthquakes shown", f"{len(shown):,}")
c2.metric("Strongest magnitude", f"{shown['magnitude'].max():.1f}" if len(shown) else "-")
c3.metric("Average depth", f"{shown['depth/km'].mean():.1f} km" if len(shown) else "-")

# 4. The map: one dot per earthquake, bigger and redder when the magnitude is higher
def color(mag):
    if mag >= 4:
        return "#d62728"   # red: magnitude 4 or more
    if mag >= 3:
        return "#ff7f0e"   # orange: magnitude 3 to 4
    return "#1f77b4"       # blue: magnitude 2 to 3

points = shown[["latitude", "longitude", "magnitude"]].copy()
points["size"] = (points["magnitude"] ** 3) * 30     # dot size in metres
points["color"] = points["magnitude"].apply(color)

st.map(points, latitude="latitude", longitude="longitude", size="size", color="color")
st.caption("Blue: magnitude 2–3 · Orange: 3–4 · Red: 4 or more")

# 5. The 10 strongest earthquakes in the selection
st.subheader("The 10 strongest earthquakes")
top10 = shown.sort_values("magnitude", ascending=False).head(10)
st.dataframe(
    top10[["time", "magnitude", "depth/km", "eventlocationname"]],
    hide_index=True,
    width="stretch",
)