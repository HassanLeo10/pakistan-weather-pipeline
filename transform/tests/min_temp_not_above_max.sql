select *
from {{ ref('fact_weather') }}
where temp_min_c > temp_max_c