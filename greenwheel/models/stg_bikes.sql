{{ config(materialized='view') }}

select
    bike_id,
    model_type as bike_model
from {{ source('greenwheel', 'raw_bikes') }}
