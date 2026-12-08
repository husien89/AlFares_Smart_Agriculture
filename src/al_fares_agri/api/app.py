
from __future__ import annotations

import os
import sqlite3
from typing import Annotated, Generator

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from al_fares_agri.database import AgriculturalStore


app = FastAPI(
    title="Al-Fares Smart Agriculture",
    description="Agricultural management API",
    version="0.4.0",
)


def get_store() -> Generator[AgriculturalStore, None, None]:
    path = os.getenv("ALFARES_DATABASE_PATH", "data/alfaris.db")
    store = AgriculturalStore(path)

    try:
        yield store
    finally:
        store.close()


StoreDependency = Annotated[AgriculturalStore, Depends(get_store)]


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
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/dashboard")
def dashboard(store: StoreDependency):
    return store.get_dashboard_summary()


@app.get("/api/v1/farms")
def list_farms(store: StoreDependency):
    return store.list_farms()


@app.post("/api/v1/farms", status_code=201)
def create_farm(
    payload: FarmCreate,
    store: StoreDependency,
):
    try:
        farm_id = store.add_farm(**payload.model_dump())
        return {"id": farm_id}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/v1/fields")
def list_fields(
    store: StoreDependency,
    farm_id: int | None = None,
):
    return store.list_fields(farm_id)


@app.post("/api/v1/fields", status_code=201)
def create_field(
    payload: FieldCreate,
    store: StoreDependency,
):
    try:
        field_id = store.add_field(**payload.model_dump())
        return {"id": field_id}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=404,
            detail="Farm not found",
        ) from exc


@app.post("/api/v1/seasons", status_code=201)
def create_season(
    payload: SeasonCreate,
    store: StoreDependency,
):
    try:
        season_id = store.add_season(**payload.model_dump())
        return {"id": season_id}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=404,
            detail="Field not found",
        ) from exc
