with scored as (
    select
        symbol,
        count(*)                                                   as n_events,
        avg(case when drop_less_than_dividend then 1.0 else 0.0 end) as favorable_ratio
    from {{ ref('stg_dividend_events') }}
    group by symbol
),
ranked as (
    select *,
           row_number() over (order by favorable_ratio desc, n_events desc) as rn
    from scored
    where n_events >= 4          -- avoid a ticker that "won" on a single event
),
best as (
    select symbol from ranked where rn <= 2      -- keep exactly 2 tickers
)
select e.*
from {{ ref('stg_dividend_events') }} e
join best b using (symbol)
order by e.symbol, e.ex_dividend_date