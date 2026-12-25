{{ config(materialized='table') }}

select
    city,
    measured_at::date as reading_date,
    round(avg(pm2_5), 1) as avg_pm2_5,
    max(pm2_5) as max_pm2_5,
    round(avg(pm10), 1) as avg_pm10,
    count(pm2_5) as hours_recorded
from {{ source('raw', 'hourly_air_quality') }}
group by city, measured_at::date