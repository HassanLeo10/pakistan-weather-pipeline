{{ config(materialized='table') }}

select
    city,
    weather_date as reading_date,
    temp_max_c,
    temp_min_c,
    temp_max_c - temp_min_c as temp_range_c,
    precipitation_mm
from {{ source('raw', 'daily_weather') }}