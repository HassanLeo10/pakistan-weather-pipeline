CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.daily_weather (
    city             TEXT NOT NULL,
    weather_date     DATE NOT NULL,
    temp_max_c       NUMERIC(4,1),
    temp_min_c       NUMERIC(4,1),
    precipitation_mm NUMERIC(6,2),
    loaded_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (city, weather_date)
);


CREATE TABLE IF NOT EXISTS raw.hourly_air_quality (
    city        TEXT NOT NULL,
    measured_at TIMESTAMP NOT NULL,
    pm2_5       NUMERIC(6,1),
    pm10        NUMERIC(6,1),
    loaded_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (city, measured_at)
);