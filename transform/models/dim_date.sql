{{ config(materialized='table') }}

with all_dates as (
    select reading_date from {{ ref('fact_weather') }}
    union
    select reading_date from {{ ref('fact_air_quality') }}
)

select
    reading_date,
    to_char(reading_date, 'FMDay') as day_name,
    extract(month from reading_date)::int as month_number,
    extract(year from reading_date)::int as year_number,
    extract(isodow from reading_date) in (6, 7) as is_weekend
from all_dates