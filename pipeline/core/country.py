"""Country parameters and browser-visible feature capabilities.

This is the single country registry shared by pipeline entry points and builders.
Capabilities are deliberately data-oriented: browser code must not infer the
country or feature availability from a currency, a missing request, or an empty
array. ``capabilities_document`` is JSON serialisable and is the contract that
the integration builder writes to ``web/data/capabilities.json``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


CapabilityStatus = Literal["available", "partial", "unavailable"]


@dataclass(frozen=True)
class Capability:
    """Availability of one user-visible dataset or map feature."""

    status: CapabilityStatus
    files: tuple[str, ...] = ()
    scope: str = "country"
    reason: str | None = None

    def __post_init__(self) -> None:
        if self.status not in {"available", "partial", "unavailable"}:
            raise ValueError(f"invalid capability status: {self.status!r}")
        if self.status != "available" and not self.reason:
            raise ValueError(f"{self.status} capability must explain why")
        if any(not name.endswith(".json") or "/" in name for name in self.files):
            raise ValueError(f"capability files must be web/data JSON basenames: {self.files!r}")

    @property
    def available(self) -> bool:
        """True when the feature has any honest, displayable coverage."""

        return self.status != "unavailable"

    def as_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "available": self.available,
            "scope": self.scope,
            "files": list(self.files),
            "reason": self.reason,
        }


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
    capabilities: dict[str, Capability]


_KZ_CAPABILITIES = {
    # Core map and panels.
    "terrain": Capability("available", ("world.json",), "hex"),
    "regions": Capability("available", ("world.json", "states.json"), "region"),
    "districts": Capability("available", ("world.json", "counties.json"), "district"),
    "cities": Capability("available", ("cities.json",), "city"),
    "lenses": Capability("available", ("lenses.json",), "region and hex"),
    "religion": Capability(
        "available", ("states.json", "lenses.json"), "2021 census region",
        "The source geography predates the 2022 reform. Exact profiles are available for 14 of 20 current regions; "
        "the six successor regions of three split areas remain null.",
    ),
    "culture": Capability(
        "available", ("states.json", "lenses.json"), "2021 census region",
        "The source geography predates the 2022 reform. Exact profiles are available for 14 of 20 current regions; "
        "the six successor regions of three split areas remain null.",
    ),
    "resources": Capability("available", ("resources.json",), "published object"),
    "almanac": Capability("available", ("sources.json",), "source file"),
    # Optional map layers.
    "roads": Capability("available", ("infrastructure.json",), "map topology"),
    "rail": Capability("available", ("infrastructure.json",), "map topology"),
    "places": Capability("available", ("places.json",), "settlement"),
    "power_grid": Capability("available", ("power_grid.json",), "published OSM object"),
    "wonders": Capability("available", ("wonders.json",), "selected object"),
    "military": Capability(
        "partial", ("military.json",), "public OSM polygon",
        "Only public OpenStreetMap landuse polygons of at least 1 km² are available. "
        "Purpose, personnel, readiness and importance are not published.",
    ),
    "ports": Capability(
        "unavailable", ("infrastructure.json",), "site",
        "No licensed open cargo turnover dataset with dated values is available.",
    ),
    "airports": Capability(
        "unavailable", ("infrastructure.json",), "site",
        "No licensed open passenger traffic dataset with dated values is available.",
    ),
    "trade": Capability(
        "unavailable", (), "interregional flow",
        "No open interregional freight flow matrix is available, so routes are not inferred.",
    ),
    "disasters": Capability(
        "unavailable", ("disasters.json",), "district event",
        "No directly downloadable machine-readable district dataset with a verified licence is published; "
        "the data.egov.kz API requires a key and returns HTTP 403 without one.",
    ),
    # Full-screen analysis features.
    "city_view": Capability(
        "partial", ("cities.json", "citizens.json", "districts.json", "specialization.json"),
        "city with regional context",
        "Population is city-level, but age and industry specialisation are published only for regions; "
        "regional values are never assigned to a city.",
    ),
    "advisors": Capability(
        "partial", ("states.json", "counties.json", "cities.json", "lenses.json"),
        "region, district and city",
        "Coverage differs by level and indicator. Missing values remain null and city rows never inherit regional values.",
    ),
    "timeline": Capability(
        "unavailable", ("timeline.json",), "region time series",
        "MacroRadar does not yet publish one comparable series from 2020 for all 20 regions for each required metric.",
    ),
    "business_lens": Capability(
        "unavailable", ("bizlens.json",), "region score",
        "A score is not calculated until every published formula input is available for a region.",
    ),
}


_US_CORE_FILES = {
    "terrain": ("world.json",), "regions": ("world.json", "states.json"),
    "districts": ("world.json", "counties.json"), "cities": ("cities.json",),
    "lenses": ("lenses.json",), "resources": ("resources.json",), "almanac": ("sources.json",),
    "roads": ("infrastructure.json",), "rail": ("infrastructure.json",),
    "ports": ("infrastructure.json",), "airports": ("infrastructure.json",),
    "wonders": ("wonders.json",), "military": ("military.json",), "trade": ("trade.json",),
    "disasters": ("disasters.json",), "city_view": ("cities.json", "citizens.json", "districts.json"),
    "advisors": ("states.json", "counties.json", "cities.json", "lenses.json"),
}
_US_CAPABILITIES = {key: Capability("available", files) for key, files in _US_CORE_FILES.items()}

_CAPABILITY_REASON_KEYS = {
    "military": "capabilityReasonMilitary",
    "ports": "capabilityReasonPorts",
    "airports": "capabilityReasonAirports",
    "trade": "capabilityReasonTrade",
    "disasters": "capabilityReasonDisasters",
    "city_view": "capabilityReasonCityView",
    "advisors": "capabilityReasonAdvisors",
    "timeline": "capabilityReasonTimeline",
    "business_lens": "capabilityReasonBusinessLens",
    "religion": "capabilityReasonCensus2021Boundaries",
    "culture": "capabilityReasonCensus2021Boundaries",
}


COUNTRIES = {
    "kz": Country(
        id="kz", name="Казахстан", bbox=(46.0, 40.5, 88.0, 55.5),
        projection={"lat1": 43.0, "lat2": 53.5, "lat0": 48.0, "lon0": 67.0},
        hex_radius_km=12.5, margin_km=200.0,
        level1_label="регион", level2_label="район или город областного значения",
        neighbours=("Россия", "Китай", "Кыргызстан", "Узбекистан", "Туркменистан"),
        capabilities=_KZ_CAPABILITIES,
    ),
    "us": Country(
        id="us", name="United States", bbox=(-132.0, 20.0, -60.0, 56.0),
        projection={"lat1": 29.5, "lat2": 45.5, "lat0": 37.5, "lon0": -96.0},
        hex_radius_km=25.0, margin_km=200.0,
        level1_label="state", level2_label="county", neighbours=("Canada", "Mexico"),
        capabilities=_US_CAPABILITIES,
    ),
}


def get(country_id: str) -> Country:
    try:
        return COUNTRIES[country_id]
    except KeyError as exc:
        raise ValueError(f"unknown country {country_id!r}; choose one of {', '.join(COUNTRIES)}") from exc


def capabilities_document(country_id: str) -> dict[str, object]:
    """Return the versioned payload for ``web/data/capabilities.json``.

    Writing remains the responsibility of a builder so provenance and atomic
    output follow the normal pipeline lifecycle.
    """

    country = get(country_id)
    capabilities = {}
    for key, value in sorted(country.capabilities.items()):
        row = value.as_dict()
        row["reason_key"] = _CAPABILITY_REASON_KEYS.get(key) if value.reason else None
        capabilities[key] = row
    return {
        "version": 1,
        "country": country.id,
        "capabilities": capabilities,
    }

