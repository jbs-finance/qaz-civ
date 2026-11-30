"""Kazakhstan social, regional and lens files.

The files retain the upstream contracts.  MacroRadar is the only approved
machine-readable regional source at this point; unavailable BNS, city and GRP
data deliberately remain null instead of being estimated.
"""

import json
import re
from pathlib import Path

from ..core.store import load_interim, load_interim_payload, save_interim, write_web
from ..core.kz_regions import BY_KATO, short_region_name
from .states import label_anchor, land_shares
from .kz_phase4 import build_phase4
from ..core.hexgrid import HexGrid
from ..core.geo import MapProjection
from .cities import add_ranks, nearest_land, free_cell

REQUIRES = ["_kz_world", "kz_boundaries", "kz_macroradar", "kz_support_map", "kz_wikidata_cities", "kz_unesco", "kz_employment", "kz_census2021"]
PRODUCES = ["_kz_scaffold", "cities.json", "states.json", "nation.json", "lenses.json", "counties.json", "resources.json"]



YIELDS = [
    {"key": "food", "icon": "y-food", "emoji": "🌾", "label": "Еда", "color": "#7fbf3f", "unit": "workers", "description": "Нет данных в фазе 1."},
    {"key": "production", "icon": "y-production", "emoji": "⚙️", "label": "Производство", "color": "#c28b50", "unit": "workers", "description": "Нет данных в фазе 1."},
    {"key": "gold", "icon": "y-gold", "emoji": "●", "label": "ВРП", "color": "#d8bd4b", "unit": "usd", "description": "Нет данных в фазе 1."},
    {"key": "science", "icon": "y-science", "emoji": "🔬", "label": "Наука", "color": "#58a7d8", "unit": "workers", "description": "Нет данных в фазе 1."},
    {"key": "culture", "icon": "y-culture", "emoji": "🎭", "label": "Культура", "color": "#b276cc", "unit": "workers", "description": "Нет данных в фазе 1."},
]

# Direct P31 values returned by the source query.  P31 is optional only to
# remain compatible with the cached response made before it was requested.
SETTLEMENT_P31 = {"Q515", "Q2456318", "Q3957", "Q486972", "Q5084", "Q532"}
REPUBLICAN_CITY_NAMES = {"Q1520": "Астана", "Q35493": "Алматы", "Q485324": "Шымкент"}
SHARED_HEX_GROUPS = (frozenset({"Q2378055", "Q4309425"}),)  # Жетысай, Мырзакент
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


def _may_share_hex(qid, occupants):
    return any(qid in group and occupants <= group for group in SHARED_HEX_GROUPS)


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
    return {"id": lid, "group": "people" if lid in {"density", "unemployment"} else "prosperity", "name": name,
            "icon": f"l-{lid}", "emoji": "●", "unit": unit, "format": fmt, "scale": scale,
            "domain": domain, "ramp": ["#1b1035", "#4b2377", "#9a3b8a", "#e0645e", "#f9b24a", "#fff3a8"],
            "higher_is": higher, "source": source, "description": description, "values": values,
            "note": "Значение распространяется на гексы региона. Ноль не используется вместо отсутствующего значения."}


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
    out, occupants = [], {}
    for qid, (year, population, row, (lon, lat)) in newest.items():
        x, y = proj(lon, lat); cell = grid.cell_at(x, y)
        if cell < 0 or owner[cell] < 0:
            cell = nearest_land(grid, owner, max(cell, 0), x, y, -1)
        if cell < 0:
            continue
        state = owner[cell]
        taken = set(occupants)
        if cell not in occupants or not _may_share_hex(qid, occupants[cell]):
            alternative = free_cell(grid, owner, taken, cell, x, y, state)
            if alternative is not None:
                cell = alternative
        occupants.setdefault(cell, set()).add(qid)
        abbr = f"KZ-{world['states'][state]}"
        name = _display_name(row)
        out.append({
            "id": qid, "name": name, "full": name, "states": [abbr], "metro": False,
            "capital": qid == "Q1520", "x": round(x, 1), "y": round(y, 1), "cell": cell,
            **econ(), "population": population, "year": year, "counties": [], "footprint": [cell], "pop_series": None,
            "source": {"id": "kz_wikidata_cities", "item": qid, "as_of": str(year),
                       "stated_in": row.get("stated_in"), "reference_url": row.get("reference_url")},
        })
    out.sort(key=lambda city: (-city["population"], city["id"]))
    add_ranks(out)
    return out


