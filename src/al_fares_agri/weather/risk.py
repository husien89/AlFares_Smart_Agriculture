cd /opt/alfaris/repo

cat > src/al_fares_agri/weather/risk.py <<'PY'
"""Validated rule-based weather alerts with configurable screening thresholds."""

from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from numbers import Real


def _validated_number(
    value: object,
    field_name: str,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
) -> float:
    """Validate a finite real number and optional boundaries."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{field_name} must be a real number")

    try:
        number = float(value)
    except (OverflowError, ValueError) as exc:
        raise ValueError(f"{field_name} must be finite") from exc

    if not isfinite(number):
        raise ValueError(f"{field_name} must be finite")

    if minimum is not None and number < minimum:
        raise ValueError(f"{field_name} must be at least {minimum}")

    if maximum is not None and number > maximum:
        raise ValueError(f"{field_name} must be at most {maximum}")

    return number


@dataclass(frozen=True, slots=True)
class WeatherSnapshot:
    """Weather measurements associated with a timezone-aware timestamp.

    precipitation_mm is an accumulated rainfall amount. Its measurement
    period must be known by the caller and must match the alert threshold
    period used in assess_weather_risks.
    """

    observed_at: datetime
    temperature_min_c: float
    temperature_max_c: float
    precipitation_mm: float = 0.0
    wind_speed_kmh: float = 0.0
    relative_humidity_pct: float = 50.0

    def __post_init__(self) -> None:
        if not isinstance(self.observed_at, datetime):
            raise TypeError("observed_at must be a datetime")

        if (
            self.observed_at.tzinfo is None
            or self.observed_at.utcoffset() is None
        ):
            raise ValueError("observed_at must include a timezone")

        minimum = _validated_number(
            self.temperature_min_c,
            "temperature_min_c",
        )
        maximum = _validated_number(
            self.temperature_max_c,
            "temperature_max_c",
        )
        precipitation = _validated_number(
            self.precipitation_mm,
            "precipitation_mm",
            minimum=0,
        )
        wind = _validated_number(
            self.wind_speed_kmh,
            "wind_speed_kmh",
            minimum=0,
        )
        humidity = _validated_number(
            self.relative_humidity_pct,
            "relative_humidity_pct",
            minimum=0,
            maximum=100,
        )

        if minimum > maximum:
            raise ValueError(
                "minimum temperature cannot exceed maximum temperature"
            )

        object.__setattr__(self, "temperature_min_c", minimum)
        object.__setattr__(self, "temperature_max_c", maximum)
        object.__setattr__(self, "precipitation_mm", precipitation)
        object.__setattr__(self, "wind_speed_kmh", wind)
        object.__setattr__(self, "relative_humidity_pct", humidity)


def assess_weather_risks(
    weather: WeatherSnapshot,
    frost_threshold_c: float = 0.0,
    heavy_rain_threshold_mm: float = 20.0,
    high_wind_threshold_kmh: float = 35.0,
) -> list[dict]:
    """Return screening alerts, not a crop-specific forecast or spray approval.

    Rainfall threshold and precipitation_mm must represent the same
    accumulation period. Default thresholds are screening defaults,
    not locally calibrated agricultural warning standards.
    """
    if not isinstance(weather, WeatherSnapshot):
        raise TypeError("weather must be a WeatherSnapshot")

    frost_threshold = _validated_number(
        frost_threshold_c,
        "frost_threshold_c",
    )
    rain_threshold = _validated_number(
        heavy_rain_threshold_mm,
        "heavy_rain_threshold_mm",
        minimum=0,
    )
    wind_threshold = _validated_number(
        high_wind_threshold_kmh,
        "high_wind_threshold_kmh",
        minimum=0,
    )

    alerts = []

    if weather.temperature_min_c <= frost_threshold:
        alerts.append(
            {
                "risk": "possible_frost",
                "severity": (
                    "high" if weather.temperature_min_c < -2 else "moderate"
                ),
                "message": (
                    "احتمال صقيع؛ تحقق من مرحلة المحصول والتوقعات المحلية."
                ),
            }
        )

    if weather.precipitation_mm >= rain_threshold:
        alerts.append(
            {
                "risk": "heavy_rain",
                "severity": "moderate",
                "message": (
                    "أمطار غزيرة محتملة؛ راقب تجمع المياه وانجراف التربة."
                ),
            }
        )

    if weather.wind_speed_kmh >= wind_threshold:
        alerts.append(
            {
                "risk": "high_wind",
                "severity": "moderate",
                "message": (
                    "رياح قوية؛ تجنب الرش عند عدم ملاءمة ظروف الملصق."
                ),
            }
        )

    if weather.relative_humidity_pct >= 90:
        alerts.append(
            {
                "risk": "high_humidity",
                "severity": "watch",
                "message": (
                    "رطوبة مرتفعة؛ راقب الأمراض التي تساعدها الرطوبة."
                ),
            }
        )

    return alerts
PY

echo "تم استبدال ملف الطقس."
