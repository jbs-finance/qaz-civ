"""Kazakhstan phase 4 outputs which can be built from the approved open sources.

Natural Earth supplies map-scale roads and railways and the published point for
Baikonur.  The source research did not find a current, machine-readable,
commercially reusable release for resource capacities, airport traffic or port
throughput.  Those collections therefore stay empty instead of being guessed.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web
from .infrastructure import links_of, sample_cells


ROAD_MAX_RANK = 6
ROAD_PRIMARY_MAX_RANK = 4
RAIL_MAX_RANK = 8
RAIL_MAIN_MAX_RANK = 6

ROAD_CLASSES = [
    {"id": "primary", "name": "Основная дорога"},
    {"id": "major", "name": "Крупная дорога"},
]
RAIL_TIERS = [
    {"id": "main", "name": "Основная линия"},
    {"id": "secondary", "name": "Второстепенная линия"},
]

RULES = {
    "roads": "Дороги Natural Earth 1:10m с рангом масштаба не выше 6. Основной класс: ранг не выше 4, "
             "либо тип Major Highway, либо признак expressway. Линии выборочно отражают сеть и не являются статистикой.",
    "rail": "Железные дороги Natural Earth 1:10m с рангом масштаба не выше 8. Основная линия: ранг не выше 6. "
            "Линии выборочно отражают сеть и не содержат данных о владельце или движении.",
    "ports": "Нет данных: не найден свежий машиночитаемый грузооборот с подтверждённой открытой лицензией. "
             "Проектная мощность не подставляется вместо фактического грузооборота.",
    "airports": "Нет данных: Natural Earth и OurAirports публикуют координаты, но не пассажиропоток. "
                "Аэропорты без требуемого показателя не ранжируются и не показываются как статистический слой.",
}

RESOURCE_NOTE = (
    "Нет опубликованных объектов: проверенные кандидаты GEM не дали прямой выгрузки с подтверждённой лицензией, "
    "WRI устарел и допускается только для сверки, а таблицы USGS доступны в PDF. Неизвестные мощности не заменены нулями."
)


def _rank(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 99


def _road_links(grid: HexGrid, proj: MapProjection, owner: list[int], features: list[dict]) -> list[list]:
    best: dict[tuple[int, int], int] = {}
    names: dict[tuple[int, int], Counter] = defaultdict(Counter)
    for feature in features:
        rank = _rank(feature.get("scalerank"))
        primary = rank <= ROAD_PRIMARY_MAX_RANK or feature.get("type") == "Major Highway" or feature.get("expressway") == 1
        if rank > ROAD_MAX_RANK and not primary:
            continue
        cls = 0 if primary else 1
        for line in feature.get("lines") or []:
            for run in sample_cells(grid, [proj(lon, lat) for lon, lat in line]):
                for a, b in links_of(grid, run):
                    if owner[a] < 0 or owner[b] < 0:
                        continue
                    pair = (a, b)
                    old = best.get(pair, 9)
                    if cls < old:
                        best[pair] = cls
                        names[pair].clear()
                    if cls == best.get(pair) and feature.get("name"):
                        names[pair][str(feature["name"])] += 1
    return [[a, b, cls, names[(a, b)].most_common(1)[0][0] if names[(a, b)] else None]
            for (a, b), cls in sorted(best.items())]


def _rail_links(grid: HexGrid, proj: MapProjection, owner: list[int], features: list[dict]) -> list[list]:
    best: dict[tuple[int, int], int] = {}
    for feature in features:
        rank = _rank(feature.get("scalerank"))
        if rank > RAIL_MAX_RANK:
            continue
        tier = 0 if rank <= RAIL_MAIN_MAX_RANK else 1
        for line in feature.get("lines") or []:
            for run in sample_cells(grid, [proj(lon, lat) for lon, lat in line]):
                for a, b in links_of(grid, run):
                    if owner[a] < 0 or owner[b] < 0:
                        continue
                    best[(a, b)] = min(tier, best.get((a, b), 9))
    return [[a, b, tier] for (a, b), tier in sorted(best.items())]


def _nearest_kz_cell(grid: HexGrid, owner: list[int], x: float, y: float, max_radii: float = 2) -> int:
    """Nearest Kazakhstan hex centre within the stated distance, or -1."""
    limit2 = (grid.radius * max_radii) ** 2
    candidates = []
    for cell, state in enumerate(owner):
        if state < 0:
            continue
        cx, cy = grid.center(*grid.col_row(cell))
        distance2 = (cx - x) ** 2 + (cy - y) ** 2
        if distance2 <= limit2:
            candidates.append((distance2, cell))
    return min(candidates)[1] if candidates else -1


def _place(world: dict, lon: float, lat: float, nearest_kz: bool = False) -> dict | None:
    grid = HexGrid(**world["grid"])
    proj = MapProjection(**world["projection"])
    x, y = proj(lon, lat)
    cell = grid.cell_at(x, y)
    if (cell < 0 or world["owner"][cell] < 0) and nearest_kz:
        cell = _nearest_kz_cell(grid, world["owner"], x, y)
    if cell < 0 or world["owner"][cell] < 0:
        return None
    state_index = world["owner"][cell]
    county_index = world["county"][cell]
    return {
        "x": round(x, 1), "y": round(y, 1), "cell": cell,
        "county": world["counties"][county_index] if county_index >= 0 else None,
        "cbsa": None, "state": f"KZ-{world['states'][state_index]}",
    }


def build_phase4(*, infrastructure: bool = True) -> None:
    world = load_interim("_kz_world")
    source = load_interim("kz_natural_earth")
    unesco = load_interim("kz_unesco")
    vintage = load_interim_payload("kz_natural_earth").get("vintage") or "Natural Earth v5.1.2"
    grid = HexGrid(**world["grid"])
    proj = MapProjection(**world["projection"])
    roads = _road_links(grid, proj, world["owner"], source.get("roads") or [])
    rail = _rail_links(grid, proj, world["owner"], source.get("rail") or [])
    if infrastructure:
        doc = {
            "version": 1,
            "vintage": {"roads": vintage, "rail": vintage, "ports": "Нет данных", "airports": "Нет пассажиропотока"},
            "sources": ["kz_natural_earth"], "rules": RULES, "road_classes": ROAD_CLASSES,
            "rail_tiers": RAIL_TIERS, "hubs": {}, "roads": roads, "rail": rail, "ports": [], "airports": [],
        }
        write_web("infrastructure.json", doc)

    write_web("resources.json", {
        "types": [], "items": [],
        "summary": {"note": RESOURCE_NOTE, "national": {}, "states": {}},
        "coverage": {
            "power_plants": "нет данных", "oil_gas": "нет данных", "coal": "нет данных",
            "metals": "нет данных", "uranium": "нет данных",
        },
    })

    spaceports = []
    for site in source.get("airports") or []:
        if site.get("type") != "spaceport":
            continue
        at = _place(world, site["lon"], site["lat"])
        if at is not None:
            spaceports.append((site, at))
    wonders = []
    for rank, (site, at) in enumerate(sorted(spaceports, key=lambda pair: pair[0]["id"]), 1):
        wonders.append({
            "id": f"ne-{site['id']}", "name": site["name"], "short": site["name"],
            "kind": "landmark", "rule": "baikonur", "rank": rank,
            "metrics": {"natural_earth_type": site.get("type"), "wikidata": site.get("wikidata")},
            "cells": None, "curated": True, "listed_as": site.get("name_en"), **at,
        })
    # The DataHub supplies a representative coordinate for each listed property.
    # A serial or transboundary property's components are not expanded: that
    # would create duplicate "wonders" without a published selection rule.
    for rank, site in enumerate(sorted(unesco.get("records") or [], key=lambda r: (r.get("year") or 0, r["id"])), 1):
        at = _place(world, site["lon"], site["lat"], nearest_kz="KZ" in site.get("iso_codes", ["KZ"]))
        if at is None:
            continue
        wonders.append({
            "id": f"unesco-{site['id']}", "name": site["name"], "short": site["name"], "kind": "landmark",
            "rule": "unesco_world_heritage", "rank": rank,
            "metrics": {"year": site.get("year"), "category": site.get("category"), "criteria": site.get("criteria"),
                        "area_hectares": site.get("area_hectares")}, "cells": None, "curated": False,
            "listed_as": site.get("name_en"), **at,
        })
    write_web("wonders.json", {
        "version": 1,
        "vintage": {"baikonur": vintage, "unesco": "UNESCO DataHub whc001"},
        "sources": ["kz_natural_earth", "kz_unesco"],
        "rules": [{
            "id": "baikonur", "kind": "landmark", "kinds": ["landmark"], "curated": True,
            "text": "Байконур включён как отдельное чудо по правилу проекта. Координата и тип spaceport взяты из Natural Earth v5.1.2.",
        }, {
            "id": "unesco_world_heritage", "kind": "landmark", "kinds": ["landmark"], "curated": False,
            "text": "Все записи Всемирного наследия ЮНЕСКО, где в наборе UNESCO DataHub whc001 указан ISO KZ и есть координата. Атрибуция: UNESCO, CC BY-SA 4.0. Для серийных и трансграничных объектов показана опубликованная координата записи, без добавления компонентов.",
        }],
        "national": {"unesco_sites": len(unesco.get("records") or []), "national_park_visits": None},
        "wonders": wonders,
        "coverage": {
            "unesco": "UNESCO DataHub whc001, CC BY-SA 4.0, атрибуция UNESCO",
            "national_parks": "нет данных: сопоставимая открытая посещаемость не найдена",
        },
    })
    if infrastructure:
        print(f"    Казахстан: {len(roads)} дорожных связей, {len(rail)} железнодорожных связей, "
              f"{len(wonders)} чудо; ресурсы, пассажиропоток и грузооборот оставлены без данных")


def _load(path: Path, name: str):
    file = path / name
    return json.loads(file.read_text()) if file.exists() else None


def check(web_dir: Path) -> list[tuple[str, str]]:
    web_dir = Path(web_dir)
    infra = _load(web_dir, "infrastructure.json")
    if infra is None:
        return [("NOTE", "infrastructure.json не построен")]
    world = _load(web_dir, "world.json") or {}
    grid_doc = world.get("grid") or {}
    if not all(k in grid_doc for k in ("radius", "cols", "rows")):
        return [("NOTE", "world.json недоступен, проверка фазы 4 пропущена")]
    grid = HexGrid(**grid_doc)
    owner = world.get("owner") or []
    problems = []
    for key, class_count in (("roads", len(infra.get("road_classes") or [])),
                             ("rail", len(infra.get("rail_tiers") or []))):
        seen = set()
        for link in infra.get(key) or []:
            if not isinstance(link, list) or len(link) < 3:
                problems.append(f"{key}: неверная форма связи")
                continue
            a, b, cls = link[:3]
            if not all(isinstance(v, int) for v in (a, b, cls)) or not (0 <= a < b < grid.size):
                problems.append(f"{key}: неверный индекс {link[:3]}")
            elif b not in grid.neighbours(a):
                problems.append(f"{key}: связь не между соседними гексами {a}, {b}")
            elif not 0 <= cls < class_count or (a, b) in seen:
                problems.append(f"{key}: неверный класс или дубль {link[:3]}")
            seen.add((a, b))
    resources = _load(web_dir, "resources.json")
    if not isinstance(resources, dict) or not isinstance(resources.get("items"), list) or not resources.get("summary", {}).get("note"):
        problems.append("resources.json должен содержать список объектов и оговорку покрытия")
    wonders = _load(web_dir, "wonders.json")
    rows = wonders.get("wonders") if isinstance(wonders, dict) else None
    if not isinstance(rows, list) or any(not isinstance(x.get("cell"), int) or owner[x["cell"]] < 0 for x in rows):
        problems.append("wonders.json содержит неверное размещение")
    if problems:
        return [("FAIL", f"казахстанские слои фазы 4: {p}") for p in problems[:12]]
    size = sum((web_dir / name).stat().st_size for name in ("resources.json", "infrastructure.json", "wonders.json"))
    return [
        ("PASS", f"infrastructure.json: {len(infra['roads'])} связей дорог, {len(infra['rail'])} связей железных дорог"),
        ("NOTE", "аэропорты и порты: нет открытых показателей пассажиропотока и грузооборота"),
        (("PASS" if resources.get("items") else "NOTE"),
         f"ресурсы: {len(resources.get('items', []))} объектов по опубликованным порогам"),
        ("PASS", f"wonders.json: {len(rows)} объектов по опубликованному правилу"),
        ("PASS", f"файлы фазы 4: {size / 1000:.1f} кБ"),
    ]
