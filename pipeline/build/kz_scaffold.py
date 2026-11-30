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
from ..sources.kz_census2021 import DISTRICT_POPULATION_URL

REQUIRES = ["_kz_world", "kz_boundaries", "kz_macroradar", "kz_support_map", "kz_wikidata_cities", "kz_osm_places", "kz_unesco",
            "kz_employment", "kz_census2021", "kz_bns_migration", "kz_bns_labor", "kz_bns_wages",
            "kz_bns_housing", "kz_bns_higher_education", "kz_bns_age"]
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
    return row.get("name_kk") or REPUBLICAN_CITY_NAMES.get(row.get("id")) or row.get("official_name") or row.get("name")


def _osm_names(row, projected_places, x, y):
    """Nearest OSM settlement within 5 km, used only for missing language labels."""
    nearest = min((((px - x) ** 2 + (py - y) ** 2, place)
                   for px, py, place in projected_places), default=(float("inf"), None))
    return nearest[1] if nearest[0] <= 25 else None


def bns_city_populations(district_population):
    """Official newest BNS city-administration totals keyed by their Russian base name."""
    out = {}
    for row in district_population.get("districts", []):
        name = str(row.get("name") or "").strip()
        if name.upper().endswith(" Г.А."):
            out[_normal(name[:-5])] = row["population"]
    return {"as_of": district_population.get("as_of"), "year": int(district_population["as_of"][:4]), "values": out}


def _deduplicate_cities(cities, max_km=35.0):
    """Remove same-name records at nearly the same point, after QID deduplication.

    Wikidata currently has two items labelled Жезказган about 21 km apart. The
    larger settlement record wins; exact QID duplicates were already collapsed
    while selecting the newest dated statement.
    """
    kept = []
    for city in sorted(cities, key=lambda c: (-c["population"], -c["year"], c["id"])):
        name = _normal(city.get("name_ru") or city["name"])
        duplicate = next((other for other in kept if _normal(other.get("name_ru") or other["name"]) == name
                          and ((city["x"] - other["x"]) ** 2 + (city["y"] - other["y"]) ** 2) ** .5 <= max_km), None)
        if duplicate is None:
            kept.append(city)
    return kept


