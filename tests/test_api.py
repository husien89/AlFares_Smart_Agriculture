import pytest

from fastapi.testclient import TestClient

from al_fares_agri.api.app import app, get_store
from al_fares_agri.database import AgriculturalStore


def make_client(tmp_path):
    db_path = tmp_path / "api-test.db"

    def override_store():
        store = AgriculturalStore(db_path)
        try:
            yield store
        finally:
            store.close()

    app.dependency_overrides[get_store] = override_store
    return TestClient(app)


def create_test_field(client):
    farm = client.post(
        "/api/v1/farms",
        json={
            "name": "مزرعة الاختبار",
            "region": "تل أبيض",
        },
    )
    assert farm.status_code == 201

    field = client.post(
        "/api/v1/fields",
        json={
            "farm_id": farm.json()["id"],
            "name": "حقل القمح",
            "area_ha": 12.5,
        },
    )
    assert field.status_code == 201

    return field.json()["id"]


def test_health_and_empty_dashboard(tmp_path):
    client = make_client(tmp_path)

    try:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

        dashboard = client.get("/api/v1/dashboard")
        assert dashboard.status_code == 200
        assert dashboard.json()["farms"] == 0
        assert dashboard.json()["fields"] == 0

    finally:
        app.dependency_overrides.clear()


def test_create_farm_and_field(tmp_path):
    client = make_client(tmp_path)

    try:
        farm = client.post(
            "/api/v1/farms",
            json={
                "name": "مزرعة الفارس",
                "region": "تل أبيض",
                "village": "ريف تل أبيض",
            },
        )

        assert farm.status_code == 201
        farm_id = farm.json()["id"]

        field = client.post(
            "/api/v1/fields",
            json={
                "farm_id": farm_id,
                "name": "حقل القمح",
                "area_ha": 12.5,
                "latitude": 36.7,
                "longitude": 38.95,
                "soil_type": "طينية",
                "irrigation_type": "تنقيط",
            },
        )

        assert field.status_code == 201

        fields = client.get(
            "/api/v1/fields",
            params={"farm_id": farm_id},
        )

        assert fields.status_code == 200
        assert len(fields.json()) == 1
        assert fields.json()[0]["area_ha"] == 12.5

        dashboard = client.get("/api/v1/dashboard")
        assert dashboard.json()["farms"] == 1
        assert dashboard.json()["fields"] == 1
        assert dashboard.json()["area_ha"] == 12.5

    finally:
        app.dependency_overrides.clear()


def test_create_crop_season(tmp_path):
    client = make_client(tmp_path)

    try:
        farm = client.post(
            "/api/v1/farms",
            json={
                "name": "مزرعة الاختبار",
                "region": "الرقة",
            },
        )
        farm_id = farm.json()["id"]

        field = client.post(
            "/api/v1/fields",
            json={
                "farm_id": farm_id,
                "name": "الحقل الأول",
                "area_ha": 10,
            },
        )
        field_id = field.json()["id"]

        season = client.post(
            "/api/v1/seasons",
            json={
                "field_id": field_id,
                "crop_code": "wheat",
                "season_name": "2026-2027",
                "status": "active",
            },
        )

        assert season.status_code == 201
        assert season.json()["id"] > 0

        dashboard = client.get("/api/v1/dashboard")
        assert dashboard.json()["seasons"] == 1

    finally:
        app.dependency_overrides.clear()


def test_invalid_field_payload(tmp_path):
    client = make_client(tmp_path)

    try:
        response = client.post(
            "/api/v1/fields",
            json={
                "farm_id": 1,
                "name": "حقل غير صالح",
                "area_ha": -2,
            },
        )

        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()


def test_field_for_missing_farm(tmp_path):
    client = make_client(tmp_path)

    try:
        response = client.post(
            "/api/v1/fields",
            json={
                "farm_id": 999,
                "name": "حقل غير موجود",
                "area_ha": 5,
            },
        )

        assert response.status_code == 404

    finally:
        app.dependency_overrides.clear()


def test_create_and_retrieve_soil_test(tmp_path):
    client = make_client(tmp_path)

    try:
        field_id = create_test_field(client)

        response = client.post(
            "/api/v1/soil-tests",
            json={
                "field_id": field_id,
                "ph": 7.2,
                "ec_ds_m": 1.4,
                "ec_method": "ECe",
                "nitrogen_mg_kg": 28,
                "phosphorus_mg_kg": 14,
                "potassium_mg_kg": 210,
                "organic_matter_percent": 2.1,
                "source": "measured",
                "laboratory_method": "Laboratory analysis",
                "test_date": "2026-12-08",
            },
        )

        assert response.status_code == 201

        created = response.json()
        assert created["id"] > 0
        assert created["field_id"] == field_id
        assert created["report"]["ph"] == 7.2
        assert (
            created["report"]["salinity_assessment"]["status"]
            == "non_saline"
        )

        retrieved = client.get(
            "/api/v1/soil-tests",
            params={"field_id": field_id},
        )

        assert retrieved.status_code == 200
        records = retrieved.json()

        assert len(records) == 1
        assert records[0]["ph"] == 7.2
        assert records[0]["ec_ds_m"] == 1.4
        assert records[0]["ec_method"] == "ECe"
        assert records[0]["nitrogen"] == 28
        assert records[0]["organic_matter_percent"] == 2.1
        assert (
            records[0]["laboratory_method"]
            == "Laboratory analysis"
        )
        assert records[0]["test_date"] == "2026-12-08"

        dashboard = client.get("/api/v1/dashboard")
        assert dashboard.json()["soil_tests"] == 1

    finally:
        app.dependency_overrides.clear()


def test_soil_test_rejects_invalid_ph(tmp_path):
    client = make_client(tmp_path)

    try:
        field_id = create_test_field(client)

        response = client.post(
            "/api/v1/soil-tests",
            json={
                "field_id": field_id,
                "ph": 15,
            },
        )

        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()


def test_soil_test_requires_ec_method(tmp_path):
    client = make_client(tmp_path)

    try:
        field_id = create_test_field(client)

        response = client.post(
            "/api/v1/soil-tests",
            json={
                "field_id": field_id,
                "ph": 7.0,
                "ec_ds_m": 2.5,
            },
        )

        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()


@pytest.mark.parametrize(
    "invalid_value",
    [
        "NaN",
        "Infinity",
        "-Infinity",
    ],
)
def test_soil_test_rejects_non_finite_values(
    tmp_path,
    invalid_value,
):
    client = make_client(tmp_path)

    try:
        field_id = create_test_field(client)

        response = client.post(
            "/api/v1/soil-tests",
            json={
                "field_id": field_id,
                "ph": invalid_value,
            },
        )

        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()


def test_soil_test_for_missing_field(tmp_path):
    client = make_client(tmp_path)

    try:
        response = client.post(
            "/api/v1/soil-tests",
            json={
                "field_id": 999,
                "ph": 7.0,
            },
        )

        assert response.status_code == 404

    finally:
        app.dependency_overrides.clear()


def test_soil_test_filter_rejects_non_positive_field_id(tmp_path):
    client = make_client(tmp_path)

    try:
        response = client.get(
            "/api/v1/soil-tests",
            params={"field_id": 0},
        )

        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()
