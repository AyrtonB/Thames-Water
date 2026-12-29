# Thames-Water

Unofficial Python client for retrieving smart meter usage data from Thames Water.

## Installation

From a clone of this repository:

```bash
pip install .
```

## Quick start

Log in with your Thames Water email and password:

```python
from thameswaterclient import ThamesWater

thames_water = ThamesWater(
    email="you@example.com",
    password="your-password",
)

print(thames_water.account_number)  # discovered from your dashboard
print(thames_water.meter_serials)   # meter serial number(s) to use below
```

After logging in, the client reads your contract account number and meter
serial numbers from your dashboard page, so you do not need to look them up
yourself.

Retrieve hourly usage for a date range (the end date is inclusive):

```python
import datetime
from thameswaterclient import meter_usage_lines_to_timeseries

meter = thames_water.meter_serials[0]
start = datetime.date(2024, 10, 1)
end = datetime.date(2024, 12, 31)

usage = thames_water.get_meter_usage(meter, start, end)
readings = meter_usage_lines_to_timeseries(start, usage.Lines)

print(usage.IsDataAvailable, len(readings))
print(readings[0])
```

`get_meter_usage` also accepts `granularity="D"` (daily) or `"M"` (monthly).
`meter_usage_lines_to_timeseries` assumes hourly, contiguous lines.

## Account number and meter serial numbers

After login, the client reads both values from the logged-in dashboard:

- `thames_water.account_number` — your contract account number.
- `thames_water.meter_serials` — the manufacturer serial number(s) from
  `Meters[*].ManuSerialNumber`. Pass one of these to `get_meter_usage`; do
  **not** use the meter `DeviceID`.

You normally do not need to supply either value. If discovery fails, you can
pass your contract account number explicitly as `account_number=...` to
`ThamesWater`. It is the `contractAccountNumber` in the URL of your logged-in
account overview page:

`https://www.thameswater.co.uk/my-account/overview?contractAccountNumber=...`

## Notes

- Smart meter data can take up to three days to appear in your online account.
- Credentials are only sent to `login.thameswater.co.uk` and
  `myaccount.thameswater.co.uk`.
- Keep credentials out of version control. Use environment variables or a
  local `.env` file (see `test_data_retrieval.py`).
- To run the tests: `pytest` (the live integration test is skipped unless
  `EMAIL` and `PASSWORD` are set).
