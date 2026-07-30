select
    symbol,
    ex_dividend_date,
    dividend_amount,
    prev_close,
    ex_date_close,
    price_drop,
    drop_less_than_dividend
from {{ source('raw', 'raw_dividend_events') }}
where ex_dividend_date >= current_date - interval '5 years'