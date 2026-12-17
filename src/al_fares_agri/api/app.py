"""
Al-Fares Smart Agriculture - Complete Integrated Application
Includes: Database, AI Diagnosis Simulation, PDF Report Generation & QR Codes.
"""

from __future__ import annotations

import os
import io
import datetime
import uuid
import sqlite3
from collections.abc import Generator
from typing import Annotated
import random

# Third-party imports for AI/Reporting features
import qrcode
import numpy as np
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel, Field

# Import existing database module
from al_fares_agri.database import AgriculturalStore

# ============================================================
# Configuration & Paths
# ============================================================
API_VERSION = "0.5.0-AI-Integrated"
DATABASE_PATH = os.getenv("ALFARES_DATABASE_PATH", "data/alfaris.db")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
REPORTS_FOLDER = os.path.join(BASE_DIR, "reports")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORTS_FOLDER, exist_ok=True)


# ============================================================
# Pydantic Models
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


class DiagnosisResult(BaseModel):
    """Standardized output for plant diagnosis."""
    disease_name: str
    confidence: float
    recommendation: str
    severity: str  # Low, Medium, High
    date: str
    image_id: str


# ============================================================
# Services (AI & Reporting Logic)
# ============================================================

class ReportGeneratorService:
    """Generates professional PDF reports with embedded images and QR codes."""
    
    @staticmethod
    def generate_pdf_report(diagnosis: DiagnosisResult, image_path: str) -> str:
        filename = f"report_{diagnosis.image_id}.pdf"
        filepath = os.path.join(REPORTS_FOLDER, filename)
        
        c = canvas.Canvas(filepath, pagesize=A4)
        width, height = A4
        
        # --- Header ---
        c.setFont("Helvetica-Bold", 24)
        c.setFillColorRGB(0.1, 0.5, 0.1) 
        c.rect(0, height - 80, width, 80, fill=1, stroke=0)
        c.setFillColorRGB(1, 1, 1)
        c.drawString(50, height - 50, "Al-Fares Smart Agri Report")
        
        # --- Metadata ---
        c.setFont("Helvetica", 12)
        c.setFillColorRGB(0, 0, 0)
        c.drawString(50, height - 100, f"Report ID: {diagnosis.image_id}")
        c.drawString(50, height - 120, f"Date: {diagnosis.date}")
        c.drawString(50, height - 140, f"Status: {'Critical' if diagnosis.severity == 'High' else 'Stable'}")
        
        # --- Diagnosis Details ---
        y_pos = height - 220
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, y_pos, f"Disease: {diagnosis.disease_name}")
        y_pos -= 30
        c.setFont("Helvetica", 12)
        c.drawString(50, y_pos, f"Confidence: {diagnosis.confidence * 100:.2f}%")
        y_pos -= 30
        c.drawString(50, y_pos, f"Severity: {diagnosis.severity}")
        y_pos -= 30
        c.drawString(50, y_pos, f"Recommendation: {diagnosis.recommendation}")
        
        # --- Insert Plant Image ---
        if os.path.exists(image_path):
            try:
                img_width = 200
                img_height = 150
                img_reader = ImageReader(image_path)
                c.drawImage(img_reader, 50, y_pos - 220, width=img_width, height=img_height, preserveAspectRatio=True)
                
                # --- QR Code on the Right ---
                qr_data = f"https://alfares-agri.com/report/{diagnosis.image_id}"
                qr = qrcode.QRCode(version=1, box_size=10, border=5)
                qr.add_data(qr_data)
                qr.make(fit=True)
                img_qr = qr.make_image(fill_color="black", back_color="white")
                
                qr_temp_path = os.path.join(UPLOAD_FOLDER, "temp_qr.png")
                img_qr.save(qr_temp_path)
                
                c.drawImage(qr_temp_path, width - 250, y_pos - 220, width=150, height=150)
                c.setFont("Helvetica-Oblique", 8)
                c.drawString(width - 240, y_pos - 280, "Scan to view digital report")
                
            except Exception as e:
                c.drawString(50, y_pos - 220, f"[Image Error: {str(e)}]")
        
        c.save()
        return filepath


