import random
import pandas as pd
import yfinance as yf
from ingest.nasdaq_tickers import get_nasdaq_symbols
from ingest.db import get_engine
from ingest.metrics import compute_drop_vs_dividend

def compute_drop_vs_dividend(prev_close, ex_close, dividend):
    """Pure, testable core metric."""
    price_drop = prev_close - ex_close          # or: prev_close - ex_open
    return price_drop, bool(price_drop < dividend)

def get_dividend_events(symbol: str, years: int = 5) -> pd.DataFrame:
    tk = yf.Ticker(symbol)
    hist = tk.history(period=f"{years}y", auto_adjust=False)   # need raw, unadjusted prices
    if hist.empty or "Dividends" not in hist.columns:
        return pd.DataFrame()
    hist = hist.reset_index()
    hist["prev_close"] = hist["Close"].shift(1)
    div = hist[hist["Dividends"] > 0].dropna(subset=["prev_close"]).copy()
    if div.empty:
        return pd.DataFrame()
    div["price_drop"] = div["prev_close"] - div["Close"]
    div["drop_less_than_dividend"] = div["price_drop"] < div["Dividends"]
    div["symbol"] = symbol
    div = div.rename(columns={
        "Date": "ex_dividend_date",
        "Dividends": "dividend_amount",
        "Close": "ex_date_close",
    })
    return div[["symbol", "ex_dividend_date", "dividend_amount",
                "prev_close", "ex_date_close", "price_drop",
                "drop_less_than_dividend"]]

def pick_dividend_payers(symbols, n=25, sample_universe=400):
    """Step 3: 25 random tickers that paid a dividend in the last year."""
    payers = []
    for sym in random.sample(symbols, min(sample_universe, len(symbols))):
        try:
            df = get_dividend_events(sym, years=1)
            if not df.empty:
                payers.append(sym)
        except Exception:
            continue
        if len(payers) >= n:
            break
    return payers

def run(load_years=5):
    symbols = get_nasdaq_symbols()
    chosen = pick_dividend_payers(symbols, n=25)          # steps 3,5
    frames = [get_dividend_events(s, years=load_years) for s in chosen]  # step 6: 5y history
    events = pd.concat([f for f in frames if not f.empty], ignore_index=True)
    events["ex_dividend_date"] = pd.to_datetime(events["ex_dividend_date"]).dt.date
    events.to_sql("raw_dividend_events", get_engine(),
                  if_exists="append", index=False, method="multi")
    return events

if __name__ == "__main__":
    run()