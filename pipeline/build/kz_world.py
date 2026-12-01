"""Kazakhstan world grid: ownership, water, relief, WorldCover and major rivers."""

from __future__ import annotations

import math
from collections import Counter

from ..core.country import get
from ..core.geo import MapProjection, Shape, ShapeIndex
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, save_interim, write_web
from ..core.kz_regions import short_region_name

REQUIRES = ["kz_boundaries", "kz_natural_earth", "kz_etopo", "kz_worldcover", "kz_osm_places"]
PRODUCES = ["_kz_world"]

WATER, FOREIGN = -1, -2
LAND, OCEAN, COAST, LAKE = range(4)
FLAT, HILLS, MOUNTAINS, PEAKS = range(4)

WATER_TABLE = [
    {"id": LAND, "name": "Суша", "rule": "Большинство из семи точек гекса находится в границах региона или соседней страны."},
    {"id": OCEAN, "name": "Море", "color": "#1b4266", "rule": "Каспийское море глубже 200 м и не у берега."},
    {"id": COAST, "name": "Побережье", "color": "#2d6d97", "rule": "Каспийское море рядом с сушей или глубиной до 200 м."},
    {"id": LAKE, "name": "Озеро", "color": "#3a80b0", "rule": "Не менее 35% точек площади гекса находится в контуре OSM."},
]
RELIEF_TABLE = [
    {"id": FLAT, "name": "Равнина", "rule": "Стандартное отклонение высоты менее 32 м."},
    {"id": HILLS, "name": "Холмы", "rule": "Стандартное отклонение высоты от 32 м."},
    {"id": MOUNTAINS, "name": "Горы", "rule": "Отклонение от 110 м, средняя высота от 1800 м или вершина от 2700 м."},
    {"id": PEAKS, "name": "Высокогорье", "rule": "Средняя высота от 2600 м или вершина от 3800 м при средней высоте от 1700 м."},
]

# Contract ids stay identical to usaciv. WorldCover has one tree class and no separate pasture class.
COVER = [
    {"id": 0, "key": "none", "name": "Нет класса", "rule": "Вода, соседняя страна или нет данных WorldCover."},
    {"id": 1, "key": "forest_deciduous", "name": "Лиственный лес", "color": "#4f7a35", "nlcd": [], "worldcover": [], "rule": "WorldCover не разделяет типы леса, поэтому класс не назначается."},
    {"id": 2, "key": "forest_evergreen", "name": "Хвойный лес", "color": "#2f5a3a", "nlcd": [], "worldcover": [], "rule": "WorldCover не разделяет типы леса, поэтому класс не назначается."},
    {"id": 3, "key": "forest_mixed", "name": "Лес", "color": "#43703f", "nlcd": [10], "worldcover": [10], "rule": "WorldCover 10, древесный покров. Тип леса не определён."},
    {"id": 4, "key": "scrub", "name": "Кустарник", "color": "#c9b07a", "nlcd": [20], "worldcover": [20], "rule": "WorldCover 20, кустарник."},
    {"id": 5, "key": "grassland", "name": "Травяной покров", "color": "#a9b35a", "nlcd": [30, 100], "worldcover": [30, 100], "rule": "WorldCover 30 или 100, травяной либо мохово-лишайниковый покров."},
    {"id": 6, "key": "pasture", "name": "Пастбище", "color": "#8fb04e", "nlcd": [], "worldcover": [], "rule": "WorldCover не выделяет пастбища отдельно, поэтому класс не назначается."},
    {"id": 7, "key": "cropland", "name": "Пашня", "color": "#c2b84e", "nlcd": [40], "worldcover": [40], "rule": "WorldCover 40, пашня."},
    {"id": 8, "key": "wetland", "name": "Водно-болотные земли", "color": "#4f8a6e", "nlcd": [90, 95], "worldcover": [90, 95], "rule": "WorldCover 90 или 95."},
    {"id": 9, "key": "urban", "name": "Застройка", "color": "#8a8378", "nlcd": [50], "worldcover": [50], "rule": "Застройка занимает не менее 5% наземных точек гекса, около 20 км² для сетки радиусом 12,5 км."},
    {"id": 10, "key": "barren", "name": "Открытый грунт", "color": "#bfae95", "nlcd": [60], "worldcover": [60], "rule": "WorldCover 60, редкая растительность или открытый грунт. Класс показывается от 20% наземных точек гекса."},
    {"id": 11, "key": "ice", "name": "Снег и лёд", "color": "#e8eef2", "nlcd": [70], "worldcover": [70], "rule": "WorldCover 70, снег или лёд."},
]
CLASS_TO_COVER = {10: 3, 20: 4, 30: 5, 100: 5, 40: 7, 90: 8, 95: 8, 50: 9, 60: 10, 70: 11}
PCT_CLASSES = {"forest": (10,), "crop": (40,), "pasture": (), "grass": (30, 100), "shrub": (20,),
               "wetland": (90, 95), "developed": (50,)}
