"""
Al-Fares Smart Agriculture API.

NOTE: plant diagnosis is a DEMO. No AI model analyzes the image yet.
"""

from __future__ import annotations

import datetime
import io
import os
import sqlite3
import tempfile
import uuid
from collections.abc import Generator
from typing import Annotated

import qrcode
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel, Field
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from al_fares_agri.database import AgriculturalStore

API_VERSION = "0.5.1"
DATABASE_PATH = os.getenv("ALFARES_DATABASE_PATH", "data/alfaris.db")
PUBLIC_URL = os.getenv("RENDER_EXTERNAL_URL", "http://localhost:8000")

WORK_DIR = os.path.join(tempfile.gettempdir(), "alfares")
UPLOAD_FOLDER = os.path.join(WORK_DIR, "uploads")
REPORTS_FOLDER = os.path.join(WORK_DIR, "reports")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORTS_FOLDER, exist_ok=True)
os.makedirs(os.path.dirname(DATABASE_PATH) or ".", exist_ok=True)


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


def build_report(report_id: str, date: str, image_path: str) -> str:
    filename = f"report_{report_id}.pdf"
    pdf = canvas.Canvas(os.path.join(REPORTS_FOLDER, filename), pagesize=A4)
    width, height = A4

    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawString(50, height - 60, "Al-Fares Smart Agri Report")
    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, height - 100, f"Report ID: {report_id}")
    pdf.drawString(50, height - 120, f"Date: {date}")
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, height - 160, "DEMO ONLY - the image was NOT analyzed.")
    pdf.drawString(50, height - 180, "Do not apply any treatment based on this report.")

    pdf.drawImage(ImageReader(image_path), 50, height - 370,
                  width=200, height=150, preserveAspectRatio=True)

    qr_buffer = io.BytesIO()
    qrcode.make(f"{PUBLIC_URL}/reports/{filename}").save(qr_buffer)
    qr_buffer.seek(0)
    pdf.drawImage(ImageReader(qr_buffer), width - 200, height - 370,
                  width=150, height=150)

    pdf.save()
    return filename


app = FastAPI(title="Al-Fares Smart Agriculture", version=API_VERSION)
app.mount("/reports", StaticFiles(directory=REPORTS_FOLDER), name="reports")


def get_store() -> Generator[AgriculturalStore, None, None]:
    with AgriculturalStore(DATABASE_PATH) as store:
        yield store


StoreDependency = Annotated[AgriculturalStore, Depends(get_store)]


def _map_store_error(exc: Exception, missing: str) -> HTTPException:
    if isinstance(exc, ValueError):
        return HTTPException(status_code=422, detail=str(exc))
    if "foreign key" in str(exc).lower():
        return HTTPException(status_code=404, detail=missing)
    return HTTPException(status_code=409, detail=str(exc))


@app.get("/")
def root() -> dict[str, str]:
    return {"name": "Al-Fares Smart Agriculture", "version": API_VERSION, "docs": "/docs"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/dashboard")
def dashboard(store: StoreDependency) -> dict:
    return store.get_dashboard_summary()


@app.get("/api/v1/farms")
def list_farms(store: StoreDependency) -> list[dict]:
    return store.list_farms()


@app.post("/api/v1/farms", status_code=201)
def create_farm(payload: FarmCreate, store: StoreDependency) -> dict[str, int]:
    try:
        return {"id": store.add_farm(**payload.model_dump())}
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise _map_store_error(exc, "Farm not found") from exc


@app.get("/api/v1/fields")
def list_fields(store: StoreDependency) -> list[dict]:
    return store.list_fields()


@app.post("/api/v1/fields", status_code=201)
def create_field(payload: FieldCreate, store: StoreDependency) -> dict[str, int]:
    try:
        return {"id": store.add_field(**payload.model_dump())}
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise _map_store_error(exc, "Farm not found") from exc


@app.get("/api/v1/seasons")
def list_seasons(store: StoreDependency) -> list[dict]:
    return store.list_seasons()


@app.post("/api/v1/seasons", status_code=201)
def create_season(payload: SeasonCreate, store: StoreDependency) -> dict[str, int]:
    try:
        return {"id": store.add_season(**payload.model_dump())}
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise _map_store_error(exc, "Field not found") from exc


@app.post("/api/v1/diagnose", summary="Plant diagnosis (DEMO)")
async def diagnose_plant(file: UploadFile = File(...)) -> dict:
    contents = await file.read()
    try:
        image = Image.open(io.BytesIO(contents)).convert("RGB")
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid image file") from exc

    report_id = uuid.uuid4().hex[:12]
    image_path = os.path.join(UPLOAD_FOLDER, f"{report_id}.jpg")
    image.save(image_path, "JPEG")
    date = datetime.datetime.now().isoformat(timespec="seconds")
    filename = build_report(report_id, date, image_path)

    return {
        "status": "demo",
        "data": {
            "disease_name": "Not analyzed (demo)",
            "confidence": 0.0,
            "recommendation": "No AI model is connected yet. Do not apply any treatment.",
            "severity": "Unknown",
            "date": date,
            "image_id": report_id,
        },
        "pdf_url": f"/reports/{filename}",
        "qr_link": f"{PUBLIC_URL}/reports/{filename}",
    }
