"""Rule-based fertilizer planning with explicit data limitations."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class FertilizerProduct:
    name: str
    nitrogen_percent: float
    phosphorus_percent: float
    potassium_percent: float

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("Fertilizer name cannot be empty")

        for value in (
            self.nitrogen_percent,
            self.phosphorus_percent,
            self.potassium_percent,
        ):
            if not 0 <= value <= 100:
                raise ValueError("NPK percentages must be between 0 and 100")


@dataclass(frozen=True)
class FertilizerPlan:
    crop_code: str
    field_area_ha: float
    product: FertilizerProduct
    rate_kg_ha: Optional[float]
    total_product_kg: Optional[float]
    status: str
    limitations: tuple[str, ...]


def create_fertilizer_plan(
    crop_code: str,
    field_area_ha: float,
    product: FertilizerProduct,
    rate_kg_ha: Optional[float] = None,
    soil_test_available: bool = False,
) -> FertilizerPlan:
    """Create a calculation plan, not a final agronomic prescription."""

    if not crop_code.strip():
        raise ValueError("Crop code cannot be empty")

    if field_area_ha <= 0:
        raise ValueError("Field area must be positive")

    if rate_kg_ha is not None and rate_kg_ha < 0:
        raise ValueError("Application rate cannot be negative")

    limitations = []

    if not soil_test_available:
        limitations.append("Soil analysis is missing.")

    limitations.append(
        "The application rate must be validated against crop needs and local recommendations."
    )

    total = (
        rate_kg_ha * field_area_ha
        if rate_kg_ha is not None
        else None
    )

    status = (
        "calculation_only"
        if soil_test_available and rate_kg_ha is not None
        else "insufficient_data"
    )

    return FertilizerPlan(
        crop_code=crop_code.strip().lower(),
        field_area_ha=field_area_ha,
        product=product,
        rate_kg_ha=rate_kg_ha,
        total_product_kg=total,
        status=status,
        limitations=tuple(limitations),
    )
