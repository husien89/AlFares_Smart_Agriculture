"""Soil test validation and cautious interpretation.

Concentrations are reported in mg/kg unless the laboratory specifies otherwise.
Electrical conductivity must include its measurement method before interpretation.
This module does not generate fertilizer prescriptions.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


DataSource = Literal["measured", "estimated"]


@dataclass(frozen=True)
class SoilAnalysis:
    """A laboratory or field soil-test record.

    Args:
        ph: Soil pH, measured on the laboratory's stated method.
        ec_ds_m: Electrical conductivity in dS/m.
        ec_method: Use "ECe" only for saturated-paste extract conductivity.
        nitrogen_mg_kg: Reported nitrogen concentration in mg/kg.
        phosphorus_mg_kg: Reported phosphorus concentration in mg/kg.
        potassium_mg_kg: Reported potassium concentration in mg/kg.
        organic_matter_percent: Organic matter as a percentage.
        source: Whether values are measured or estimated.
        laboratory_method: Optional laboratory method/reference.
    """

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
        if not 0 <= self.ph <= 14:
            raise ValueError("Soil pH must be between 0 and 14.")

        if self.source not in ("measured", "estimated"):
            raise ValueError("source must be 'measured' or 'estimated'.")

        numeric_fields = {
            "ec_ds_m": self.ec_ds_m,
            "nitrogen_mg_kg": self.nitrogen_mg_kg,
            "phosphorus_mg_kg": self.phosphorus_mg_kg,
            "potassium_mg_kg": self.potassium_mg_kg,
            "organic_matter_percent": self.organic_matter_percent,
        }

        for name, value in numeric_fields.items():
            if value is not None and value < 0:
                raise ValueError(f"{name} cannot be negative.")

        if self.ec_ds_m is not None and not self.ec_method:
            raise ValueError(
                "ec_method is required when electrical conductivity is provided."
            )

        if self.organic_matter_percent is not None:
            if self.organic_matter_percent > 100:
                raise ValueError("Organic matter percentage cannot exceed 100.")

    def validate(self) -> bool:
        """Return True when the supplied values pass validation."""
        return True

    def assess_ph(self) -> dict[str, str]:
        """Provide a broad pH interpretation, not a crop-specific diagnosis."""
        if self.ph < 5.5:
            category = "strongly_acidic"
            message = "التربة حمضية؛ يلزم تفسير النتيجة وفق نوع التربة والمحصول."
        elif self.ph < 6.5:
            category = "slightly_acidic"
            message = "التربة مائلة للحموضة."
        elif self.ph <= 7.5:
            category = "near_neutral"
            message = "درجة الحموضة قريبة من التعادل."
        elif self.ph <= 8.5:
            category = "slightly_alkaline"
            message = "التربة مائلة للقلوية."
        else:
            category = "strongly_alkaline"
            message = "التربة مرتفعة القلوية؛ افحص الكربونات ومصدر القلوية."

        return {
            "category": category,
            "message_ar": message,
        }

    def assess_salinity(self) -> dict[str, str | float | None]:
        """Interpret salinity only when EC is saturated-paste ECe.

        The common screening bands below are broad reference bands.
        Crop tolerance, soil texture, drainage and sampling depth matter.
        """
        if self.ec_ds_m is None:
            return {
                "status": "not_available",
                "ec_ds_m": None,
                "message_ar": "لم تُدخل قراءة التوصيل الكهربائي EC.",
            }

        if self.ec_method != "ECe":
            return {
                "status": "method_not_comparable",
                "ec_ds_m": self.ec_ds_m,
                "message_ar": (
                    "لا يمكن تصنيف الملوحة دون معرفة طريقة القياس. "
                    "حدود ECe لا تُطبّق مباشرة على مستخلص 1:5 أو طرق أخرى."
                ),
            }

        ec = self.ec_ds_m
        if ec < 2:
            status = "non_salinescreen"
            message = "ملوحة منخفضة وفق فحص ECe العام."
        elif ec < 4:
            status = "slightly_salinescreen"
            message = "ملوحة خفيفة؛ تختلف الاستجابة حسب المحصول."
        elif ec < 8:
            status = "moderately_salinescreen"
            message = "ملوحة متوسطة؛ يلزم تقييم تحمل المحصول والصرف."
        elif ec < 16:
            status = "strongly_salinescreen"
            message = "ملوحة مرتفعة؛ يلزم تقييم متخصص لإدارة التربة والمياه."
        else:
            status = "very_high_salinescreen"
            message = "ملوحة مرتفعة جداً؛ يلزم تحليل متخصص قبل اتخاذ القرار."

        return {
            "status": status,
            "ec_ds_m": ec,
            "message_ar": message,
        }

    def to_report(self) -> dict[str, object]:
        """Return a structured report while preserving data provenance."""
        nutrient_values = {
            "nitrogen_mg_kg": self.nitrogen_mg_kg,
            "phosphorus_mg_kg": self.phosphorus_mg_kg,
            "potassium_mg_kg": self.potassium_mg_kg,
        }

        missing_nutrients = [
            name for name, value in nutrient_values.items() if value is None
        ]

        notes = [
            "تفسير NPK يحتاج إلى معرفة طريقة الاستخلاص ونوع التربة والمحصول.",
            "لا تُحوّل هذه النتائج وحدها إلى جرعات سماد نهائية.",
        ]

        if self.source == "estimated":
            notes.append("بعض أو كل القيم مدخلة كتقديرات وليست قياسات مخبرية.")

        return {
            "source": self.source,
            "laboratory_method": self.laboratory_method,
            "ph": self.ph,
            "ph_assessment": self.assess_ph(),
            "ec_ds_m": self.ec_ds_m,
            "ec_method": self.ec_method,
            "salinity_assessment": self.assess_salinity(),
            "nutrients": nutrient_values,
            "missing_nutrients": missing_nutrients,
            "organic_matter_percent": self.organic_matter_percent,
            "notes": notes,
            }
