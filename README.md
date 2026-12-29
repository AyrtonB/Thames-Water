# Thames-Water

Thames Water API client. From a clone of this repository, install with:

```
pip install .
```

Log in with:

```python
from thameswaterclient import ThamesWater

email = 'myname@provider.com'
password = '**********'
account_number = 123456789  # your contract account number

thames_water = ThamesWater(email=email, password=password, account_number=account_number)
```

You can then retrieve your hourly data and convert it into a list of `Measurement` objects:

```python
import datetime
from thameswaterclient import meter_usage_lines_to_timeseries

meter = 123456789  # your meter serial number (not the DeviceID)
start = datetime.date(2024, 10, 1)
end = datetime.date(2024, 12, 31)

meter_usage = thames_water.get_meter_usage(meter, start, end)
s_readings = meter_usage_lines_to_timeseries(start, meter_usage.Lines)
```
