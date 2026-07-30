"""Pure, dependency-free metric logic. No network, no pandas, no yfinance."""
from decimal import Decimal


def compute_drop_vs_dividend(prev_close, ex_close, dividend):
    """Return (price_drop, is_favorable).

    Favorable = the price fell by *less* than the dividend paid,
    which is the profitable case for a dividend-capture strategy.

    Uses Decimal so monetary boundary cases (drop == dividend)
    behave correctly instead of being decided by float rounding error.
    """
    price_drop = Decimal(str(prev_close)) - Decimal(str(ex_close))
    dividend = Decimal(str(dividend))
    return price_drop, bool(price_drop < dividend)
