"""Kazakhstan social, regional and lens files.

The files retain the upstream contracts.  MacroRadar is the only approved
machine-readable regional source at this point; unavailable BNS, city and GRP
data deliberately remain null instead of being estimated.
"""

import json
import itertools
import re
from collections import Counter, defaultdict
from pathlib import Path

from ..core.store import load_interim, load_interim_payload, save_interim, write_web
from ..core.kz_regions import BY_KATO, short_region_name
from .states import label_anchor, land_shares
from .kz_phase4 import build_phase4
from ..core.hexgrid import HexGrid
from ..core.geo import MapProjection
from .cities import add_ranks, nearest_land

REQUIRES = ["_kz_world", "kz_boundaries", "kz_macroradar", "kz_support_map", "kz_wikidata_cities", "kz_unesco", "kz_employment", "kz_census2021"]
PRODUCES = ["_kz_scaffold", "cities.json", "states.json", "nation.json", "lenses.json", "counties.json", "resources.json"]



YIELDS = [
    {"key": "food", "icon": "y-food", "emoji": "🌾", "label": "Еда", "color": "#7fbf3f", "unit": "workers", "description": "Занятые в секции A ОКЭД: сельское, лесное и рыбное хозяйство."},
    {"key": "production", "icon": "y-production", "emoji": "⚙️", "label": "Производство", "color": "#c28b50", "unit": "workers", "description": "Занятые в секциях B, C, D, E и F ОКЭД: промышленность и строительство."},
    {"key": "gold", "icon": "y-gold", "emoji": "●", "label": "ВРП", "color": "#d8bd4b", "unit": "million_kzt", "description": "Валовой региональный продукт в миллионах тенге."},
    {"key": "science", "icon": "y-science", "emoji": "🔬", "label": "Наука", "color": "#58a7d8", "unit": "workers", "description": "Занятые в секциях M и P ОКЭД: профессиональная, научная и техническая деятельность, образование."},
    {"key": "culture", "icon": "y-culture", "emoji": "🎭", "label": "Культура", "color": "#b276cc", "unit": "workers", "description": "Занятые в секции R ОКЭД: искусство, развлечения и отдых."},
]

# Direct P31 values returned by the source query.  P31 is optional only to
# remain compatible with the cached response made before it was requested.
SETTLEMENT_P31 = {"Q515", "Q2456318", "Q3957", "Q486972", "Q5084", "Q532"}
REPUBLICAN_CITY_NAMES = {"Q1520": "Астана", "Q35493": "Алматы", "Q485324": "Шымкент"}
_ADMIN_KATO = re.compile(r"^(?:\d{2}0{7}|\d{4}0{5})$")


def _normal(value):
    return " ".join((value or "").casefold().replace("ё", "е").split())


def _is_administrative_row(row, regional_names):
    """Reject regions and districts without relying on a new Wikidata fetch."""
    name = _normal(row.get("name"))
    if name in regional_names or "область" in name or "район" in name or "администрац" in name:
        return True
    # A regional or district KATO with all subordinate positions zero is an
    # administrative unit.  The three republican cities are real cities even
    # though their top-level KATO can have that shape.
    return row.get("id") not in REPUBLICAN_CITY_NAMES and bool(_ADMIN_KATO.fullmatch(str(row.get("kato") or "")))


def _settlement_row(row):
    """Use P31 when present; old cached rows have no P31 and use safeguards above."""
    p31 = row.get("p31")
    return not p31 or p31 in SETTLEMENT_P31


def _display_name(row):
    return REPUBLICAN_CITY_NAMES.get(row.get("id")) or row.get("official_name") or row.get("name")


