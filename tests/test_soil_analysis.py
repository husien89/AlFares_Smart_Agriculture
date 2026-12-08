import math

import pytest

from al_fares_agri.soil.analysis import SoilAnalysis


def test_valid_soil_analysis():
    result = SoilAnalysis(
        ph=7.2,
        ec_ds_m=1.4,
        ec_method="ECe",
        nitrogen_mg_kg=28,
        phosphorus_mg_kg=14,
        potassium_mg_kg=210,
        organic_matter_percent=2.1,
    )

    assert result.validate() is True
    assert result.assess_ph()["status"] == "neutral"
    assert result.assess_salinity()["status"] == "non_saline"


def test_invalid_ph_is_rejected():
    with pytest.raises(ValueError):
        SoilAnalysis(ph=15)


def test_negative_nutrient_is_rejected():
    with pytest.raises(ValueError):
        SoilAnalysis(
            ph=7,
            nitrogen_mg_kg=-1,
        )


def test_ec_requires_measurement_method():
    with pytest.raises(ValueError):
        SoilAnalysis(
            ph=7,
            ec_ds_m=2.5,
        )


def test_unknown_ec_method_is_not_classified_as_ece():
    result = SoilAnalysis(
        ph=7.1,
        ec_ds_m=3.0,
        ec_method="1:5",
    )

    assert (
        result.assess_salinity()["status"]
        == "method_not_comparable"
    )


def test_ece_salinity_screening():
    result = SoilAnalysis(
        ph=7.5,
        ec_ds_m=5.2,
        ec_method="ECe",
    )

    assert (
        result.assess_salinity()["status"]
        == "moderately_saline"
    )


def test_non_saline_soil():
    result = SoilAnalysis(
        ph=7.0,
        ec_ds_m=1.0,
        ec_method="ECe",
    )

    assert result.assess_salinity()["status"] == "non_saline"


def test_missing_salinity_measurement():
    result = SoilAnalysis(ph=7.0)

    assert result.assess_salinity()["status"] == "unknown"


def test_report_identifies_missing_nutrients():
    result = SoilAnalysis(
        ph=7.0,
        source="estimated",
    )

    report = result.to_report()

    assert report["source"] == "estimated"
    assert len(report["missing_nutrients"]) == 3
    assert report["organic_matter_percent"] is None

    assert any(
        "تقديرات" in note
        for note in report["notes"]
    )


def test_invalid_organic_matter_is_rejected():
    with pytest.raises(ValueError):
        SoilAnalysis(
            ph=7.0,
            organic_matter_percent=120,
        )


def test_all_salinity_categories():
    cases = [
        (1.0, "non_saline"),
        (3.0, "slightly_saline"),
        (5.0, "moderately_saline"),
        (10.0, "strongly_saline"),
        (18.0, "very_high_salinity"),
    ]

    for ec_value, expected_status in cases:
        result = SoilAnalysis(
            ph=7.0,
            ec_ds_m=ec_value,
            ec_method="ECe",
        )

        assert (
            result.assess_salinity()["status"]
            == expected_status
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("ph", math.nan),
        ("ph", math.inf),
        ("ec_ds_m", math.nan),
        ("nitrogen_mg_kg", math.inf),
        ("organic_matter_percent", math.nan),
    ],
)
def test_non_finite_values_are_rejected(field, value):
    data = {"ph": 7.0}
    data[field] = value

    with pytest.raises(ValueError):
        SoilAnalysis(**data)
