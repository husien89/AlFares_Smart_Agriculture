cat > src/al_fares_agri/api/app.py <<'PY'
from __future__ import annotations

import os
import sqlite3
from typing import Any, Generator

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from al_fares_agri.database import AgriculturalStore


app = FastAPI(
    title="Al-Fares Smart Agriculture",
    description="واجهة إدارة البيانات الزراعية لمنظومة الفارس",
    version="0.4.0",
)


def get_store() -> Generator[AgriculturalStore, None, None]:
    database_path = os.getenv(
        "ALFARES_DATABASE_PATH",
        "data/alfaris.db",
    )

    store = AgriculturalStore(database_path)

    try:
        yield store
    finally:
        store.close()


class FarmCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    region: str = Field(min_length=1, max_length=120)
    owner_name: str | None = None
    village: str | None = None


class FieldCreate(BaseModel):
    farm_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=200)
    area_ha: float = Field(gt=0)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    soil_type: str | None = None
    irrigation_type: str | None = None


class SeasonCreate(BaseModel):
    field_id: int = Field(gt=0)
    crop_code: str = Field(min_length=1, max_length=40)
    season_name: str = Field(min_length=1, max_length=120)
    sowing_date: str | None = None
    harvest_date: str | None = None
    status: str = "planned"
    notes: str | None = None


@app.get("/")
def root():
    return {
        "name": "Al-Fares Smart Agriculture",
        "version": "0.4.0",
        "documentation": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/dashboard")
def dashboard(
    store: AgriculturalStore = Depends(get_store),
):
    return store.get_dashboard_summary()


@app.get("/api/v1/farms")
def list_farms(
    store: AgriculturalStore = Depends(get_store),
) -> list[dict[str, Any]]:
    return store.list_farms()


@app.post("/api/v1/farms", status_code=201)
def create_farm(
    payload: FarmCreate,
    store: AgriculturalStore = Depends(get_store),
):
    try:
        farm_id = store.add_farm(
            name=payload.name,
            region=payload.region,
            owner_name=payload.owner_name,
            village=payload.village,
        )

        return {"id": farm_id}

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc


@app.get("/api/v1/fields")
def list_fields(
    farm_id: int | None = None,
    store: AgriculturalStore = Depends(get_store),
):
    return store.list_fields(farm_id=farm_id)


@app.post("/api/v1/fields", status_code=201)
def create_field(
    payload: FieldCreate,
    store: AgriculturalStore = Depends(get_store),
):
    try:
        field_id = store.add_field(**payload.model_dump())
        return {"id": field_id}

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=404,
            detail="المزرعة غير موجودة",
        ) from exc


@app.post("/api/v1/seasons", status_code=201)
def create_season(
    payload: SeasonCreate,
    store: AgriculturalStore = Depends(get_store),
):
    try:
        season_id = store.add_season(**payload.model_dump())
        return {"id": season_id}

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=404,
            detail="الحقل غير موجود",
        ) from exc
PY
