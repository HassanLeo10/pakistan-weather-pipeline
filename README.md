# Pakistan Weather and Air Quality Pipeline

An ELT pipeline that collects weather and air quality data for five Pakistani cities, stores it in PostgreSQL, and uses dbt to build and test a star schema. A Power BI dashboard sits on top.

![Pakistan Air Quality Dashboard](dashboard.png)

Between 27 September and 26 December 2026, Lahore's PM2.5 averaged 97.9 µg/m³, about twice that of Peshawar, the next highest city.

```mermaid
flowchart LR
    A[Open-Meteo APIs] --> B[Python]
    B --> C[(PostgreSQL: raw)]
    C --> D[dbt models and tests]
    D --> E[(PostgreSQL: analytics)]
    E --> F[Power BI dashboard]
```

## How it works

1. **Extract:** `pipeline.py` pulls the last 90 days of daily weather and hourly PM2.5 and PM10 for Lahore, Karachi, Islamabad, Peshawar and Quetta.
2. **Load:** rows are upserted into the `raw` schema, so running it again updates rows instead of duplicating them.
3. **Transform:** dbt turns hourly air quality into daily figures and builds the tables below.
4. **Test:** 9 data tests check for duplicates, missing values, unknown cities and impossible temperatures.
5. **Report:** `weather-dashboard.pbix` reads the `analytics` tables and shows PM2.5 by city and over time, with a city filter and three DAX measures.

## Tables

| Table | One row per | Contents |
|---|---|---|
| `fact_weather` | city and day | High, low, temperature range, rain |
| `fact_air_quality` | city and day | Average and maximum PM2.5, average PM10, hours recorded |
| `dim_city` | city | Province and coordinates |
| `dim_date` | day | Day name, month, year, weekend flag |

## Run it (Windows PowerShell)

You need Python 3.12 and Docker Desktop.

1. Copy `.env.example` to `.env` and set a password.
2. Run:

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
docker compose up -d
Get-Content schema.sql | docker compose exec -T db psql -U weather -d weather
python pipeline.py
dotenv run -- dbt build --project-dir transform --profiles-dir transform
```

To open the dashboard, use Power BI Desktop. It holds a copy of the data, so the database only needs to be running when you refresh it.

If `psql` says the database is starting up, wait a few seconds and run that line again.

## Known limits

- "Days Above WHO Guideline" uses the World Health Organization's 2021 24-hour PM2.5 guideline of 15 µg/m³.
- The data comes from weather and air quality models, not ground sensors.
- The current day includes forecast hours, so its values change until the day ends.
- It is run by hand. Scheduling is not set up yet.
- A new city must be added in both `pipeline.py` and `dim_city.sql`.

## Built with

Python, PostgreSQL, dbt, Docker, Power BI

Weather and air quality data by [Open-Meteo.com](https://open-meteo.com/).
