"""Crop-specific soil pH screening.

This module performs a preliminary pH comparison only.
It does not provide a complete agronomic suitability decision.
"""

from typing import Any

from al_fares_agri.crops.models import Crop
from al_fares_agri.soil.analysis import SoilAnalysis


def assess_crop_soil_suitability(
    crop: Crop,
    soil: SoilAnalysis,
) -> dict[str, Any]:
    """Compare measured soil pH with the crop catalog reference range."""

    minimum = crop.suitable_ph_min
    maximum = crop.suitable_ph_max

    if minimum is None or maximum is None:
        ph_status = "reference_range_unavailable"
        ph_message = (
            "لا يتوفر نطاق pH مرجعي مكتمل لهذا المحصول."
        )
    elif soil.ph < minimum:
        ph_status = "below_reference_range"
        ph_message = (
            "قيمة pH أقل من النطاق المرجعي المسجل للمحصول."
        )
    elif soil.ph > maximum:
        ph_status = "above_reference_range"
        ph_message = (
            "قيمة pH أعلى من النطاق المرجعي المسجل للمحصول."
        )
    else:
        ph_status = "within_reference_range"
        ph_message = (
            "قيمة pH ضمن النطاق المرجعي المسجل للمحصول."
        )

    salinity = soil.assess_salinity()

    missing_nutrients = [
        name
        for name, value in {
            "nitrogen_mg_kg": soil.nitrogen_mg_kg,
            "phosphorus_mg_kg": soil.phosphorus_mg_kg,
            "potassium_mg_kg": soil.potassium_mg_kg,
        }.items()
        if value is None
    ]

    limitations = [
        "هذا تقييم أولي للحموضة فقط وليس حكماً نهائياً على ملاءمة التربة.",
        "النطاقات مأخوذة من كتالوج المحاصيل الحالي وتحتاج إلى توثيق ومعايرة محلية.",
        "لم يتم تقييم تحمل المحصول للملوحة لعدم توفر حدود موثقة خاصة به.",
        "لا يمكن إصدار توصية سمادية نهائية من هذه المقارنة.",
    ]

    if missing_nutrients:
        limitations.append(
            "بيانات بعض العناصر الغذائية غير متوفرة."
        )

    if salinity["status"] != "non_saline":
        limitations.append(
            "تقييم الملوحة يحتاج إلى مراجعة مستقلة وفق طريقة القياس."
        )

    return {
        "crop": {
            "code": crop.code,
            "name_ar": crop.name_ar,
            "name_en": crop.name_en,
        },
        "assessment_scope": "ph_screening_only",
        "ph_assessment": {
            "measured_ph": soil.ph,
            "reference_min": minimum,
            "reference_max": maximum,
            "status": ph_status,
            "message": ph_message,
        },
        "salinity_assessment": salinity,
        "missing_nutrients": missing_nutrients,
        "limitations": limitations,
        "final_agronomic_decision": False,
    }