BARE_VISIBILITY_PCT = 20
URBAN_VISIBILITY_PCT = 5
FIELD_CROP_THRESHOLD_PCT = 10
LAKE_WATER_SHARE = 0.35
LAKE_WATER_SHARE_BY_NAME = {}
LAKE_SIMPLIFY_KM = 0.5
NEIGHBOUR_SIMPLIFY_KM = 2.0
NEIGHBOUR_MARGIN_KM = 450.0
LAND_MIN_ALT_M = -50
RELIEF_THRESHOLDS = {
    "hills_std_m": 32,
    "mountains_std_m": 110,
    "mountains_mean_m": 1800,
    "mountains_high_m": 2700,
    "peaks_mean_m": 2600,
    "peaks_high_m": 3800,
    "peaks_high_min_mean_m": 1700,
    "valley_min_samples": 12,
    "valley_lower_share": 0.60,
    "valley_max_m": 500,
    "valley_range_m": 70,
}
NEIGHBOUR_IDS = {
    "Russia": "russia", "China": "china", "Kyrgyzstan": "kyrgyzstan",
    "Uzbekistan": "uzbekistan", "Turkmenistan": "turkmenistan",
    "Azerbaijan": "azerbaijan", "Iran": "iran",
}


def majority(values, centre=None):
    if not values: return None
    counts = Counter(values); best = max(counts.values()); tied = {v for v, n in counts.items() if n == best}
    return centre if centre in tied else next(v for v in values if v in tied)


def relief_class(mean, std, high=None):
    """Relief for a 12.5 km cell, calibrated from the denser ETOPO1 sample.

    ``high`` keeps a high summit visible when its cell also contains a broad
    valley.  Standard deviation still drives the ordinary hill and mountain
    classes, as in usaciv.
    """
    high = mean if high is None else high
    t = RELIEF_THRESHOLDS
    if mean >= t["peaks_mean_m"] or (high >= t["peaks_high_m"] and mean >= t["peaks_high_min_mean_m"]): return PEAKS
    if std >= t["mountains_std_m"] or mean >= t["mountains_mean_m"] or high >= t["mountains_high_m"]: return MOUNTAINS
    if std >= t["hills_std_m"]: return HILLS
    return FLAT


def is_valley_floor(samples):
    """Ease low, flat valley floors whose edge happens to touch a range."""
    t = RELIEF_THRESHOLDS
    if len(samples) < t["valley_min_samples"]:
        return False
    values = sorted(samples)
    low = values[:max(6, int(len(values) * t["valley_lower_share"]))]
    return low[-1] < t["valley_max_m"] and low[-1] - low[0] < t["valley_range_m"]


def hex_lattice(radius, step=1.0):
    """Regular sample points inside a pointy-top hex, in map kilometres."""
    extent = math.ceil(radius / step)
    values = (k * step for k in range(-extent, extent + 1))
    axis = list(values)
    return [(x, y) for y in axis for x in axis
            if abs(x) <= math.sqrt(3) * radius / 2
            and abs(y) + abs(x) / math.sqrt(3) <= radius]


