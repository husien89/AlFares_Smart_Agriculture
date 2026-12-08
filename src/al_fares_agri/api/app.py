
"""REST API for AL-FARES Smart Agriculture."""

from __future__ import annotations

import os
import sqlite3
from datetime import date
from typing import Any, Generator, Literal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from al_fares_agri.database import AgriculturalStore
from al_fares_agri.soil.analysis import SoilAnalysis


app = FastAPI(
    title="منظومة الفارس لتقنيات الزراعة الذكية",
    description="إدارة وتحليل العمليات الزراعية والمزارع والحقول",
    version="0.3.0",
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
    area_ha: float = Field(gt=0, allow_inf_nan=False)
    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90,
        allow_inf_nan=False,
    )
    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180,
        allow_inf_nan=False,
    )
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


class SoilTestCreate(BaseModel):
    field_id: int = Field(gt=0)
    ph: float = Field(ge=0, le=14, allow_inf_nan=False)

    ec_ds_m: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False,
    )
    ec_method: str | None = Field(default=None, max_length=40)

    nitrogen_mg_kg: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False,
    )
    phosphorus_mg_kg: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False,
    )
    potassium_mg_kg: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False,
    )
    organic_matter_percent: float | None = Field(
        default=None,
        ge=0,
        le=100,
        allow_inf_nan=False,
    )

    source: Literal["measured", "estimated"] = "measured"
    laboratory_method: str | None = Field(
        default=None,
        max_length=120,
    )
    test_date: date | None = None


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "AL-FARES Smart Agriculture",
        "version": "0.3.0",
        "documentation": "/docs",
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/dashboard")
def dashboard(
    store: AgriculturalStore = Depends(get_store),
) -> dict[str, Any]:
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
) -> dict[str, int]:
    try:
        farm_id = store.add_farm(**payload.model_dump())
        return {"id": farm_id}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/v1/fields")
def list_fields(
    farm_id: int | None = None,
    store: AgriculturalStore = Depends(get_store),
) -> list[dict[str, Any]]:
    if farm_id is not None and farm_id <= 0:
        raise HTTPException(
            status_code=422,
            detail="farm_id must be positive",
        )
    return store.list_fields(farm_id=farm_id)


@app.post("/api/v1/fields", status_code=201)
def create_field(
    payload: FieldCreate,
    store: AgriculturalStore = Depends(get_store),
) -> dict[str, int]:
    try:
        field_id = store.add_field(**payload.model_dump())
        return {"id": field_id}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=404,
            detail="المزرعة غير موجودة",
        ) from exc


@app.post("/api/v1/seasons", status_code=201)
def create_season(
    payload: SeasonCreate,
    store: AgriculturalStore = Depends(get_store),
) -> dict[str, int]:
    try:
        season_id = store.add_season(**payload.model_dump())
        return {"id": season_id}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=404,
            detail="الحقل غير موجود",
        ) from exc


@app.post("/api/v1/soil-tests", status_code=201)
def create_soil_test(
    payload: SoilTestCreate,
    store: AgriculturalStore = Depends(get_store),
) -> dict[str, Any]:
    data = payload.model_dump(exclude={"field_id", "test_date"})

    try:
        analysis = SoilAnalysis(**data)
        soil_test_id = store.add_soil_test(
            field_id=payload.field_id,
            analysis=analysis,
            test_date=(
                payload.test_date.isoformat()
                if payload.test_date
                else None
            ),
        )

        return {
            "id": soil_test_id,
            "field_id": payload.field_id,
            "test_date": (
                payload.test_date.isoformat()
                if payload.test_date
                else None
            ),
            "report": analysis.to_report(),
        }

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


@app.get("/api/v1/soil-tests")
def list_soil_tests(
    field_id: int | None = None,
    store: AgriculturalStore = Depends(get_store),
) -> list[dict[str, Any]]:
    if field_id is not None and field_id <= 0:
        raise HTTPException(
            status_code=422,
            detail="field_id must be positive",
        )

    return store.list_soil_tests(field_id=field_id)
