import os

import psycopg
import requests
from dotenv import load_dotenv

load_dotenv()

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

CITIES = [
    ("Lahore", 31.5497, 74.3436),
    ("Karachi", 24.8608, 67.0104),
    ("Islamabad", 33.7215, 73.0433),
    ("Peshawar", 34.0080, 71.5785),
    ("Quetta", 30.1841, 67.0014),
]

WEATHER_UPSERT = """
    INSERT INTO raw.daily_weather
        (city, weather_date, temp_max_c, temp_min_c, precipitation_mm)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (city, weather_date) DO UPDATE SET
        temp_max_c = EXCLUDED.temp_max_c,
        temp_min_c = EXCLUDED.temp_min_c,
        precipitation_mm = EXCLUDED.precipitation_mm,
        loaded_at = now()
"""

AIR_UPSERT = """
    INSERT INTO raw.hourly_air_quality
        (city, measured_at, pm2_5, pm10)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (city, measured_at) DO UPDATE SET
        pm2_5 = EXCLUDED.pm2_5,
        pm10 = EXCLUDED.pm10,
        loaded_at = now()
"""


def fetch(url, latitude, longitude, extra):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "timezone": "Asia/Karachi",
        "past_days": 90,
        "forecast_days": 1,
    }
    params.update(extra)
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def extract_weather(city, latitude, longitude):
    fields = "temperature_2m_max,temperature_2m_min,precipitation_sum"
    daily = fetch(WEATHER_URL, latitude, longitude, {"daily": fields})["daily"]

    rows = []
    for i in range(len(daily["time"])):
        rows.append((
            city,
            daily["time"][i],
            daily["temperature_2m_max"][i],
            daily["temperature_2m_min"][i],
            daily["precipitation_sum"][i],
        ))
    return rows


def extract_air_quality(city, latitude, longitude):
    hourly = fetch(AIR_URL, latitude, longitude, {"hourly": "pm2_5,pm10"})["hourly"]

    rows = []
    for i in range(len(hourly["time"])):
        rows.append((
            city,
            hourly["time"][i],
            hourly["pm2_5"][i],
            hourly["pm10"][i],
        ))
    return rows


def load(weather_rows, air_rows):
    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
    ) as conn:
        with conn.cursor() as cur:
            cur.executemany(WEATHER_UPSERT, weather_rows)
            cur.executemany(AIR_UPSERT, air_rows)


weather_rows = []
air_rows = []
for city, latitude, longitude in CITIES:
    weather_rows.extend(extract_weather(city, latitude, longitude))
    air_rows.extend(extract_air_quality(city, latitude, longitude))
    print(f"{city}: done")

load(weather_rows, air_rows)
print(f"Saved {len(weather_rows)} weather rows and {len(air_rows)} air quality rows")
