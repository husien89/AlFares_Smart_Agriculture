"""Core data models for agricultural crops."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Crop:
    code: str
    name_ar: str
    name_en: str
    scientific_name: Optional[str] = None
    category: str = "field_crop"
    growing_days: Optional[int] = None
    water_requirement_mm: Optional[float] = None
    suitable_ph_min: Optional[float] = None
    suitable_ph_max: Optional[float] = None

    def __post_init__(self):
        if not self.code.strip():
            raise ValueError("Crop code cannot be empty")

        if not self.name_ar.strip():
            raise ValueError("Arabic crop name cannot be empty")

        if self.growing_days is not None and self.growing_days <= 0:
            raise ValueError("Growing days must be positive")

        if self.water_requirement_mm is not None:
            if self.water_requirement_mm < 0:
                raise ValueError("Water requirement cannot be negative")

        if self.suitable_ph_min is not None:
            if not 0 <= self.suitable_ph_min <= 14:
                raise ValueError("Minimum pH must be between 0 and 14")

        if self.suitable_ph_max is not None:
            if not 0 <= self.suitable_ph_max <= 14:
                raise ValueError("Maximum pH must be between 0 and 14")

        if (
            self.suitable_ph_min is not None
            and self.suitable_ph_max is not None
            and self.suitable_ph_min > self.suitable_ph_max
        ):
            raise ValueError("Minimum pH cannot exceed maximum pH")


@dataclass(frozen=True)
class CropSeason:
    crop_code: str
    season_name: str
    sowing_date: Optional[date] = None
    harvest_date: Optional[date] = None
    status: str = "planned"

    def __post_init__(self):
        if not self.crop_code.strip():
            raise ValueError("Crop code cannot be empty")

        if not self.season_name.strip():
            raise ValueError("Season name cannot be empty")

        if (
            self.sowing_date is not None
            and self.harvest_date is not None
            and self.harvest_date < self.sowing_date
        ):
            raise ValueError("Harvest date cannot precede sowing date")
