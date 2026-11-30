"""Deterministic geographic regression checks for Kazakhstan water and rivers."""

from __future__ import annotations

import math

from .geo import MapProjection


# P625 and P2046 are reference metadata, not claims that the Wikidata point is
# an area centroid or that a seasonal water surface must equal the stated area.
# The pinned OSM metrics are the regression baseline for centroid and extent.
WATER_REFERENCES = {
    "Caspian Sea": {"qid": "Q5484", "p625": [50.5, 42.0], "p2046": 386400,
                    "centroid": [50.7596, 41.5179], "extent": [46.7383, 36.5720, 54.1389, 46.9863]},
    "North Aral Sea": {"qid": "Q3358037", "p625": [60.7, 46.5], "p2046": 3300,
                       "centroid": [60.6988, 46.4503], "extent": [59.9780, 46.0867, 61.5338, 46.7853]},
    "Lake Balkhash": {"qid": "Q134485", "p625": [74.8789, 46.5408], "p2046": 18200,
                      "centroid": [75.6232, 46.2986], "extent": [73.3985, 45.0200, 79.2519, 46.8333]},
    "Alakol": {"qid": "Q310547", "p625": [81.7642, 46.0811], "p2046": 2650,
                "centroid": [81.7232, 46.1332], "extent": [81.3428, 45.7286, 82.1510, 46.5051]},
    "Lake Sasykkol": {"qid": "Q2039551", "p625": [80.9747, 46.5756], "p2046": 600,
                      "centroid": [80.9494, 46.5842], "extent": [80.5957, 46.4490, 81.2305, 46.7123]},
    "Lake Zaysan": {"qid": "Q216621", "p625": [84.0, 48.0], "p2046": 1860,
                    "centroid": [83.9395, 47.9942], "extent": [82.9867, 47.6765, 84.7970, 48.2962]},
    "Kapchagay Reservoir": {"qid": "Q1112158", "p625": [77.4833, 43.8167], "p2046": None,
                            "centroid": [77.5928, 43.8198], "extent": [77.0687, 43.7118, 78.1624, 43.9455]},
    "Lake Tengiz": {"qid": "Q931708", "p625": [68.9, 50.4397], "p2046": 1590,
                    "centroid": [69.0066, 50.4125], "extent": [68.6405, 50.1820, 69.5833, 50.7085]},
    "Shardara Reservoir": {"qid": "Q2474777", "p625": [67.9982, 41.2004], "p2046": None,
                           "centroid": [68.1404, 41.1345], "extent": [67.9043, 41.0092, 68.4276, 41.2520]},
    "Bukhtarma Reservoir": {"qid": "Q999142", "p625": [83.5142, 48.9019], "p2046": 5490,
                            "centroid": [83.7629, 48.9717], "extent": [83.3218, 48.2709, 84.5016, 49.7519]},
}

RIVER_CONTROLS = {
    "Иртыш": ("Павлодар", "Q486282", 76.9564, 52.3156),
    "Сырдарья": ("Кызылорда", "Q491123", 65.4999, 44.8479),
    "Или": ("Конаев", "Q1816833", 77.0833, 43.8833),
    "Урал": ("Уральск", "Q487439", 51.3725, 51.2225),
    "Ишим": ("Петропавловск", "Q488379", 69.1408, 54.8622),
    "Тобол": ("Костанай", "Q488990", 63.6246, 53.2144),
    "Чу": ("Шу", "Q145802", 73.7614, 43.5983),
}