def econ():
    return {"population": None, "employed": None, "yields": {y["key"]: None for y in YIELDS},
            "yield_jobs": {y["key"]: None for y in YIELDS if y["unit"] == "workers"}, "jobs": {},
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


def cities_from_wikidata(world, rows, bns_cities=None, osm_places=()):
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
    projected_places = [(proj(p["lon"], p["lat"])[0], proj(p["lon"], p["lat"])[1], p)
                        for p in osm_places if p.get("type") in {"city", "town"}]
    out = []
    for qid, (year, population, row, (lon, lat)) in newest.items():
        x, y = proj(lon, lat); cell = grid.cell_at(x, y)
        if cell < 0 or owner[cell] < 0:
            cell = nearest_land(grid, owner, max(cell, 0), x, y, -1)
        if cell < 0:
            continue
        state = owner[cell]
        abbr = f"KZ-{world['states'][state]}"
        osm = _osm_names(row, projected_places, x, y)
        name_ru = row.get("name_ru") or row.get("official_name") or row.get("name")
        name_kk = row.get("name_kk") or (osm or {}).get("name_kk") or (osm or {}).get("name")
        name_en = row.get("name_en") or (osm or {}).get("name_en")
        if name_kk and name_kk.endswith(" қаласы"):  # Wikidata kk label of a few cities carries the word «city»
            name_kk = name_kk[: -len(" қаласы")]
        name = name_kk or _display_name(row)
        stated_in = row.get("stated_in")
        reference_url = row.get("reference_url")
        population_source = {"id": "kz_wikidata_cities", "item": qid, "as_of": str(year),
                             "stated_in": stated_in,
                             "stated_in_url": f"https://www.wikidata.org/wiki/{stated_in}" if stated_in else None,
                             "reference_url": reference_url,
                             "url": reference_url or (f"https://www.wikidata.org/wiki/{stated_in}" if stated_in else None)}
        crosscheck = None
        if bns_cities:
            bns_population = bns_cities["values"].get(_normal(name_ru))
            if bns_population is not None:
                difference = abs(population - bns_population) / bns_population
                use_bns = difference > .20
                crosscheck = {"source": "kz_census2021", "as_of": bns_cities["as_of"],
                              "population": bns_population, "difference": round(difference, 4), "used": use_bns}
                if use_bns:
                    population, year = bns_population, bns_cities["year"]
                    population_source = {"id": "kz_census2021", "as_of": bns_cities["as_of"],
                                         "url": DISTRICT_POPULATION_URL,
                                         "reason": "Расхождение с датированным утверждением Wikidata больше 20 процентов."}
        out.append({
            "id": qid, "name": name, "full": name, "name_ru": name_ru, "name_kk": name_kk, "name_en": name_en,
            "full_ru": name_ru, "full_kk": name_kk, "full_en": name_en,
            "states": [abbr], "metro": False,
            "capital": qid == "Q1520", "x": round(x, 1), "y": round(y, 1), "cell": cell,
            **econ(), "population": population, "population_year": year, "year": year,
            "counties": [], "footprint": [cell], "pop_series": None,
            "source": population_source, "coordinate_source": {"id": "kz_wikidata_cities", "item": qid},
            "population_crosscheck": crosscheck,
        })
    out = _deduplicate_cities(out)
    out.sort(key=lambda city: (-city["population"], city["id"]))
    add_ranks(out)
    # Wikidata statements span many years. Population ranks are only meaningful
    # within one dated slice, never across the entire mixed-vintage list. Other
    # rank fields and the upstream peer-navigation shape remain unchanged.
    by_year = defaultdict(list)
    for city in out:
        by_year[city["population_year"]].append(city)
    for year, same_year in by_year.items():
        ordered = sorted(same_year, key=lambda city: (-city["population"], city["id"]))
        for rank, city in enumerate(ordered, 1):
            city["ranks"]["population"] = rank
            city["population_rank_scope"] = {"year": year, "count": len(ordered)}
    return out


OKED_JOBS = {
    "A": "food",
    "B-F": "production",
    "M,P": "science",
    "R": "culture",
}

OKED_INDUSTRIES = {
    "A": "Секция A ОКЭД: сельское, лесное и рыбное хозяйство",
    "B-F": "Секции B, C, D, E и F ОКЭД: промышленность и строительство",
    "M,P": "Секции M и P ОКЭД: профессиональная, научная и техническая деятельность, образование",
    "R": "Секция R ОКЭД: искусство, развлечения и отдых",
}


def county_land_shares(world, county_index):
    """WorldCover shares as 0..1 fractions, weighted by county sample hits."""
    samples, pct, cover = world.get("county_samples") or [], world.get("pct") or {}, world.get("cover") or []
    weights = Counter()
    for cell, county_samples in enumerate(samples):
        if cell < len(cover) and cover[cell]:
            hits = sum(sample == county_index for sample in county_samples)
            if hits:
                weights[cell] = hits
    total = sum(weights.values())
    if not total:
        return {key: None for key in ("forest", "crop", "pasture", "developed")}
    result = {key: round(sum(pct[key][cell] * hits for cell, hits in weights.items()) / total / 100, 4)
              for key in ("forest", "crop", "developed")}
    result["pasture"] = None  # ESA WorldCover 2021 has no separate pasture class.
    return result


def build():
    world = load_interim("_kz_world"); bounds = load_interim("kz_boundaries"); grid = HexGrid(**world["grid"])
    macro = load_interim("kz_macroradar")["rows"]
    bns_economy = load_interim_payload("kz_employment")
    economy = bns_economy.get("data", bns_economy)
    grp = economy.get("grp", {})
    employment = economy.get("employment", {})
    census = load_interim("kz_census2021")
    migration = load_interim("kz_bns_migration")
    labor = load_interim("kz_bns_labor")
    wages = load_interim("kz_bns_wages")
    housing = load_interim("kz_bns_housing")
    higher_education = load_interim("kz_bns_higher_education")
    age = load_interim("kz_bns_age")
    current_population = census["population"]
    wikidata_rows = load_interim("kz_wikidata_cities")["rows"]
    osm_places = load_interim("kz_osm_places")["places"]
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
        labor_row = labor["regions"][code]
        employed, emp_sid, emp_date = labor_row["employed"], "kz_bns_labor", labor["as_of"]
        unemployment, unemp_sid, unemp_date = labor_row["unemployment"], "kz_bns_labor", labor["as_of"]
        salary, sal_sid, sal_date = wages["regions"][code]["average_monthly"], "kz_bns_wages", wages["as_of"]
        doctors, doc_sid, doc_date = metric(macro, code, "врачей", "10")
        support, sup_sid, sup_date = metric(macro, code, "support.region_coverage")
        data = econ()
        data.update({"population": round(population) if population is not None else None,
                     "employed": round(employed) if employed is not None else None,
                     "median_income": salary, "unemployment": unemployment,
                     "support_coverage": round(support) if support is not None else None,
                     "labor_force": labor_row["labor_force"], "unemployed": labor_row["unemployed"],
                     "migration": {**migration["regions"][code], "as_of": migration["as_of"]},
                     "higher_education_students": higher_education["regions"][code]["students"],
                     "higher_education_as_of": higher_education["as_of"],
                     "age": {**age["regions"][code], "as_of": age["as_of"]},
                     "jobs": {}, "source_refs": {"population": [pop_sid, pop_date], "employed": [emp_sid, emp_date],
                     "unemployment": [unemp_sid, unemp_date], "salary": [sal_sid, sal_date], "doctors": [doc_sid, doc_date],
                     "support": [sup_sid, sup_date], "migration": ["kz_bns_migration", migration["as_of"]],
                     "higher_education_students": ["kz_bns_higher_education", higher_education["as_of"]],
                     "age": ["kz_bns_age", age["as_of"]]}})
        data["population_as_of"] = pop_date
        data["employment_as_of"] = emp_date
        for yield_key in ("food", "production", "science", "culture"):
            data["yields"][yield_key] = employment_row.get(yield_key)
            data["yield_jobs"][yield_key] = employment_row.get(yield_key)
        data["jobs"] = {oked: employment_row.get(yield_key) for oked, yield_key in OKED_JOBS.items()}
        if code in grp:
            data["gdp"] = grp[code]["value"]
            data["gdp_year"] = int(grp[code]["period"][:4])
            data["yields"]["gold"] = data["gdp"]
        short = short_region_name(meta["name"])
        canonical = BY_KATO[code]
        states.append({"fips": code, "abbr": meta["abbr"], "name": short,
                       "name_ru": canonical[2], "name_kk": canonical[3], "name_en": canonical[4], **data,
                       "ranks": {y["key"]: None for y in YIELDS}, "label": label_anchor(grid, world["owner"], i, short),
                       "land": land_shares(world, i), "energy": None})
    cities = cities_from_wikidata(world, wikidata_rows,
                                  bns_city_populations(census["district_population"]), osm_places)
    housing_names = {
        "Astana": "Астана", "Almaty": "Алматы", "Shymkent": "Шымкент", "Aktau": "Актау", "Aktobe": "Актобе",
        "Atyrau": "Атырау", "Zhezkazgan": "Жезказган", "Kokshetau": "Кокшетау", "Karagandy": "Караганда",
        "Konaev": "Конаев", "Kostanay": "Костанай", "Kyzylorda": "Кызылорда", "Uralsk": "Уральск",
        "Ust-Kamenogorsk": "Усть-Каменогорск", "Pavlodar": "Павлодар", "Petropavlovsk": "Петропавловск",
        "Semey": "Семей", "Taldykurgan": "Талдыкорган", "Taraz": "Тараз", "Turkistan": "Туркестан",
    }
    cities_by_name = {}
    for city in cities:
        for field in ("name", "name_ru", "name_kk", "name_en"):
            if city.get(field):
                cities_by_name[_normal(city[field])] = city
    housing_by_state = {}
    for source_name, row in housing["cities"].items():
        city = cities_by_name.get(_normal(housing_names[source_name]))
        if city is None:
            raise ValueError(f"BNS housing city is absent from cities.json: {source_name}")
        city.update({"home_value": row["new"], "housing_resale_m2": row["resale"], "median_rent": row["rent"],
                     "housing_as_of": housing["as_of"], "housing_unit": housing["unit"]})
        city.setdefault("source_refs", {})["housing"] = ["kz_bns_housing", housing["as_of"]]
        owner = world["owner"][city["cell"]]
        if owner < 0:
            raise ValueError(f"BNS housing city is outside a Kazakhstan region: {city['name']}")
        if owner in housing_by_state:
            raise ValueError(f"BNS housing has more than one published city for region index {owner}")
        housing_by_state[owner] = row["new"]
        states[owner]["home_value"] = row["new"]
        states[owner]["housing_level"] = "крупный город региона"
        states[owner]["housing_as_of"] = housing["as_of"]
        states[owner]["source_refs"]["housing"] = ["kz_bns_housing", housing["as_of"]]
    for key in ("food", "production", "gold", "science", "culture"):
        ordered = sorted((s for s in states if s["yields"][key] is not None), key=lambda s: -s["yields"][key])
        for rank, state in enumerate(ordered, 1): state["ranks"][key] = rank
    national = econ(); national["population"] = current_population["national"]
    national.update({**labor["national"], "median_income": wages["national"]["average_monthly"],
                     "home_value": housing["national"]["new"], "median_rent": housing["national"]["rent"],
                     "housing_resale_m2": housing["national"]["resale"], "housing_as_of": housing["as_of"],
                     "housing_unit": housing["unit"], "higher_education_students": higher_education["national"],
                     "source_refs": {"employed": ["kz_bns_labor", labor["as_of"]],
                                     "unemployment": ["kz_bns_labor", labor["as_of"]],
                                     "salary": ["kz_bns_wages", wages["as_of"]],
                                     "housing": ["kz_bns_housing", housing["as_of"]]}})
    national_employment = employment.get("national", {})
    national["employed"] = national_employment.get("total")
    for yield_key in ("food", "production", "science", "culture"):
        national["yields"][yield_key] = national_employment.get(yield_key)
        national["yield_jobs"][yield_key] = national_employment.get(yield_key)
    national["jobs"] = {oked: national_employment.get(yield_key) for oked, yield_key in OKED_JOBS.items()}
    national["gdp"] = sum(s["gdp"] or 0 for s in states) or None
    national["gdp_year"] = max((s["gdp_year"] for s in states if s["gdp_year"]), default=None)
    national["yields"]["gold"] = national["gdp"]
    # MacroRadar remains preferred for regional totals.  It currently has no
    # complete approved population series, so a city sum is not promoted to a
    # national estimate.
    write_web("cities.json", cities); write_web("states.json", states)
    write_web("nation.json", {"vintage": "БНС: население на 1 октября 2026 года, занятость за III квартал 2026 года", "year": 2026,
                               "gdp_vintage": economy.get("grp_vintage"), "nation": national, "yields": YIELDS,
                               "industries": OKED_INDUSTRIES,
                               "notes": ["Население регионов: БНС на 1 октября 2026 года. Занятость: БНС, III квартал 2026 года. ВРП опубликован только для регионов: Gold городов остаётся null."]})

    district_population = match_district_population(bounds["counties"], census["district_population"])
    projection = MapProjection(**world["projection"])
    county_records = []
    for county_index, county in enumerate(bounds["counties"]):
        area = polygon_area_km2(county["rings"], projection)
        population = district_population[county_index]
        code = _region_code(county)
        cells = [cell for cell, index in enumerate(world["county"]) if index == county_index]
        land = county_land_shares(world, county_index)
        county_records.append({"geoid": county["geoid"], "name": county["name"], "state": f"KZ-{code}",
                               "population": population, "population_as_of": census["district_population"]["as_of"],
                               "land_km2": round(area, 1), "density": round(population / area, 2) if area else None,
                               **land, "cell": cells[0] if cells else None,
                               "cell_reason": None if cells else "Ни один центр гекса не попал в границу этой административной единицы."})

    # Regional values are spread over owned land cells. District density uses
    # the exact OSM polygon area in the equal-area map projection.
    def cells_for(idx): return [i for i, o in enumerate(world["owner"]) if o == idx]
    lens_defs = []
    metrics = [("unemployment", "Безработица", "доля рабочей силы", "pct", "linear", "bad", "unemployment",
                "Уровень безработицы = безработные / рабочая сила. III квартал 2026 года. БНС, выборочное обследование занятости."),
               ("salary", "Зарплата", "тенге в месяц", "int", "log", "good", "median_income",
                "Среднемесячная номинальная зарплата = фонд начисленной зарплаты / фактическая численность работников / 3 месяца. II квартал 2026 года, БНС."),]
    for lid, name, unit, fmt, scale, higher, field, tooltip in metrics:
        values = [None] * grid.size
        for idx, st in enumerate(states):
            v = st[field]
            for cell in cells_for(idx): values[cell] = v
        if any(v is not None for v in values):
            lens_defs.append(lens(values, lid, name, unit, fmt, scale, higher, tooltip,
                                  "kz_bns_labor" if lid == "unemployment" else "kz_bns_wages"))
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
    mechanics_lenses = [
        ("migration_net", "Сальдо межрегиональной миграции", "человек", "int", "linear", "neutral",
         lambda s: s["migration"]["net"], "kz_bns_migration",
         "Сальдо = прибывшие из других регионов минус выбывшие в другие регионы. 2025 год. Это наблюдаемые перемещения, не причинная оценка привлекательности."),
        ("higher_education_students", "Студенты вузов", "человек", "int", "log", "neutral",
         lambda s: s["higher_education_students"], "kz_bns_higher_education",
         "Число студентов организаций высшего и послевузовского образования в регионе на начало 2025/26 учебного года."),
        ("age_65_plus", "Население 65 лет и старше", "доля населения", "pct", "linear", "neutral",
         lambda s: s["age"]["shares"]["age_65_plus"], "kz_bns_age",
         "Доля = сумма опубликованных возрастных групп 65 лет и старше / население всех возрастов. На начало 2026 года."),
    ]
    for lid, name, unit, fmt, scale, higher, getter, source, description in mechanics_lenses:
        values = [None] * grid.size
        for idx, state in enumerate(states):
            for cell in cells_for(idx):
                values[cell] = getter(state)
        lens_defs.append(lens(values, lid, name, unit, fmt, scale, higher, description, source))
    housing_values = [None] * grid.size
    for state_index, value in housing_by_state.items():
        for cell in cells_for(state_index):
            housing_values[cell] = value
    housing_tooltip = ("Уровень: крупный город региона. Цена нового жилья за м² в 20 опубликованных крупных городах, октябрь 2026 года. "
                       "Значение города распространяется на гексы его региона только для сравнения покрытия. Это не цена всей области и не стоимость земли.")
    lens_defs.append(lens(housing_values, "housing_new_m2", "Новое жильё", "тенге за м²", "int", "log", "neutral",
                          housing_tooltip, "kz_bns_housing"))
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
               "forest", "crop", "pasture", "developed", "cbsa", "cell", "cell_reason"]
    field_meta = {
        "geoid": ("Идентификатор границы", "text", "", "kz_boundaries", "Идентификатор объекта в официальной выгрузке границ."),
        "name": ("Название", "text", "", "kz_boundaries", "Название административной единицы в выгрузке границ."),
        "state": ("Регион", "text", "", "kz_boundaries", "Код региона KZ плюс двухзначный префикс КАТО."),
        "population": ("Население", "int", "человек", "kz_census2021", "БНС: численность населения района или города областного значения на начало 2025 года."),
        "population_as_of": ("Дата населения", "text", "", "kz_census2021", "Дата, на которую БНС опубликовало численность населения."),
        "land_km2": ("Площадь суши", "km2", "км²", "kz_boundaries", "Площадь границы OSM в равновеликой проекции."),
        "density": ("Плотность населения", "float", "человек на км²", "kz_census2021", "Население БНС, делённое на площадь границы OSM."),
        "forest": ("Лес", "pct", "доля суши", "kz_worldcover", "Доля леса 0..1 по семплам WorldCover внутри административной единицы."),
        "crop": ("Пашня", "pct", "доля суши", "kz_worldcover", "Доля пашни 0..1 по семплам WorldCover внутри административной единицы."),
        "pasture": ("Пастбища", "pct", "доля суши", "kz_worldcover", "WorldCover не выделяет пастбища отдельно, поэтому значение отсутствует."),
        "developed": ("Застроенная территория", "pct", "доля суши", "kz_worldcover", "Доля застроенной территории 0..1 по семплам WorldCover внутри административной единицы."),
        "cbsa": ("Городская агломерация", "text", "", None, "Для Казахстана сопоставимый открытый справочник городских агломераций не опубликован."),
        "cell": ("Клетка карты", "int", "индекс гекса", "kz_boundaries", "Первый гекс, центр которого находится внутри границы. Для малых единиц может отсутствовать."),
        "cell_reason": ("Причина отсутствия клетки", "text", "", "kz_boundaries", "Причина null в поле cell; null, когда клетка определена."),
    }
    pct_missing = {"poverty", "foreign_born", "bachelors", "broadband", "commute", "homeownership", "uninsured"}
    text_missing = {"income": "Доход", "home_value": "Стоимость жилья", "median_age": "Медианный возраст"}
    fields = []
    for column in columns:
        meta = field_meta.get(column)
        if meta is None:
            label = text_missing.get(column, {"poverty": "Бедность", "foreign_born": "Родившиеся за рубежом",
                    "bachelors": "Высшее образование", "broadband": "Широкополосный интернет",
                    "commute": "Время в пути", "homeownership": "Собственное жильё",
                    "uninsured": "Без медицинского страхования"}.get(column, column))
            fmt = "pct" if column in pct_missing else "float" if column == "median_age" else "int"
            meta = (label, fmt, "доля" if fmt == "pct" else "", None,
                    "Сопоставимое опубликованное машиночитаемое значение для этой административной единицы отсутствует.")
        label, fmt, unit, source, description = meta
        fields.append({"key": column, "label": label, "format": fmt, "unit": unit,
                       "higher_is": "neutral", "source": source, "description": description})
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
                or source.get("id") not in {"kz_wikidata_cities", "kz_census2021"} or not source.get("as_of"):
            problems.append(f"{city.get('id')}: нет года оценки или источника")
    if problems:
        return [("FAIL", f"cities.json: {problem}") for problem in problems[:12]]
    years = [city["year"] for city in cities]
    return [("PASS", f"cities.json: {len(cities)} городов, годы оценки {min(years)}…{max(years)}, у каждого есть источник")]
