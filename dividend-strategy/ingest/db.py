from sqlalchemy import create_engine, text
import os

DB_URL = os.getenv("DB_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/dividends")

def get_engine():
    return create_engine(DB_URL)

def create_table():
    ddl = """
    CREATE TABLE IF NOT EXISTS raw_dividend_events (
        symbol            TEXT        NOT NULL,
        ex_dividend_date  DATE        NOT NULL,   -- step 4: ex_dividend column
        dividend_amount   NUMERIC     NOT NULL,   -- step 4: dividend_amount column
        prev_close        NUMERIC,
        ex_date_close     NUMERIC,
        price_drop        NUMERIC,
        drop_less_than_dividend BOOLEAN,
        loaded_at         TIMESTAMP   DEFAULT now(),
        PRIMARY KEY (symbol, ex_dividend_date)
    );
    """
    with get_engine().begin() as conn:
        conn.execute(text(ddl))

if __name__ == "__main__":
    create_table()