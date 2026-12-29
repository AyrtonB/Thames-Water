import os
import datetime

import pytest
from dotenv import load_dotenv

from thameswaterclient import ThamesWater, meter_usage_lines_to_timeseries


load_dotenv()


@pytest.mark.skipif(
    not all(os.environ.get(key) for key in ("EMAIL", "PASSWORD", "ACCOUNT_NUMBER", "METER")),
    reason="Thames Water credentials are not configured",
)
def test_hourly_reading_retrieval():
    email = os.environ['EMAIL']
    password = os.environ['PASSWORD']
    account_number = os.environ['ACCOUNT_NUMBER']
    meter = os.environ['METER']

    thames_water = ThamesWater(email=email, password=password, account_number=account_number)

    start = datetime.date(2025, 2, 11)
    end = datetime.date(2025, 2, 16)

    meter_usage = thames_water.get_meter_usage(meter, start, end)
    readings = meter_usage_lines_to_timeseries(start, meter_usage.Lines)

    assert len(readings) > 0
