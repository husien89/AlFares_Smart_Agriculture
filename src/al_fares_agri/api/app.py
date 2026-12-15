"""FastAPI application for AL-FARES Smart Agriculture."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from al_fares_agri.database import AgriculturalStore

API_VERSION = "0.4.0"
DATABASE_PATH = os.getenv("ALFARES_DATABASE_PATH", "data/alfaris.db")


app = FastAPI(
    title="Al-Fares Smart Agriculture",
    description="Agricultural management API",
    version=API_VERSION,
)


# ============================================================
# Database dependency
# ============================================================

def get_store() -> Generator[AgriculturalStore, None, None]:
    """Provide a transactional database connection for each request."""
    with AgriculturalStore(DATABASE_PATH) as store:
        yield store


StoreDependency = Annotated[AgriculturalStore, Depends(get_store)]


# ============================================================
# Request models
# ============================================================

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


# ============================================================
# Helpers
# ============================================================

def _map_store_error(
    exc: ValueError | sqlite3.IntegrityError, missing: str
) -> HTTPException:
    """ValueError -> 422, FK violation -> 404, other constraint -> 409."""
    if isinstance(exc, ValueError):
        return HTTPException(status_code=422, detail=str(exc))
    if "foreign key" in str(exc).lower():
        return HTTPException(status_code=404, detail=missing)
    return HTTPException(status_code=409, detail=str(exc))


# ============================================================
# General endpoints
# ============================================================

@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Al-Fares Smart Agriculture",
        "version": API_VERSION,
        "docs": "/docs",
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# ============================================================
# Dashboard
# ============================================================

@app.get("/api/v1/dashboard")
def dashboard(store: StoreDependency) -> dict:
    return store.get_dashboard_summary()


# ============================================================
# Farms
# ============================================================

@app.get("/api/v1/farms")
def list_farms(store: StoreDependency) -> list[dict]:
    return store.list_farms()


@app.post("/api/v1/farms", status_code=201)
def create_farm(payload: FarmCreate, store: StoreDependency) -> dict[str, int]:
    try:
        farm_id = store.add_farm(**payload.model_dump())
        return {"id": farm_id}
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise _map_store_error(exc, "Farm not found") from exc


# ============================================================
# Fields
# ============================================================

@app.get("/api/v1/fields")
def list_fields(
    store: StoreDependency,
    farm_id: Annotated[int | None, Field(gt=0)] = None,
) -> list[dict]:
    """List fields, optionally filtered by farm."""
    return store.list_fields(farm_id)


@app.post("/api/v1/fields", status_code=201)
def create_field(payload: FieldCreate, store: StoreDependency) -> dict[str, int]:
    try:
        field_id = store.add_field(**payload.model_dump())
        return {"id": field_id}
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise _map_store_error(exc, "Farm not found") from exc


# ============================================================
# Growing seasons
# ============================================================

@app.post("/api/v1/seasons", status_code=201)
def create_season(payload: SeasonCreate, store: StoreDependency) -> dict[str, int]:
    try:
        season_id = store.add_season(**payload.model_dump())
        return {"id": season_id}
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise _map_store_error(exc, "Field not found") from exc
