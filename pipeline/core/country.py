"""Country parameters shared by sources, builders and command line entry points."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Country:
    id: str
    name: str
    bbox: tuple[float, float, float, float]
    projection: dict[str, float]
    hex_radius_km: float
    margin_km: float
    level1_label: str
    level2_label: str
    neighbours: tuple[str, ...]


COUNTRIES = {
    "kz": Country(
        id="kz", name="Казахстан", bbox=(46.0, 40.5, 88.0, 55.5),
        projection={"lat1": 43.0, "lat2": 53.5, "lat0": 48.0, "lon0": 67.0},
        hex_radius_km=12.5, margin_km=200.0,
        level1_label="регион", level2_label="район или город областного значения",
        neighbours=("Россия", "Китай", "Кыргызстан", "Узбекистан", "Туркменистан"),
    ),
    "us": Country(
        id="us", name="United States", bbox=(-132.0, 20.0, -60.0, 56.0),
        projection={"lat1": 29.5, "lat2": 45.5, "lat0": 37.5, "lon0": -96.0},
        hex_radius_km=25.0, margin_km=200.0,
        level1_label="state", level2_label="county", neighbours=("Canada", "Mexico"),
    ),
}


def get(country_id: str) -> Country:
    try:
        return COUNTRIES[country_id]
    except KeyError as exc:
        raise ValueError(f"unknown country {country_id!r}; choose one of {', '.join(COUNTRIES)}") from exc