def _deduplicate_cities(cities, max_km=35.0):
    """Remove same-name records at nearly the same point, after QID deduplication.

    Wikidata currently has two items labelled Жезказган about 21 km apart. The
    larger settlement record wins; exact QID duplicates were already collapsed
    while selecting the newest dated statement.
    """
    kept = []
    for city in sorted(cities, key=lambda c: (-c["population"], -c["year"], c["id"])):
        name = _normal(city["name"])
        duplicate = next((other for other in kept if _normal(other["name"]) == name
                          and ((city["x"] - other["x"]) ** 2 + (city["y"] - other["y"]) ** 2) ** .5 <= max_km), None)
        if duplicate is None:
            kept.append(city)
    return kept


def econ():
    return {"population": None, "employed": None, "yields": {y["key"]: None for y in YIELDS}, "jobs": {},
            "median_income": None, "median_rent": None, "home_value": None, "unemployment": None,
            "rent_burden": None, "gdp": None, "gdp_year": None, "growth": None, "growth_years": None}


def latest(rows, code, words):
    """Select a latest regional MacroRadar record by stable Russian title words."""
    candidates = [r for r in rows if r["kato"] == code and all(w in (r.get("name") or "").lower() for w in words)]
    return max(candidates, key=lambda r: str(r.get("as_of", "")), default=None)


def metric(rows, code, *words):
    r = latest(rows, code, tuple(w.lower() for w in words))
    return (r["value"] if r else None), (r["series_id"] if r else None), (r.get("as_of") if r else None)


def lens(values, lid, name, unit, fmt, scale, higher, description, source="kz_macroradar"):
    good = sorted(v for v in values if v is not None)
    domain = [good[max(0, round((len(good) - 1) * .02))], good[min(len(good) - 1, round((len(good) - 1) * .98))]] if good else [0, 1]
    if domain[0] == domain[1]: domain[1] = domain[0] + 1
    return {"id": lid, "group": "people" if lid in {"population", "density", "unemployment"} else "prosperity", "name": name,
            "icon": f"l-{lid}", "emoji": "●", "unit": unit, "format": fmt, "scale": scale,
            "domain": domain, "ramp": ["#1b1035", "#4b2377", "#9a3b8a", "#e0645e", "#f9b24a", "#fff3a8"],
            "higher_is": higher, "source": source, "description": description, "values": values,
            "note": "Значение распространяется на гексы региона. Ноль не используется вместо отсутствующего значения."}


def _region_code(boundary):
    kk = _normal(boundary.get("region_kk"))
    return next((code for code, meta in BY_KATO.items() if _normal(meta[3]) == kk), None)


def match_district_population(counties, population):
    """Match 227 BNS rows to OSM units, resolving duplicate names by regional sums."""
    aliases = {"а.алатау": "г.а.алатау"}
    source = defaultdict(list)
    for row in population["districts"]:
        source[_normal(row["name"])].append(row["population"])
    boundary_groups = defaultdict(list)
    for index, county in enumerate(counties):
        boundary_groups[aliases.get(_normal(county["name"]), _normal(county["name"]))].append(index)
    assigned, duplicate_groups = {}, []
    for name, indices in boundary_groups.items():
        values = source.get(name, [])
        if len(indices) == len(values) == 1:
            assigned[indices[0]] = values[0]
        elif len(indices) == len(values) and len(indices) > 1:
            duplicate_groups.append((indices, values))
        else:
            raise ValueError(f"district population name mismatch: {name!r}, {len(indices)} boundaries, {len(values)} rows")
    base = Counter()
    for index, value in assigned.items():
        base[_region_code(counties[index])] += value
    solutions = []

    def search(group_index, additions, values_by_index):
        if group_index == len(duplicate_groups):
            if all(base[code] + additions[code] == population["regions"][code] for code in BY_KATO):
                solutions.append(dict(values_by_index))
            return
        indices, values = duplicate_groups[group_index]
        for permutation in itertools.permutations(values):
            new_additions, new_values = additions.copy(), dict(values_by_index)
            for index, value in zip(indices, permutation):
                new_additions[_region_code(counties[index])] += value
                new_values[index] = value
            search(group_index + 1, new_additions, new_values)

    search(0, Counter(), {})
    if len(solutions) != 1:
        raise ValueError(f"district population duplicate resolution has {len(solutions)} solutions")
    assigned.update(solutions[0])
    if len(assigned) != len(counties):
        raise ValueError(f"district population coverage: {len(assigned)} of {len(counties)}")
    return assigned


