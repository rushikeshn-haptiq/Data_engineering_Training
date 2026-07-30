# gx/validate_raw.py
import great_expectations as gx
from ingest.db import get_engine

context = gx.get_context()
ds = context.data_sources.add_postgres("pg", connection_string=str(get_engine().url))
asset = ds.add_table_asset("raw", table_name="raw_dividend_events")
batch = asset.add_batch_definition_whole_table("whole").get_batch()

suite = gx.ExpectationSuite("raw_suite")
suite.add_expectation(gx.expectations.ExpectColumnValuesToNotBeNull(column="symbol"))
suite.add_expectation(gx.expectations.ExpectColumnValuesToBeBetween(column="dividend_amount", min_value=0, strict_min=True))
suite.add_expectation(gx.expectations.ExpectColumnValuesToBeOfType(column="ex_dividend_date", type_="DATE"))

results = batch.validate(suite)
assert results.success, results
print("GX validation passed")