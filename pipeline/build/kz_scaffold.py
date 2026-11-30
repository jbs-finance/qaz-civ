"""Kazakhstan social, regional and lens files.

The files retain the upstream contracts.  MacroRadar is the only approved
machine-readable regional source at this point; unavailable BNS, city and GRP
data deliberately remain null instead of being estimated.
"""

from ..core.store import load_interim, load_interim_payload, save_interim, write_web
from ..core.kz_regions import BY_KATO
from .states import label_anchor, land_shares
from .kz_phase4 import build_phase4
from ..core.hexgrid import HexGrid

REQUIRES = ["_kz_world", "kz_boundaries", "kz_macroradar", "kz_support_map"]
PRODUCES = ["_kz_scaffold", "cities.json", "states.json", "nation.json", "lenses.json", "counties.json", "resources.json"]

YIELDS = [
    {"key": "food", "icon": "y-food", "emoji": "🌾", "label": "Еда", "color": "#7fbf3f", "unit": "workers", "description": "Нет данных в фазе 1."},
    {"key": "production", "icon": "y-production", "emoji": "⚙️", "label": "Производство", "color": "#c28b50", "unit": "workers", "description": "Нет данных в фазе 1."},
    {"key": "gold", "icon": "y-gold", "emoji": "●", "label": "ВРП", "color": "#d8bd4b", "unit": "usd", "description": "Нет данных в фазе 1."},
    {"key": "science", "icon": "y-science", "emoji": "🔬", "label": "Наука", "color": "#58a7d8", "unit": "workers", "description": "Нет данных в фазе 1."},
    {"key": "culture", "icon": "y-culture", "emoji": "🎭", "label": "Культура", "color": "#b276cc", "unit": "workers", "description": "Нет данных в фазе 1."},
]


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


def build():
    world = load_interim("_kz_world"); bounds = load_interim("kz_boundaries"); grid = HexGrid(**world["grid"])
    macro = load_interim("kz_macroradar")["rows"]
    # Titles in the current public catalog are intentionally matched by their
    # semantic Russian words, not by volatile legacy geo ids.
    states = []
    for i, meta in enumerate(bounds["states"]):
        code = meta["fips"]
        population, pop_sid, pop_date = metric(macro, code, "численность", "населения")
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
        states.append({"fips": code, "abbr": meta["abbr"], "name": meta["name"], **data,
                       "ranks": {y["key"]: None for y in YIELDS}, "label": label_anchor(grid, world["owner"], i, meta["name"]),
                       "land": land_shares(world, i), "energy": None})
    for key in ("population", "employed"):
        ordered = sorted((s for s in states if s[key] is not None), key=lambda s: -s[key])
        for n, state in enumerate(ordered, 1): state.setdefault("ranks", {})[key] = n
    national = econ(); national["population"] = sum(s["population"] or 0 for s in states) or None; national["employed"] = sum(s["employed"] or 0 for s in states) or None
    write_web("cities.json", []); write_web("states.json", states)
    write_web("nation.json", {"vintage": "MacroRadar: последние доступные региональные наблюдения", "year": 2026,
                               "gdp_vintage": None, "nation": national, "yields": YIELDS, "industries": {},
                               "notes": ["Города от 10 000 жителей и ВРП не опубликованы: у БНС пока не подтверждены лицензия и стабильный машиночитаемый файл."]})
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
    save_interim("_kz_scaffold", {"version": 2, "regions": len(states), "macro_rows": len(macro)})