def clip_segment(p, q, w, h):
    (x0, y0), (x1, y1) = p, q; dx, dy = x1 - x0, y1 - y0; a, b = 0.0, 1.0
    for pk, qk in ((-dx, x0), (dx, w - x0), (-dy, y0), (dy, h - y0)):
        if pk == 0:
            if qk < 0: return None
            continue
        t = qk / pk
        if pk < 0: a = max(a, t)
        else: b = min(b, t)
        if a > b: return None
    return (x0 + a * dx, y0 + a * dy), (x0 + b * dx, y0 + b * dy)


def _simplify_open(points, tolerance):
    """Douglas Peucker for an open projected line."""
    if len(points) <= 2:
        return points[:]
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        x0, y0 = points[a]; x1, y1 = points[b]
        dx, dy = x1 - x0, y1 - y0
        norm = math.hypot(dx, dy)
        best, at = -1.0, -1
        for i in range(a + 1, b):
            x, y = points[i]
            distance = (abs(dy * (x - x0) - dx * (y - y0)) / norm
                        if norm else math.hypot(x - x0, y - y0))
            if distance > best:
                best, at = distance, i
        if at >= 0 and best > tolerance:
            keep[at] = True
            stack.extend(((a, at), (at, b)))
    return [point for point, retain in zip(points, keep) if retain]


def simplify_ring(points, tolerance=LAKE_SIMPLIFY_KM):
    """Simplify a closed projected ring without collapsing it through its shared endpoint."""
    points = points[:-1] if len(points) > 1 and points[0] == points[-1] else points[:]
    if len(points) < 4:
        return points + points[:1]
    split = max(range(1, len(points)), key=lambda i: math.dist(points[0], points[i]))
    first = _simplify_open(points[:split + 1], tolerance)
    second = _simplify_open(points[split:] + [points[0]], tolerance)
    ring = first + second[1:]
    return ring if ring[-1] == ring[0] else ring + [ring[0]]


def water_metric(meta, probe):
    """Area-weighted centroid, equal-area surface and geographic extent."""
    area2 = cx = cy = 0.0
    points = [point for ring in meta["rings"] for point in ring]
    for ring in meta["rings"]:
        projected = [probe(lon, lat) for lon, lat in ring]
        for (x0, y0), (x1, y1) in zip(projected, projected[1:] + projected[:1]):
            cross = x0 * y1 - x1 * y0
            area2 += cross
            cx += (x0 + x1) * cross
            cy += (y0 + y1) * cross
    if not points or abs(area2) < 1e-9:
        raise ValueError(f"empty water geometry: {meta['source_name']}")
    lon, lat = probe.inverse(cx / (3 * area2), cy / (3 * area2))
    lons, lats = zip(*points)
    return {
        "source_name": meta["source_name"], "osm_id": str(meta["osm_id"]),
        "centroid": [round(lon, 4), round(lat, 4)],
        "extent": [round(min(lons), 4), round(min(lats), 4), round(max(lons), 4), round(max(lats), 4)],
        "area_km2": round(abs(area2) / 2),
    }


