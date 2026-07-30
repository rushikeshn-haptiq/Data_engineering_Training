"""Prefect flow orchestrating the dividend ingestion (steps 1-6)."""
import random
import pandas as pd
from prefect import flow, task, get_run_logger
from prefect.tasks import exponential_backoff

from ingest.db import create_table, get_engine
from ingest.nasdaq_tickers import get_nasdaq_symbols
from ingest.dividends import get_dividend_events


@task(retries=3, retry_delay_seconds=exponential_backoff(backoff_factor=5),
      retry_jitter_factor=1.0, log_prints=True)
def fetch_events(symbol: str, years: int) -> pd.DataFrame:
    """One retriable network unit: pull dividend history for a single ticker."""
    return get_dividend_events(symbol, years=years)


@task
def setup_table():
    create_table()


@task
def pick_payers(symbols, n=25, sample_universe=400):
    """Step 3: find 25 tickers that paid a dividend in the last year."""
    logger = get_run_logger()
    payers = []
    for sym in random.sample(symbols, min(sample_universe, len(symbols))):
        df = fetch_events.fn(sym, years=1)   # .fn = call the plain function, no sub-task overhead
        if not df.empty:
            payers.append(sym)
            logger.info(f"{sym} is a dividend payer ({len(payers)}/{n})")
        if len(payers) >= n:
            break
    return payers


@task
def load_to_db(events: pd.DataFrame) -> int:
    events["ex_dividend_date"] = pd.to_datetime(events["ex_dividend_date"]).dt.date
    events.to_sql("raw_dividend_events", get_engine(),
                  if_exists="append", index=False, method="multi")
    return len(events)


@flow(name="dividend-ingestion", log_prints=True)
def dividend_ingestion(load_years: int = 5):
    logger = get_run_logger()
    setup_table()                                        # step 1
    symbols = get_nasdaq_symbols()                       # steps 2-3
    chosen = pick_payers(symbols, n=25)                  # steps 3,5
    logger.info(f"Selected tickers: {chosen}")

    # submit one retriable task per ticker -> Prefect runs & retries them
    futures = [fetch_events.submit(s, load_years) for s in chosen]  # step 6: 5y history
    frames = [f.result() for f in futures]

    events = pd.concat([f for f in frames if not f.empty], ignore_index=True)
    rows = load_to_db(events)                            # step 4: load into table
    logger.info(f"Loaded {rows} dividend events")
    return events


if __name__ == "__main__":
    dividend_ingestion()
