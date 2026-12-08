cat > tests/test_api.py <<'PY'
import pytest
from fastapi.testclient import TestClient

from al_fares_agri.api.app import app, get_store
from al_fares_agri.database import AgriculturalStore


@pytest.fixture
def client(tmp_path):
    app.dependency_overrides.clear()

    db_path = tmp_path / "api-test.db"

    def override_store():
        with AgriculturalStore(db_path) as store:
            yield store

    app.dependency_overrides[get_store] = override_store

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == "Al-Fares Smart Agriculture"
    assert response.json()["version"] == "0.4.0"
    assert response.json()["docs"] == "/docs"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_empty_dashboard(client):
    response = client.get("/api/v1/dashboard")

    assert response.status_code == 200

    data = response.json()

    assert data["farms"] == 0
    assert data["fields"] == 0
    assert data["area_ha"] == 0
    assert data["seasons"] == 0
    assert data["soil_tests"] == 0
    assert data["operations"] == 0


def test_create_farm_and_field(client):
    farm_response = client.post(
        "/api/v1/farms",
        json={
            "name": "Test Farm",
            "region": "Tal Abyad",
            "village": "Test Village",
        },
    )

    assert farm_response.status_code == 201

    farm_id = farm_response.json()["id"]
    assert farm_id > 0

    field_response = client.post(
        "/api/v1/fields",
        json={
            "farm_id": farm_id,
            "name": "Field One",
            "area_ha": 12.5,
            "latitude": 36.7,
            "longitude": 38.95,
        },
    )

    assert field_response.status_code == 201

    field_id = field_response.json()["id"]
    assert field_id > 0

    farms_response = client.get("/api/v1/farms")
    assert farms_response.status_code == 200
    assert len(farms_response.json()) == 1

    fields_response = client.get(
        "/api/v1/fields",
        params={"farm_id": farm_id},
    )

    assert fields_response.status_code == 200
    assert len(fields_response.json()) == 1

    dashboard = client.get("/api/v1/dashboard")

    assert dashboard.status_code == 200
    assert dashboard.json()["farms"] == 1
    assert dashboard.json()["fields"] == 1
    assert dashboard.json()["area_ha"] == 12.5


def test_invalid_farm_payload(client):
    response = client.post(
        "/api/v1/farms",
        json={
            "name": "",
            "region": "Tal Abyad",
        },
    )

    assert response.status_code == 422


def test_invalid_field_area(client):
    response = client.post(
        "/api/v1/fields",
        json={
            "farm_id": 1,
            "name": "Invalid Field",
            "area_ha": -2,
        },
    )

    assert response.status_code == 422


def test_invalid_field_coordinates(client):
    response = client.post(
        "/api/v1/fields",
        json={
            "farm_id": 1,
            "name": "Invalid Coordinates",
            "area_ha": 5,
            "latitude": 91,
            "longitude": 38.95,
        },
    )

    assert response.status_code == 422


def test_field_with_unknown_farm_returns_404(client):
    response = client.post(
        "/api/v1/fields",
        json={
            "farm_id": 999999,
            "name": "Orphan Field",
            "area_ha": 5,
        },
    )

    assert response.status_code == 404


def test_create_season(client):
    farm_response = client.post(
        "/api/v1/farms",
        json={
            "name": "Season Test Farm",
            "region": "Raqqa",
        },
    )

    assert farm_response.status_code == 201
    farm_id = farm_response.json()["id"]

    field_response = client.post(
        "/api/v1/fields",
        json={
            "farm_id": farm_id,
            "name": "Season Test Field",
            "area_ha": 10,
        },
    )

    assert field_response.status_code == 201
    field_id = field_response.json()["id"]

    season_response = client.post(
        "/api/v1/seasons",
        json={
            "field_id": field_id,
            "crop_code": "wheat",
            "season_name": "2026-2027",
            "status": "active",
        },
    )

    assert season_response.status_code == 201
    assert season_response.json()["id"] > 0

    dashboard = client.get("/api/v1/dashboard")

    assert dashboard.status_code == 200
    assert dashboard.json()["seasons"] == 1


def test_season_with_unknown_field_returns_404(client):
    response = client.post(
        "/api/v1/seasons",
        json={
            "field_id": 999999,
            "crop_code": "wheat",
            "season_name": "2026-2027",
        },
    )

    assert response.status_code == 404
PY
