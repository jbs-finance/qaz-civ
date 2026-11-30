"""Kazakhstan roads and railways from the cached Geofabrik OSM PBF."""

from __future__ import annotations

import json
import math
from collections import defaultdict, deque
from pathlib import Path

from ..core.geo import MapProjection, Shape, ShapeIndex
from ..core.hexgrid import HexGrid
from ..core.paths import WEB_DATA
from ..core.store import load_interim, load_interim_payload, write_web
from . import infrastructure as common

REQUIRES = ["_world", "kz_boundaries", "kz_osm_places", "cities.json"]
PRODUCES = ["infrastructure.json"]

TOLERANCE_KM = 1.5
NODE_JOIN_KM = 1.0
ROAD_CLASSES = [{"id": "main", "name": "Основная автодорога"}, {"id": "other", "name": "Прочая основная автодорога"}]
RAIL_TIERS = [{"id": "main", "name": "Главная железнодорожная линия"}, {"id": "branch", "name": "Ответвление"}]
RULES = {
    "roads": "OpenStreetMap highway=motorway, trunk, primary из выгрузки Geofabrik. Геометрия упрощена алгоритмом Дугласа Пекера с допуском 1,5 км и привязана к соседним центрам гексов. motorway и trunk: основной класс, primary: прочий класс.",
    "rail": "OpenStreetMap railway=rail без service. Сохраняются usage=main, usage=branch и связанные с ними участки без usage. Узлы примыкания сохраняются при упрощении, концы путей склеиваются в пределах 1 км. Геометрия упрощена алгоритмом Дугласа Пекера с допуском 1,5 км и привязана к соседним центрам гексов. Это топология карты, не статистика движения.",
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


def line_links(grid, points, owner, inside=None):
    links = set()
    for run in common.sample_cells(grid, points, keep=inside):
        for a, b in common.links_of(grid, run):
            # A coarse hex centre can be water or foreign while the exact OSM
            # line is inside Kazakhstan.  The boundary predicate clips source
            # geometry; owner must not cut that valid link at the hex edge.
            if inside is not None or owner[a] >= 0 and owner[b] >= 0:
                links.add((a, b))
    return links


def select_rail(records, proj=None):
    """Keep main/branch rail and untagged components attached to that network."""
    kept = [r for r in records if r["tags"].get("usage") in {"main", "branch"}]
    untagged = [r for r in records if r["tags"].get("usage") is None]
    connected_nodes = {node for r in kept for node in r.get("nodes", [])}
    spatial = defaultdict(list)

    def add_points(records_to_add):
        if proj is None:
            return
        for rec in records_to_add:
            for lon, lat in rec["points"]:
                x, y = proj(lon, lat)
                spatial[(math.floor(x / NODE_JOIN_KM), math.floor(y / NODE_JOIN_KM))].append((x, y))

    def near_kept(rec):
        if proj is None:
            return False
        for lon, lat in (rec["points"][0], rec["points"][-1]):
            x, y = proj(lon, lat)
            bx, by = math.floor(x / NODE_JOIN_KM), math.floor(y / NODE_JOIN_KM)
            if any(math.dist((x, y), point) <= NODE_JOIN_KM
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                   for point in spatial[(bx + dx, by + dy)]):
                return True
        return False

    add_points(kept)
    pending = untagged
    while pending:
        attached, rest = [], []
        for rec in pending:
            (attached if connected_nodes.intersection(rec.get("nodes", [])) or near_kept(rec) else rest).append(rec)
        if not attached:
            break
        kept.extend(attached)
        connected_nodes.update(node for r in attached for node in r.get("nodes", []))
        add_points(attached)
        pending = rest
    return kept


def _snap_junctions(lines, tolerance=NODE_JOIN_KM):
    """Snap endpoints to nearby rail vertices and return protected vertices."""
    vertices = [(i, j, point) for i, (_rec, points) in enumerate(lines) for j, point in enumerate(points)]
    endpoints = {n for n, (line, pos, _point) in enumerate(vertices)
                 if pos in {0, len(lines[line][1]) - 1}}
    parent = list(range(len(vertices)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a, b):
        a, b = root(a), root(b)
        if a != b:
            parent[max(a, b)] = min(a, b)

    bins = defaultdict(list)
    for i, (_line, _pos, (x, y)) in enumerate(vertices):
        bx, by = math.floor(x / tolerance), math.floor(y / tolerance)
        bins[(bx, by)].append(i)
    for i in endpoints:
        line, _pos, (x, y) = vertices[i]
        bx, by = math.floor(x / tolerance), math.floor(y / tolerance)
        candidates = [other for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                      for other in bins[(bx + dx, by + dy)] if vertices[other][0] != line]
        if candidates:
            other = min(candidates, key=lambda n: math.dist((x, y), vertices[n][2]))
            if math.dist((x, y), vertices[other][2]) <= tolerance:
                union(i, other)
    groups = defaultdict(list)
    for i, vertex in enumerate(vertices):
        groups[root(i)].append((i, vertex))
    protected = defaultdict(set)
    for group in groups.values():
        if len(group) < 2:
            continue
        x = sum(item[1][2][0] for item in group) / len(group)
        y = sum(item[1][2][1] for item in group) / len(group)
        for _n, (line, pos, _point) in group:
            lines[line][1][pos] = (x, y)
            protected[line].add(pos)
    return protected


def _simplify_topology(rec, points, shared_nodes, protected=()):
    """Douglas Peucker each span between OSM junctions, retaining topology."""
    nodes = rec.get("nodes") or [None] * len(points)
    cuts = sorted({0, len(points) - 1, *protected,
                   *(i for i, node in enumerate(nodes[1:-1], 1) if node in shared_nodes)})
    out = []
    for a, b in zip(cuts, cuts[1:]):
        span = simplify(points[a:b + 1])
        out.extend(span if not out else span[1:])
    return out


def build_network(grid, proj, owner, transport, inside=None):
    buckets = {"roads": {}, "rail": {}}
    selected = {"roads": transport["roads"], "rail": select_rail(transport["rail"], proj)}
    node_counts = defaultdict(int)
    for rec in selected["rail"]:
        for node in set(rec.get("nodes", [])):
            node_counts[node] += 1
    shared_nodes = {node for node, count in node_counts.items() if count > 1}
    for key in buckets:
        lines = [(rec, [proj(lon, lat) for lon, lat in rec["points"]]) for rec in selected[key]]
        protected = _snap_junctions(lines) if key == "rail" else {}
        for line_index, (rec, raw_points) in enumerate(lines):
            points = _simplify_topology(rec, raw_points, shared_nodes, protected.get(line_index, ())) if key == "rail" else simplify(raw_points)
            cls = (0 if rec["tags"].get("highway") in {"motorway", "trunk"} else 1) if key == "roads" else (0 if rec["tags"].get("usage") in {None, "main"} else 1)
            for pair in line_links(grid, points, owner, inside):
                buckets[key][pair] = min(cls, buckets[key].get(pair, cls))
    return {key: [[a, b, cls] for (a, b), cls in sorted(rows.items())] for key, rows in buckets.items()}


CORRIDORS = [
    ("Караганда, Балхаш, Мойынты, Шу, Алматы", ["Караганда", "Балхаш", "Мойынты", "Шу", "Алматы"]),
    ("Алматы, Достык", ["Алматы", "Достык"]),
    ("Алматы, Хоргос", ["Алматы", "Хоргос"]),
    ("Жезказган, Бейнеу", ["Жезказган", "Бейнеу"]),
    ("Шалкар, Макат", ["Шалкар", "Макат"]),
    ("Астана, Петропавловск", ["Астана", "Петропавловск"]),
    ("Павлодар, Экибастуз", ["Павлодар", "Экибастуз"]),
]

# Stable OSM place ids from the cited Geofabrik export.  Astana is absent from
# that point layer, so its already sourced cities.json coordinate is used.
ANCHOR_PLACE_IDS = {
    "Караганда": "240865457", "Балхаш": "244017974", "Мойынты": "254316151",
    "Шу": "240505390", "Алматы": "26544289", "Достык": "243508453",
    "Хоргос": "411935261", "Жезказган": "271203690", "Бейнеу": "253983700",
    "Шалкар": "271147978", "Макат": "253725107", "Петропавловск": "1457457600",
    "Павлодар": "240872918", "Экибастуз": "537561303",
}


def _centre(grid, cell):
    return grid.center(*grid.col_row(cell))


def anchor_points(source, cities, proj):
    places = {p["id"]: p for p in source["places"]}
    anchors = {}
    for name, osm_id in ANCHOR_PLACE_IDS.items():
        place = places.get(osm_id)
        if not place:
            raise ValueError(f"rail validation anchor {name}: OSM place {osm_id} missing")
        anchors[name] = proj(place["lon"], place["lat"])
    astana = next((c for c in cities if c.get("name") == "Астана"), None)
    if not astana or not all(isinstance(astana.get(k), (int, float)) for k in ("x", "y")):
        raise ValueError("rail validation anchor Астана missing from cities.json")
    anchors["Астана"] = (astana["x"], astana["y"])
    return anchors


def corridor_components(grid, rail, anchors):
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
    component_cells = defaultdict(list)
    for cell, group in component.items():
        component_cells[group].append(cell)

    def component_gap(a, b):
        if a == b:
            return 0.0
        return min(math.dist(_centre(grid, u), _centre(grid, v))
                   for u in component_cells[a] for v in component_cells[b])

    hits = {}
    for corridor, names in CORRIDORS:
        chosen = []
        for name in names:
            x, y = anchors[name]
            near = min(graph, key=lambda c: math.hypot(_centre(grid, c)[0]-x, _centre(grid, c)[1]-y)) if graph else -1
            chosen.append({"name": name, "cell": near, "distance_km": round(math.hypot(_centre(grid, near)[0]-x, _centre(grid, near)[1]-y), 1) if near >= 0 else None,
                           "component": component.get(near)})
        gaps = [round(component_gap(a["component"], b["component"]), 1)
                if a["component"] is not None and b["component"] is not None else None
                for a, b in zip(chosen, chosen[1:])]
        max_gap = max((gap for gap in gaps if gap is not None), default=None)
        hits[corridor] = {"anchors": chosen, "gaps_km": gaps, "max_gap_km": max_gap,
                          "connected": max_gap is not None and max_gap <= 5}
    return hits


def build():
    world = load_interim("_world")
    grid = HexGrid(**world["grid"]); proj = MapProjection(**world["projection"])
    boundaries = load_interim("kz_boundaries")
    boundary_index = ShapeIndex([
        Shape([[proj(lon, lat) for lon, lat in ring] for ring in state["rings"]])
        for state in boundaries["states"]
    ], cell_km=100)
    inside = lambda x, y: boundary_index.locate(x, y) >= 0
    source_payload = load_interim_payload("kz_osm_places")
    source = source_payload["data"]
    source_vintage = source_payload.get("vintage") or "OpenStreetMap Geofabrik"
    network = build_network(grid, proj, world["owner"], source["transport"], inside)
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    validation = corridor_components(grid, network["rail"], anchor_points(source, cities, proj))
    doc = {"version": 1, "country": "kz", "vintage": {"roads": source_vintage, "rail": source_vintage, "ports": "Нет данных", "airports": "Нет данных"},
           "sources": ["kz_osm_places"], "rules": RULES, "road_classes": ROAD_CLASSES, "rail_tiers": RAIL_TIERS, "hubs": {},
           **network, "ports": [], "airports": [], "network_validation": {"max_gap_km": 5, "corridors": validation}}
    write_web("infrastructure.json", doc)
    print(f"    OSM transport: {len(network['roads'])} road links, {len(network['rail'])} rail links")


def check(web_dir: Path):
    path = Path(web_dir) / "infrastructure.json"
    if not path.exists():
        return [("NOTE", "infrastructure.json не построен")]
    try:
        doc = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        return [("FAIL", f"infrastructure.json не читается: {exc}")]
    if not isinstance(doc, dict):
        return [("FAIL", "infrastructure.json: верхний уровень должен быть объектом")]
    if doc.get("country") != "kz":
        return [("NOTE", "infrastructure.json: не казахстанский вариант")]

    problems = []
    required = {"version", "country", "vintage", "sources", "rules", "road_classes", "rail_tiers",
                "hubs", "roads", "rail", "ports", "airports", "network_validation"}
    missing = sorted(required - set(doc))
    if missing:
        problems.append(f"нет полей {missing}")
    if doc.get("version") != 1:
        problems.append("version должен быть 1")
    if doc.get("sources") != ["kz_osm_places"]:
        problems.append("источник дорог и железных дорог должен быть kz_osm_places")
    vintage = doc.get("vintage")
    if not isinstance(vintage, dict) or not all(isinstance(vintage.get(k), str) and vintage[k]
                                                for k in ("roads", "rail", "ports", "airports")):
        problems.append("vintage должен содержать непустые строки roads, rail, ports, airports")
    if doc.get("road_classes") != ROAD_CLASSES or doc.get("rail_tiers") != RAIL_TIERS:
        problems.append("таблицы классов дорог или железных дорог не совпадают с контрактом")
    if doc.get("ports") != [] or doc.get("airports") != [] or doc.get("hubs") != {}:
        problems.append("порты, аэропорты и hubs должны оставаться пустыми без источника трафика")
    rules = doc.get("rules")
    if not isinstance(rules, dict) or set(RULES) - set(rules):
        problems.append("не опубликованы все правила отбора")

    validation = doc.get("network_validation")
    corridors = validation.get("corridors") if isinstance(validation, dict) else None
    expected = {name for name, _anchors in CORRIDORS}
    if not isinstance(corridors, dict) or set(corridors) != expected:
        problems.append("network_validation должен содержать ровно семь опубликованных коридоров")
    elif validation.get("max_gap_km") != 5:
        problems.append("порог разрыва железнодорожного коридора должен быть 5 км")
    else:
        for name, anchor_names in CORRIDORS:
            row = corridors[name]
            anchors = row.get("anchors") if isinstance(row, dict) else None
            if not isinstance(anchors, list) or [x.get("name") for x in anchors if isinstance(x, dict)] != anchor_names:
                problems.append(f"{name}: неверный список контрольных пунктов")
                continue
            gaps = row.get("gaps_km")
            if not isinstance(gaps, list) or len(gaps) != len(anchor_names) - 1:
                problems.append(f"{name}: неверное число разрывов")
            if row.get("connected") is not True or not isinstance(row.get("max_gap_km"), (int, float)) or row["max_gap_km"] > 5:
                problems.append(f"{name}: коридор не связан в пределах 5 км")

    if problems:
        return [("FAIL", f"infrastructure.json: {message}") for message in problems[:10]]
    return [("PASS", f"infrastructure.json KZ: {len(doc['roads'])} связей дорог, {len(doc['rail'])} связей железных дорог, provenance заполнен")]
