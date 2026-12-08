"""Agricultural field water balance calculations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WaterBalance:
    et0_mm: float
    crop_coefficient: float
    effective_rain_mm: float
    irrigation_mm: float
    crop_et_mm: float
    net_irrigation_mm: float
    gross_irrigation_mm: float
    volume_m3_ha: float


def calculate_water_balance(
    et0_mm: float,
    crop_coefficient: float,
    effective_rain_mm: float = 0.0,
    soil_water_contribution_mm: float = 0.0,
    application_efficiency: float = 0.85,
) -> WaterBalance:
    """Estimate irrigation requirement from supplied field measurements."""

    if et0_mm < 0:
        raise ValueError("ET0 cannot be negative")

    if crop_coefficient < 0:
        raise ValueError("Crop coefficient cannot be negative")

    if effective_rain_mm < 0 or soil_water_contribution_mm < 0:
        raise ValueError("Water contributions cannot be negative")

    if not 0 < application_efficiency <= 1:
        raise ValueError("Efficiency must be greater than 0 and at most 1")

    crop_et = et0_mm * crop_coefficient

    net = max(
        0.0,
        crop_et - effective_rain_mm - soil_water_contribution_mm,
    )

    gross = net / application_efficiency

    # 1 mm of water over 1 hectare equals 10 cubic metres.
    volume = gross * 10.0

    return WaterBalance(
        et0_mm=et0_mm,
        crop_coefficient=crop_coefficient,
        effective_rain_mm=effective_rain_mm,
        irrigation_mm=net,
        crop_et_mm=crop_et,
        net_irrigation_mm=net,
        gross_irrigation_mm=gross,
        volume_m3_ha=volume,
    )
