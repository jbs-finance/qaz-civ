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
GRID_TOLERANCE_KM = 1.5

POWER_TYPES = {
    "coal": ("coal_plant", "Угольная электростанция", "r-coal_plant", "#6d6255"),
    "gas": ("gas_plant", "Газовая электростанция", "r-gas_plant", "#a65c23"),
    "natural_gas": ("gas_plant", "Газовая электростанция", "r-gas_plant", "#a65c23"),
    "wind": ("wind", "Ветроэлектростанция", "r-wind", "#70a9c8"),
    "solar": ("solar", "Солнечная электростанция", "r-solar", "#d9a928"),
    "hydro": ("hydro", "Гидроэлектростанция", "r-hydro", "#347eaa"),
    "nuclear": ("nuclear", "Атомная электростанция", "r-nuclear", "#d4c148"),
}
TYPE_ORDER = ("nuclear", "hydro", "coal_plant", "gas_plant", "wind", "solar", "power_plant",
              "mine", "quarry", "mineshaft")
TYPE_RANK = {type_id: rank for rank, type_id in enumerate(TYPE_ORDER)}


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
    """Return total outer-ring area and its area-weighted centroid.

    OSM member ways do not guarantee a common winding direction.  Summing
    signed cross products across disjoint rings can therefore cancel real
    area, so every joined outer ring is measured independently.
    """
    total_area = weighted_x = weighted_y = 0.0
    fallback = []
    for ring in rings:
        fallback.extend(ring)
        if len(ring) < 3:
            continue
        area2 = cx = cy = 0.0
        pairs = zip(ring, ring[1:] + ring[:1])
        for (x0, y0), (x1, y1) in pairs:
            cross = x0 * y1 - x1 * y0
            area2 += cross; cx += (x0 + x1) * cross; cy += (y0 + y1) * cross
        if abs(area2) < 1e-8:
            continue
        area = abs(area2) / 2
        total_area += area
        weighted_x += (cx / (3 * area2)) * area
        weighted_y += (cy / (3 * area2)) * area
    if total_area:
        return total_area, (weighted_x / total_area, weighted_y / total_area)
    if not fallback:
        return 0.0, None
    return 0.0, (sum(x for x, _ in fallback) / len(fallback), sum(y for _, y in fallback) / len(fallback))


