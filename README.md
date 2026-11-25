# CIDS Project: Earthquake Data System
**Team Members:** Federico Borghesi Carratu', Francesca Caputo, Benjamin Paraski 

A small data system that downloads the earthquakes recorded in and around Italy from the INGV web service, stores them in PostgreSQL and shows them in a Streamlit dashboard. Everything runs with one command: `docker compose up --build`.

## How to run

1. Install and start **Docker Desktop** (wait until it says *Engine running*).
2. Clone the repository and enter the folder:
   ```bash
   git clone https://github.com/francescacaputo4/CIDS-GroupF.git
   cd CIDS-GroupF
   ```
3. Start everything:
   ```bash
   docker compose up --build
   ```
   The loader downloads the data (internet connection needed, about 5–10 seconds), then the dashboard starts.
4. Open http://localhost:8501 in your browser.
5. To stop: press `Ctrl + C`, then run `docker compose down`. To also delete the data: `docker compose down -v`.

Optional: choose how many years of data to load (default 4), e.g. `YEARS_BACK=1 docker compose up --build` on Mac/Linux or `$env:YEARS_BACK=1; docker compose up --build` on Windows PowerShell.

## Mandatory Answers to Project Questions 

1. **What question do you answer?**
We analyze the occurrence, frequency, and magnitude distribution of seismic events recorded in Italy to identify spatial and temporal patterns: where earthquakes happen, how many there are each month, and how many are strong.

2. **Which data, and how do you get it?**
We use the public earthquake catalogue of INGV (Istituto Nazionale di Geofisica e Vulcanologia) through its FDSN event web service, without login. The loader downloads the last 4 years (magnitude ≥ 2), one year per request, as pipe-separated text. The request uses a geographic rectangle around Italy (latitude 35–48, longitude 6–19), so the data also include some events in neighbouring countries and at sea.

3. **Which database, and why?**
We use **PostgreSQL (SQL)** because the earthquake dataset follows a strict relational structure where every record contains identical columns (timestamp, coordinates, depth, magnitude) that benefit from relational integrity and indexing.

4. **What processing do you do?**
- In the loader: column names are cleaned, times are converted to real dates, and duplicate events (on the border between two yearly requests) are removed.
- In the dashboard: empty or constant columns (catalog, contributor, contributorid, magauthor, eventtype) are hidden; earthquakes are counted per month and per magnitude band (2–3, 3–4, 4–5, 5+); on the map they can be filtered by minimum magnitude and year, and the 10 strongest are listed.

5. **What does the user see at the end?**
A **Streamlit** dashboard at http://localhost:8501 with three pages:
- **Home**: the period covered, a bar chart of earthquakes per month and a chart of earthquakes per magnitude band;
- **Dataset**: the full table of earthquakes;
- **Map**: a map of Italy with one dot per earthquake (bigger and redder for stronger ones), filters for magnitude and year, three key numbers and the 10 strongest earthquakes.

6. **What will you measure?**
Loading time, query time with and without indexes, container memory with `docker stats`, and database disk space, with three data sizes: **25%, 50%, and 100%** (1, 2 and 4 years). See the Measurements section.

## Data source

Earthquake catalogue of INGV, FDSN event web service: https://terremoti.ingv.it/en/webservices_and_software

Citation: ISIDe Working Group (2007). *Italian Seismological Instrumental and Parametric Database (ISIDe)*. Istituto Nazionale di Geofisica e Vulcanologia (INGV). https://doi.org/10.13127/ISIDE

License: data published by INGV under the Creative Commons Attribution 4.0 International License (CC BY 4.0).

## Architecture

```mermaid
flowchart LR
    INGV["INGV web service<br/>(internet)"] -- "earthquake data<br/>(pipe-separated text)" --> loader
    subgraph compose["docker compose up"]
        loader["loader<br/>Python + pandas"] -- "rows (INSERT)" --> db[("db<br/>PostgreSQL 16<br/>volume: db_data")]
        db -- "SQL queries" --> app["app<br/>Streamlit"]
    end
    app -- "web page on port 8501" --> user["User's browser"]
```