class AIDiagnosisService:
    """Simulates AI Engine for mobile camera input."""
    
    DISEASES_DB = [
        {"name": "Tomato Leaf Mold", "rec": "Apply fungicide and improve ventilation.", "sev": "Medium"},
        {"name": "Healthy", "rec": "Continue current irrigation schedule.", "sev": "Low"},
        {"name": "Bacterial Spot", "rec": "Remove infected plants and treat soil.", "sev": "High"}
    ]
    
    @staticmethod
    async def process_mobile_image(file: UploadFile) -> dict:
        file_ext = file.filename.split('.')[-1]
        unique_id = str(uuid.uuid4())[:8]
        filename = f"{unique_id}.{file_ext}"
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        
        contents = await file.read()
        with open(save_path, "wb") as f:
            f.write(contents)
            
        # Simulate AI Analysis
        disease_choice = random.choice(AIDiagnosisService.DISEASES_DB)
        
        result = DiagnosisResult(
            disease_name=disease_choice["name"],
            confidence=random.uniform(0.85, 0.99),
            recommendation=disease_choice["rec"],
            severity=disease_choice["sev"],
            date=datetime.datetime.now().isoformat(),
            image_id=unique_id
        )
        
        pdf_path = ReportGeneratorService.generate_pdf_report(result, save_path)
        
        return {
            "status": "success",
            "data": result.dict(),
            "pdf_url": f"/reports/{os.path.basename(pdf_path)}",
            "qr_link": f"https://alfares-agri.com/report/{unique_id}"
        }


# ============================================================
# App Initialization
# ============================================================

app = FastAPI(
    title="Al-Fares Smart Agriculture",
    description="Agricultural management API with AI Diagnosis & PDF Reports",
    version=API_VERSION,
)


# Database dependency
def get_store() -> Generator[AgriculturalStore, None, None]:
    with AgriculturalStore(DATABASE_PATH) as store:
        yield store

StoreDependency = Annotated[AgriculturalStore, Depends(get_store)]


# Helpers
def _map_store_error(exc: ValueError | sqlite3.IntegrityError, missing: str) -> HTTPException:
    if isinstance(exc, ValueError):
        return HTTPException(status_code=422, detail=str(exc))
    if "foreign key" in str(exc).lower():
        return HTTPException(status_code=404, detail=missing)
    return HTTPException(status_code=409, detail=str(exc))


# General endpoints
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


# Dashboard
@app.get("/api/v1/dashboard")
def dashboard(store: StoreDependency) -> dict:
    return store.get_dashboard_summary()


# Farms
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


# Fields
@app.get("/api/v1/fields")
def list_fields(store: StoreDependency) -> list[dict]:
    return store.list_fields()

@app.post("/api/v1/fields", status_code=201)
def create_field(payload: FieldCreate, store: StoreDependency) -> dict[str, int]:
    try:
        field_id = store.add_field(**payload.model_dump())
        return {"id": field_id}
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise _map_store_error(exc, "Field not found") from exc


# Seasons
@app.get("/api/v1/seasons")
def list_seasons(store: StoreDependency) -> list[dict]:
    return store.list_seasons()

@app.post("/api/v1/seasons", status_code=201)
def create_season(payload: SeasonCreate, store: StoreDependency) -> dict[str, int]:
    try:
        season_id = store.add_season(**payload.model_dump())
        return {"id": season_id}
    except (ValueError, sqlite3.IntegrityError) as exc:
        raise _map_store_error(exc, "Season creation failed") from exc


# ============================================================
# NEW: AI Diagnosis & Reporting Endpoint
# ============================================================

@app.post("/api/v1/diagnose", summary="Mobile AI Diagnosis")
async def diagnose_plant(file: UploadFile = File(...)):
    """
    Endpoint for Mobile App: Captures image, runs AI, returns PDF & QR data.
    """
    try:
        result = await AIDiagnosisService.process_mobile_image(file)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Diagnosis failed: {str(e)}")

from al_fares_agri.api import data_loader


@app.get("/api/v1/reference")
def reference() -> dict:
    return {
        "regions": data_loader.get_regions(),
        "crops": data_loader.get_crops(),
        "soils": data_loader.get_soil_profiles(),
        "diseases": data_loader.get_diseases(),
    }
