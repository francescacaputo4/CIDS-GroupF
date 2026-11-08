# CIDS Project: Earthquake Data System
**Team Members:** [Insert the 4 names here]

## 📋 Mandatory Answers to Project Questions (Slide 34)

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

# CIDS-GroupF
1) Start Docker
2) In a terminal within the project folder, run this to start everything:
docker compose build --no-cache app loader
3) After docker has finished building, run:
docker compose up
4) Navigate to http://localhost:8501/
# To shut it down type:
docker compose down --remove-orphans
