import os
import datetime

import pytest
from dotenv import load_dotenv

from thameswaterclient import ThamesWater, meter_usage_lines_to_timeseries


load_dotenv()


@pytest.mark.skipif(
    not all(os.environ.get(key) for key in ("EMAIL", "PASSWORD")),
    reason="Thames Water credentials are not configured",
)
def test_hourly_reading_retrieval():
    email = os.environ['EMAIL']
    password = os.environ['PASSWORD']

    thames_water = ThamesWater(email=email, password=password)

    assert thames_water.account_number
    assert thames_water.meter_serials

    meter = os.environ.get('METER') or thames_water.meter_serials[0]
    start = datetime.date(2025, 2, 11)
    end = datetime.date(2025, 2, 16)

    meter_usage = thames_water.get_meter_usage(meter, start, end)
    readings = meter_usage_lines_to_timeseries(start, meter_usage.Lines)

    assert len(readings) > 0
