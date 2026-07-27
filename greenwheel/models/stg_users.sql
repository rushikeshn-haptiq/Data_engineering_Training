{{ config(materialized='view') }}

select
    user_id,
    upper(user_name) as user_name,
    lower(email)     as email
from {{ source('greenwheel', 'raw_users') }}