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
        make_weather(**{
