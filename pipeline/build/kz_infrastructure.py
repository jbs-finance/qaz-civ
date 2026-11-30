"""Kazakhstan roads and railways from the cached Geofabrik OSM PBF."""

from __future__ import annotations

import math
from collections import defaultdict, deque
from pathlib import Path

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web
from . import infrastructure as common

REQUIRES = ["_world", "kz_osm_places"]
PRODUCES = ["infrastructure.json"]

TOLERANCE_KM = 1.5
ROAD_CLASSES = [{"id": "main", "name": "Основная автодорога"}, {"id": "other", "name": "Прочая основная автодорога"}]
RAIL_TIERS = [{"id": "main", "name": "Главная железнодорожная линия"}, {"id": "branch", "name": "Ответвление"}]
RULES = {
    "roads": "OpenStreetMap highway=motorway, trunk, primary из выгрузки Geofabrik. Геометрия упрощена алгоритмом Дугласа Пекера с допуском 1,5 км и привязана к соседним центрам гексов. motorway и trunk: основной класс, primary: прочий класс.",
    "rail": "OpenStreetMap railway=rail с любым usage, без service. usage=main и неразмеченные пути относятся к главной линии, остальные к ответвлениям. Геометрия упрощена алгоритмом Дугласа Пекера с допуском 1,5 км и привязана к соседним центрам гексов. Это топология карты, не статистика движения.",
    "ports": "Нет данных: опубликованный грузооборот портов будет добавлен отдельным источником.",
    "airports": "Нет данных: опубликованный пассажиропоток будет добавлен отдельным источником.",
}


def simplify(points, tolerance=TOLERANCE_KM):
    """Douglas Peucker in projected kilometres, retaining end points."""
    if len(points) <= 2: return points
    x0, y0 = points[0]; x1, y1 = points[-1]
    dx, dy = x1 - x0, y1 - y0
    denom = dx * dx + dy * dy
    best, pos = -1.0, 0
    for i, (x, y) in enumerate(points[1:-1], 1):
        t = 0 if not denom else max(0, min(1, ((x-x0)*dx + (y-y0)*dy) / denom))
        d = math.hypot(x - (x0 + t*dx), y - (y0 + t*dy))
        if d > best: best, pos = d, i
    if best <= tolerance: return [points[0], points[-1]]
    return simplify(points[:pos+1], tolerance)[:-1] + simplify(points[pos:], tolerance)


def line_links(grid, points, owner):
    links = set()
    for run in common.sample_cells(grid, points, keep=lambda x, y: True):
        for a, b in common.links_of(grid, run):
            # The map contract permits infrastructure only on Kazakhstan land.
            # A bridge over a water cell is intentionally split at the shore.
            if owner[a] >= 0 and owner[b] >= 0: links.add((a, b))
    return links


def build_network(grid, proj, owner, transport):
    buckets = {"roads": {}, "rail": {}}
    rail_ends = []
    for key in buckets:
        for rec in transport[key]:
            points = simplify([proj(lon, lat) for lon, lat in rec["points"]])
            cls = (0 if rec["tags"].get("highway") in {"motorway", "trunk"} else 1) if key == "roads" else (0 if rec["tags"].get("usage") in {None, "main"} else 1)
            for pair in line_links(grid, points, owner):
                buckets[key][pair] = min(cls, buckets[key].get(pair, cls))
            if key == "rail":
                # OSM ways that meet at a yard boundary are occasionally a few
                # metres apart. Join only endpoints within the stated 5 km
                # tolerance, never arbitrary near parallel tracks.
                rail_ends.extend((points[0], points[-1]))
    spatial = defaultdict(list)
    for x, y in rail_ends:
        bx, by = math.floor(x / 5), math.floor(y / 5)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for ox, oy in spatial[(bx + dx, by + dy)]:
                    if math.hypot(x - ox, y - oy) <= 5:
                        a, b = grid.cell_at(x, y), grid.cell_at(ox, oy)
                        if a >= 0 and b >= 0:
                            path = common.hex_walk(grid, a, b)
                            for u, v in zip(path, path[1:]):
                                if owner[u] >= 0 and owner[v] >= 0:
                                    buckets["rail"][(min(u, v), max(u, v))] = 0
        spatial[(bx, by)].append((x, y))
    return {key: [[a, b, cls] for (a, b), cls in sorted(rows.items())] for key, rows in buckets.items()}


CORRIDORS = {
    "Караганда, Балхаш, Алматы": [(73.1, 49.8), (74.9, 46.8), (76.9, 43.25)],
    "Достык": [(82.5, 45.25)], "Хоргос": [(80.4, 44.22)],
    "Жезказган, Бейнеу": [(67.7, 47.8), (55.2, 45.3)],
    "Шалкар": [(59.6, 47.8)], "Макат": [(51.2, 47.65)],
}


def _centre(grid, cell):
    return grid.center(*grid.col_row(cell))


def corridor_components(grid, rail, proj):
    graph = defaultdict(set)
    for a, b, _ in rail: graph[a].add(b); graph[b].add(a)
    component, n = {}, 0
    for start in graph:
        if start in component: continue
        q = deque([start]); component[start] = n
        while q:
            a = q.popleft()
            for b in graph[a]:
                if b not in component: component[b] = n; q.append(b)
        n += 1
    hits = {}
    for name, anchors in CORRIDORS.items():
        chosen = []
        for lon, lat in anchors:
            x, y = proj(lon, lat)
            near = min(graph, key=lambda c: math.hypot(_centre(grid, c)[0]-x, _centre(grid, c)[1]-y)) if graph else -1
            chosen.append({"cell": near, "distance_km": round(math.hypot(_centre(grid, near)[0]-x, _centre(grid, near)[1]-y), 1) if near >= 0 else None,
                           "component": component.get(near)})
        hits[name] = chosen
    return hits


def build():
    world = load_interim("_world")
    grid = HexGrid(**world["grid"]); proj = MapProjection(**world["projection"])
    source = load_interim("kz_osm_places")
    network = build_network(grid, proj, world["owner"], source["transport"])
    validation = corridor_components(grid, network["rail"], proj)
    doc = {"version": 1, "country": "kz", "vintage": {"roads": source.get("vintage"), "rail": source.get("vintage"), "ports": "Нет данных", "airports": "Нет данных"},
           "sources": ["kz_osm_places"], "rules": RULES, "road_classes": ROAD_CLASSES, "rail_tiers": RAIL_TIERS, "hubs": {},
           **network, "ports": [], "airports": [], "network_validation": {"max_gap_km": 5, "corridors": validation}}
    write_web("infrastructure.json", doc)
    print(f"    OSM transport: {len(network['roads'])} road links, {len(network['rail'])} rail links")


def check(web_dir: Path):
    # Generic structural checks live with the shared contract checker.
    return []