def polygon_area_km2(rings, projection):
    """Area of a polygon bag in the map's equal-area kilometre projection."""
    signed = 0.0
    for ring in rings:
        points = [projection(lon, lat) for lon, lat in ring]
        signed += sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1])) / 2
    return abs(signed)


def _point(wkt):
    """Read the simple Point(lon lat) representation emitted by Wikidata."""
    try:
        lon, lat = wkt.removeprefix("Point(").removesuffix(")").split()
        return float(lon), float(lat)
    except (AttributeError, TypeError, ValueError):
        return None


def regional_wikidata_population(rows, code, name):
    """Newest same-method dated statement for the named first-level unit only.

    A KATO prefix alone is not sufficient: it would also match every city in a
    region.  Match the published regional label as well, and return null when
    that unambiguous Wikidata statement does not exist.
    """
    candidates = []
    for row in rows:
        try:
            population, year = int(float(row.get("population"))), int(str(row.get("date"))[:4])
        except (TypeError, ValueError):
            continue
        kato = str(row.get("kato") or "")
        if kato.startswith(code) and row.get("name") == name and population > 0:
            candidates.append((year, population, row))
    return max(candidates, default=(None, None, None))


def cities_from_wikidata(world, rows):
    """One newest, dated statement per settlement; no reverse-geocoded estimates."""
    # The SPARQL response also carries first-level units so their population can
    # be a fallback for states.json.  Do not turn administrative units into city
    # banners; the three republican cities are the exception.
    regional_names = {_normal(meta[2]) for code, meta in BY_KATO.items() if code not in {"71", "75", "79"}}
    newest = {}
    for row in rows:
        point = _point(row.get("coord"))
        try:
            population, year = int(float(row.get("population"))), int(str(row.get("date"))[:4])
        except (TypeError, ValueError):
            continue
        # Q232 is Kazakhstan itself.  Requiring a published KATO or P131 keeps
        # unrelated geographic entities out without inventing an affiliation.
        if row.get("id") == "Q232" or _is_administrative_row(row, regional_names) or not _settlement_row(row) \
                or not point or population < 10_000 or not (row.get("kato") or row.get("parent")) \
                or not (row.get("stated_in") or row.get("reference_url")):  # SUPERPROMPT 5.2: Wikidata only with a cited source
            continue
        old = newest.get(row["id"])
        if old is None or (year, population) > (old[0], old[1]):
            newest[row["id"]] = (year, population, row, point)
    proj, grid, owner = MapProjection(**world["projection"]), HexGrid(**world["grid"]), world["owner"]
    out = []
    for qid, (year, population, row, (lon, lat)) in newest.items():
        x, y = proj(lon, lat); cell = grid.cell_at(x, y)
        if cell < 0 or owner[cell] < 0:
            cell = nearest_land(grid, owner, max(cell, 0), x, y, -1)
        if cell < 0:
            continue
        state = owner[cell]
        abbr = f"KZ-{world['states'][state]}"
        name = _display_name(row)
        out.append({
            "id": qid, "name": name, "full": name, "states": [abbr], "metro": False,
            "capital": qid == "Q1520", "x": round(x, 1), "y": round(y, 1), "cell": cell,
            **econ(), "population": population, "year": year, "counties": [], "footprint": [cell], "pop_series": None,
            "source": {"id": "kz_wikidata_cities", "item": qid, "as_of": str(year),
                       "stated_in": row.get("stated_in"), "reference_url": row.get("reference_url")},
        })
    out = _deduplicate_cities(out)
    out.sort(key=lambda city: (-city["population"], city["id"]))
    add_ranks(out)
    return out


