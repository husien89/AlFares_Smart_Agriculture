cd /opt/alfaris/repo

cat > tests/test_yield_model.py <<'PY'
"""Tests for the simplified yield scenario estimator."""

import pytest

from al_fares_agri.production.yield_model import estimate_yield_scenario


def test_basic_yield_scenario():
    result = estimate_yield_scenario(4, 0.9, 0.8, 1)

    assert result["estimated_yield_t_ha"] == 2.88


def test_default_factors_preserve_reference_yield():
    result = estimate_yield_scenario(4)

    assert result["estimated_yield_t_ha"] == 4


def test_zero_factor_produces_zero_yield():
    result = estimate_yield_scenario(4, 0, 0.8, 1)

    assert result["estimated_yield_t_ha"] == 0


def test_factors_at_one_preserve_reference_yield():
    result = estimate_yield_scenario(3.5, 1, 1, 1)

    assert result["estimated_yield_t_ha"] == 3.5


@pytest.mark.parametrize(
    "reference_yield",
    [-1, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_reference_yield_values_are_rejected(reference_yield):
    with pytest.raises(ValueError):
        estimate_yield_scenario(reference_yield)


@pytest.mark.parametrize(
    "factor",
    [-0.1, 1.01, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_stress_factors_are_rejected(factor):
    with pytest.raises(ValueError):
        estimate_yield_scenario(4, water_factor=factor)


@pytest.mark.parametrize(
    "arguments",
    [
        (True,),
        ("4",),
        (None,),
        (4, True),
        (4, 0.8, "0.9"),
        (4, 0.8, 0.9, None),
    ],
)
def test_invalid_input_types_are_rejected(arguments):
    with pytest.raises(TypeError):
        estimate_yield_scenario(*arguments)


def test_assumptions_are_returned_as_validated_numbers():
    result = estimate_yield_scenario(4, 0.9, 0.8, 1)

    assert result["assumptions"] == {
        "reference_yield_t_ha": 4.0,
        "water_factor": 0.9,
        "nutrition_factor": 0.8,
        "health_factor": 1.0,
    }


def test_notice_explains_model_limitations():
    result = estimate_yield_scenario(4)

    assert "not a guaranteed forecast" in result["notice"]
    assert "calibration" in result["notice"]
PY

echo "تم إنشاء اختبارات الإنتاجية."
