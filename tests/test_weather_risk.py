
cd /opt/alfaris/repo

cat > tests/test_weather_risk.py <<'PY'
"""Tests for weather snapshot validation and risk screening."""

from datetime import UTC, datetime

import pytest

from al_fares_agri.weather.risk import (
    WeatherSnapshot,
    assess_weather_risks,
)


def make_weather(**overrides):
    values = {
        "observed_at": datetime.now(UTC),
        "temperature_min_c": 5,
        "temperature_max_c": 15,
        "precipitation_mm": 0,
        "wind_speed_kmh": 10,
        "relative_humidity_pct": 50,
    }
    values.update(overrides)
    return WeatherSnapshot(**values)


def test_all_four_weather_alerts():
    weather = make_weather(
        temperature_min_c=-3,
        precipitation_mm=25,
        wind_speed_kmh=40,
        relative_humidity_pct=95,
    )

    risks = {
        item["risk"]
        for item in assess_weather_risks(weather)
    }

    assert risks == {
        "possible_frost",
        "heavy_rain",
        "high_wind",
        "high_humidity",
    }


def test_no_alerts_under_default_thresholds():
    weather = make_weather()

    assert assess_weather_risks(weather) == []


def test_frost_threshold_can_be_configured():
    weather = make_weather(temperature_min_c=2)

    alerts = assess_weather_risks(weather, frost_threshold_c=3)

    assert [item["risk"] for item in alerts] == ["possible_frost"]


def test_rain_and_wind_thresholds_can_be_configured():
    weather = make_weather(
        precipitation_mm=10,
        wind_speed_kmh=20,
    )

    alerts = assess_weather_risks(
        weather,
        heavy_rain_threshold_mm=10,
        high_wind_threshold_kmh=20,
    )

    assert {item["risk"] for item in alerts} == {
        "heavy_rain",
        "high_wind",
    }


def test_frost_severity():
    moderate = make_weather(temperature_min_c=-1)
    high = make_weather(temperature_min_c=-3)

    assert assess_weather_risks(moderate)[0]["severity"] == "moderate"
    assert assess_weather_risks(high)[0]["severity"] == "high"


@pytest.mark.parametrize(
    "field,value",
    [
        ("temperature_min_c", float("nan")),
        ("temperature_max_c", float("inf")),
        ("precipitation_mm", float("nan")),
        ("wind_speed_kmh", float("inf")),
        ("relative_humidity_pct", float("-inf")),
    ],
)
def test_non_finite_weather_values_are_rejected(field, value):
    with pytest.raises(ValueError):
        make_weather(**{field: value})


@pytest.mark.parametrize(
    "field,value",
    [
        ("temperature_min_c", True),
        ("temperature_max_c", "15"),
        ("precipitation_mm", False),
        ("wind_speed_kmh", "10"),
        ("relative_humidity_pct", None),
    ],
)
def test_invalid_weather_value_types_are_rejected(field, value):
    with pytest.raises(TypeError):
        make_weather(**{field: value})


@pytest.mark.parametrize(
    "field,value",
    [
        ("precipitation_mm", -1),
        ("wind_speed_kmh", -1),
        ("relative_humidity_pct", -1),
        ("relative_humidity_pct", 101),
    ],
)
def test_weather_boundaries_are_enforced(field, value):
    with pytest.raises(ValueError):
        make_weather(**{field: value})


def test_minimum_temperature_cannot_exceed_maximum():
    with pytest.raises(ValueError, match="minimum temperature"):
        make_weather(
            temperature_min_c=20,
            temperature_max_c=10,
        )


def test_timestamp_must_be_datetime():
    with pytest.raises(TypeError):
        make_weather(observed_at="2026-12-08T10:00:00Z")


def test_timestamp_must_include_timezone():
    with pytest.raises(ValueError, match="timezone"):
        make_weather(observed_at=datetime(2026, 12, 8, 10, 0))


@pytest.mark.parametrize(
    "arguments",
    [
        {"frost_threshold_c": float("nan")},
        {"heavy_rain_threshold_mm": -1},
        {"high_wind_threshold_kmh": float("inf")},
        {"high_wind_threshold_kmh": "35"},
        {"frost_threshold_c": True},
    ],
)
def test_invalid_alert_thresholds_are_rejected(arguments):
    with pytest.raises((TypeError, ValueError)):
        assess_weather_risks(make_weather(), **arguments)


def test_wrong_weather_object_is_rejected():
    with pytest.raises(TypeError):
        assess_weather_risks(None)
PY

echo "تم إنشاء اختبارات الطقس."
