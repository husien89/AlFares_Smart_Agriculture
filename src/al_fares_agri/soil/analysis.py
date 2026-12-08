from al_fares_agri.soil.analysis import SoilAnalysis


def test_soil_analysis_valid_ph():
    soil = SoilAnalysis(ph=7.0)

    result = soil.assess_ph()

    assert result["status"] == "neutral"


def test_soil_analysis_acidic_ph():
    soil = SoilAnalysis(ph=5.5)

    result = soil.assess_ph()

    assert result["status"] == "acidic"


def test_soil_analysis_alkaline_ph():
    soil = SoilAnalysis(ph=8.5)

    result = soil.assess_ph()

    assert result["status"] == "alkaline"


def test_soil_analysis_moderately_saline():
    soil = SoilAnalysis(
        ph=7.5,
        ec_ds_m=6.0,
        ec_method="ECe",
    )

    result = soil.assess_salinity()

    assert result["status"] == "moderately_saline"


def test_soil_analysis_non_saline():
    soil = SoilAnalysis(
        ph=7.0,
        ec_ds_m=1.0,
        ec_method="ECe",
    )

    result = soil.assess_salinity()

    assert result["status"] == "non_saline"


def test_soil_analysis_missing_salinity():
    soil = SoilAnalysis(ph=7.0)

    result = soil.assess_salinity()

    assert result["status"] == "unknown"


def test_soil_analysis_ec_method_not_comparable():
    soil = SoilAnalysis(
        ph=7.0,
        ec_ds_m=1.0,
        ec_method="1:5",
    )

    result = soil.assess_salinity()

    assert result["status"] == "method_not_comparable"

