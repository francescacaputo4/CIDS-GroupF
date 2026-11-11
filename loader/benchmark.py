"""
Performance measurements (Requirement 5).

Run it AFTER the loader has filled the database:
    docker compose run --rm loader python benchmark.py

It measures:
  - how many rows are in the database
  - the time of our main queries, WITHOUT and WITH an index (average of 3 runs)
  - how much disk space the database and the table use
Memory (RAM) is measured separately with:  docker stats
"""
import os
import time

from sqlalchemy import create_engine, text

DB_URL = (
    f"postgresql+psycopg2://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
    f"@{os.environ['DB_HOST']}:5432/{os.environ['DB_NAME']}"
)

RUNS = 3  # every test is repeated 3 times and we report the average

# Column names come straight from the INGV file, so they are capitalised
# and must be written between double quotes in SQL.
QUERIES = {
    "Events per year": """
        SELECT EXTRACT(YEAR FROM "Time") AS year, COUNT(*)
        FROM earthquakes GROUP BY year ORDER BY year
    """,
    "Events by magnitude band": """
        SELECT FLOOR("Magnitude") AS band, COUNT(*)
        FROM earthquakes GROUP BY band ORDER BY band
    """,
    "Strong events (M >= 4)": """
        SELECT "Time", "Magnitude", "EventLocationName"
        FROM earthquakes WHERE "Magnitude" >= 4 ORDER BY "Magnitude" DESC
    """,
    "Events in the last month": """
        SELECT * FROM earthquakes
        WHERE "Time" >= (SELECT MAX("Time") FROM earthquakes) - INTERVAL '30 days'
    """,
}

INDEXES = [
    'CREATE INDEX IF NOT EXISTS idx_time ON earthquakes ("Time")',
    'CREATE INDEX IF NOT EXISTS idx_mag ON earthquakes ("Magnitude")',
]


def time_query(conn, sql: str) -> float:
    """Run the query RUNS times and return the average time in milliseconds."""
    times = []
    for _ in range(RUNS):
        t0 = time.perf_counter()
        conn.execute(text(sql)).fetchall()
        times.append(time.perf_counter() - t0)
    return sum(times) / len(times) * 1000


def main():
    engine = create_engine(DB_URL)
    with engine.begin() as conn:
        rows = conn.execute(text("SELECT COUNT(*) FROM earthquakes")).scalar()
        first, last = conn.execute(text('SELECT MIN("Time"), MAX("Time") FROM earthquakes')).one()
        print(f"Rows in database: {rows}  (from {first:%Y-%m-%d} to {last:%Y-%m-%d})\n")

        # 1) Without indexes
        conn.execute(text("DROP INDEX IF EXISTS idx_time, idx_mag"))
        without = {name: time_query(conn, sql) for name, sql in QUERIES.items()}

        # 2) With indexes
        for sql in INDEXES:
            conn.execute(text(sql))
        conn.execute(text("ANALYZE earthquakes"))
        with_idx = {name: time_query(conn, sql) for name, sql in QUERIES.items()}

        print(f"{'Query':<28}{'no index':>12}{'with index':>14}")
        for name in QUERIES:
            print(f"{name:<28}{without[name]:>9.1f} ms{with_idx[name]:>11.1f} ms")

        db_size = conn.execute(text(
            "SELECT pg_size_pretty(pg_database_size(current_database()))")).scalar()
        table_size = conn.execute(text(
            "SELECT pg_size_pretty(pg_total_relation_size('earthquakes'))")).scalar()
        print(f"\nDatabase size on disk:            {db_size}")
        print(f"Table 'earthquakes' (with indexes): {table_size}")


if __name__ == "__main__":
    main()