def build():
    country = get("kz"); bounds = load_interim("kz_boundaries"); ne = load_interim("kz_natural_earth")
    osm = load_interim("kz_osm_places")
    etopo = load_interim("kz_etopo"); wc = load_interim("kz_worldcover")
    states, counties = bounds["states"], bounds["counties"]
    probe = MapProjection(0, 0, 0, **country.projection)
    projected = [probe._albers(lon, lat) for s in states for ring in s["rings"] for lon, lat in ring]
    xs, ys = zip(*projected)
    # The home view needs enough real geography to show the five land neighbours
    # and Azerbaijan and Iran across the Caspian.  The old 200 km frame clipped
    # the latter two and reduced the land neighbours to a narrow fog strip.
    margin = NEIGHBOUR_MARGIN_KM
    # Expand the frame without changing the phase of the established odd-r
    # grid.  Fourteen whole row steps and twelve whole column steps keep every
    # old point in the same relative hex while leaving at least 437 km on each
    # side for neighbouring countries.
    old_margin = country.margin_km
    row_shift = round((margin - old_margin) / (1.5 * country.hex_radius_km))
    if row_shift % 2:
        row_shift += 1
    col_shift = round((margin - old_margin) / (math.sqrt(3) * country.hex_radius_km))
    x_margin = old_margin + col_shift * math.sqrt(3) * country.hex_radius_km
    y_margin = old_margin + row_shift * 1.5 * country.hex_radius_km
    proj = MapProjection(min(xs) - (x_margin - margin), max(ys) + (y_margin - margin), margin,
                         **country.projection)
    width = max(xs) - min(xs) + 2 * margin; height = max(ys) - min(ys) + 2 * margin
    grid = HexGrid.covering(width, height, country.hex_radius_km)
    print(f"    grid {grid.cols}×{grid.rows} = {grid.size} hexes of {grid.radius:g} km")

    def shape(rings): return Shape([[proj(lon, lat) for lon, lat in r] for r in rings])
    state_idx = ShapeIndex([shape(s["rings"]) for s in states])
    county_idx = ShapeIndex([shape(c["rings"]) for c in counties], cell_km=60)
    neighbour_source = [c for c in ne["countries"] if c["name"] in NEIGHBOUR_IDS]
    foreign_idx = ShapeIndex([shape(c["rings"]) for c in neighbour_source], cell_km=200)
    # OSM shorelines are far denser than the one-kilometre raster lattice. Simplify
    # once in map kilometres before both point-in-polygon work and browser output.
    lake_shapes = []
    for meta in osm["water"]:
        if not meta.get("render"):
            continue
        projected_rings = [simplify_ring([proj(lon, lat) for lon, lat in ring]) for ring in meta["rings"]]
        lake_shapes.append((meta, Shape(projected_rings), projected_rings))
    water_metrics = [water_metric(meta, probe._albers) for meta in osm["water"]]

    offsets = [(0.0, 0.0)] + [(0.6 * grid.radius * math.cos(math.radians(60 * k - 30)),
                                0.6 * grid.radius * math.sin(math.radians(60 * k - 30))) for k in range(6)]
    owner, water = [WATER] * grid.size, [OCEAN] * grid.size
    foreign_country = [-1] * grid.size
    county, county_samples = [-1] * grid.size, [[] for _ in range(grid.size)]
    for i in range(grid.size):
        cx, cy = grid.center(*grid.col_row(i)); kinds = []
        foreign_samples = []
        for dx, dy in offsets:
            x, y = cx + dx, cy + dy
            if (s := state_idx.locate(x, y)) >= 0: kinds.append(s)
            elif (f := foreign_idx.locate(x, y)) >= 0:
                kinds.append(FOREIGN); foreign_samples.append(f)
            else: kinds.append("sea")
        land = [v for v in kinds if isinstance(v, int)]
        if len(land) >= 4:
            kz = [v for v in land if v >= 0]; owner[i] = majority(kz, kinds[0]) if len(kz) >= len(land) / 2 else FOREIGN
            water[i] = LAND
            if owner[i] == FOREIGN:
                foreign_country[i] = majority(foreign_samples)
        if owner[i] >= 0:
            smp = [county_idx.locate(cx + dx, cy + dy) for dx, dy in offsets]; county_samples[i] = smp
            valid = [v for v in smp if v >= 0]; county[i] = majority(valid, smp[0]) if valid else -1

    # Guarantee one cell at the
    # nearest point to the published polygon centre so all 20 first-level units remain selectable.
    claimed = set(owner)
    for s, meta in enumerate(states):
        if s in claimed: continue
        pts = [proj(lon, lat) for ring in meta["rings"] for lon, lat in ring]
        tx = (min(x for x, _ in pts) + max(x for x, _ in pts)) / 2
        ty = (min(y for _, y in pts) + max(y for _, y in pts)) / 2
        cell = min(range(grid.size), key=lambda i: math.dist(grid.center(*grid.col_row(i)), (tx, ty)))
        owner[cell], water[cell] = s, LAND
        cx, cy = grid.center(*grid.col_row(cell)); smp = [county_idx.locate(cx + dx, cy + dy) for dx, dy in offsets]
        county_samples[cell] = smp; valid = [v for v in smp if v >= 0]; county[cell] = majority(valid, smp[0]) if valid else -1
        claimed.add(s)

    # The OSM vector is authoritative for the visible shoreline. Raster classification is deliberately stricter:
    # every lake cell needs 35% sampled coverage. The vector shoreline remains authoritative for display.
    lake_lattice = hex_lattice(grid.radius)
    lake_cells = {}
    for meta, lake_shape, _projected_rings in lake_shapes:
        selected = []
        water_share = LAKE_WATER_SHARE_BY_NAME.get(meta["source_name"], LAKE_WATER_SHARE)
        x0, y0, x1, y1 = lake_shape.bbox
        for i in range(grid.size):
            cx, cy = grid.center(*grid.col_row(i))
            if cx + grid.radius < x0 or cx - grid.radius > x1 or cy + grid.radius < y0 or cy - grid.radius > y1:
                continue
            overlap = sum(lake_shape.contains(cx + dx, cy + dy) for dx, dy in lake_lattice)
            if overlap >= math.ceil(water_share * len(lake_lattice)):
                owner[i], county[i], county_samples[i], water[i] = WATER, -1, [], LAKE
                selected.append(i)
        lake_cells[meta["source_name"]] = selected
    print("    lake hexes: " + ", ".join(f"{name} {len(cells)}" for name, cells in lake_cells.items()))
    metrics_by_name = {row["source_name"]: row for row in water_metrics}
    for name, cells in lake_cells.items():
        centres = [proj.inverse(*grid.center(*grid.col_row(cell))) for cell in cells]
        metrics_by_name[name]["water_hexes"] = len(cells)
        metrics_by_name[name]["water_hex_extent"] = ([round(min(p[0] for p in centres), 4), round(min(p[1] for p in centres), 4),
                                                        round(max(p[0] for p in centres), 4), round(max(p[1] for p in centres), 4)]
                                                       if centres else None)

    stats = [[0, 0.0, 0.0] for _ in range(grid.size)]
    land_stats = [[0, 0.0, 0.0] for _ in range(grid.size)]
    land_samples = [[] for _ in range(grid.size)]
    below = [[0, 0.0] for _ in range(grid.size)]
    for lat, lon, alt in zip(etopo["lat"], etopo["lon"], etopo["alt"]):
        i = grid.cell_at(*proj(lon, lat))
        if i < 0: continue
        n, s, ss = stats[i]; stats[i] = [n + 1, s + alt, ss + alt * alt]
        if alt >= LAND_MIN_ALT_M:
            n, s, ss = land_stats[i]; land_stats[i] = [n + 1, s + alt, ss + alt * alt]
            land_samples[i].append(alt)
        if alt < 0: below[i][0] += 1; below[i][1] += alt
    elev, elev_max, relief = [0] * grid.size, [0] * grid.size, [0] * grid.size
    valley_floors = 0
    for i, (n, s, ss) in enumerate(stats):
        if not n:
            if water[i] != LAND: elev[i] = -4000
            continue
        if water[i] == LAND:
            ln, ls, lss = land_stats[i]
            if ln:
                mean = ls / ln; std = math.sqrt(max(0, lss / ln - mean * mean))
            else:
                mean = max(0, s / n); std = math.sqrt(max(0, ss / n - (s / n) ** 2))
            high = max(land_samples[i], default=mean)
            elev[i] = round(max(0, mean)); elev_max[i] = max(0, round(high))
            relief[i] = relief_class(elev[i], std, elev_max[i])
            if relief[i] in (HILLS, MOUNTAINS) and is_valley_floor(land_samples[i]):
                relief[i] -= 1; valley_floors += 1
        else:
            mean = s / n
            elev[i] = round(below[i][1] / below[i][0]) if below[i][0] else min(0, round(mean))
    print(f"    {valley_floors} low valley-floor hexes eased one relief class")
    for i in range(grid.size):
        if water[i] == OCEAN and (elev[i] > -200 or any(water[j] == LAND for j in grid.neighbours(i))): water[i] = COAST

    cover, pct = [0] * grid.size, {k: [0] * grid.size for k in PCT_CLASSES}
    west, south, east, north = wc["bbox"]; rows = wc["rows"]; wh, ww = wc["height"], wc["width"]
    # One-kilometre sampling over the actual pointy-top hex, matching the WMS resolution. The old 2 km
    # circumscribed-circle lattice both sampled outside the hex and hid mixed sparse-ground cells.
    lattice = hex_lattice(grid.radius)
    for i in range(grid.size):
        if owner[i] < 0: continue
        cx, cy = grid.center(*grid.col_row(i)); counts = Counter()
        for ox, oy in lattice:
            lon, lat = proj.inverse(cx + ox, cy + oy)
            col = int((lon - west) / (east - west) * ww); row = int((north - lat) / (north - south) * wh)
            if 0 <= col < ww and 0 <= row < wh and rows[row][col] not in (0, 80): counts[rows[row][col]] += 1
        total = sum(counts.values())
        if not total: continue
        developed = round(100 * counts[50] / total)
        dominant = max(counts, key=counts.get)
        # A hex can contain extensive bare or sparse ground without class 60 being the plurality. Keep that
        # official class visible when it covers at least a fifth of the cell; pct values still retain exact shares.
        cover[i] = (9 if developed >= URBAN_VISIBILITY_PCT else 10 if 100 * counts[60] / total >= BARE_VISIBILITY_PCT
                    else CLASS_TO_COVER.get(dominant, 0))
        for key, classes in PCT_CLASSES.items(): pct[key][i] = round(100 * sum(counts[c] for c in classes) / total)
    print(f"    {len(lattice)} WorldCover points per Kazakhstan land hex")

    rivers = []
    river_rank = {"Иртыш": 3, "Сырдарья": 3, "Или": 4, "Урал": 3, "Ишим": 4, "Тобол": 5, "Чу": 5}
    for rv in osm["rivers"]:
        flat = []
        for a, b in zip(rv["line"], rv["line"][1:]):
            seg = clip_segment(proj(*a), proj(*b), width, height)
            if seg:
                if not flat: flat.extend(seg[0])
                flat.extend(seg[1])
        if len(flat) >= 4:
            rivers.append({"name": rv["name"], "rank": river_rank[rv["name"]],
                           "pts": [round(v, 1) for v in flat]})

    lakes = []
    for meta, lake_shape, projected_rings in lake_shapes:
        rings = []
        for ring in projected_rings:
            if len(ring) >= 4:
                rings.append([round(value, 1) for point in ring for value in point])
        lakes.append({"name": meta["name_ru"], "source_name": meta["source_name"], "source_id": f"osm-{meta['osm_id']}",
                      "rings": rings, "hexes": len(lake_cells[meta["source_name"]]),
                      "water_share": LAKE_WATER_SHARE_BY_NAME.get(meta["source_name"], LAKE_WATER_SHARE),
                      "sample_points": len(lake_lattice)})

    neighbours = []
    for source in neighbour_source:
        rings = []
        for ring in source["rings"]:
            projected_ring = simplify_ring([proj(lon, lat) for lon, lat in ring], NEIGHBOUR_SIMPLIFY_KM)
            if len(projected_ring) >= 4:
                rings.append([round(value, 1) for point in projected_ring for value in point])
        neighbours.append({"id": NEIGHBOUR_IDS[source["name"]], "source_name": source["name"], "rings": rings})

    thresholds = {
        "relief": RELIEF_THRESHOLDS,
        "lake": {"water_share": LAKE_WATER_SHARE, "sample_spacing_km": 1.0,
                 "simplify_km": LAKE_SIMPLIFY_KM},
        "cover": {"urban_min_pct": URBAN_VISIBILITY_PCT,
                  "barren_min_pct": BARE_VISIBILITY_PCT},
        "field_texture": {"crop_min_pct": FIELD_CROP_THRESHOLD_PCT,
                          "share_step_pct": 10},
    }
    tables = {"water": WATER_TABLE, "relief": RELIEF_TABLE, "cover": COVER,
              "lakes": [{"name": meta["name_ru"], "source_name": meta["source_name"],
                         "source_id": f"osm-{meta['osm_id']}", "hexes": len(lake_cells[meta["source_name"]])}
                        for meta, _, _ in lake_shapes],
              "notes": {"water": "Каспий считается морем. Озёра и водохранилища взяты из OSM, части Арала показаны раздельно.",
                        "relief": "ETOPO1, выборка около 3,7 км; высотный ряд и дисперсия внутри гекса.",
                        "cover": ("ESA WorldCover 2021 v200, RGB WMS около 1 км, CC BY 4.0. "
                                  "Застройка показывается от 5%, класс 60 от 20% площади гекса, остальные классы по преобладанию."),
                        "thresholds": thresholds}}
    public_states = [{"fips": s["fips"], "abbr": s["abbr"], "name": short_region_name(s["name"])} for s in states]
    public_counties = [{
        "geoid": c["geoid"],
        # The canonical map label is the published Kazakh name. Keep all
        # published languages so the browser never has to transliterate it.
        "name": c.get("name_kk") or c["name"],
        "name_ru": c["name"],
        "name_kk": c.get("name_kk") or None,
        "name_en": c.get("name_en") or None,
    } for c in counties]
    out = {"version": 2, "grid": grid.to_dict(), "projection": proj.to_dict(),
           "width": round(width, 1), "height": round(height, 1),
           "margin": margin, "owner": owner, "foreign_country": foreign_country, "county": county, "elev": elev, "elev_max": elev_max,
           "water": water, "relief": relief, "cover": cover, "pct": pct, "tables": tables,
           "states": public_states, "counties": public_counties, "neighbours": neighbours, "rivers": rivers, "lakes": lakes,
           "geo_validation": {"water": water_metrics}}
    write_web("world.json", out)
    interim = {"grid": grid.to_dict(), "projection": proj.to_dict(), "owner": owner, "county": county,
               "county_samples": county_samples, "states": [s["fips"] for s in states],
               "counties": [c["geoid"] for c in counties], "water": water, "cover": cover, "pct": pct}
    save_interim("_kz_world", interim)
    save_interim("_world", interim)


