import os

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine

TABLE = os.getenv("DB_TABLE", "earthquakes")

@st.cache_resource
def get_engine():
    url = (
        f"postgresql+psycopg2://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
        f"@{os.environ['DB_HOST']}:5432/{os.environ['DB_NAME']}"
    )
    return create_engine(url)

@st.cache_data(ttl=300)
def load_data() -> pd.DataFrame:
    df = pd.read_sql(f'SELECT * FROM "{TABLE}"', get_engine())
    df.columns = [c.lower() for c in df.columns]
    return df