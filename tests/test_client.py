import datetime
import json
from unittest.mock import patch

from thameswaterclient import (
    BROWSER_USER_AGENT,
    Line,
    ThamesWater,
    meter_usage_lines_to_timeseries,
)


ACCOUNT_HTML = (
    "<script>TW.bus.account="
    + json.dumps(
        {
            "Number": "900035420628",
            "Meters": [
                {
                    "DeviceID": "34510998",
                    "ManuSerialNumber": "310065770",
                    "MeterMode": "SMART",
                }
            ],
        }
    )
    + ";</script>"
)


class FakeResponse:
    def __init__(self, payload=None, text=""):
        self._payload = payload
        self.text = text

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


def make_client(account_number=None):
    with patch.object(ThamesWater, "_authenticate", return_value=None), patch.object(
        ThamesWater, "_load_account_details", return_value=None
    ):
        return ThamesWater(
            email="user@example.com",
            password="secret",
            account_number=account_number,
        )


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


def test_load_account_details_discovers_account_number_and_meter_serials():
    client = make_client()

    with patch.object(client.s, "get", return_value=FakeResponse(text=ACCOUNT_HTML)):
        client._load_account_details()

    assert client.account_number == 900035420628
    assert client.meter_serials == ["310065770"]


def test_load_account_details_keeps_explicit_account_number():
    client = make_client(account_number=123456789012)

    with patch.object(client.s, "get", return_value=FakeResponse(text=ACCOUNT_HTML)):
        client._load_account_details()

    assert client.account_number == 123456789012
    assert client.meter_serials == ["310065770"]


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