def check(web_dir):
    import json
    from ..core.geo_validation import validate_geography, validate_world_geography_contract
    p = web_dir / "world.json"
    if not p.exists(): return [("NOTE", "world.json отсутствует")]
    w = json.loads(p.read_text()); land = sum(o >= 0 for o in w.get("owner", [])); foreign = sum(o == -2 for o in w.get("owner", []))
    if not w.get("states") or not all(str(s.get("abbr", "")).startswith("KZ-") for s in w["states"]):
        return [("NOTE", "kz_world: набор не относится к Казахстану")]
    rows = [("PASS" if len(w.get("states", [])) == 20 else "FAIL", f"регионы: {len(w.get('states', []))} из 20"),
            ("PASS" if land else "FAIL", f"гексы Казахстана: {land}; соседние страны: {foreign}")]
    bad_names = [s.get("name") for s in w.get("states", [])
                 if not s.get("name") or str(s.get("name")).startswith("KZ-")]
    rows.append(("FAIL" if bad_names else "PASS", "все 20 подписей регионов заполнены" if not bad_names
                 else f"пустые подписи: {', '.join(map(str, bad_names))}"))
    district_names = w.get("counties", [])
    missing_languages = [row.get("geoid") for row in district_names
                         if not row.get("name_kk") or not row.get("name_en")]
    rows.append(("FAIL" if missing_languages else "PASS",
                 f"районы: казахские и английские издательские названия у {len(district_names)} из {len(district_names)}"
                 if not missing_languages else f"районы без name_kk или name_en: {', '.join(map(str, missing_languages[:8]))}"))
    lake_counts = {lake.get("source_name"): lake.get("hexes", 0) for lake in w.get("tables", {}).get("lakes", [])}
    balkhash = lake_counts.get("Lake Balkhash", 0)
    aral = sum(lake_counts.get(name, 0) for name in ("North Aral Sea", "West Aral Sea", "East Aral Sea"))
    vector_lakes = {lake.get("source_name"): lake for lake in w.get("lakes", [])}
    balkhash_rings = vector_lakes.get("Lake Balkhash", {}).get("rings", [])
    horizontal_travel = max((sum(abs(ring[i + 2] - ring[i]) for i in range(0, len(ring) - 2, 2)) / 2
                             for ring in balkhash_rings), default=0)
    rows.append(("PASS" if balkhash > 10 and aral > 2 and horizontal_travel >= 550 else "FAIL",
                 f"водные гексы по контурам: Балхаш {balkhash}; Арал {aral}"))
    rows.append(("PASS" if horizontal_travel >= 550 else "FAIL",
                 f"горизонтальный ход контура Балхаша: {horizontal_travel:.0f} км"))
    cities_path = web_dir / "cities.json"
    if cities_path.exists():
        water_rows, river_rows = validate_geography(w, json.loads(cities_path.read_text()))
        failed_water = [row["name"] for row in water_rows if not row["pass"]]
        failed_rivers = [f"{row['name']} ({row['distance_km']:.1f} км)" for row in river_rows if not row["pass"]]
        rows.append(("FAIL" if failed_water else "PASS", "геометрия 10 водоёмов в допуске 10%" if not failed_water
                     else f"геометрия вне допуска: {', '.join(failed_water)}"))
        rows.append(("FAIL" if failed_rivers else "PASS", "7 рек проходят не далее 10 км от контрольных городов"
                     if not failed_rivers else f"реки вне допуска: {', '.join(failed_rivers)}"))
    missing = [s["name"] for i, s in enumerate(w.get("states", [])) if i not in set(w.get("owner", []))]
    rows.append(("FAIL" if missing else "PASS", "все регионы владеют гексами" if not missing else f"нет гексов: {', '.join(missing)}"))
    by_fips = {state.get("fips"): i for i, state in enumerate(w.get("states", []))}
    mountain_shares = {}
    for fips in ("19", "33", "63", "23"):
        cells = [i for i, owner in enumerate(w.get("owner", [])) if owner == by_fips.get(fips)]
        mountain_shares[fips] = (sum(w["relief"][i] >= MOUNTAINS for i in cells) / len(cells)) if cells else 0
    mountain_ok = (all(mountain_shares[fips] > 0.18 for fips in ("19", "33", "63"))
                   and mountain_shares["23"] < 0.02)
    rows.append(("PASS" if mountain_ok else "FAIL",
                 "доля горных гексов: " + ", ".join(
                     f"{fips} {mountain_shares[fips]:.1%}" for fips in ("19", "33", "63", "23"))))
    expected_neighbours = set(NEIGHBOUR_IDS.values())
    actual_neighbours = {row.get("id") for row in w.get("neighbours", [])}
    rows.append(("PASS" if actual_neighbours == expected_neighbours else "FAIL",
                 f"соседи Natural Earth: {len(actual_neighbours)} из {len(expected_neighbours)}"))
    contract_errors = validate_world_geography_contract(w)
    rows.append(("FAIL" if contract_errors else "PASS", "контракт воды, рельефа и покрова согласован"
                 if not contract_errors else f"ошибки контракта мира: {'; '.join(contract_errors[:4])}"))
    return rows
