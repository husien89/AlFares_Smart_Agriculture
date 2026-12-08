"""Soil analysis module."""

from dataclasses import dataclass

@dataclass
class SoilAnalysis:
    ph: float
    salinity: float

    def validate(self) -> bool:
        return (
            0 <= self.ph <= 14
            and self.salinity >= 0
        )