| Container | What it does |
|---|---|
| `db` | PostgreSQL 16 database. Stores the `earthquakes` table. A volume keeps the data when the containers stop. |
| `loader` | Python script. Downloads the last years of earthquakes from INGV, one year per request, and writes them into the database. Then it stops. |
| `app` | Streamlit dashboard. Reads the data from the database with SQL and shows it in the browser at http://localhost:8501. |

The containers reach each other by service name (`db`), not `localhost`. Docker Compose starts them in order: `db` → `loader` (when the database is healthy) → `app` (when the loader has finished).

## Measurements 

**Laptop:** MacBook Air M2 (Docker limit 3.8 GB RAM). **Data:** INGV earthquakes in and around Italy, magnitude ≥ 2.
All measurements were taken on the same laptop on 25 November 2026. Every size was measured 3 times, alternating the order (1 → 2 → 4 years, three times), and every run started from an empty database (`docker compose down -v`). The table shows the average of the 3 runs; each query time is itself the average of 3 executions.

| Measurement | 25% (1 year) | 50% (2 years) | 100% (4 years) |
|---|---|---|---|
| Rows loaded | 2,187 | 3,934 | 8,165 |
| Raw CSV size | 0.26 MB | 0.46 MB | 0.98 MB |
| Download time | 1.0 s | 2.0 s | 4.6 s |
| Insert into DB time | 0.2 s | 0.2 s | 0.4 s |
| **Total loader time** | **1.2 s** | **2.3 s** | **5.0 s** |
| Query "events per year": no index / with index | 1.0 / 0.8 ms | 1.5 / 1.2 ms | 2.8 / 2.5 ms |
| Query "events by magnitude band": no index / with index | 0.6 / 0.5 ms | 0.9 / 0.8 ms | 1.6 / 1.3 ms |
| Query "strong events (M ≥ 4)": no index / with index | 0.5 / 0.2 ms | 0.6 / 0.3 ms | 1.0 / 0.4 ms |
| Query "events in the last month": no index / with index | 1.3 / 0.9 ms | 1.6 / 0.9 ms | 2.4 / 0.8 ms |
| Table size on disk (with indexes) | 488 kB | 816 kB | 1,648 kB |
| Database size on disk | 8,039 kB | 8,367 kB | 9,199 kB |
| RAM – `db` container | 26 MB* | 27 MB | 26 MB |
| RAM – `app` container | 42 MB* | 42 MB | 42 MB |

\* Without the very first run of the day, when the Docker images had just been rebuilt (db 106 MB, app 69 MB). In the other two runs the values were the same as for 2 and 4 years.

**Total loader time, the 3 runs:**

| | Run 1 | Run 2 | Run 3 | Average |
|---|---|---|---|---|
| 1 year | 1.2 s | 1.2 s | 1.1 s | 1.2 s |
| 2 years | 2.3 s | 2.0 s | 2.6 s | 2.3 s |
| 4 years | 5.1 s | 4.8 s | 5.1 s | 5.0 s |

**How we measured**
1. `docker compose down -v` to start from an empty database.
2. `YEARS_BACK=1 docker compose up --build` (or 2, or 4): at the end the loader prints the `MEASUREMENTS` block.
3. In a second terminal: `docker stats --no-stream` for memory (taken after loading, when the loader container has already stopped).
4. `YEARS_BACK=1 docker compose run --rm loader python benchmark.py` (or 2, or 4) for query times and disk size.

**What the numbers mean**
- Loading time grows with the data: 4 years take about 4 times longer than 1 year (1.2 s vs 5.0 s). Most of the time is the download from INGV (one request per year), while inserting into PostgreSQL takes less than 0.5 s. So the slow part is the network, and this is also why the times change a bit between runs.
- With the index on time, the "last month" query stays at about 0.9 ms even with more data. Without the index it gets slower (1.3 → 2.4 ms) because the database has to read all the rows.
- The index on magnitude makes the "strong events" query about 2–3 times faster.
- For "events per year" the index helps only a little, because the database still has to count all the rows.
- Disk space grows with the data (488 kB → 1.6 MB for the table). The full database is about 8–9 MB because PostgreSQL has its own system files.
- Memory stays the same with 1, 2 or 4 years (about 26 MB for the database and 42 MB for the app). Only the first run of the day used more.