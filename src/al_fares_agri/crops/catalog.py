
"""Initial crop catalog for the Euphrates and Jazira agricultural regions."""

from .models import Crop


CROP_CATALOG = {
    "wheat": Crop(
        code="wheat",
        name_ar="القمح",
        name_en="Wheat",
        scientific_name="Triticum aestivum",
        growing_days=150,
        water_requirement_mm=450,
        suitable_ph_min=6.0,
        suitable_ph_max=7.5,
    ),
    "barley": Crop(
        code="barley",
        name_ar="الشعير",
        name_en="Barley",
        scientific_name="Hordeum vulgare",
        growing_days=120,
        water_requirement_mm=350,
        suitable_ph_min=6.0,
        suitable_ph_max=8.0,
    ),
    "cotton": Crop(
        code="cotton",
        name_ar="القطن",
        name_en="Cotton",
        scientific_name="Gossypium hirsutum",
        growing_days=180,
        water_requirement_mm=700,
        suitable_ph_min=5.8,
        suitable_ph_max=8.0,
    ),
    "maize": Crop(
        code="maize",
        name_ar="الذرة",
        name_en="Maize",
        scientific_name="Zea mays",
        growing_days=140,
        water_requirement_mm=550,
        suitable_ph_min=5.8,
        suitable_ph_max=7.5,
    ),
}


def get_crop(code: str) -> Crop:
    """Return a crop by its unique code."""
    normalized = code.strip().lower()

    try:
        return CROP_CATALOG[normalized]
    except KeyError as exc:
        raise ValueError(f"Unknown crop code: {code}") from exc


def list_crops():
    """Return all supported crops."""
    return list(CROP_CATALOG.values())


def search_crops(query: str):
    """Search crops by Arabic name, English name, or code."""
    term = query.strip().casefold()

    if not term:
        return list_crops()

    return [
        crop
        for crop in CROP_CATALOG.values()
        if term in crop.code.casefold()
        or term in crop.name_ar.casefold()
        or term in crop.name_en.casefold()
    ]
