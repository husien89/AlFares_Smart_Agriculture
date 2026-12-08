cd /opt/alfaris/repo

cat > src/al_fares_agri/soil/analysis.py <<'PY'
"""Validation and preliminary interpretation of soil measurements.

Salinity thresholds assume electrical conductivity of the saturation-paste
extract (ECe), measured in dS/m at 25 °C.

Other extraction methods, such as 1:5 soil-water extracts, must not be
interpreted using these thresholds without a locally validated conversion.

This module provides preliminary screening, not fertilizer prescriptions
or a complete assessment of crop suitability.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from numbers import Real


@dataclass(frozen=True, slots=True)
class SoilReport:
    """Preliminary soil interpretation."""

    ph_class: str
    salinity_class: str
    observations: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SoilAnalysis:
    """Basic soil measurements.

    Args:
        ph: Soil pH, expected range 0..14.
        salinity: Electrical conductivity in dS/m (ECe basis).
        organic_matter_pct: Optional organic matter percentage, 0..100.
    """

    ph: float
    salinity: float
    organic_matter_pct: float | None = None

    @staticmethod
    def _is_valid_number(value: object) -> bool:
        """Check that a value is a finite real number, excluding booleans."""
        return (
            isinstance(value, Real)
            and not isinstance(value, bool)
            and isfinite(value)
        )

    def validate(self) -> bool:
        """Return True only when all supplied measurements are valid."""
        if not self._is_valid_number(self.ph):
            return False

        if not self._is_valid_number(self.salinity):
            return False

        if not 0 <= self.ph <= 14:
            return False

        if self.salinity < 0:
            return False

        if self.organic_matter_pct is not None:
            if not self._is_valid_number(self.organic_matter_pct):
                return False

            if not 0 <= self.organic_matter_pct <= 100:
                return False

        return True

    def validate_or_raise(self) -> None:
        """Raise ValueError with a useful message for invalid measurements."""
        if not self._is_valid_number(self.ph):
            raise ValueError("pH must be a finite real number")

        if not 0 <= self.ph <= 14:
            raise ValueError("pH must be between 0 and 14")

        if not self._is_valid_number(self.salinity):
            raise ValueError("salinity must be a finite real number")

        if self.salinity < 0:
            raise ValueError("salinity cannot be negative")

        if self.organic_matter_pct is not None:
            if not self._is_valid_number(self.organic_matter_pct):
                raise ValueError("organic matter must be a finite real number")

            if not 0 <= self.organic_matter_pct <= 100:
                raise ValueError(
                    "organic matter must be between 0 and 100 percent"
                )

    def interpret(self) -> SoilReport:
        """Return cautious preliminary classifications."""
        self.validate_or_raise()

        if self.ph < 5.5:
            ph_class = "acidic"
            ph_note = (
                "التربة حمضية؛ تحقّق مخبرياً من الحاجة إلى المعالجة "
                "قبل إضافة أي مادة."
            )
        elif self.ph < 7.5:
            ph_class = "near_neutral"
            ph_note = "درجة الحموضة قريبة من المتعادل."
        elif self.ph < 8.5:
            ph_class = "alkaline"
            ph_note = (
                "التربة قلوية؛ افحص توفر العناصر الصغرى وخصائص التربة "
                "قبل أي إضافة."
            )
        else:
            ph_class = "strongly_alkaline"
            ph_note = (
                "قلوية مرتفعة؛ يلزم تقييم مخبري ومراجعة مصدر القلوية."
            )

        # General ECe screening bands; crop tolerance varies.
        if self.salinity < 2:
            salinity_class = "non_saline"
            salinity_note = "الملوحة منخفضة وفق تصنيف ECe الإرشادي."
        elif self.salinity < 4:
            salinity_class = "slightly_saline"
            salinity_note = "توجد ملوحة خفيفة؛ راعِ حساسية المحصول."
        elif self.salinity < 8:
            salinity_class = "moderately_saline"
            salinity_note = "الملوحة متوسطة وقد تؤثر في المحاصيل الحساسة."
        elif self.salinity < 16:
            salinity_class = "strongly_saline"
            salinity_note = "الملوحة مرتفعة؛ يلزم تقييم الصرف ومياه الري."
        else:
            salinity_class = "very_strongly_saline"
            salinity_note = (
                "الملوحة مرتفعة جداً؛ اطلب تقييماً متخصصاً قبل الزراعة."
            )

        observations = [ph_note, salinity_note]

        if self.organic_matter_pct is not None:
            if self.organic_matter_pct < 1:
                observations.append(
                    "المادة العضوية منخفضة جداً وفق قيمة الفحص المدخلة."
                )
            elif self.organic_matter_pct < 2:
                observations.append(
                    "المادة العضوية منخفضة؛ قارنها بنوع التربة والمنطقة."
                )
            else:
                observations.append(
                    "سُجلت المادة العضوية؛ يلزم تفسيرها وفق طريقة المختبر."
                )

        observations.append(
            "هذا فحص أولي فقط؛ لا يحدد جرعات السماد أو صلاحية المحصول "
            "دون بيانات إضافية."
        )

        return SoilReport(
            ph_class=ph_class,
            salinity_class=salinity_class,
            observations=tuple(observations),
        )
PY
