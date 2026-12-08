"""SQLite persistence layer using only Python's standard library."""

from __future__ import annotations

import math
import sqlite3
from pathlib import Path
from types import TracebackType
from typing import Any, Self


_SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS farms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    owner_name TEXT,
    region TEXT NOT NULL,
    village TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fields (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER NOT NULL REFERENCES farms(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    area_ha REAL NOT NULL CHECK(area_ha > 0),
    latitude REAL,
    longitude REAL,
    soil_type TEXT,
    irrigation_type TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS seasons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    field_id INTEGER NOT NULL REFERENCES fields(id) ON DELETE CASCADE,
    crop_code TEXT NOT NULL,
    season_name TEXT NOT NULL,
    sowing_date TEXT,
    harvest_date TEXT,
    status TEXT NOT NULL DEFAULT 'planned'
        CHECK(status IN ('planned', 'active', 'completed', 'cancelled')),
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS field_operations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    season_id INTEGER NOT NULL REFERENCES seasons(id) ON DELETE CASCADE,
    operation_type TEXT NOT NULL,
    operation_date TEXT NOT NULL,
    product_name TEXT,
    quantity REAL CHECK(quantity IS NULL OR quantity >= 0),
    unit TEXT,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS soil_tests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    field_id INTEGER NOT NULL REFERENCES fields(id) ON DELETE CASCADE,
    sample_date TEXT NOT NULL,
    ph REAL CHECK(ph IS NULL OR (ph >= 0 AND ph <= 14)),
    ec_ds_m REAL CHECK(ec_ds_m IS NULL OR ec_ds_m >= 0),
    organic_matter_pct REAL CHECK(
        organic_matter_pct IS NULL
        OR (organic_matter_pct >= 0 AND organic_matter_pct <= 100)
    ),
    nitrogen_mg_kg REAL CHECK(
        nitrogen_mg_kg IS NULL OR nitrogen_mg_kg >= 0
    ),
    phosphorus_mg_kg REAL CHECK(
        phosphorus_mg_kg IS NULL OR phosphorus_mg_kg >= 0
    ),
    potassium_mg_kg REAL CHECK(
        potassium_mg_kg IS NULL OR potassium_mg_kg >= 0
    ),
    lab_name TEXT,
    source_status TEXT NOT NULL DEFAULT 'user_reported',
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS weather_observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    field_id INTEGER NOT NULL REFERENCES fields(id) ON DELETE CASCADE,
    observed_at TEXT NOT NULL,
    tmin_c REAL,
    tmax_c REAL,
    rainfall_mm REAL CHECK(
        rainfall_mm IS NULL OR rainfall_mm >= 0
    ),
    wind_ms REAL CHECK(
        wind_ms IS NULL OR wind_ms >= 0
    ),
    humidity_pct REAL CHECK(
        humidity_pct IS NULL
        OR (humidity_pct >= 0 AND humidity_pct <= 100)
    ),
    source TEXT NOT NULL,
    source_status TEXT NOT NULL DEFAULT 'unverified',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_fields_farm
    ON fields(farm_id);

CREATE INDEX IF NOT EXISTS idx_seasons_field
    ON seasons(field_id);

CREATE INDEX IF NOT EXISTS idx_operations_season_date
    ON field_operations(season_id, operation_date);

CREATE INDEX IF NOT EXISTS idx_soil_field_date
    ON soil_tests(field_id, sample_date);

CREATE INDEX IF NOT EXISTS idx_weather_field_date
    ON weather_observations(field_id, observed_at);
"""


class AgriculturalStore:
    """Repository for farms, fields, seasons and agronomic records.

    Pass ':memory:' for a temporary database or a filesystem path
    for persistent storage.
    """

    def __init__(
        self,
        database_path: str | Path = "data/alfaris.db",
    ) -> None:
        self.database_path = str(database_path)

        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(
                parents=True,
                exist_ok=True,
            )

        self._connection = sqlite3.connect(self.database_path)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.executescript(_SCHEMA)
        self._connection.commit()

    @staticmethod
    def _validate_positive_id(
        value: int,
        field_name: str,
    ) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(
                f"معرّف {field_name} يجب أن يكون عدداً صحيحاً موجباً"
            )

    @staticmethod
    def _validate_finite_values(
        values: dict[str, Any],
    ) -> None:
        """Reject non-finite numeric values such as NaN and Infinity."""
        for name, value in values.items():
            if value is None:
                continue

            if isinstance(value, bool):
                raise ValueError(
                    f"القيمة الرقمية للحقل {name} غير صالحة"
                )

            if isinstance(value, (int, float)):
                if not math.isfinite(value):
                    raise ValueError(
                        f"القيمة الرقمية للحقل {name} غير صالحة"
                    )

    def close(self) -> None:
        """Close the database connection."""
        self._connection.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        try:
            if exc_type is None:
                self._connection.commit()
            else:
                self._connection.rollback()
        finally:
            self.close()

    def _insert(
        self,
        table: str,
        values: dict[str, Any],
    ) -> int:
        """Insert a record using internal table and column names."""
        if not values:
            raise ValueError("لا يمكن إدخال سجل فارغ")

        columns = ", ".join(values)
        placeholders = ", ".join("?" for _ in values)

        try:
            cursor = self._connection.execute(
                f"INSERT INTO {table} ({columns}) VALUES ({placeholders})",
                tuple(values.values()),
            )
            self._connection.commit()

            if cursor.lastrowid is None:
                raise RuntimeError("تعذر الحصول على معرّف السجل الجديد")

            return int(cursor.lastrowid)

        except Exception:
            self._connection.rollback()
            raise

    def add_farm(
        self,
        name: str,
        region: str,
        owner_name: str | None = None,
        village: str | None = None,
    ) -> int:
        if not name.strip() or not region.strip():
            raise ValueError("اسم المزرعة والمنطقة مطلوبان")

        return self._insert(
            "farms",
            {
                "name": name.strip(),
                "region": region.strip(),
                "owner_name": owner_name,
                "village": village,
            },
        )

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
        self._validate_positive_id(farm_id, "المزرعة")

        self._validate_finite_values(
            {
                "area_ha": area_ha,
                "latitude": latitude,
                "longitude": longitude,
            }
        )

        if not name.strip() or area_ha <= 0:
            raise ValueError(
                "اسم الحقل والمساحة الموجبة مطلوبان"
            )

        if (latitude is None) != (longitude is None):
            raise ValueError(
                "يجب إدخال خط العرض والطول معاً"
            )

        if latitude is not None and not -90 <= latitude <= 90:
            raise ValueError("خط العرض خارج النطاق")

        if longitude is not None and not -180 <= longitude <= 180:
            raise ValueError("خط الطول خارج النطاق")

        return self._insert(
            "fields",
            {
                "farm_id": farm_id,
                "name": name.strip(),
                "area_ha": area_ha,
                "latitude": latitude,
                "longitude": longitude,
                "soil_type": soil_type,
                "irrigation_type": irrigation_type,
            },
        )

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
        self._validate_positive_id(field_id, "الحقل")

        if not crop_code.strip() or not season_name.strip():
            raise ValueError(
                "رمز المحصول واسم الموسم مطلوبان"
            )

        if status not in {
            "planned",
            "active",
            "completed",
            "cancelled",
        }:
            raise ValueError("حالة الموسم غير معتمدة")

        return self._insert(
            "seasons",
            {
                "field_id": field_id,
                "crop_code": crop_code.strip().lower(),
                "season_name": season_name.strip(),
                "sowing_date": sowing_date,
                "harvest_date": harvest_date,
                "status": status,
                "notes": notes,
            },
        )

    def add_operation(
        self,
        season_id: int,
        operation_type: str,
        operation_date: str,
        product_name: str | None = None,
        quantity: float | None = None,
        unit: str | None = None,
        notes: str | None = None,
    ) -> int:
        self._validate_positive_id(season_id, "الموسم")
        self._validate_finite_values({"quantity": quantity})

        if not operation_type.strip() or not operation_date.strip():
            raise ValueError(
                "نوع العملية وتاريخها مطلوبان"
            )

        if quantity is not None and quantity < 0:
            raise ValueError(
                "كمية العملية لا يمكن أن تكون سالبة"
            )

        return self._insert(
            "field_operations",
            {
                "season_id": season_id,
                "operation_type": operation_type.strip(),
                "operation_date": operation_date.strip(),
                "product_name": product_name,
                "quantity": quantity,
                "unit": unit,
                "notes": notes,
            },
        )

    def add_soil_test(
        self,
        field_id: int,
        sample_date: str,
        **measurements: Any,
    ) -> int:
        self._validate_positive_id(field_id, "الحقل")

        allowed = {
            "ph",
            "ec_ds_m",
            "organic_matter_pct",
            "nitrogen_mg_kg",
            "phosphorus_mg_kg",
            "potassium_mg_kg",
            "lab_name",
            "source_status",
            "notes",
        }

        unknown = set(measurements) - allowed
        if unknown:
            raise ValueError(
                f"حقول تحليل تربة غير معروفة: {', '.join(sorted(unknown))}"
            )

        if not sample_date.strip():
            raise ValueError("تاريخ أخذ العينة مطلوب")

        self._validate_finite_values(measurements)

        return self._insert(
            "soil_tests",
            {
                "field_id": field_id,
                "sample_date": sample_date.strip(),
                **measurements,
            },
        )

    def add_weather_observation(
        self,
        field_id: int,
        observed_at: str,
        source: str,
        **measurements: Any,
    ) -> int:
        self._validate_positive_id(field_id, "الحقل")

        allowed = {
            "tmin_c",
            "tmax_c",
            "rainfall_mm",
            "wind_ms",
            "humidity_pct",
            "source_status",
        }

        unknown = set(measurements) - allowed
        if unknown:
            raise ValueError(
                f"حقول طقس غير معروفة: {', '.join(sorted(unknown))}"
            )

        if not observed_at.strip() or not source.strip():
            raise ValueError(
                "تاريخ الرصد والمصدر مطلوبان"
            )

        self._validate_finite_values(measurements)

        tmin = measurements.get("tmin_c")
        tmax = measurements.get("tmax_c")

        if tmin is not None and tmax is not None and tmin > tmax:
            raise ValueError(
                "الحرارة الدنيا أكبر من العظمى"
            )

        rainfall = measurements.get("rainfall_mm")
        if rainfall is not None and rainfall < 0:
            raise ValueError(
                "كمية الأمطار لا يمكن أن تكون سالبة"
            )

        wind = measurements.get("wind_ms")
        if wind is not None and wind < 0:
            raise ValueError(
                "سرعة الرياح لا يمكن أن تكون سالبة"
            )

        humidity = measurements.get("humidity_pct")
        if humidity is not None and not 0 <= humidity <= 100:
            raise ValueError(
                "الرطوبة يجب أن تكون بين 0 و100"
            )

        return self._insert(
            "weather_observations",
            {
                "field_id": field_id,
                "observed_at": observed_at.strip(),
                "source": source.strip(),
                **measurements,
            },
        )

    def list_farms(self) -> list[dict[str, Any]]:
        rows = self._connection.execute(
            "SELECT * FROM farms ORDER BY id"
        ).fetchall()

        return [dict(row) for row in rows]

    def list_fields(
        self,
        farm_id: int | None = None,
    ) -> list[dict[str, Any]]:
        if farm_id is None:
            rows = self._connection.execute(
                "SELECT * FROM fields ORDER BY id"
            )
        else:
            self._validate_positive_id(farm_id, "المزرعة")

            rows = self._connection.execute(
                "SELECT * FROM fields WHERE farm_id = ? ORDER BY id",
                (farm_id,),
            )

        return [dict(row) for row in rows.fetchall()]

    def get_dashboard_summary(self) -> dict[str, int | float]:
        row = self._connection.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM farms) AS farms,
                (SELECT COUNT(*) FROM fields) AS fields,
                (SELECT COALESCE(SUM(area_ha), 0) FROM fields) AS area_ha,
                (SELECT COUNT(*) FROM seasons) AS seasons,
                (SELECT COUNT(*) FROM soil_tests) AS soil_tests,
                (SELECT COUNT(*) FROM field_operations) AS operations
            """
        ).fetchone()

        return dict(row)
