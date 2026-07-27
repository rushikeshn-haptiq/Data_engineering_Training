{{ config(materialized='table') }}

with trips as (
    select * from {{ source('greenwheel', 'raw_trips') }}
),

bikes as (
    select * from {{ ref('stg_bikes') }}
)

select
    b.bike_id,
    b.bike_model,
    count(t.trip_id)                                 as total_trips,
    coalesce(sum(t.trip_cost), 0)                    as total_cost,
    coalesce(sum(t.trip_duration_seconds), 0) / 60.0 as total_minutes
from bikes b
left join trips t
    on t.bike_id = b.bike_id
group by
    b.bike_id,
    b.bike_model
order by
    total_minutes desc
