{{ config(materialized='table') }}

select * from (
    values
        ('Lahore', 'Punjab', 31.5497, 74.3436),
        ('Karachi', 'Sindh', 24.8608, 67.0104),
        ('Islamabad', 'Islamabad Capital Territory', 33.7215, 73.0433),
        ('Peshawar', 'Khyber Pakhtunkhwa', 34.0080, 71.5785),
        ('Quetta', 'Balochistan', 30.1841, 67.0014)
) as cities (city, province, latitude, longitude)