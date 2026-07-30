import pandas as pd

def get_nasdaq_symbols():
    # Official Nasdaq symbol directory (pipe-delimited)
    url = "https://raw.githubusercontent.com/rreichel3/US-Stock-Symbols/main/nasdaq/nasdaq_full_tickers.json"
    df = pd.read_json(url)
    return df["symbol"].dropna().tolist()