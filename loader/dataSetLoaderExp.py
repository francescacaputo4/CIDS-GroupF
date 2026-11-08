import io
import os
import time
import requests
import pandas as pd
from sqlalchemy import create_engine

# FIXED: Now points to the official INGV FDSN query service endpoint
BASE_URL = "https://webservices.ingv.it/fdsnws/event/1/query"

LOCAL_PATH = "data/ingv_events.csv"

DEFAULT_PARAMS = {
    "starttime": "2020-01-01",
    "endtime": "2024-12-31",
    "minmag": 2,
    "minlat": 35,
    "maxlat": 48,
    "minlon": 6,
    "maxlon": 19,
    "format": "text",
}

def fetch_events(params: dict | None = None) -> pd.DataFrame:
    """Query the INGV FDSN event service and return a DataFrame."""
    query = {**DEFAULT_PARAMS, **(params or {})}
    r = requests.get(BASE_URL, params=query, timeout=60)
    r.raise_for_status()

    # 204 means the query was valid but matched no events
    if r.status_code == 204 or not r.text.strip():
        return pd.DataFrame()

    # Format is pipe-delimited; the header line starts with '#'
    df = pd.read_csv(io.StringIO(r.text), sep="|")
    df.columns = [c.lstrip("#").strip() for c in df.columns]
    df["Time"] = pd.to_datetime(df["Time"], errors="coerce")
    return df

def fetch_events_by_year(start_year: int, end_year: int) -> pd.DataFrame:
    """Fetch one year at a time, in case the service limits results per request."""
    frames = []
    for year in range(start_year, end_year + 1):
        print(f"Fetching {year}...")
        df = fetch_events({
            "starttime": f"{year}-01-01",
            "endtime": f"{year}-12-31T23:59:59",
        })
        frames.append(df)
    return pd.concat(frames, ignore_index=True)

def get_dataset(refresh: bool = False) -> pd.DataFrame:
    """Return the cached CSV if present, otherwise download and cache it."""
    if os.path.exists(LOCAL_PATH) and not refresh:
        return pd.read_csv(LOCAL_PATH, parse_dates=["Time"])

    df = fetch_events_by_year(2020, 2024)
    os.makedirs(os.path.dirname(LOCAL_PATH), exist_ok=True)
    df.to_csv(LOCAL_PATH, index=False)
    return df

def save_to_postgres(df: pd.DataFrame):
    """Upload the DataFrame directly into the Docker PostgreSQL database."""
    if df.empty:
        print("No data to save.")
        return
        
    print("Connecting to PostgreSQL database...")
    # Uses the credentials matching our compose.yaml structure
    engine = create_engine("postgresql+psycopg2://team:teampassword@db:5432/earthquakes")
    
    print("Writing data into 'earthquakes' table...")
    # automatically creates the table schema and drops/replaces older runs
    df.to_sql("earthquakes", con=engine, if_exists="replace", index=False)
    print("PostgreSQL Database populated successfully!")

if __name__ == "__main__":
    # Wait briefly for DB healthcheck container readiness
    print("Giving database container a moment to initialize...")
    time.sleep(5)
    
    # 1. Download and get the local CSV cache
    df = get_dataset()
    print("First few rows downloaded:")
    print(df.head())
    print(f"Dataset shape: {df.shape}")
    
    # 2. Automatically save all rows into the assignment SQL database
    save_to_postgres(df)