def simplify_line(points, tolerance=GRID_TOLERANCE_KM):
    """Douglas Peucker for display-only grid lines in projected kilometres."""
    if len(points) <= 2:
        return points
    x0, y0 = points[0]; x1, y1 = points[-1]
    dx, dy = x1 - x0, y1 - y0
    denom = dx * dx + dy * dy
    best, pos = -1.0, 0
    for index, (x, y) in enumerate(points[1:-1], 1):
        t = 0 if not denom else max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / denom))
        distance = math.hypot(x - (x0 + t * dx), y - (y0 + t * dy))
        if distance > best:
            best, pos = distance, index
    if best <= tolerance:
        return [points[0], points[-1]]
    return simplify_line(points[:pos + 1], tolerance)[:-1] + simplify_line(points[pos:], tolerance)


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
    power_vintage = load_interim_payload("kz_osm_power").get("vintage") or "OpenStreetMap Geofabrik"
    landuse_vintage = load_interim_payload("kz_osm_landuse").get("vintage") or "OpenStreetMap Geofabrik"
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
            for line_number, line in enumerate(feature.get("lines", [])):
                run = []

                def save_run():
                    if len(run) < 2:
                        return
                    points = simplify_line(run)
                    grid_lines.append({"id": f"way-{feature['id']}-{line_number}-{len(grid_lines)}",
                                       "voltage_kv": round(kv, 1),
                                       "pts": [round(v, 1) for pair in points for v in pair]})

                for lon, lat in line:
                    xy = proj(lon, lat)
                    if inside_kz(country_shapes, xy):
                        run.append(xy)
                    else:
                        save_run()
                        run = []
                save_run()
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

    type_rows = sorted(types.values(), key=lambda row: (TYPE_RANK.get(row["id"], len(TYPE_RANK)), row["id"]))
    items.sort(key=lambda row: (TYPE_RANK.get(row["type"], len(TYPE_RANK)), -row["value"], row["detail"]))
    grid_lines.sort(key=lambda row: row["id"])
    substations.sort(key=lambda row: row["id"])
    national = {}
    states = defaultdict(dict)
    for t in type_rows:
        rows = [x for x in items if x["type"] == t["id"]]
        national[t["id"]] = {"count": len(rows), "value": round(sum(x["value"] for x in rows), 2), "unit": t["unit"]}
        for state in sorted({x["state"] for x in rows}):
            subset = [x for x in rows if x["state"] == state]
            states[state][t["id"]] = {"count": len(subset), "value": round(sum(x["value"] for x in subset), 2), "unit": t["unit"]}
    write_web("resources.json", {"version": 1, "vintage": {"power": power_vintage, "landuse": landuse_vintage},
        "sources": ["kz_osm_power", "kz_osm_landuse"], "types": type_rows, "items": items,
        "summary": {"note": "Итоги относятся только к объектам, прошедшим опубликованные пороги OSM. Это не полный отраслевой баланс.",
                    "national": national, "states": dict(states)},
        "coverage": {"power_plants": len([x for x in items if types[x["type"]]["category"] == "energy"]),
                     "extraction": len([x for x in items if types[x["type"]]["category"] == "mineral"])}})
    write_web("power_grid.json", {"version": 1, "vintage": power_vintage, "sources": ["kz_osm_power"],
        "rule": f"Показаны линии и подстанции OSM с опубликованным напряжением не менее {GRID_MIN_KV:.0f} кВ. Геометрия линий упрощена с допуском {GRID_TOLERANCE_KM:g} км. Перетоки и пропускная способность не моделируются.",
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
    try:
        doc = json.loads(path.read_text()); grid = json.loads(grid_path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        return [("FAIL", f"resources.json или power_grid.json не читается: {exc}")]
    if not isinstance(doc, dict) or not isinstance(grid, dict):
        return [("FAIL", "resources.json и power_grid.json: верхний уровень должен быть объектом")]
    problems = []
    required_resources = {"version", "vintage", "sources", "types", "items", "summary", "coverage"}
    required_grid = {"version", "vintage", "sources", "rule", "lines", "substations"}
    if required_resources - set(doc): problems.append(f"resources.json нет полей {sorted(required_resources - set(doc))}")
    if required_grid - set(grid): problems.append(f"power_grid.json нет полей {sorted(required_grid - set(grid))}")
    if doc.get("version") != 1 or grid.get("version") != 1: problems.append("version должен быть 1")
    if doc.get("sources") != ["kz_osm_power", "kz_osm_landuse"]: problems.append("неверные sources ресурсов")
    if grid.get("sources") != ["kz_osm_power"]: problems.append("неверные sources энергосети")
    if not isinstance(doc.get("vintage"), dict) or not all(doc["vintage"].get(k) for k in ("power", "landuse")):
        problems.append("resources.json vintage должен разделять power и landuse")
    if not isinstance(grid.get("vintage"), str) or not grid["vintage"]: problems.append("power_grid.json vintage пуст")

    type_rows = doc.get("types", []) if isinstance(doc.get("types"), list) else []
    type_ids = {x.get("id") for x in type_rows if isinstance(x, dict)}
    if len(type_ids) != len(type_rows): problems.append("дублирующиеся или неверные типы ресурсов")
    type_by_id = {x["id"]: x for x in type_rows if isinstance(x, dict) and isinstance(x.get("id"), str)}
    for row in doc.get("items", []):
        if not isinstance(row, dict) or row.get("type") not in type_ids or not isinstance(row.get("value"), (int, float)) or row["value"] <= 0 or not row.get("detail"):
            problems.append("неверная запись ресурса")
            continue
        unit = type_by_id[row["type"]].get("unit")
        if unit == "МВт" and row["value"] < PLANT_MIN_MW: problems.append("электростанция ниже порога 100 МВт")
        if unit == "км²" and row["value"] < QUARRY_MIN_KM2: problems.append("контур добычи ниже порога 1 км²")
        if unit == "объект" and row["value"] != 1: problems.append("точка mineshaft должна иметь значение 1")

    line_ids = []
    for line in grid.get("lines", []) if isinstance(grid.get("lines"), list) else []:
        line_ids.append(line.get("id") if isinstance(line, dict) else None)
        if not isinstance(line, dict):
            problems.append("неверная линия электропередачи")
            continue
        if line.get("voltage_kv", 0) < GRID_MIN_KV or len(line.get("pts", [])) < 4 or len(line["pts"]) % 2:
            problems.append("неверная линия электропередачи")
        elif not all(isinstance(value, (int, float)) and math.isfinite(value) for value in line["pts"]):
            problems.append("нечисловые координаты линии электропередачи")
    if len(line_ids) != len(set(line_ids)) or None in line_ids: problems.append("id линий электропередачи должны быть уникальны")
    substation_ids = []
    for row in grid.get("substations", []) if isinstance(grid.get("substations"), list) else []:
        substation_ids.append(row.get("id") if isinstance(row, dict) else None)
        if not isinstance(row, dict) or row.get("voltage_kv", 0) < GRID_MIN_KV:
            problems.append("неверная подстанция")
    if len(substation_ids) != len(set(substation_ids)) or None in substation_ids: problems.append("id подстанций должны быть уникальны")

    world_path = web_dir / "world.json"
    if world_path.exists():
        try:
            world = json.loads(world_path.read_text())
            owner = world.get("owner", [])
            state_ids = [row.get("abbr") for row in world.get("states", [])]
            for row in grid.get("substations", []):
                cell = row.get("cell")
                if (not isinstance(cell, int) or not 0 <= cell < len(owner) or owner[cell] < 0
                        or row.get("state") != state_ids[owner[cell]]):
                    problems.append(f"подстанция {row.get('id')}: неверные cell или state")
        except (OSError, json.JSONDecodeError, AttributeError, IndexError, TypeError) as exc:
            problems.append(f"world.json не позволяет проверить подстанции: {exc}")

    summary = doc.get("summary")
    if not isinstance(summary, dict) or not isinstance(summary.get("national"), dict) or set(summary["national"]) != type_ids:
        problems.append("summary.national не совпадает с типами ресурсов")
    else:
        for type_id in type_ids:
            rows = [row for row in doc["items"] if row.get("type") == type_id]
            got = summary["national"][type_id]
            if got.get("count") != len(rows) or got.get("unit") != type_by_id[type_id].get("unit") or abs(got.get("value", -1) - sum(row["value"] for row in rows)) > 0.011:
                problems.append(f"summary.national.{type_id} не совпадает с items")
    if problems: return [("FAIL", x) for x in problems[:10]]
    return [("PASS", f"resources.json: {len(doc.get('items', []))} объектов, {len(type_ids)} типов"),
            ("PASS", f"power_grid.json: {len(grid.get('lines', []))} линий, {len(grid.get('substations', []))} подстанций")]
