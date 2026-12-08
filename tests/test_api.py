cat > tests/test_api.py <<'PY'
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


def test_health_and_dashboard(tmp_path):
    client = make_client(tmp_path)

    try:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

        response = client.get("/api/v1/dashboard")
        assert response.status_code == 200
        assert response.json()["farms"] == 0

    finally:
        app.dependency_overrides.clear()


def test_create_farm_and_field(tmp_path):
    client = make_client(tmp_path)

    try:
        farm = client.post(
            "/api/v1/farms",
            json={
                "name": "مزرعة الاختبار",
                "region": "تل أبيض",
                "village": "اختبار",
            },
        )

        assert farm.status_code == 201
        farm_id = farm.json()["id"]

        field = client.post(
            "/api/v1/fields",
            json={
                "farm_id": farm_id,
                "name": "الحقل الأول",
                "area_ha": 12.5,
                "latitude": 36.7,
                "longitude": 38.95,
            },
        )

        assert field.status_code == 201

        fields = client.get(
            "/api/v1/fields",
            params={"farm_id": farm_id},
        )

        assert fields.status_code == 200
        assert len(fields.json()) == 1

        dashboard = client.get("/api/v1/dashboard")
        assert dashboard.json()["fields"] == 1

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
PY