def build():
    world = load_interim("_kz_world"); bounds = load_interim("kz_boundaries"); grid = HexGrid(**world["grid"])
    macro = load_interim("kz_macroradar")["rows"]
    bns_economy = load_interim_payload("kz_employment")
    grp = bns_economy.get("data", bns_economy).get("grp", {})
    wikidata_rows = load_interim("kz_wikidata_cities")["rows"]
    # Titles in the current public catalog are intentionally matched by their
    # semantic Russian words, not by volatile legacy geo ids.
    states = []
    for i, meta in enumerate(bounds["states"]):
        code = meta["fips"]
        population, pop_sid, pop_date = metric(macro, code, "численность", "населения")
        wiki_year, wiki_population, wiki_row = regional_wikidata_population(wikidata_rows, code, meta["name"])
        if population is None and wiki_population is not None:
            population, pop_sid, pop_date = wiki_population, "kz_wikidata_cities", str(wiki_year)
        employed, emp_sid, emp_date = metric(macro, code, "занят")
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
        if code in grp:
            data["gdp"] = grp[code]["value"]
            data["gdp_year"] = int(grp[code]["period"][:4])
            data["yields"]["gold"] = data["gdp"]
        short = short_region_name(meta["name"])
        states.append({"fips": code, "abbr": meta["abbr"], "name": short, **data,
                       "ranks": {y["key"]: None for y in YIELDS}, "label": label_anchor(grid, world["owner"], i, short),
                       "land": land_shares(world, i), "energy": None})
    for key in ("population", "employed"):
        ordered = sorted((s for s in states if s[key] is not None), key=lambda s: -s[key])
        for n, state in enumerate(ordered, 1): state.setdefault("ranks", {})[key] = n
    cities = cities_from_wikidata(world, wikidata_rows)
    for key in ("gold",):
        ordered = sorted((s for s in states if s["yields"][key] is not None), key=lambda s: -s["yields"][key])
        for rank, state in enumerate(ordered, 1): state["ranks"][key] = rank
    national = econ(); national["population"] = sum(s["population"] or 0 for s in states) or None; national["employed"] = sum(s["employed"] or 0 for s in states) or None
    national["gdp"] = sum(s["gdp"] or 0 for s in states) or None
    national["gdp_year"] = max((s["gdp_year"] for s in states if s["gdp_year"]), default=None)
    national["yields"]["gold"] = national["gdp"]
    # MacroRadar remains preferred for regional totals.  It currently has no
    # complete approved population series, so a city sum is not promoted to a
    # national estimate.
    write_web("cities.json", cities); write_web("states.json", states)
    write_web("nation.json", {"vintage": "MacroRadar: последние доступные региональные наблюдения", "year": 2026,
                               "gdp_vintage": bns_economy.get("vintage"), "nation": national, "yields": YIELDS, "industries": {},
                               "notes": ["Города от 10 000 жителей: Wikidata CC0, только датированные утверждения с координатами и P1938 или P131. ВРП БНС опубликован только для регионов: Gold городов остаётся null."]})
    # Regional values are spread over owned land cells only.  Density is not
    # fabricated: WorldPop's polygon API was not run for this build.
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
    write_web("lenses.json", {"vintage": "MacroRadar: последние доступные значения", "groups": [{"id": "people", "name": "Люди"}, {"id": "prosperity", "name": "Экономика"}], "lenses": lens_defs})
    write_web("resources.json", {"types": [], "items": [], "summary": {"note": "Фаза 4", "national": {}, "states": {}}})
    columns = ["geoid", "name", "state", "population", "land_km2", "density", "income", "home_value", "poverty",
               "median_age", "foreign_born", "bachelors", "broadband", "commute", "homeownership", "uninsured",
               "forest", "crop", "pasture", "developed", "cbsa", "cell"]
    fields = [{"key": c, "label": c, "format": "text" if c in {"geoid", "name", "state", "cbsa"} else "int",
               "unit": "", "higher_is": "neutral", "source": "kz_boundaries", "description": "Нет опубликованного машиночитаемого значения."} for c in columns]
    rows = [[c["geoid"], c["name"], None, *([None] * (len(columns) - 3))] for c in bounds["counties"]]
    write_web("counties.json", {"vintage": "Фаза 1", "fields": fields, "columns": columns, "rows": rows})
    build_phase4()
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