def build():
    world = load_interim("_kz_world"); bounds = load_interim("kz_boundaries"); grid = HexGrid(**world["grid"])
    macro = load_interim("kz_macroradar")["rows"]
    bns_economy = load_interim_payload("kz_employment")
    economy = bns_economy.get("data", bns_economy)
    grp = economy.get("grp", {})
    employment = economy.get("employment", {})
    census = load_interim("kz_census2021")
    current_population = census["population"]
    wikidata_rows = load_interim("kz_wikidata_cities")["rows"]
    # Titles in the current public catalog are intentionally matched by their
    # semantic Russian words, not by volatile legacy geo ids.
    states = []
    for i, meta in enumerate(bounds["states"]):
        code = meta["fips"]
        population, pop_sid, pop_date = current_population["states"].get(code), "kz_census2021", current_population["as_of"]
        wiki_year, wiki_population, wiki_row = regional_wikidata_population(wikidata_rows, code, meta["name"])
        if population is None and wiki_population is not None:
            population, pop_sid, pop_date = wiki_population, "kz_wikidata_cities", str(wiki_year)
        employment_row = employment.get("regions", {}).get(code, {})
        employed, emp_sid, emp_date = employment_row.get("total"), "kz_employment", employment.get("as_of")
        unemployment, unemp_sid, unemp_date = metric(macro, code, "безработ")
        salary, sal_sid, sal_date = metric(macro, code, "заработ")
        doctors, doc_sid, doc_date = metric(macro, code, "врачей", "10")
        support, sup_sid, sup_date = metric(macro, code, "support.region_coverage")
        data = econ()
        data.update({"population": round(population) if population is not None else None,
                     "employed": round(employed) if employed is not None else None,
                     "median_income": salary, "unemployment": unemployment / 100 if unemployment is not None and unemployment > 1 else unemployment,
                     "support_coverage": round(support) if support is not None else None,
                     "jobs": {}, "source_refs": {"population": [pop_sid, pop_date], "employed": [emp_sid, emp_date],
                     "unemployment": [unemp_sid, unemp_date], "salary": [sal_sid, sal_date], "doctors": [doc_sid, doc_date],
                     "support": [sup_sid, sup_date]}})
        data["population_as_of"] = pop_date
        data["employment_as_of"] = emp_date
        for yield_key in ("food", "production", "science", "culture"):
            data["yields"][yield_key] = employment_row.get(yield_key)
            data["jobs"][yield_key] = employment_row.get(yield_key)
        if code in grp:
            data["gdp"] = grp[code]["value"]
            data["gdp_year"] = int(grp[code]["period"][:4])
            data["yields"]["gold"] = data["gdp"]
        short = short_region_name(meta["name"])
        states.append({"fips": code, "abbr": meta["abbr"], "name": short, **data,
                       "ranks": {y["key"]: None for y in YIELDS}, "label": label_anchor(grid, world["owner"], i, short),
                       "land": land_shares(world, i), "energy": None})
    cities = cities_from_wikidata(world, wikidata_rows)
    for key in ("food", "production", "gold", "science", "culture"):
        ordered = sorted((s for s in states if s["yields"][key] is not None), key=lambda s: -s["yields"][key])
        for rank, state in enumerate(ordered, 1): state["ranks"][key] = rank
    national = econ(); national["population"] = current_population["national"]
    national_employment = employment.get("national", {})
    national["employed"] = national_employment.get("total")
    for yield_key in ("food", "production", "science", "culture"):
        national["yields"][yield_key] = national_employment.get(yield_key)
        national["jobs"][yield_key] = national_employment.get(yield_key)
    national["gdp"] = sum(s["gdp"] or 0 for s in states) or None
    national["gdp_year"] = max((s["gdp_year"] for s in states if s["gdp_year"]), default=None)
    national["yields"]["gold"] = national["gdp"]
    # MacroRadar remains preferred for regional totals.  It currently has no
    # complete approved population series, so a city sum is not promoted to a
    # national estimate.
    write_web("cities.json", cities); write_web("states.json", states)
    write_web("nation.json", {"vintage": "БНС: население на 1 октября 2026 года, занятость за III квартал 2026 года", "year": 2026,
                               "gdp_vintage": economy.get("grp_vintage"), "nation": national, "yields": YIELDS,
                               "industries": {"A": "Сельское, лесное и рыбное хозяйство", "B-F": "Промышленность и строительство", "M,P": "Профессиональная, научная и техническая деятельность, образование", "R": "Искусство, развлечения и отдых"},
                               "notes": ["Население регионов: БНС на 1 октября 2026 года. Занятость: БНС, III квартал 2026 года. ВРП опубликован только для регионов: Gold городов остаётся null."]})

    district_population = match_district_population(bounds["counties"], census["district_population"])
    projection = MapProjection(**world["projection"])
    county_records = []
    for county_index, county in enumerate(bounds["counties"]):
        area = polygon_area_km2(county["rings"], projection)
        population = district_population[county_index]
        code = _region_code(county)
        cells = [cell for cell, index in enumerate(world["county"]) if index == county_index]
        county_records.append({"geoid": county["geoid"], "name": county["name"], "state": f"KZ-{code}",
                               "population": population, "population_as_of": census["district_population"]["as_of"],
                               "land_km2": round(area, 1), "density": round(population / area, 2) if area else None,
                               "cell": cells[0] if cells else None})

    # Regional values are spread over owned land cells. District density uses
    # the exact OSM polygon area in the equal-area map projection.
    def cells_for(idx): return [i for i, o in enumerate(world["owner"]) if o == idx]
    lens_defs = []
    metrics = [("unemployment", "Безработица", "доля рабочей силы", "pct", "linear", "bad", "unemployment"),
               ("salary", "Зарплата", "тенге", "int", "log", "good", "median_income")]
    for lid, name, unit, fmt, scale, higher, field in metrics:
        values = [None] * grid.size
        for idx, st in enumerate(states):
            v = st[field]
            for cell in cells_for(idx): values[cell] = v
        if any(v is not None for v in values):
            lens_defs.append(lens(values, lid, name, unit, fmt, scale, higher, f"Последнее значение MacroRadar по региону: {name.lower()}."))
    regional_lenses = [
        ("population", "Население", "человек", "int", "log", "neutral", lambda s: s["population"], "kz_census2021", "Численность населения региона на 1 октября 2026 года."),
        ("gdp_per_capita", "ВРП на душу", "тенге на человека", "int", "log", "good", lambda s: round(s["gdp"] * 1_000_000 / s["population"]) if s.get("gdp") is not None and s.get("population") else None, "kz_employment", "ВРП 2023 года в текущих тенге на одного жителя по численности 2026 года: годы различаются, показатель служит только обзорной линзой."),
    ]
    for yield_key, title in (("food", "Доля занятых: еда"), ("production", "Доля занятых: производство"),
                             ("science", "Доля занятых: наука"), ("culture", "Доля занятых: культура")):
        regional_lenses.append((f"employment_{yield_key}", title, "доля занятых", "pct", "linear", "neutral",
                                lambda s, key=yield_key: s["yields"].get(key) / s["employed"] if s.get("employed") and s["yields"].get(key) is not None else None,
                                "kz_employment", f"Доля занятых в группе {yield_key} по правилу ОКЭД, III квартал 2026 года."))
    for lid, name, unit, fmt, scale, higher, getter, source, description in regional_lenses:
        values = [None] * grid.size
        for idx, state in enumerate(states):
            value = getter(state)
            for cell in cells_for(idx): values[cell] = value
        lens_defs.append(lens(values, lid, name, unit, fmt, scale, higher, description, source))
    density_values = [None] * grid.size
    for cell, county_index in enumerate(world["county"]):
        if 0 <= county_index < len(county_records) and world["owner"][cell] >= 0:
            density_values[cell] = county_records[county_index]["density"]
    lens_defs.append(lens(density_values, "density", "Плотность населения", "человек на км²", "float", "log", "neutral",
                          "Население района на начало 2025 года, делённое на площадь его границы OSM в равновеликой проекции.", "kz_census2021"))
    write_web("lenses.json", {"vintage": "БНС и MacroRadar: даты указаны в описании показателя", "groups": [{"id": "people", "name": "Люди"}, {"id": "prosperity", "name": "Экономика"}], "lenses": lens_defs})
    write_web("resources.json", {"types": [], "items": [], "summary": {"note": "Фаза 4", "national": {}, "states": {}}})
    columns = ["geoid", "name", "state", "population", "population_as_of", "land_km2", "density", "income", "home_value", "poverty",
               "median_age", "foreign_born", "bachelors", "broadband", "commute", "homeownership", "uninsured",
               "forest", "crop", "pasture", "developed", "cbsa", "cell"]
    fields = []
    for column in columns:
        fmt = "text" if column in {"geoid", "name", "state", "population_as_of", "cbsa"} else "float" if column == "density" else "km2" if column == "land_km2" else "int"
        source = "kz_census2021" if column in {"population", "population_as_of", "density"} else "kz_boundaries"
        description = ("БНС: численность населения района или города областного значения на начало 2025 года." if column in {"population", "population_as_of"}
                       else "Население БНС, делённое на площадь границы OSM." if column == "density"
                       else "Площадь границы OSM в равновеликой проекции." if column == "land_km2"
                       else "Нет опубликованного машиночитаемого значения.")
        fields.append({"key": column, "label": column, "format": fmt, "unit": "", "higher_is": "neutral", "source": source, "description": description})
    rows = []
    for record in county_records:
        row = {column: None for column in columns}; row.update(record)
        rows.append([row[column] for column in columns])
    write_web("counties.json", {"vintage": "БНС: население на начало 2025 года; площади OSM", "fields": fields, "columns": columns, "rows": rows})
    # Transport is built separately from the OSM PBF by kz_infrastructure.
    # Keep phase-4's documented empty resources and published wonders here.
    build_phase4(infrastructure=False)
    save_interim("_kz_scaffold", {"version": 2, "regions": len(states), "cities": len(cities), "macro_rows": len(macro)})


