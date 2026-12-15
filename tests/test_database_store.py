import math
import sqlite3

import pytest

from al_fares_agri.database import AgriculturalStore


@pytest.fixture
def db():
    """Provide an isolated in-memory agricultural database."""
    with AgriculturalStore(":memory:") as store:
        yield store


def create_field(db):
    farm_id = db.add_farm("مزرعة تجريبية", "تل أبيض")
    field_id = db.add_field(
        farm_id,
        "الحقل الشمالي",
        12.5,
        latitude=36.7,
        longitude=38.95,
    )
    return farm_id, field_id


def test_farm_field_season_and_summary(db):
    farm_id, field_id = create_field(db)

    season_id = db.add_season(
        field_id,
        "wheat",
        "2026-2027",
        status="active",
    )

    db.add_operation(
        season_id,
        "sowing",
        "2026-11-01",
        quantity=180,
        unit="kg",
    )

    summary = db.get_dashboard_summary()

    assert summary["farms"] == 1
    assert summary["fields"] == 1
    assert summary["area_ha"] == 12.5
    assert summary["seasons"] == 1
    assert summary["operations"] == 1

    assert db.list_farms()[0]["id"] == farm_id
    assert db.list_fields(farm_id)[0]["id"] == field_id


def test_multiple_farms_and_fields(db):
    farm1 = db.add_farm("Farm A", "Raqqa")
    farm2 = db.add_farm("Farm B", "تل أبيض")

    db.add_field(farm1, "Field A", 5)
    db.add_field(farm2, "Field B", 10)

    assert len(db.list_farms()) == 2
    assert len(db.list_fields()) == 2
    assert len(db.list_fields(farm1)) == 1
    assert len(db.list_fields(farm2)) == 1


def test_invalid_farm_data(db):
    with pytest.raises(ValueError):
        db.add_farm("", "Raqqa")

    with pytest.raises(ValueError):
        db.add_farm("Farm", "")


@pytest.mark.parametrize(
    "area",
    [0, -1, -10, float("nan"), float("inf"), -float("inf")],
)
def test_invalid_area_values_are_rejected(db, area):
    farm_id = db.add_farm("Farm", "Raqqa")

    with pytest.raises(ValueError):
        db.add_field(farm_id, "Invalid field", area)


@pytest.mark.parametrize(
    "latitude,longitude",
    [
        (100, 20),
        (-100, 20),
        (36, 200),
        (36, -200),
        (36, None),
        (None, 38),
        (float("nan"), 38),
        (36, float("inf")),
    ],
)
def test_invalid_coordinates_are_rejected(
    db,
    latitude,
    longitude,
):
    farm_id = db.add_farm("Farm", "Raqqa")

    with pytest.raises(ValueError):
        db.add_field(
            farm_id,
            "Invalid coordinates",
            1,
            latitude,
            longitude,
        )


def test_boolean_values_are_rejected_as_measurements(db):
    farm_id = db.add_farm("Farm", "Raqqa")

    with pytest.raises(ValueError):
        db.add_field(farm_id, "Field", True)


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        -float("inf"),
    ],
)
def test_non_finite_soil_values_are_rejected(db, value):
    _, field_id = create_field(db)

    with pytest.raises(ValueError):
        db.add_soil_test(
            field_id,
            "2026-10-10",
            ph=value,
        )


def test_unknown_soil_fields_are_rejected(db):
    _, field_id = create_field(db)

    with pytest.raises(ValueError):
        db.add_soil_test(
            field_id,
            "2026-10-10",
            unknown_measurement=10,
        )


def test_invalid_soil_ph_is_rejected_by_database(db):
    _, field_id = create_field(db)

    with pytest.raises(sqlite3.IntegrityError):
        db.add_soil_test(
            field_id,
            "2026-10-10",
            ph=15,
        )


def test_valid_soil_analysis_record(db):
    _, field_id = create_field(db)

    test_id = db.add_soil_test(
        field_id,
        "2026-10-10",
        ph=7.4,
        ec_ds_m=2.1,
        organic_matter_pct=1.2,
        nitrogen_mg_kg=28,
        phosphorus_mg_kg=14,
        potassium_mg_kg=210,
        source_status="lab_verified",
    )

    assert test_id > 0
    assert db.get_dashboard_summary()["soil_tests"] == 1


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        -float("inf"),
    ],
)
def test_non_finite_weather_values_are_rejected(db, value):
    _, field_id = create_field(db)

    with pytest.raises(ValueError):
        db.add_weather_observation(
            field_id,
            "2026-12-01",
            "station-A",
            rainfall_mm=value,
        )


def test_weather_temperature_order_is_validated(db):
    _, field_id = create_field(db)

    with pytest.raises(ValueError):
        db.add_weather_observation(
            field_id,
            "2026-12-01",
            "station-A",
            tmin_c=12,
            tmax_c=5,
        )


@pytest.mark.parametrize(
    "measurements",
    [
        {"rainfall_mm": -1},
        {"wind_ms": -1},
        {"humidity_pct": -1},
        {"humidity_pct": 101},
    ],
)
def test_invalid_weather_measurements_are_rejected(
    db,
    measurements,
):
    _, field_id = create_field(db)

    with pytest.raises(ValueError):
        db.add_weather_observation(
            field_id,
            "2026-12-01",
            "station-A",
            **measurements,
        )


def test_valid_weather_observation(db):
    _, field_id = create_field(db)

    observation_id = db.add_weather_observation(
        field_id,
        "2026-12-01",
        "station-A",
        tmin_c=2,
        tmax_c=15,
        rainfall_mm=4,
        wind_ms=3,
        humidity_pct=65,
    )

    assert observation_id > 0


def test_invalid_season_status_is_rejected(db):
    _, field_id = create_field(db)

    with pytest.raises(ValueError):
        db.add_season(
            field_id,
            "wheat",
            "2026-2027",
            status="unknown",
        )


def test_invalid_operation_quantity_is_rejected(db):
    _, field_id = create_field(db)

    season_id = db.add_season(
        field_id,
        "wheat",
        "2026-2027",
    )

    with pytest.raises(ValueError):
        db.add_operation(
            season_id,
            "fertilizing",
            "2026-12-01",
            quantity=-5,
        )


def test_foreign_key_enforced(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.add_field(999, "Orphan", 1)


def test_cascade_delete_preserves_database_integrity(db):
    farm_id, field_id = create_field(db)

    season_id = db.add_season(
        field_id,
        "wheat",
        "2026-2027",
    )

    db.add_operation(
        season_id,
        "sowing",
        "2026-11-01",
        quantity=100,
    )

    db._connection.execute(
        "DELETE FROM farms WHERE id = ?",
        (farm_id,),
    )
    db._connection.commit()

    summary = db.get_dashboard_summary()

    assert summary["farms"] == 0
    assert summary["fields"] == 0
    assert summary["seasons"] == 0
    assert summary["operations"] == 0


def test_empty_database_summary(db):
    summary = db.get_dashboard_summary()

    assert summary["farms"] == 0
    assert summary["fields"] == 0
    assert summary["area_ha"] == 0
    assert summary["seasons"] == 0
    assert summary["soil_tests"] == 0
    assert summary["operations"] == 0


def test_database_integrity(db):
    result = db._connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()

    assert result[0] == "ok"


def test_math_module_is_available():
    assert math.isfinite(12.5)
