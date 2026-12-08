import sqlite3

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from io import BytesIO

from al_fares_agri.api.app import app


@pytest.fixture
def vision_client(tmp_path, monkeypatch):
    database_path = tmp_path / "vision-api.sqlite3"
    media_path = tmp_path / "originals"

    monkeypatch.setenv(
        "ALFARES_DATABASE_PATH",
        str(database_path),
    )
    monkeypatch.setenv(
        "ALFARES_MEDIA_DIR",
        str(media_path),
    )

    previous = app.dependency_overrides.copy()
    app.dependency_overrides.clear()

    try:
        with TestClient(app) as client:
            yield client, database_path, media_path
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


def make_png():
    image = Image.new("RGB", (32, 24), "green")
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def test_upload_saves_original_and_database_record(vision_client):
    client, database_path, media_path = vision_client
    original = make_png()

    response = client.post(
        "/api/v1/vision/images",
        data={"category": "plant"},
        files={
            "file": (
                "plant.png",
                original,
                "image/png",
            )
        },
    )

    assert response.status_code == 201
    result = response.json()

    assert result["category"] == "plant"
    assert result["analysis_status"] == "not_analyzed"

    saved_file = media_path / result["filename"]
    assert saved_file.exists()
    assert saved_file.read_bytes() == original

    with sqlite3.connect(database_path) as db:
        row = db.execute(
            """
            SELECT image_id, filename, sha256, category
            FROM vision_images
            WHERE image_id = ?
            """,
            (result["image_id"],),
        ).fetchone()

    assert row is not None
    assert row[0] == result["image_id"]
    assert row[1] == result["filename"]
    assert row[2] == result["sha256"]
    assert row[3] == "plant"


def test_upload_rejects_invalid_image(vision_client):
    client, database_path, media_path = vision_client

    response = client.post(
        "/api/v1/vision/images",
        data={"category": "soil"},
        files={
            "file": (
                "invalid.png",
                b"not-an-image",
                "image/png",
            )
        },
    )

    assert response.status_code == 422
    assert list(media_path.iterdir()) == []

    with sqlite3.connect(database_path) as db:
        count = db.execute(
            "SELECT COUNT(*) FROM vision_images"
        ).fetchone()[0]

    assert count == 0


def test_list_vision_images(vision_client):
    client, _, _ = vision_client

    upload = client.post(
        "/api/v1/vision/images",
        data={"category": "seed"},
        files={
            "file": (
                "seed.png",
                make_png(),
                "image/png",
            )
        },
    )

    assert upload.status_code == 201

    response = client.get(
        "/api/v1/vision/images",
        params={"category": "seed"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "seed"
