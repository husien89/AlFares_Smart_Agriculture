
"""Soil analysis and agricultural soil assessment."""

from .analysis import SoilAnalysis
from .crop_suitability import assess_crop_soil_suitability

__all__ = [
    "SoilAnalysis",
    "assess_crop_soil_suitability",
]
