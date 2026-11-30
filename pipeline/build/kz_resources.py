"""Kazakhstan OSM resources and the public high voltage grid."""

from __future__ import annotations

import json
import math
import re
from collections import defaultdict
from pathlib import Path

from ..core.geo import MapProjection, Shape
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web


REQUIRES = ["_kz_scaffold", "_kz_world", "kz_boundaries", "kz_osm_power", "kz_osm_landuse"]
# kz_scaffold remains the registry owner of resources.json for compatibility;
# this later Kazakhstan builder replaces that placeholder and owns the new grid
# file.  The explicit country build order runs it after kz_scaffold.
PRODUCES = ["power_grid.json"]

PLANT_MIN_MW = 100.0
QUARRY_MIN_KM2 = 1.0
GRID_MIN_KV = 220.0

POWER_TYPES = {
    "coal": ("coal_plant", "Угольная электростанция", "r-coal_plant", "#6d6255"),
    "gas": ("gas_plant", "Газовая электростанция", "r-gas_plant", "#a65c23"),
    "natural_gas": ("gas_plant", "Газовая электростанция", "r-gas_plant", "#a65c23"),
    "wind": ("wind", "Ветроэлектростанция", "r-wind", "#70a9c8"),
    "solar": ("solar", "Солнечная электростанция", "r-solar", "#d9a928"),
    "hydro": ("hydro", "Гидроэлектростанция", "r-hydro", "#347eaa"),
    "nuclear": ("nuclear", "Атомная электростанция", "r-nuclear", "#d4c148"),
}


def parse_power(value) -> float | None:
    """OSM power string to MW.  Ambiguous values are left unknown."""
    if not isinstance(value, str) or not value.strip():
        return None
    values = []
    for part in re.split(r"[;,]", value.lower().replace(" ", "")):
        m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)(gw|mw|kw|w)?", part)
        if not m:
            return None
        number, unit = float(m.group(1)), m.group(2) or "w"
        values.append(number * {"gw": 1000, "mw": 1, "kw": .001, "w": .000001}[unit])
    return sum(values) if values else None


def parse_voltage(value) -> float | None:
    if not isinstance(value, str):
        return None
    nums = []
    for token in re.split(r"[;,/]", value.lower().replace(" ", "")):
        m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)(kv|v)?", token)
        if not m:
            continue
        n = float(m.group(1)); nums.append(n if m.group(2) == "kv" else n / 1000)
    return max(nums) if nums else None


def join_lines(lines):
    pending = [list(x) for x in lines if len(x) >= 2]
    rings = []
    while pending:
        chain = pending.pop()
        changed = True
        while changed:
            changed = False
            for i, line in enumerate(pending):
                if chain[-1] == line[0]: chain.extend(line[1:])
                elif chain[-1] == line[-1]: chain.extend(reversed(line[:-1]))
                elif chain[0] == line[-1]: chain = line[:-1] + chain
                elif chain[0] == line[0]: chain = list(reversed(line[1:])) + chain
                else: continue
                pending.pop(i); changed = True; break
        rings.append(chain)
    return rings


def polygon_metrics(rings):
    area2 = cx = cy = 0.0
    for ring in rings:
        if len(ring) < 3:
            continue
        pairs = zip(ring, ring[1:] + ring[:1])
        for (x0, y0), (x1, y1) in pairs:
            cross = x0 * y1 - x1 * y0
            area2 += cross; cx += (x0 + x1) * cross; cy += (y0 + y1) * cross
    if abs(area2) < 1e-8:
        points = [p for r in rings for p in r]
        if not points: return 0.0, None
        return 0.0, (sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points))
    return abs(area2) / 2, (cx / (3 * area2), cy / (3 * area2))


def project_feature(feature, proj):
    if feature.get("point"):
        return [], proj(*feature["point"])
    rings = join_lines([[proj(lon, lat) for lon, lat in line] for line in feature.get("lines", [])])
    return rings, polygon_metrics(rings)[1]


