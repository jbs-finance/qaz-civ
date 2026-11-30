"""Kazakhstan GDACS events, regional lens and browser event feed."""

from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from ..core.geo import MapProjection, Shape
from ..core.paths import WEB_DATA
from ..core.store import load_interim, load_interim_payload, write_web

REQUIRES = ["_kz_scaffold", "_kz_world", "kz_boundaries", "kz_disasters"]
PRODUCES = ["disasters.json"]

RECENT_DAYS = 365
TYPE_ROWS = (
    {"id": "earthquake", "code": "EQ", "name_key": "disasterTypeEarthquake", "name": "Землетрясение", "name_en": "Earthquake"},
    {"id": "flood", "code": "FL", "name_key": "disasterTypeFlood", "name": "Наводнение", "name_en": "Flood"},
    {"id": "cyclone", "code": "TC", "name_key": "disasterTypeCyclone", "name": "Тропический циклон", "name_en": "Tropical cyclone"},
    {"id": "volcano", "code": "VO", "name_key": "disasterTypeVolcano", "name": "Извержение вулкана", "name_en": "Volcanic eruption"},
    {"id": "wildfire", "code": "WF", "name_key": "disasterTypeWildfire", "name": "Природный пожар", "name_en": "Wildfire"},
    {"id": "drought", "code": "DR", "name_key": "disasterTypeDrought", "name": "Засуха", "name_en": "Drought"},
)
TYPE_BY_CODE = {row["code"]: row["id"] for row in TYPE_ROWS}


def _region_shapes(boundaries: dict, projection: MapProjection) -> list[tuple[dict, Shape]]:
    return [(row, Shape([[projection(lon, lat) for lon, lat in ring] for ring in row["rings"]]))
            for row in boundaries["states"]]


def build_document(source: dict, world: dict, boundaries: dict) -> dict:
    """Assign publisher centroids to the current exact region boundaries."""
    if source.get("country") != "kz" or not isinstance(source.get("events"), list):
        raise ValueError("kz_disasters: invalid source payload")
    projection = MapProjection(**world["projection"])
    shapes = _region_shapes(boundaries, projection)
    region_meta = {row["fips"]: row for row in boundaries["states"]}
    if set(region_meta) != set(world["states"]):
        raise ValueError("kz_disasters: boundary and world region codes differ")
    events = []
    excluded = Counter()
    for raw in source["events"]:
        event_type = TYPE_BY_CODE.get(raw.get("event_code"))
        if not event_type:
            excluded["unsupported_type"] += 1
            continue
        point = projection(raw["longitude"], raw["latitude"])
        matches = [row for row, shape in shapes if shape.contains(*point)]
        if len(matches) != 1:
            excluded["outside_kazakhstan" if not matches else "overlapping_regions"] += 1
            continue
        region = matches[0]
        events.append({
            "id": raw["id"], "region": region["fips"], "region_abbr": region["abbr"],
            "region_name_ru": region["name"], "region_name_kk": region.get("name_kk"),
            "region_name_en": region.get("name_en"), "date": raw["date"], "end_date": raw.get("end_date"),
            "type": event_type, "title": raw.get("title"), "longitude": raw["longitude"],
            "latitude": raw["latitude"], "alert_level": raw.get("alert_level"),
            "severity": raw.get("severity"), "severity_unit": raw.get("severity_unit"),
            "severity_text": raw.get("severity_text"), "source_url": raw["source_url"],
        })
    events.sort(key=lambda row: (row["date"], row["id"]), reverse=True)
    if not events:
        raise ValueError("kz_disasters: no GDACS centroids fall inside Kazakhstan")
    regions = {}
    for code in world["states"]:
        selected = [row for row in events if row["region"] == code]
        by_type = Counter(row["type"] for row in selected)
        meta = region_meta[code]
        regions[code] = {
            "name_ru": meta["name"], "name_kk": meta.get("name_kk"), "name_en": meta.get("name_en"),
            "total": len(selected), "by_type": {row["id"]: by_type[row["id"]] for row in TYPE_ROWS},
            "last_date": max((row["date"] for row in selected), default=None),
        }
    as_of = date.fromisoformat(source["as_of"])
    recent_from = (as_of - timedelta(days=RECENT_DAYS)).isoformat()
    recent = [row for row in events if row["date"] >= recent_from]
    return {
        "version": 1, "country": "kz", "sources": ["kz_disasters"], "vintage": source["vintage"],
        "available": True, "scope": "region event centroid", "window": [source["since"], source["as_of"]],
        "as_of": source["as_of"],
        "rule": ("Событие учитывается один раз по идентификатору GDACS, если опубликованный центроид лежит строго "
                 "внутри границы региона Казахстана. Период начинается 1 января 2000 года. Это автоматические "
                 "глобальные оповещения, а не полный реестр МЧС и не мера ущерба."),
        "types": list(TYPE_ROWS), "regions": regions, "events": events,
        "recent_days": RECENT_DAYS, "recent": recent,
        "coverage": {"api_events": len(source["events"]), "mapped_events": len(events),
                     "mapped_regions": sum(row["total"] > 0 for row in regions.values()),
                     "excluded": dict(sorted(excluded.items())),
                     "note": "События вне точной границы Казахстана не переносятся в ближайший регион."},
    }


