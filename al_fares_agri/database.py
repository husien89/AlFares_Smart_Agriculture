"""SQLite persistence layer for AL-FARES Smart Agriculture."""

from __future__ import annotations

import math
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Any

from al_fares_agri.diseases import DISEASES

SEASON_STATUSES = {"planned", "active", "completed", "harvested", "cancelled"}

# Public keyword name -> (column name, kind)
_SOIL_FIELDS: dict[str, tuple[str, str]] = {
    "ph": ("ph", "number"),
    "ec_ds_m": ("ec_ds_m", "number"),
    "salinity": ("salinity", "number"),
    "organic_matter_pct": ("organic_matter_percent", "percent"),
    "organic_matter_percent": ("organic_matter_percent", "percent"),
    "nitrogen_mg_kg": ("nitrogen", "number"),
    "phosphorus_mg_kg": ("phosphorus", "number"),
    "potassium_mg_kg": ("potassium", "number"),
    "ec_method": ("ec_method", "text"),
    "laboratory_method": ("laboratory_method", "text"),
    "source_status": ("source", "text"),
    "source": ("source", "text"),
}


def _iso_date(value: Any, name: str) -> str:
    """Return an ISO date string (YYYY-MM-DD) or raise ValueError."""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    try:
        return date.fromisoformat(str(value).strip()).isoformat()
    except ValueError as exc:
        raise ValueError(f"{name} must be an ISO date (YYYY-MM-DD)") from exc


