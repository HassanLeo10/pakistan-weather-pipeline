# Pakistan Weather and Air Quality Pipeline

An ELT pipeline that collects weather and air quality data for five Pakistani cities, stores it in PostgreSQL, and uses dbt to build and test a star schema.

```mermaid
flowchart LR
    A[Open-Meteo APIs] --> B[Python]
    B --> C[(PostgreSQL: raw)]
    C --> D[dbt models and tests]
    D --> E[(PostgreSQL: analytics)]
```

## How it works

1. **Extract:** `pipeline.py` pulls daily weather and hourly PM2.5 and PM10 for Lahore, Karachi, Islamabad, Peshawar and Quetta.
2. **Load:** rows are upserted into the `raw` schema, so running it again updates rows instead of duplicating them.
3. **Transform:** dbt turns hourly air quality into daily figures and builds the tables below.
4. **Test:** 9 data tests check for duplicates, missing values, unknown cities and impossible temperatures.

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

If `psql` says the database is starting up, wait a few seconds and run that line again.

## Known limits

- The data comes from weather and air quality models, not ground sensors.
- The current day includes forecast hours, so its values change until the day ends.
- It is run by hand. Scheduling is not set up yet.
- A new city must be added in both `pipeline.py` and `dim_city.sql`.

## Built with

Python, PostgreSQL, dbt, Docker

Weather and air quality data by [Open-Meteo.com](https://open-meteo.com/).
