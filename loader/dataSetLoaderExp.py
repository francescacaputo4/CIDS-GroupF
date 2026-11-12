import io
import os
import time
from datetime import datetime, timezone

import pandas as pd
import requests
from sqlalchemy import create_engine

BASE_URL = "https://webservices.ingv.it/fdsnws/event/1/query"
LOCAL_PATH = "data/ingv_events.csv"

# NEW: how many years back to fetch (override with YEARS_BACK in compose.yaml)
YEARS_BACK = int(os.getenv("YEARS_BACK", "4"))

# starttime/endtime removed: they are now computed at runtime
DEFAULT_PARAMS = {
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

    df = pd.read_csv(io.StringIO(r.text), sep="|")
    df.columns = [c.lstrip("#").strip() for c in df.columns]
    df["Time"] = pd.to_datetime(df["Time"], errors="coerce")
    return df


# NEW: replaces fetch_events_by_year
def fetch_events_rolling(years: int = YEARS_BACK) -> pd.DataFrame:
    """Fetch the last `years` years up to now, one year per request."""
    end = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
    start = pd.Timestamp(end) - pd.DateOffset(years=years)
    end = pd.Timestamp(end)

    fmt = "%Y-%m-%dT%H:%M:%S"
    frames = []
    cur = start
    while cur < end:
        nxt = min(cur + pd.DateOffset(years=1), end)
        print(f"Fetching {cur.date()} to {nxt.date()}...")
        frames.append(fetch_events({
            "starttime": cur.strftime(fmt),
            "endtime": nxt.strftime(fmt),
        }))
        cur = nxt

    frames = [f for f in frames if not f.empty]
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames, ignore_index=True)
    # events on a chunk boundary can appear twice
    return df.drop_duplicates(subset="EventID").reset_index(drop=True)


def get_dataset(refresh: bool = False) -> pd.DataFrame:
    """Return the cached CSV if present, otherwise download and cache it."""
    if os.path.exists(LOCAL_PATH) and not refresh:
        return pd.read_csv(LOCAL_PATH, parse_dates=["Time"])

    df = fetch_events_rolling(YEARS_BACK)   # CHANGED
    if not df.empty:
        os.makedirs(os.path.dirname(LOCAL_PATH), exist_ok=True)
        df.to_csv(LOCAL_PATH, index=False)
    return df


def save_to_postgres(df: pd.DataFrame):
    """Upload the DataFrame directly into the Docker PostgreSQL database."""
    if df.empty:
        print("No data to save.")
        return

    print("Connecting to PostgreSQL database...")
    engine = create_engine("postgresql+psycopg2://team:teampassword@db:5432/earthquakes")

    print("Writing data into 'earthquakes' table...")
    df.to_sql("earthquakes", con=engine, if_exists="replace", index=False)
    print("PostgreSQL Database populated successfully!")


if __name__ == "__main__":
    print("Giving database container a moment to initialize...")
    time.sleep(5)

    # Performance measurement (Requirement 5): time each step with perf_counter
    t_start = time.perf_counter()

    # CHANGED: refresh=True so a stale cached CSV is never reused
    df = get_dataset(refresh=True)
    t_download = time.perf_counter() - t_start
    print("First few rows downloaded:")
    print(df.head())
    print(f"Dataset shape: {df.shape}")

    t_insert_start = time.perf_counter()
    save_to_postgres(df)
    t_insert = time.perf_counter() - t_insert_start

    csv_mb = os.path.getsize(LOCAL_PATH) / 1_000_000 if os.path.exists(LOCAL_PATH) else 0
    print("\n===== MEASUREMENTS =====")
    print(f"Years loaded:        {YEARS_BACK}")
    print(f"Rows loaded:         {len(df)}")
    print(f"Raw CSV size:        {csv_mb:.2f} MB")
    print(f"Download time:       {t_download:.1f} s")
    print(f"Insert into DB time: {t_insert:.1f} s")
    print(f"Total loader time:   {time.perf_counter() - t_start:.1f} s")