def _number(
    value: Any,
    name: str,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
    allow_equal_min: bool = True,
) -> float:
    """Return a finite float or raise ValueError (booleans are rejected)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{name} must be finite")
    if minimum is not None:
        if number < minimum or (not allow_equal_min and number == minimum):
            raise ValueError(f"{name} is below the allowed minimum")
    if maximum is not None and number > maximum:
        raise ValueError(f"{name} is above the allowed maximum")
    return number


def _positive_id(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


class AgriculturalStore:
    """Persistent storage for farms, fields, seasons and farm records."""

    def __init__(self, database_path: str | Path = "data/alfaris.db"):
        self.database_path = str(database_path)

        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)

        self._connection = sqlite3.connect(
            self.database_path,
            check_same_thread=False,
        )
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self.initialize()

    # Backwards-compatible public name used by other modules.
    @property
    def connection(self) -> sqlite3.Connection:
        return self._connection

    def __enter__(self) -> "AgriculturalStore":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is not None:
            self._connection.rollback()
        self.close()

    def _ensure_column(self, table: str, column: str, definition: str) -> None:
        """Add a column to an existing table without deleting stored data."""
        existing = {
            row["name"]
            for row in self._connection.execute(
                f"PRAGMA table_info({table})"
            ).fetchall()
        }
        if column not in existing:
            self._connection.execute(
                f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
            )

    def initialize(self) -> None:
        """Create tables and safely extend older database schemas."""
        self._connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS farms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                region TEXT NOT NULL,
                owner_name TEXT,
                village TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS fields (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farm_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                area_ha REAL NOT NULL CHECK(area_ha > 0),
                latitude REAL,
                longitude REAL,
                soil_type TEXT,
                irrigation_type TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (farm_id)
                    REFERENCES farms(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS seasons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER NOT NULL,
                crop_code TEXT NOT NULL,
                season_name TEXT NOT NULL,
                sowing_date TEXT,
                harvest_date TEXT,
                status TEXT NOT NULL DEFAULT 'planned',
                notes TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (field_id)
                    REFERENCES fields(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS soil_tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER NOT NULL,
                ph REAL,
                salinity REAL,
                nitrogen REAL,
                phosphorus REAL,
                potassium REAL,
                test_date TEXT,
                source TEXT,
                FOREIGN KEY (field_id)
                    REFERENCES fields(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS irrigation_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER NOT NULL,
                water_m3 REAL NOT NULL CHECK(water_m3 >= 0),
                irrigation_date TEXT,
                method TEXT,
                source TEXT,
                FOREIGN KEY (field_id)
                    REFERENCES fields(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS operations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                season_id INTEGER NOT NULL,
                operation_type TEXT NOT NULL,
                operation_date TEXT,
                quantity REAL CHECK(quantity IS NULL OR quantity >= 0),
                unit TEXT,
                notes TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (season_id)
                    REFERENCES seasons(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS weather_observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER NOT NULL,
                observed_on TEXT NOT NULL,
                station TEXT,
                tmin_c REAL,
                tmax_c REAL,
                rainfall_mm REAL CHECK(rainfall_mm IS NULL OR rainfall_mm >= 0),
                wind_ms REAL CHECK(wind_ms IS NULL OR wind_ms >= 0),
                humidity_pct REAL CHECK(
                    humidity_pct IS NULL
                    OR (humidity_pct >= 0 AND humidity_pct <= 100)
                ),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (field_id)
                    REFERENCES fields(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS treatments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                disease_key TEXT NOT NULL UNIQUE,
                active_ingredient TEXT,
                dose TEXT,
                phi_days INTEGER,
                notes TEXT
            );

            CREATE TABLE IF NOT EXISTS diagnoses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER,
                crop TEXT NOT NULL,
                image_path TEXT,
                disease_key TEXT,
                disease_name_ar TEXT,
                disease_name_en TEXT,
                confidence REAL,
                severity TEXT,
                status TEXT NOT NULL,
                model_notes TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (field_id)
                    REFERENCES fields(id) ON DELETE SET NULL
            );

            CREATE INDEX IF NOT EXISTS idx_fields_farm ON fields(farm_id);
            CREATE INDEX IF NOT EXISTS idx_seasons_field ON seasons(field_id);
            CREATE INDEX IF NOT EXISTS idx_operations_season
                ON operations(season_id);
            CREATE INDEX IF NOT EXISTS idx_weather_field
                ON weather_observations(field_id);
            CREATE INDEX IF NOT EXISTS idx_diagnoses_field
                ON diagnoses(field_id);
            """
        )

        # Additive migration: preserve all existing soil test records.
        self._ensure_column("soil_tests", "ec_ds_m", "REAL")
        self._ensure_column("soil_tests", "ec_method", "TEXT")
        self._ensure_column("soil_tests", "organic_matter_percent", "REAL")
        self._ensure_column("soil_tests", "laboratory_method", "TEXT")

        # Triggers also protect databases created by older versions.
        self._connection.executescript(
            """
            CREATE INDEX IF NOT EXISTS idx_soil_tests_field
                ON soil_tests(field_id);

            CREATE TRIGGER IF NOT EXISTS trg_soil_ph_insert
            BEFORE INSERT ON soil_tests
            WHEN NEW.ph IS NOT NULL AND (NEW.ph < 0 OR NEW.ph > 14)
            BEGIN
                SELECT RAISE(ABORT, 'soil pH must be between 0 and 14');
            END;

            CREATE TRIGGER IF NOT EXISTS trg_soil_ph_update
            BEFORE UPDATE OF ph ON soil_tests
            WHEN NEW.ph IS NOT NULL AND (NEW.ph < 0 OR NEW.ph > 14)
            BEGIN
                SELECT RAISE(ABORT, 'soil pH must be between 0 and 14');
            END;
            """
        )
        self.seed_treatments()
        self._connection.commit()

    # ------------------------------------------------------------------ farms
    def add_farm(
        self,
        name: str,
        region: str,
        owner_name: str | None = None,
        village: str | None = None,
    ) -> int:
        if not str(name).strip() or not str(region).strip():
            raise ValueError("Farm name and region are required")

        cursor = self._connection.execute(
            """
            INSERT INTO farms (name, region, owner_name, village)
            VALUES (?, ?, ?, ?)
            """,
            (name.strip(), region.strip(), owner_name, village),
        )
        self._connection.commit()
        return int(cursor.lastrowid)

    def list_farms(self) -> list[dict[str, Any]]:
        rows = self._connection.execute(
            "SELECT * FROM farms ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]

    # ----------------------------------------------------------------- fields
    def add_field(
        self,
        farm_id: int,
        name: str,
        area_ha: float,
        latitude: float | None = None,
        longitude: float | None = None,
        soil_type: str | None = None,
        irrigation_type: str | None = None,
    ) -> int:
        _positive_id(farm_id, "Farm ID")
        if not str(name).strip():
            raise ValueError("Field name is required")
        area = _number(area_ha, "Field area", minimum=0, allow_equal_min=False)

        if (latitude is None) != (longitude is None):
            raise ValueError("Latitude and longitude must be given together")
        if latitude is not None:
            latitude = _number(latitude, "Latitude", minimum=-90, maximum=90)
            longitude = _number(longitude, "Longitude", minimum=-180, maximum=180)

        cursor = self._connection.execute(
            """
            INSERT INTO fields (
                farm_id, name, area_ha, latitude, longitude,
                soil_type, irrigation_type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                farm_id,
                name.strip(),
                area,
                latitude,
                longitude,
                soil_type,
                irrigation_type,
            ),
        )
        self._connection.commit()
        return int(cursor.lastrowid)

    def list_fields(self, farm_id: int | None = None) -> list[dict[str, Any]]:
        if farm_id is None:
            rows = self._connection.execute(
                "SELECT * FROM fields ORDER BY id DESC"
            ).fetchall()
        else:
            rows = self._connection.execute(
                "SELECT * FROM fields WHERE farm_id = ? ORDER BY id DESC",
                (farm_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    # ---------------------------------------------------------------- seasons
    def add_season(
        self,
        field_id: int,
        crop_code: str,
        season_name: str,
        sowing_date: str | None = None,
        harvest_date: str | None = None,
        status: str = "planned",
        notes: str | None = None,
    ) -> int:
        _positive_id(field_id, "Field ID")
        if not str(crop_code).strip() or not str(season_name).strip():
            raise ValueError("Crop code and season name are required")
        if status not in SEASON_STATUSES:
            raise ValueError(
                f"Invalid season status; use one of {sorted(SEASON_STATUSES)}"
            )
        if sowing_date is not None:
            sowing_date = _iso_date(sowing_date, "sowing_date")
        if harvest_date is not None:
            harvest_date = _iso_date(harvest_date, "harvest_date")

        cursor = self._connection.execute(
            """
            INSERT INTO seasons (
                field_id, crop_code, season_name,
                sowing_date, harvest_date, status, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                field_id,
                crop_code.strip().lower(),
                season_name.strip(),
                sowing_date,
                harvest_date,
                status,
                notes,
            ),
        )
        self._connection.commit()
        return int(cursor.lastrowid)

    def add_operation(
        self,
        season_id: int,
        operation_type: str,
        operation_date: str | None = None,
        quantity: float | None = None,
        unit: str | None = None,
        notes: str | None = None,
    ) -> int:
        _positive_id(season_id, "Season ID")
        if not str(operation_type).strip():
            raise ValueError("Operation type is required")
        if quantity is not None:
            quantity = _number(quantity, "Quantity", minimum=0)
        if operation_date is not None:
            operation_date = _iso_date(operation_date, "operation_date")

        cursor = self._connection.execute(
            """
            INSERT INTO operations (
                season_id, operation_type, operation_date,
                quantity, unit, notes
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                season_id,
                operation_type.strip().lower(),
                operation_date,
                quantity,
                unit,
                notes,
            ),
        )
        self._connection.commit()
        return int(cursor.lastrowid)

    # ------------------------------------------------------------- irrigation
    def add_irrigation_record(
        self,
        field_id: int,
        water_m3: float,
        irrigation_date: str | None = None,
        method: str | None = None,
        source: str | None = None,
    ) -> int:
        _positive_id(field_id, "Field ID")
        water = _number(water_m3, "water_m3", minimum=0)
        if irrigation_date is not None:
            irrigation_date = _iso_date(irrigation_date, "irrigation_date")

        cursor = self._connection.execute(
            """
            INSERT INTO irrigation_records
                (field_id, water_m3, irrigation_date, method, source)
            VALUES (?, ?, ?, ?, ?)
            """,
            (field_id, water, irrigation_date, method, source),
        )
        self._connection.commit()
        return int(cursor.lastrowid)

    def list_irrigation_records(
        self, field_id: int | None = None
    ) -> list[dict[str, Any]]:
        if field_id is None:
            rows = self._connection.execute(
                "SELECT * FROM irrigation_records ORDER BY id DESC"
            ).fetchall()
        else:
            rows = self._connection.execute(
                """
                SELECT * FROM irrigation_records
                WHERE field_id = ? ORDER BY id DESC
                """,
                (field_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    # ------------------------------------------------------------------- soil
    def add_soil_test(
        self,
        field_id: int,
        analysis: Any = None,
        test_date: str | None = None,
        **measurements: Any,
    ) -> int:
        """Store a soil test.

        Two call styles are supported:
          add_soil_test(field_id, "2026-10-10", ph=7.4, nitrogen_mg_kg=28)
          add_soil_test(field_id, soil_analysis_object, test_date="2026-10-10")
        """
        _positive_id(field_id, "Field ID")

        if isinstance(analysis, datetime):
            test_date = analysis.date().isoformat()
        elif isinstance(analysis, date):
            test_date = analysis.isoformat()
        elif isinstance(analysis, str):
            test_date = _iso_date(analysis, "test_date")
        elif analysis is not None:
            for key in (
                "ph",
                "ec_ds_m",
                "ec_method",
                "nitrogen_mg_kg",
                "phosphorus_mg_kg",
                "potassium_mg_kg",
                "organic_matter_percent",
                "laboratory_method",
                "source",
            ):
                value = getattr(analysis, key, None)
                if value is not None and key not in measurements:
                    measurements[key] = value

        if test_date is not None:
            test_date = _iso_date(test_date, "test_date")

        measurements = {
            key: value for key, value in measurements.items() if value is not None
        }
        unknown = set(measurements) - set(_SOIL_FIELDS)
        if unknown:
            raise ValueError(f"Unknown soil fields: {sorted(unknown)}")
        if not measurements:
            raise ValueError("At least one soil measurement is required")

        columns: dict[str, Any] = {}
        for key, value in measurements.items():
            column, kind = _SOIL_FIELDS[key]
            if kind == "text":
                columns[column] = str(value)
            elif key == "ph":
                # Range is enforced by the database (IntegrityError).
                columns[column] = _number(value, "pH")
            elif kind == "percent":
                columns[column] = _number(value, key, minimum=0, maximum=100)
            else:
                columns[column] = _number(value, key, minimum=0)

        columns["field_id"] = field_id
        columns["test_date"] = test_date

        names = ", ".join(columns)
        marks = ", ".join("?" for _ in columns)
        cursor = self._connection.execute(
            f"INSERT INTO soil_tests ({names}) VALUES ({marks})",
            tuple(columns.values()),
        )
        self._connection.commit()
        return int(cursor.lastrowid)

    def list_soil_tests(self, field_id: int | None = None) -> list[dict[str, Any]]:
        if field_id is None:
            rows = self._connection.execute(
                "SELECT * FROM soil_tests ORDER BY id DESC"
            ).fetchall()
        else:
            rows = self._connection.execute(
                "SELECT * FROM soil_tests WHERE field_id = ? ORDER BY id DESC",
                (field_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    # ---------------------------------------------------------------- weather
    def add_weather_observation(
        self,
        field_id: int,
        observed_on: str,
        station: str | None = None,
        tmin_c: float | None = None,
        tmax_c: float | None = None,
        rainfall_mm: float | None = None,
        wind_ms: float | None = None,
        humidity_pct: float | None = None,
    ) -> int:
        _positive_id(field_id, "Field ID")
        observed_on = _iso_date(observed_on, "observed_on")

        if tmin_c is not None:
            tmin_c = _number(tmin_c, "tmin_c", minimum=-90, maximum=70)
        if tmax_c is not None:
            tmax_c = _number(tmax_c, "tmax_c", minimum=-90, maximum=70)
        if tmin_c is not None and tmax_c is not None and tmin_c > tmax_c:
            raise ValueError("tmin_c cannot be greater than tmax_c")
        if rainfall_mm is not None:
            rainfall_mm = _number(rainfall_mm, "rainfall_mm", minimum=0)
        if wind_ms is not None:
            wind_ms = _number(wind_ms, "wind_ms", minimum=0)
        if humidity_pct is not None:
            humidity_pct = _number(humidity_pct, "humidity_pct", minimum=0, maximum=100)

        cursor = self._connection.execute(
            """
            INSERT INTO weather_observations (
                field_id, observed_on, station, tmin_c, tmax_c,
                rainfall_mm, wind_ms, humidity_pct
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                field_id,
                observed_on,
                station,
                tmin_c,
                tmax_c,
                rainfall_mm,
                wind_ms,
                humidity_pct,
            ),
        )
        self._connection.commit()
        return int(cursor.lastrowid)

    # ------------------------------------------------------------ treatments
    def seed_treatments(self) -> None:
        """Insert the treatment knowledge base without overwriting edits."""
        for key, info in DISEASES.items():
            self._connection.execute(
                """
                INSERT OR IGNORE INTO treatments
                    (disease_key, active_ingredient, dose, phi_days, notes)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    key,
                    info["active_ingredient"],
                    info["dose"],
                    info["phi_days"],
                    info["notes"],
                ),
            )

    def get_treatment(self, disease_key: str) -> dict[str, Any] | None:
        row = self._connection.execute(
            """
            SELECT t.disease_key, d.name_ar AS disease_name_ar,
                   d.name_en AS disease_name_en,
                   t.active_ingredient, t.dose, t.phi_days, t.notes
            FROM treatments t
            WHERE t.disease_key = ?
            """,
            (disease_key,),
        ).fetchone()
        return dict(row) if row else None

    # ----------------------------------------------------------- diagnoses
    def add_diagnosis(
        self,
        *,
        crop: str,
        image_path: str | None,
        analysis: dict[str, Any],
    ) -> int:
        status = analysis["status"]
        disease_key = analysis["disease_key"]
        names
