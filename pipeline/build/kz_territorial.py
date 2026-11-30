"""Public OSM military land use as a territorial control layer."""

from __future__ import annotations

import json
from pathlib import Path

from ..core.geo import MapProjection, Shape
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web
from .kz_resources import inside_kz, join_lines, kz_shapes, locate, polygon_metrics

REQUIRES = ["_kz_scaffold", "_kz_world", "kz_boundaries", "kz_osm_landuse"]
PRODUCES = ["military.json"]
MIN_AREA_KM2 = 1.0
EXCLUDED_OSM_IDS = {6725906}  # Байконур already appears under the published wonder rule.


def build():
    world = load_interim("_kz_world")
    source = load_interim("kz_osm_landuse")
    boundaries = load_interim("kz_boundaries")
    vintage = load_interim_payload("kz_osm_landuse").get("vintage") or "OpenStreetMap Geofabrik"
    proj = MapProjection(**world["projection"]); grid = HexGrid(**world["grid"])
    country_shapes = kz_shapes(boundaries, proj)
    rows = []
    for feature in source.get("features", []):
        if feature["tags"].get("landuse") != "military": continue
        if feature["id"] in EXCLUDED_OSM_IDS: continue
        rings = join_lines([[proj(lon, lat) for lon, lat in line] for line in feature.get("lines", [])])
        area, point = polygon_metrics(rings)
        if point is None or area < MIN_AREA_KM2 or not inside_kz(country_shapes, point): continue
        placed = locate(world, *point)
        if not placed: continue
        cell, state = placed
        shape = Shape(rings)
        cells = []
        x0, y0, x1, y1 = shape.bbox
        for i, owner in enumerate(world["owner"]):
            if owner < 0: continue
            x, y = grid.center(*grid.col_row(i))
            if x0 <= x <= x1 and y0 <= y <= y1 and shape.contains(x, y): cells.append(i)
        if not cells: cells = [cell]
        tier = "major" if area >= 100 else "base" if area >= 10 else "site"
        rows.append({"id": f"osm-{feature['kind']}-{feature['id']}",
                     "name": feature["tags"].get("name:ru") or feature["tags"].get("name"),
                     "component": "other", "joint": False, "status": None, "tier": tier,
                     "curated": False, "area_km2": round(area, 2), "cells": cells,
                     "x": round(point[0], 1), "y": round(point[1], 1), "cell": cell,
                     "county": None, "cbsa": None, "state": state})
    rows.sort(key=lambda x: (-x["area_km2"], x["id"]))
    write_web("military.json", {"version": 1, "vintage": {"landuse": vintage}, "sources": ["kz_osm_landuse"],
        "rule": f"Публичные контуры OSM landuse=military площадью не менее {MIN_AREA_KM2:g} км².",
        "rules": {"tier": "major от 100 км², base от 10 км², site от 1 км²", "ranges": "Все отобранные контуры показаны штриховкой",
                  "installations": "Название только из name:ru или name OSM. Без названия поле равно null."},
        "caveats": "Слой показывает открыто размеченную территорию OSM. Он не показывает персонал, назначение, боеготовность или оценку важности.",
        "components": [{"id": "other", "name": "Публичная территория OSM", "codes": []}],
        "installations": rows, "ranges": [{**x, "installation": x["id"], "hex_state": x["state"]} for x in rows],
        "states": {}, "national": {}, "cities": {}})


def check(web_dir: Path):
    path = Path(web_dir) / "military.json"
    if not path.exists(): return [("NOTE", "military.json не построен")]
    doc = json.loads(path.read_text()); bad = []
    for row in doc.get("installations", []):
        if not isinstance(row.get("area_km2"), (int, float)) or row["area_km2"] < MIN_AREA_KM2 or not row.get("cells"):
            bad.append(row.get("id"))
    return [("FAIL", f"неверные территории: {bad[:5]}")] if bad else [("PASS", f"military.json: {len(doc.get('installations', []))} публичных контуров OSM")]
