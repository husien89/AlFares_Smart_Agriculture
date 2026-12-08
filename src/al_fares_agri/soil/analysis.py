from dataclasses import dataclass
from math import isfinite
from typing import Literal


DataSource = Literal["measured", "estimated"]


@dataclass(frozen=True)
class SoilAnalysis:
    """Validated soil analysis with measurement provenance."""

    ph: float
    ec_ds_m: float | None = None
    ec_method: str | None = None

    nitrogen_mg_kg: float | None = None
    phosphorus_mg_kg: float | None = None
    potassium_mg_kg: float | None = None

    organic_matter_percent: float | None = None

    source: DataSource = "measured"
    laboratory_method: str | None = None

    def __post_init__(self) -> None:
        numeric_values = {
            "ph": self.ph,
            "ec_ds_m": self.ec_ds_m,
            "nitrogen_mg_kg": self.nitrogen_mg_kg,
            "phosphorus_mg_kg": self.phosphorus_mg_kg,
            "potassium_mg_kg": self.potassium_mg_kg,
            "organic_matter_percent": self.organic_matter_percent,
        }

        for name, value in numeric_values.items():
            if value is not None and not isfinite(value):
                raise ValueError(f"{name} must be a finite number.")

        if not 0 <= self.ph <= 14:
            raise ValueError("Soil pH must be between 0 and 14.")

        if self.source not in ("measured", "estimated"):
            raise ValueError(
                "source must be 'measured' or 'estimated'."
            )

        if self.ec_ds_m is not None:
            if self.ec_ds_m < 0:
                raise ValueError("EC cannot be negative.")

            if not self.ec_method or not self.ec_method.strip():
                raise ValueError(
                    "ec_method is required when EC is provided."
                )

        nutrients = {
            "nitrogen_mg_kg": self.nitrogen_mg_kg,
            "phosphorus_mg_kg": self.phosphorus_mg_kg,
            "potassium_mg_kg": self.potassium_mg_kg,
        }

        for name, value in nutrients.items():
            if value is not None and value < 0:
                raise ValueError(f"{name} cannot be negative.")

        if self.organic_matter_percent is not None:
            if not 0 <= self.organic_matter_percent <= 100:
                raise ValueError(
                    "Organic matter must be between 0 and 100 percent."
                )

    def validate(self) -> bool:
        return True

    def assess_ph(self) -> dict:
        if self.ph < 6.5:
            status = "acidic"
        elif self.ph <= 7.5:
            status = "neutral"
        else:
            status = "alkaline"

        return {
            "status": status,
            "category": status,
            "ph": self.ph,
        }

    def assess_salinity(self) -> dict:
        if self.ec_ds_m is None:
            return {
                "status": "unknown",
                "ec_ds_m": None,
                "ec_method": None,
                "message": "EC measurement is not available.",
            }

        method = self.ec_method.strip().upper()

        if method != "ECE":
            return {
                "status": "method_not_comparable",
                "ec_ds_m": self.ec_ds_m,
                "ec_method": self.ec_method,
                "message": (
                    "This EC method cannot be classified using "
                    "ECe salinity thresholds."
                ),
            }

        ec = self.ec_ds_m

        if ec < 2:
            status = "non_saline"
        elif ec < 4:
            status = "slightly_saline"
        elif ec < 8:
            status = "moderately_saline"
        elif ec < 16:
            status = "strongly_saline"
        else:
            status = "very_high_salinity"

        return {
            "status": status,
            "ec_ds_m": ec,
            "ec_method": self.ec_method,
            "unit": "dS/m",
        }

    def to_report(self) -> dict:
        nutrients = {
            "nitrogen_mg_kg": self.nitrogen_mg_kg,
            "phosphorus_mg_kg": self.phosphorus_mg_kg,
            "potassium_mg_kg": self.potassium_mg_kg,
        }

        missing_nutrients = [
            name
            for name, value in nutrients.items()
            if value is None
        ]

        notes = []

        if self.source == "estimated":
            notes.append(
                "هذه البيانات تقديرات وليست قياسات مخبرية مؤكدة."
            )

        if missing_nutrients:
            notes.append(
                "بعض العناصر الغذائية غير متوفرة في التحليل."
            )

        if self.ec_ds_m is not None and (
            self.ec_method.strip().upper() != "ECE"
        ):
            notes.append(
                "لا يمكن تصنيف الملوحة باستخدام حدود ECe "
                "لأن طريقة قياس EC مختلفة."
            )

        return {
            "source": self.source,
            "ph": self.ph,
            "ph_assessment": self.assess_ph(),
            "ec_ds_m": self.ec_ds_m,
            "ec_method": self.ec_method,
            "salinity_assessment": self.assess_salinity(),
            "nitrogen_mg_kg": self.nitrogen_mg_kg,
            "phosphorus_mg_kg": self.phosphorus_mg_kg,
            "potassium_mg_kg": self.potassium_mg_kg,
            "organic_matter_percent": self.organic_matter_percent,
            "missing_nutrients": missing_nutrients,
            "laboratory_method": self.laboratory_method,
            "notes": notes,
        }
