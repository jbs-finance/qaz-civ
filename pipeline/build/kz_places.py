"""Project OSM settlement points into map coordinates for the optional label layer."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ..core.geo import MapProjection, Shape, ShapeIndex
from ..core.hexgrid import HexGrid
from ..core.store import load_interim, load_interim_payload, write_web


REQUIRES = ["_kz_world", "kz_osm_places", "kz_boundaries"]
PRODUCES = ["places.json"]

CYRILLIC = re.compile(r"[\u0400-\u04ff]")


def display_name(row):
    """Prefer a published Kazakh/Russian Cyrillic label; use Latin only as fallback."""
    candidates = [row.get("name_kk"), row.get("name_ru"), row.get("name")]
    for value in candidates:
        if isinstance(value, str) and value.strip() and CYRILLIC.search(value):
            return value.strip()
    return next((value.strip() for value in candidates if isinstance(value, str) and value.strip()), "")


def build():
    world = load_interim("_kz_world")
    source = load_interim("kz_osm_places")
    payload = load_interim_payload("kz_osm_places")
    proj = MapProjection(**world["projection"])
    grid = HexGrid(**world["grid"])
    regions = load_interim("kz_boundaries")["states"]
    kz_index = ShapeIndex([Shape([[proj(lon, lat) for lon, lat in r] for r in s["rings"]]) for s in regions])
    places = []
    for row in source["places"]:
        x, y = proj(row["lon"], row["lat"])
        cell = grid.cell_at(x, y)
        # The Geofabrik extract includes border strips of China, Russia and others: keep points inside
        # Kazakhstan's own region polygons (a border hex alone would still admit the neighbour's side).
        if cell < 0 or kz_index.locate(x, y) < 0:
            continue
        places.append({
            "id": row["id"], "type": row["type"],
            "name": display_name(row), "name_osm": row["name"],
            "name_ru": row.get("name_ru"), "name_kk": row.get("name_kk"), "name_en": row.get("name_en"),
            "x": round(x, 3), "y": round(y, 3), "cell": cell,
            "population": row.get("population"), "population_date": row.get("population_date"),
            "population_source": row.get("population_source"),
        })
    places.sort(key=lambda p: ({"city": 0, "town": 1, "village": 2, "locality": 3}[p["type"]], p["name"].casefold(), p["id"]))
    write_web("places.json", {"version": 1, "vintage": payload.get("vintage"),
                                "sources": ["kz_osm_places"], "places": places})


def check(web_dir: Path) -> list[tuple[str, str]]:
    path = Path(web_dir) / "places.json"
    if not path.exists():
        return [("NOTE", "places.json не построен")]
    doc = json.loads(path.read_text())
    world_path = Path(web_dir) / "world.json"
    if not world_path.exists():
        return [("NOTE", "places.json: world.json отсутствует, проверка ячеек пропущена")]
    world = json.loads(world_path.read_text())
    size = world["grid"]["cols"] * world["grid"]["rows"]
    rows = doc.get("places") if isinstance(doc, dict) else None
    problems = []
    if doc.get("version") != 1 or doc.get("sources") != ["kz_osm_places"] or not isinstance(rows, list):
        problems.append("неверная верхняя структура")
        rows = rows if isinstance(rows, list) else []
    ids = set()
    for row in rows:
        if not isinstance(row, dict) or row.get("type") not in {"city", "town", "village", "locality"} \
                or not isinstance(row.get("name"), str) or not row["name"].strip() \
                or not isinstance(row.get("x"), (int, float)) or not isinstance(row.get("y"), (int, float)) \
                or not isinstance(row.get("cell"), int) or not 0 <= row["cell"] < size:
            problems.append(f"повреждённая строка {row!r}")
            continue
        if row["id"] in ids:
            problems.append(f"повтор OSM id {row['id']}")
        ids.add(row["id"])
        if row.get("population") is not None and (not isinstance(row["population"], int) or row["population"] <= 0):
            problems.append(f"неверное население {row['id']}")
    required = [{"балхаш", "балқаш"}, {"приозерск", "приозёрск"}, {"саяк", "саяқ"},
                {"коунрад", "конырат", "қоңырат"}, {"восточный коунрад", "шығыс қоңырат"}]
    names = {p.get("name", "").casefold().replace("ё", "е") for p in rows}
    missing = sorted("/".join(options) for options in required if not options & names)
    if missing:
        problems.append(f"нет контрольных пунктов: {', '.join(missing)}")
    if problems:
        return [("FAIL", f"places.json: {p}") for p in problems[:12]]
    with_population = sum(p.get("population") is not None for p in rows)
    return [("PASS", f"places.json: {len(rows)} пунктов OSM, население указано у {with_population}")]
