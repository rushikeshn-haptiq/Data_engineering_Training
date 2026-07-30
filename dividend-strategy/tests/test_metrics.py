from ingest.metrics import compute_drop_vs_dividend

def test_drop_smaller_than_dividend_is_favorable():
    drop, favorable = compute_drop_vs_dividend(prev_close=100, ex_close=99.5, dividend=0.8)
    assert drop == 0.5
    assert favorable is True

def test_drop_larger_than_dividend_is_unfavorable():
    _, favorable = compute_drop_vs_dividend(100, 98.5, 0.8)  # drop 1.5 > 0.8
    assert favorable is False

def test_drop_equal_to_dividend_is_not_favorable():
    _, favorable = compute_drop_vs_dividend(100, 99.2, 0.8)  # drop == dividend
    assert favorable is False