def disaster_lens(document: dict, world: dict) -> dict:
    values = [None if owner < 0 else document["regions"][world["states"][owner]]["total"] for owner in world["owner"]]
    counts = sorted(row["total"] for row in document["regions"].values())
    low, high = counts[0], counts[-1]
    if low == high:
        high = low + 1
    return {
        "id": "disasters", "group": "hazards", "name_key": "disasterLensName", "name": "События GDACS",
        "name_en": "GDACS events", "icon": "l-disasters", "emoji": "🌪️",
        "unit_key": "disasterLensUnit", "unit": "событий", "format": "int", "scale": "linear",
        "domain": [low, high], "ramp": ["#fff3a8", "#f9b24a", "#e0645e", "#9a3b8a", "#4b2377", "#1b1035"],
        "higher_is": "neutral", "source": "kz_disasters", "description_key": "disasterLensDescription",
        "description": "Число событий GDACS с 2000 года по центроиду в регионе.", "note_key": "disasterLensNote",
        "note": "GDACS не является полным реестром МЧС. Число событий не измеряет ущерб или риск.", "values": values,
    }


def _write_lens(document: dict, world: dict) -> None:
    path = WEB_DATA / "lenses.json"
    if not path.exists():
        raise FileNotFoundError("lenses.json missing: kz_scaffold must run before kz_disasters")
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["groups"] = [row for row in payload.get("groups", []) if row.get("id") != "hazards"]
    payload["groups"].append({"id": "hazards", "name_key": "disasterGroupName", "name": "Опасности", "name_en": "Hazards"})
    payload["lenses"] = [row for row in payload.get("lenses", []) if row.get("id") != "disasters"]
    payload["lenses"].append(disaster_lens(document, world))
    write_web("lenses.json", payload)


def build() -> None:
    payload = load_interim_payload("kz_disasters")
    source = {**payload["data"], "vintage": payload.get("vintage")}
    world = load_interim("_kz_world")
    document = build_document(source, world, load_interim("kz_boundaries"))
    write_web("disasters.json", document)
    _write_lens(document, world)


def check(web_dir: Path) -> list[tuple[str, str]]:
    path = Path(web_dir) / "disasters.json"
    if not path.exists():
        return [("NOTE", "disasters.json: не построен")]
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        return [("FAIL", f"disasters.json: неверный JSON ({exc})")]
    if not isinstance(doc, dict):
        return [("FAIL", "disasters.json: верхний уровень должен быть объектом")]
    if doc.get("country") != "kz":
        return [("NOTE", "disasters.json: не казахстанский файл")]
    errors = []
    required = {"version", "country", "sources", "vintage", "available", "scope", "window", "as_of",
                "rule", "types", "regions", "events", "recent_days", "recent", "coverage"}
    missing = sorted(required - set(doc))
    if missing: errors.append(f"отсутствуют ключи {missing}")
    if doc.get("version") != 1 or doc.get("available") is not True: errors.append("требуются version 1 и available true")
    if doc.get("sources") != ["kz_disasters"]: errors.append("sources должен ссылаться на kz_disasters")
    types = {row.get("id") for row in doc.get("types", []) if isinstance(row, dict)}
    if types != {row["id"] for row in TYPE_ROWS}: errors.append("каталог типов не совпадает с контрактом")
    events, regions = doc.get("events"), doc.get("regions")
    if not isinstance(events, list) or not isinstance(regions, dict):
        errors.append("events и regions имеют неверный тип"); events, regions = [], {}
    ids, counted = set(), Counter()
    for row in events:
        if not isinstance(row, dict): errors.append("строка события должна быть объектом"); continue
        if row.get("id") in ids: errors.append(f"повтор события {row.get('id')}")
        ids.add(row.get("id"))
        if row.get("region") not in regions or row.get("type") not in types: errors.append(f"неизвестный регион или тип у {row.get('id')}")
        if not isinstance(row.get("date"), str) or not isinstance(row.get("source_url"), str) or not row["source_url"].startswith("https://"):
            errors.append(f"нет даты или URL у {row.get('id')}")
        counted[(row.get("region"), row.get("type"))] += 1
    type_order = [row["id"] for row in TYPE_ROWS]
    for code, region in regions.items():
        expected = {kind: counted[(code, kind)] for kind in type_order}
        if region.get("total") != sum(expected.values()) or region.get("by_type") != expected:
            errors.append(f"итоги региона {code} не совпадают с событиями")
    world_path = Path(web_dir) / "world.json"
    if world_path.exists():
        world = json.loads(world_path.read_text(encoding="utf-8"))
        if set(regions) != {row["fips"] for row in world.get("states", [])}: errors.append("охват регионов не совпадает с world.json")
    lenses_path = Path(web_dir) / "lenses.json"
    if lenses_path.exists():
        lenses = json.loads(lenses_path.read_text(encoding="utf-8"))
        if sum(row.get("id") == "disasters" for row in lenses.get("lenses", [])) != 1: errors.append("линза disasters отсутствует или повторяется")
    if errors:
        return [("FAIL", f"disasters.json: {'; '.join(errors[:8])}")]
    mapped_regions = sum(row.get("total", 0) > 0 for row in regions.values())
    return [("PASS", f"disasters.json: {len(events)} событий GDACS, {mapped_regions} регионов с событиями"),
            ("NOTE", "disasters.json: GDACS не является полным реестром МЧС и не измеряет ущерб")]
