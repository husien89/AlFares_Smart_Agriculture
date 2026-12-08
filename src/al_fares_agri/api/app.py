"""FastAPI application for AL-FARES Smart Agriculture."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from al_fares_agri.database import AgriculturalStore


app = FastAPI(
    title="Al-Fares Smart Agriculture",
    description="Agricultural management API",
    version="0.4.0",
)


# ============================================================
# Database dependency
# ============================================================

def get_store() -> Generator[AgriculturalStore, None, None]:
    """Provide a transactional database connection for each request."""
    database_path = os.getenv("ALFARES_DATABASE_PATH", "data/alfaris.db")

    with AgriculturalStore(database_path) as store:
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
# General endpoints
# ============================================================

@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Al-Fares Smart Agriculture",
        "version": "0.4.0",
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
def create_farm(
    payload: FarmCreate,
    store: StoreDependency,
) -> dict[str, int]:
    try:
        farm_id = store.add_farm(**payload.model_dump())
        return {"id": farm_id}

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc


# ============================================================
# Fields
# ============================================================

@app.get("/api/v1/fields")
def list_fields(
    store: StoreDependency,
    farm_id: int | None = None,
) -> list[dict]:
    """List fields, optionally filtered by farm."""
    return store.list_fields(farm_id)


@app.post("/api/v1/fields", status_code=201)
def create_field(
    payload: FieldCreate,
    store: StoreDependency,
) -> dict[str, int]:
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
            detail="Farm not found",
        ) from exc


# ============================================================
# Growing seasons
# ============================================================

@app.post("/api/v1/seasons", status_code=201)
def create_season(
    payload: SeasonCreate,
    store: StoreDependency,
) -> dict[str, int]:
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
            detail="Field not found",
        ) from exc