def check(web_dir: Path) -> list[tuple[str, str]]:
    path = Path(web_dir) / "cities.json"
    if not path.exists():
        return [("NOTE", "cities.json не построен")]
    cities = json.loads(path.read_text())
    if not cities:
        return [("NOTE", "cities.json: Wikidata ещё не получен, города не опубликованы")]
    # The generic check-suite deliberately feeds every builder a tiny US-shaped
    # fixture.  This Kazakhstan-specific validation must not judge that fixture.
    if not all(isinstance(city, dict) and str(city.get("id", "")).startswith("Q") for city in cities):
        return [("NOTE", "cities.json: не казахстанский набор, проверка источников пропущена")]
    problems = []
    if not 10 <= len(cities) <= 500:
        problems.append(f"неразумное число городов: {len(cities)}")
    for city in cities:
        source = city.get("source") if isinstance(city, dict) else None
        if not isinstance(city.get("year"), int) or city["year"] < 1900 or not isinstance(source, dict) \
                or source.get("id") != "kz_wikidata_cities" or not source.get("as_of"):
            problems.append(f"{city.get('id')}: нет года оценки или источника")
    if problems:
        return [("FAIL", f"cities.json: {problem}") for problem in problems[:12]]
    years = [city["year"] for city in cities]
    return [("PASS", f"cities.json: {len(cities)} городов, годы оценки {min(years)}…{max(years)}, у каждого есть источник")]
