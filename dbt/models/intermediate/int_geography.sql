select zip_code_prefix, min(city) as city, min(state) as state,
       avg(latitude) as latitude, avg(longitude) as longitude
from {{ ref('stg_geolocation') }}
group by zip_code_prefix