def validate_world_geography_contract(world: dict) -> list[str]:
    """Validate the public water, relief and cover arrays and vector-lake schema."""
    errors = []
    grid = world.get("grid", {})
    size = grid.get("cols", 0) * grid.get("rows", 0)
    for key in ("owner", "county", "elev", "elev_max", "water", "relief", "cover"):
        if len(world.get(key, [])) != size:
            errors.append(f"{key}: ожидалось {size} значений")
    for key, values in world.get("pct", {}).items():
        if len(values) != size:
            errors.append(f"pct.{key}: ожидалось {size} значений")
        elif any(not isinstance(value, int) or value < 0 or value > 100 for value in values):
            errors.append(f"pct.{key}: доля вне диапазона 0..100")
    if any(value not in range(4) for value in world.get("water", [])):
        errors.append("water: неизвестный класс")
    if any(value not in range(4) for value in world.get("relief", [])):
        errors.append("relief: неизвестный класс")
    if any(value not in range(12) for value in world.get("cover", [])):
        errors.append("cover: неизвестный класс")

    tables = world.get("tables", {})
    thresholds = tables.get("notes", {}).get("thresholds", {})
    required_thresholds = {
        "relief": ("hills_std_m", "mountains_std_m", "mountains_mean_m", "mountains_high_m",
                   "peaks_mean_m", "peaks_high_m", "peaks_high_min_mean_m"),
        "lake": ("water_share", "sample_spacing_km", "simplify_km"),
        "cover": ("urban_min_pct", "barren_min_pct"),
        "field_texture": ("crop_min_pct", "share_step_pct"),
    }
    for group, keys in required_thresholds.items():
        values = thresholds.get(group, {})
        missing = [key for key in keys if not isinstance(values.get(key), (int, float))]
        if missing:
            errors.append(f"tables.notes.thresholds.{group}: нет {', '.join(missing)}")

    table_lakes = {row.get("source_name") for row in tables.get("lakes", [])}
    vector_lakes = world.get("lakes", [])
    if {row.get("source_name") for row in vector_lakes} != table_lakes:
        errors.append("lakes: векторный и табличный перечни различаются")
    for lake in vector_lakes:
        name = lake.get("source_name", "?")
        share = lake.get("water_share")
        if not isinstance(share, (int, float)) or not 0 < share <= 1:
            errors.append(f"{name}: неверный water_share")
        if not isinstance(lake.get("sample_points"), int) or lake["sample_points"] <= 0:
            errors.append(f"{name}: неверное число точек выборки")
        valid_rings = 0
        for ring in lake.get("rings", []):
            if not isinstance(ring, list) or len(ring) < 8 or len(ring) % 2:
                errors.append(f"{name}: неверное векторное кольцо")
                continue
            if not all(isinstance(value, (int, float)) and math.isfinite(value) for value in ring):
                errors.append(f"{name}: нечисловая координата")
                continue
            if ring[:2] != ring[-2:]:
                errors.append(f"{name}: кольцо не замкнуто")
                continue
            valid_rings += 1
        if not valid_rings:
            errors.append(f"{name}: нет пригодных колец")
    return errors


def _segment_distance(point, a, b):
    x, y = point; x0, y0 = a; x1, y1 = b
    dx, dy = x1 - x0, y1 - y0
    t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
    return math.hypot(x - x0 - t * dx, y - y0 - t * dy)


def validate_geography(world: dict, cities: list[dict], tolerance=0.10, river_km=10.0):
    """Return water and river result rows; every row has a boolean ``pass``."""
    actual = {row["source_name"]: row for row in world.get("geo_validation", {}).get("water", [])}
    water_rows = []
    for name, ref in WATER_REFERENCES.items():
        row = actual.get(name)
        if row is None:
            water_rows.append({"name": name, "pass": False, "error": "нет фактической геометрии"})
            continue
        lon_span = ref["extent"][2] - ref["extent"][0]
        lat_span = ref["extent"][3] - ref["extent"][1]
        centroid_delta = max(abs(row["centroid"][0] - ref["centroid"][0]) / lon_span,
                             abs(row["centroid"][1] - ref["centroid"][1]) / lat_span)
        extent_delta = max(abs(value - expected) / (lon_span if i % 2 == 0 else lat_span)
                           for i, (value, expected) in enumerate(zip(row["extent"], ref["extent"])))
        water_rows.append({"name": name, "pass": max(centroid_delta, extent_delta) <= tolerance,
                           "centroid_delta": centroid_delta, "extent_delta": extent_delta,
                           "actual": row, "reference": ref})

    city_ids = {row.get("id") for row in cities}
    projection = MapProjection(**world["projection"])
    lines = {}
    for river in world.get("rivers", []):
        points = list(zip(river.get("pts", [])[::2], river.get("pts", [])[1::2]))
        lines.setdefault(river.get("name"), []).extend(zip(points, points[1:]))
    river_rows = []
    for river, (city_name, qid, lon, lat) in RIVER_CONTROLS.items():
        segments = lines.get(river, [])
        point = projection(lon, lat)
        distance = (min((_segment_distance(point, a, b) for a, b in segments), default=math.inf)
                    if qid in city_ids else math.inf)
        river_rows.append({"name": river, "city": city_name, "qid": qid, "distance_km": distance,
                           "pass": distance <= river_km})
    return water_rows, river_rows
