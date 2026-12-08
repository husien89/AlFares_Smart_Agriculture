
import pytest

from al_fares_agri.crops.catalog import get_crop
from al_fares_agri.crops.models import Crop
from al_fares_agri.soil.analysis import SoilAnalysis
from al_fares_agri.soil.crop_suitability import (
    assess_crop_soil_suitability,
)


@pytest.mark.parametrize(
    "crop_code,ph,expected_status",
    [
        ("wheat", 6.8, "within_reference_range"),
        ("wheat", 5.5, "below_reference_range"),
        ("wheat", 8.0, "above_reference_range"),
        ("barley", 7.0, "within_reference_range"),
        ("cotton", 7.0, "within_reference_range"),
        ("maize", 7.0, "within_reference_range"),
    ],
)
def test_crop_ph_reference_screening(
    crop_code,
    ph,
    expected_status,
):
    crop = get_crop(crop_code)
    soil = SoilAnalysis(ph=ph)

    result = assess_crop_soil_suitability(crop, soil)

    assert result["assessment_scope"] == "ph_screening_only"
    assert result["ph_assessment"]["status"] == expected_status
    assert result["final_agronomic_decision"] is False


def test_missing_crop_ph_reference_range():
    crop = Crop(
        code="test_crop",
        name_ar="محصول تجريبي",
        name_en="Test crop",
    )
    soil = SoilAnalysis(ph=7.0)

    result = assess_crop_soil_suitability(crop, soil)

    assert (
        result["ph_assessment"]["status"]
        == "reference_range_unavailable"
    )


def test_assessment_reports_missing_nutrients():
    crop = get_crop("wheat")
    soil = SoilAnalysis(ph=7.0)

    result = assess_crop_soil_suitability(crop, soil)

    assert set(result["missing_nutrients"]) == {
        "nitrogen_mg_kg",
        "phosphorus_mg_kg",
        "potassium_mg_kg",
    }


def test_assessment_preserves_salinity_method_limitation():
    crop = get_crop("wheat")
    soil = SoilAnalysis(
        ph=7.0,
        ec_ds_m=3.0,
        ec_method="1:5",
    )

    result = assess_crop_soil_suitability(crop, soil)

    assert (
        result["salinity_assessment"]["status"]
        == "method_not_comparable"
    )


def test_assessment_does_not_issue_fertilizer_recommendation():
    crop = get_crop("wheat")
    soil = SoilAnalysis(
        ph=7.0,
        nitrogen_mg_kg=25,
        phosphorus_mg_kg=15,
        potassium_mg_kg=200,
    )

    result = assess_crop_soil_suitability(crop, soil)

    assert result["final_agronomic_decision"] is False
    assert result["assessment_scope"] == "ph_screening_only"
