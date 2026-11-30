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
    try:
        doc = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        return [("FAIL", f"military.json не читается: {exc}")]
    if not isinstance(doc, dict):
        return [("FAIL", "military.json: верхний уровень должен быть объектом")]
    bad = []
    required = {"version", "vintage", "sources", "rule", "rules", "caveats", "components",
                "installations", "ranges", "states", "national", "cities"}
    if required - set(doc): bad.append(f"нет полей {sorted(required - set(doc))}")
    if doc.get("version") != 1: bad.append("version должен быть 1")
    if doc.get("sources") != ["kz_osm_landuse"]: bad.append("источник должен быть kz_osm_landuse")
    if not isinstance(doc.get("vintage"), dict) or not doc["vintage"].get("landuse"): bad.append("vintage.landuse пуст")
    if doc.get("states") != {} or doc.get("national") != {} or doc.get("cities") != {}:
        bad.append("несуществующая статистика не должна заполнять states, national или cities")
    if doc.get("components") != [{"id": "other", "name": "Публичная территория OSM", "codes": []}]:
        bad.append("components должен описывать только нейтральную публичную территорию OSM")
    rows = doc.get("installations", []) if isinstance(doc.get("installations"), list) else []
    ids = [row.get("id") for row in rows if isinstance(row, dict)]
    if len(ids) != len(rows) or len(ids) != len(set(ids)): bad.append("id территорий должны быть уникальны")
    for row in doc.get("installations", []):
        if not isinstance(row, dict):
            bad.append("запись территории не объект")
            continue
        if (not isinstance(row.get("area_km2"), (int, float)) or row["area_km2"] < MIN_AREA_KM2
                or not row.get("cells")):
            bad.append(str(row.get("id")))
            continue
        if row.get("status") is not None or row.get("joint") is not False or row.get("curated") is not False or row.get("component") != "other":
            bad.append(f"{row.get('id')}: приписана отсутствующая характеристика")
        if row.get("id") == "osm-relation-6725906": bad.append("Байконур должен оставаться только в wonders.json")
    ranges = doc.get("ranges")
    if not isinstance(ranges, list) or {row.get("installation") for row in ranges if isinstance(row, dict)} != set(ids):
        bad.append("ranges должны один в один ссылаться на отобранные территории")
    return [("FAIL", f"military.json: {message}") for message in bad[:10]] if bad else [("PASS", f"military.json: {len(rows)} публичных контуров OSM, provenance заполнен")]
