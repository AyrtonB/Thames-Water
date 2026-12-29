import datetime
from unittest.mock import patch

from thameswaterclient import (
    BROWSER_USER_AGENT,
    Line,
    ThamesWater,
    meter_usage_lines_to_timeseries,
)


class FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


def make_client():
    with patch.object(ThamesWater, "_authenticate", return_value=None):
        return ThamesWater(email="user@example.com", password="secret", account_number=123456789)


def usage_payload(lines):
    return {
        "IsError": False,
        "IsDataAvailable": lines is not None,
        "IsConsumptionAvailable": False,
        "TargetUsage": 0.0,
        "AverageUsage": 0.0,
        "ActualUsage": 0.0,
        "MyUsage": "NA",
        "AverageUsagePerPerson": 0.0,
        "IsMO365Customer": False,
        "IsMOPartialCustomer": False,
        "IsMOCompleteCustomer": False,
        "IsExtraMonthConsumptionMessage": False,
        "AlertsValues": None,
        "Lines": lines,
    }


def test_session_has_browser_user_agent():
    client = make_client()
    assert client.s.headers["user-agent"] == BROWSER_USER_AGENT


def test_get_meter_usage_uses_granularity_and_parses_continuous_flow():
    client = make_client()
    payload = usage_payload([
        {
            "Label": "0:00",
            "Usage": 16.0,
            "continuousFlow": 0.0,
            "Read": 1247481.0,
            "IsEstimated": False,
            "MeterSerialNumberHis": "310065770",
        }
    ])

    with patch.object(client.s, "get", return_value=FakeResponse(payload)) as mock_get:
        usage = client.get_meter_usage(
            310065770,
            datetime.date(2026, 12, 20),
            datetime.date(2026, 12, 26),
            granularity="D",
        )

    params = mock_get.call_args.kwargs["params"]
    assert params["granularity"] == "D"
    assert params["meter"] == 310065770
    assert len(usage.Lines) == 1
    assert usage.Lines[0].continuousFlow == 0.0


def test_get_meter_usage_handles_missing_lines():
    client = make_client()

    with patch.object(client.s, "get", return_value=FakeResponse(usage_payload(None))):
        usage = client.get_meter_usage(
            310065770,
            datetime.date(2026, 12, 20),
            datetime.date(2026, 12, 26),
        )

    assert usage.Lines == []


def test_meter_usage_lines_to_timeseries():
    start = datetime.date(2026, 12, 20)
    lines = [
        Line(
            Label=f"{hour}:00",
            Usage=float(hour),
            Read=float(1000 + hour),
            IsEstimated=False,
            MeterSerialNumberHis="310065770",
        )
        for hour in range(24)
    ]

    readings = meter_usage_lines_to_timeseries(start, lines)

    assert len(readings) == 24
    assert readings[0].hour_start.date() == start
    assert readings[0].hour_start.hour == 0
    assert readings[0].hour_start.tzinfo is not None
    assert readings[-1].hour_start.hour == 23
    assert readings[-1].usage == 23
    assert readings[-1].total == 1023
