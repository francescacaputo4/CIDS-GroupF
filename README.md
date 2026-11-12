# CIDS Project: Earthquake Data System
**Team Members:** Federico Borghesi Carratu', Francesca Caputo, Benjamin Paraski 

## Mandatory Answers to Project Questions 

1. **What question do you answer?**
We analyze the occurrence, frequency, and magnitude distribution of seismic events recorded in Italy to identify spatial and temporal patterns in historical earthquake data.

2. **Which data, and how do you get it?**
We use the public dataset provided by the INGV (Istituto Nazionale di Geofisica e Vulcanologia) via their open web service API, which is automatically fetched as CSV data upon system startup.

3. **Which database, and why?**
We use **PostgreSQL (SQL)** because the earthquake dataset follows a strict relational structure where every record contains identical columns (timestamp, coordinates, depth, magnitude) that benefit from relational integrity and indexing.

4. **What processing do you do?**
The system cleans the raw CSV entries, filters out irrelevant anomalies, computes basic descriptive statistics (averages, historical maximums), and groups events by magnitude thresholds.

5. **What does the user see at the end?**
The end-user accesses a clean dashboard built with **Streamlit** (accessible via local browser), displaying filtered data tables and the primary statistical distributions.

6. **What will you measure?**
We will measure the execution time of core data loading and indexing queries, peak container memory allocation using `docker stats`, and total database disk space occupancy across three data scales: **25%, 50%, and 100%**.


## Measurements (Requirement 5)

**Laptop:** MacBook Air M2. Data: INGV earthquakes in Italy, magnitude ≥ 2. Query times are the average of 3 runs.

| Measurement | 25% (1 year) | 50% (2 years) | 100% (4 years) |
|---|---|---|---|
| Rows loaded | | | 8,280 |
| Raw CSV size | | | 1.00 MB |
| Download time | | | 4.5 s |
| Insert into DB time | | | 0.7 s |
| Total loader time | | | 5.2 s |
| Query "strong events (M ≥ 4)": no index / with index | | | 2.2 ms / 0.8 ms |
| Query "events in the last month": no index / with index | | | 6.2 ms / 3.9 ms |
| Query "events per year": no index / with index | | | 7.1 ms / 11.1 ms |
| Table size on disk (with indexes) | | | 1.6 MB |
| Database size on disk | | | 9.2 MB |
| Peak RAM – `db` container | | | |
| Peak RAM – `loader` container | | | |

**How we measured**
1. Set `YEARS_BACK` in `compose.yaml` (1, 2 or 4).
2. In a second terminal, run `docker stats` and note the highest `MEM USAGE` of `db` and `loader`.
3. Run `docker compose up --build`. At the end the loader prints the `MEASUREMENTS` block (rows, CSV size, times).
4. With the database still running, run `docker compose run --rm loader python benchmark.py` for query times and disk size.
5. `docker compose down -v` before the next size, so every test starts from an empty database.

**What the numbers mean (first results)**
- Most of the loading time (4.5 of 5.2 s) is spent downloading from the INGV API; writing into PostgreSQL is fast (0.7 s).
- The index on magnitude makes the "strong events" query about 3× faster, because the database jumps directly to the few matching rows.
- The index does not help the "events per year" query: to count by year the database must read every row anyway.
- The table takes 1.6 MB, close to the 1 MB of the raw CSV; the rest of the 9.2 MB are PostgreSQL's own system files.


# CIDS-GroupF
1) Start Docker
2) In a terminal within the project folder, run this to start everything:
docker compose build --no-cache app loader
3) After docker has finished building, run:
docker compose up
4) Navigate to http://localhost:8501/
# To shut it down type:
docker compose down --remove-orphans