def locate(world, x, y):
    grid = HexGrid(**world["grid"])
    cell = grid.cell_at(x, y)
    if cell < 0 or world["owner"][cell] < 0:
        candidates = [(math.dist((x, y), grid.center(*grid.col_row(i))), i)
                      for i, owner in enumerate(world["owner"]) if owner >= 0]
        distance, cell = min(candidates, default=(math.inf, -1))
        if distance > grid.radius * 2: return None
    state = world["states"][world["owner"][cell]]
    return cell, f"KZ-{state}"


def _display_name(feature):
    return feature["tags"].get("name:ru") or feature["tags"].get("name")


def kz_shapes(boundaries, proj):
    return [Shape([[proj(lon, lat) for lon, lat in ring] for ring in row["rings"]])
            for row in boundaries.get("states", [])]


def inside_kz(shapes, point):
    return any(shape.contains(*point) for shape in shapes)


def build():
    world = load_interim("_kz_world")
    power = load_interim("kz_osm_power")
    landuse = load_interim("kz_osm_landuse")
    boundaries = load_interim("kz_boundaries")
    vintage = load_interim_payload("kz_osm_power").get("vintage") or "OpenStreetMap Geofabrik"
    proj = MapProjection(**world["projection"])
    country_shapes = kz_shapes(boundaries, proj)
    types = {}
    items = []
    grid_lines = []
    substations = []

    for feature in power.get("features", []):
        tags = feature["tags"]
        if tags.get("power") == "line":
            kv = parse_voltage(tags.get("voltage"))
            if kv is None or kv < GRID_MIN_KV: continue
            for line in feature.get("lines", []):
                run = []
                for lon, lat in line:
                    xy = proj(lon, lat)
                    if inside_kz(country_shapes, xy):
                        run.append(xy)
                    else:
                        if len(run) >= 2:
                            grid_lines.append({"id": f"way-{feature['id']}", "voltage_kv": round(kv, 1),
                                               "pts": [round(v, 1) for pair in run for v in pair]})
                        run = []
                if len(run) >= 2:
                    grid_lines.append({"id": f"way-{feature['id']}", "voltage_kv": round(kv, 1),
                                       "pts": [round(v, 1) for pair in run for v in pair]})
            continue
        rings, point = project_feature(feature, proj)
        if point is None: continue
        if not inside_kz(country_shapes, point): continue
        placed = locate(world, *point)
        if not placed: continue
        cell, state = placed
        if tags.get("power") == "plant":
            mw = parse_power(tags.get("plant:output:electricity") or tags.get("generator:output:electricity"))
            if mw is None or mw < PLANT_MIN_MW: continue
            source = (tags.get("plant:source") or tags.get("generator:source") or "other").split(";")[0]
            tid, name, icon, color = POWER_TYPES.get(source, ("power_plant", "Электростанция", "r-gas_plant", "#90724f"))
            types[tid] = {"id": tid, "name": name, "category": "energy", "emoji": "⚡", "icon": icon,
                          "color": color, "unit": "МВт", "source": "kz_osm_power",
                          "description": f"Объекты OSM power=plant с опубликованной мощностью не менее {PLANT_MIN_MW:.0f} МВт. Пропуски мощности не оцениваются."}
            items.append({"type": tid, "name": _display_name(feature), "x": round(point[0], 1), "y": round(point[1], 1),
                          "cell": cell, "state": state, "cbsa": None, "value": round(mw, 1),
                          "detail": f"OSM {feature['kind']} {feature['id']}; plant:source={source}"})
        elif tags.get("power") == "substation":
            kv = parse_voltage(tags.get("voltage"))
            if kv is None or kv < GRID_MIN_KV: continue
            substations.append({"id": f"{feature['kind']}-{feature['id']}", "name": _display_name(feature),
                                "voltage_kv": round(kv, 1), "x": round(point[0], 1), "y": round(point[1], 1),
                                "cell": cell, "state": state})

    for feature in landuse.get("features", []):
        tags = feature["tags"]
        if tags.get("landuse") == "military": continue
        rings, point = project_feature(feature, proj)
        if point is None: continue
        area, _ = polygon_metrics(rings)
        if tags.get("man_made") == "mineshaft":
            tid, value, unit, threshold = "mineshaft", 1, "объект", "Все опубликованные точки OSM man_made=mineshaft"
        else:
            if area < QUARRY_MIN_KM2: continue
            tid, value, unit = ("quarry" if tags.get("landuse") == "quarry" else "mine"), round(area, 2), "км²"
            threshold = f"Контуры площадью не менее {QUARRY_MIN_KM2:g} км²"
        if not inside_kz(country_shapes, point): continue
        placed = locate(world, *point)
        if not placed: continue
        cell, state = placed
        types.setdefault(tid, {"id": tid, "name": "Шахтный ствол" if tid == "mineshaft" else "Карьер" if tid == "quarry" else "Рудник",
                               "category": "mineral", "emoji": "⛏️", "icon": "r-coal_mine", "color": "#8b6845",
                               "unit": unit, "source": "kz_osm_landuse",
                               "description": f"{threshold}. Значение равно площади контура или числу опубликованных точек."})
        items.append({"type": tid, "name": _display_name(feature), "x": round(point[0], 1), "y": round(point[1], 1),
                      "cell": cell, "state": state, "cbsa": None, "value": value,
                      "detail": f"OSM {feature['kind']} {feature['id']}"})

    type_rows = list(types.values())
    national = {}
    states = defaultdict(dict)
    for t in type_rows:
        rows = [x for x in items if x["type"] == t["id"]]
        national[t["id"]] = {"count": len(rows), "value": round(sum(x["value"] for x in rows), 2), "unit": t["unit"]}
        for state in sorted({x["state"] for x in rows}):
            subset = [x for x in rows if x["state"] == state]
            states[state][t["id"]] = {"count": len(subset), "value": round(sum(x["value"] for x in subset), 2), "unit": t["unit"]}
    write_web("resources.json", {"version": 1, "vintage": vintage,
        "sources": ["kz_osm_power", "kz_osm_landuse"], "types": type_rows, "items": items,
        "summary": {"note": "Итоги относятся только к объектам, прошедшим опубликованные пороги OSM. Это не полный отраслевой баланс.",
                    "national": national, "states": dict(states)},
        "coverage": {"power_plants": len([x for x in items if types[x["type"]]["category"] == "energy"]),
                     "extraction": len([x for x in items if types[x["type"]]["category"] == "mineral"])}})
    write_web("power_grid.json", {"version": 1, "vintage": vintage, "sources": ["kz_osm_power"],
        "rule": f"Показаны линии и подстанции OSM с опубликованным напряжением не менее {GRID_MIN_KV:.0f} кВ. Перетоки и пропускная способность не моделируются.",
        "lines": grid_lines, "substations": substations})


