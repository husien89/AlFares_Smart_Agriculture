"""SQLite persistence layer for AL-FARES Smart Agriculture."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from al_fares_agri.soil.analysis import SoilAnalysis


class AgriculturalStore:
    """Persistent storage for farms, fields, seasons and farm records."""

    def __init__(self, database_path: str | Path = "data/alfaris.db"):
        self.database_path = str(database_path)

        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(
                parents=True,
                exist_ok=True,
            )

        self.connection = sqlite3.connect(
            self.database_path,
            check_same_thread=False,
        )
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.initialize()

    def _ensure_column(self, table: str, column: str, definition: str) -> None:
        """Add a column to an existing table without deleting stored data."""
        existing = {
            row["name"]
            for row in self.connection.execute(
                f"PRAGMA table_info({table})"
            ).fetchall()
        }

        if column not in existing:
            self.connection.execute(
                f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
            )

    def initialize(self) -> None:
        """Create tables and safely extend older database schemas."""
        self.connection.executescript(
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

            CREATE INDEX IF NOT EXISTS idx_fields_farm
                ON fields(farm_id);

            CREATE INDEX IF NOT EXISTS idx_seasons_field
                ON seasons(field_id);
            """
        )

        # Additive migration: preserve all existing soil test records.
        self._ensure_column("soil_tests", "ec_ds_m", "REAL")
        self._ensure_column("soil_tests", "ec_method", "TEXT")
        self._ensure_column(
            "soil_tests",
            "organic_matter_percent",
            "REAL",
        )
        self._ensure_column(
            "soil_tests",
            "laboratory_method",
            "TEXT",
        )

        self.connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_soil_tests_field
            ON soil_tests(field_id)
            """
        )
        self.connection.commit()

    def add_farm(
        self,
        name: str,
        region: str,
        owner_name: str | None = None,
        village: str | None = None,
    ) -> int:
        if not name.strip() or not region.strip():
            raise ValueError("Farm name and region are required")

        cursor = self.connection.execute(
            """
            INSERT INTO farms (name, region, owner_name, village)
            VALUES (?, ?, ?, ?)
            """,
            (name.strip(), region.strip(), owner_name, village),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def list_farms(self) -> list[dict[str, Any]]:
        rows = self.connection.execute(
            "SELECT * FROM farms ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]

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
        if farm_id <= 0:
            raise ValueError("Farm ID must be positive")
        if not name.strip():
            raise ValueError("Field name is required")
        if area_ha <= 0:
            raise ValueError("Field area must be positive")

        cursor = self.connection.execute(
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
                area_ha,
                latitude,
                longitude,
                soil_type,
                irrigation_type,
            ),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def list_fields(
        self,
        farm_id: int | None = None,
    ) -> list[dict[str, Any]]:
        if farm_id is None:
            rows = self.connection.execute(
                "SELECT * FROM fields ORDER BY id DESC"
            ).fetchall()
        else:
            rows = self.connection.execute(
                """
                SELECT * FROM fields
                WHERE farm_id = ?
                ORDER BY id DESC
                """,
                (farm_id,),
            ).fetchall()

        return [dict(row) for row in rows]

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
        if field_id <= 0:
            raise ValueError("Field ID must be positive")
        if not crop_code.strip() or not season_name.strip():
            raise ValueError("Crop code and season name are required")

        cursor = self.connection.execute(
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
        self.connection.commit()
        return int(cursor.lastrowid)

    def add_soil_test(
        self,
        field_id: int,
        analysis: SoilAnalysis,
        test_date: str | None = None,
    ) -> int:
        """Persist a validated soil analysis for an existing field."""
        if field_id <= 0:
            raise ValueError("Field ID must be positive")

        cursor = self.connection.execute(
            """
            INSERT INTO soil_tests (
                field_id,
                ph,
                ec_ds_m,
                ec_method,
                nitrogen,
                phosphorus,
                potassium,
                organic_matter_percent,
                test_date,
                source,
                laboratory_method
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                field_id,
                analysis.ph,
                analysis.ec_ds_m,
                analysis.ec_method,
                analysis.nitrogen_mg_kg,
                analysis.phosphorus_mg_kg,
                analysis.potassium_mg_kg,
                analysis.organic_matter_percent,
                test_date,
                analysis.source,
                analysis.laboratory_method,
            ),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def list_soil_tests(
        self,
        field_id: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return soil tests, optionally filtered by field."""
        if field_id is None:
            rows = self.connection.execute(
                "SELECT * FROM soil_tests ORDER BY id DESC"
            ).fetchall()
        else:
            rows = self.connection.execute(
                """
                SELECT * FROM soil_tests
                WHERE field_id = ?
                ORDER BY id DESC
                """,
                (field_id,),
            ).fetchall()

        return [dict(row) for row in rows]

    def get_dashboard_summary(self) -> dict[str, Any]:
        farms = self.connection.execute(
            "SELECT COUNT(*) FROM farms"
        ).fetchone()[0]

        fields = self.connection.execute(
            "SELECT COUNT(*) FROM fields"
        ).fetchone()[0]

        area = self.connection.execute(
            "SELECT COALESCE(SUM(area_ha), 0) FROM fields"
        ).fetchone()[0]

        seasons = self.connection.execute(
            "SELECT COUNT(*) FROM seasons"
        ).fetchone()[0]

        soil_tests = self.connection.execute(
            "SELECT COUNT(*) FROM soil_tests"
        ).fetchone()[0]

        irrigation = self.connection.execute(
            """
            SELECT COUNT(*) AS records,
                   COALESCE(SUM(water_m3), 0) AS water
            FROM irrigation_records
            """
        ).fetchone()

        return {
            "farms": farms,
            "fields": fields,
            "area_ha": round(area, 2),
            "seasons": seasons,
            "soil_tests": soil_tests,
            "irrigation_records": irrigation["records"],
            "water_m3": round(irrigation["water"], 2),
        }

    def close(self) -> None:
        self.connection.close()