def check(web_dir: Path):
    web_dir = Path(web_dir)
    path = web_dir / "resources.json"
    grid_path = web_dir / "power_grid.json"
    if not path.exists() and not grid_path.exists():
        return [("NOTE", "resources.json и power_grid.json не построены")]
    if not path.exists() or not grid_path.exists():
        if path.exists():
            existing = json.loads(path.read_text())
            if "kz_osm_power" not in (existing.get("sources") or []):
                return [("NOTE", "power_grid.json не построен для этого варианта resources.json")]
        return [("FAIL", "ресурсы и энергосеть должны строиться вместе")]
    doc = json.loads(path.read_text()); grid = json.loads(grid_path.read_text())
    problems = []
    type_ids = {x.get("id") for x in doc.get("types", [])}
    for row in doc.get("items", []):
        if row.get("type") not in type_ids or not isinstance(row.get("value"), (int, float)) or not row.get("detail"):
            problems.append("неверная запись ресурса")
    for line in grid.get("lines", []):
        if line.get("voltage_kv", 0) < GRID_MIN_KV or len(line.get("pts", [])) < 4 or len(line["pts"]) % 2:
            problems.append("неверная линия электропередачи")
    if problems: return [("FAIL", x) for x in problems[:10]]
    return [("PASS", f"resources.json: {len(doc.get('items', []))} объектов, {len(type_ids)} типов"),
            ("PASS", f"power_grid.json: {len(grid.get('lines', []))} линий, {len(grid.get('substations', []))} подстанций")]
