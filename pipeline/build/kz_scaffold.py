"""Phase 1 browser scaffolding. Later phases replace these null-only economic files."""

from ..core.store import load_interim, save_interim, write_web
from .states import label_anchor, land_shares
from .kz_phase4 import build_phase4
from ..core.hexgrid import HexGrid

REQUIRES = ["_kz_world", "kz_boundaries"]
PRODUCES = ["_kz_scaffold"]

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


def build():
    world = load_interim("_kz_world"); bounds = load_interim("kz_boundaries"); grid = HexGrid(**world["grid"])
    states = []
    for i, meta in enumerate(bounds["states"]):
        states.append({"fips": meta["fips"], "abbr": meta["abbr"], "name": meta["name"], **econ(),
                       "ranks": {y["key"]: None for y in YIELDS}, "label": label_anchor(grid, world["owner"], i, meta["name"]),
                       "land": land_shares(world, i), "energy": None})
    write_web("cities.json", []); write_web("states.json", states)
    write_web("nation.json", {"vintage": "Фаза 1: социально-экономические данные не загружены", "year": 2026,
                               "gdp_vintage": None, "nation": econ(), "yields": YIELDS, "industries": {}})
    write_web("lenses.json", {"vintage": "Фаза 1", "groups": [], "lenses": []})
    write_web("resources.json", {"types": [], "items": [], "summary": {"note": "Фаза 4", "national": {}, "states": {}}})
    columns = ["geoid", "name", "state", "population", "land_km2", "density", "income", "home_value", "poverty",
               "median_age", "foreign_born", "bachelors", "broadband", "commute", "homeownership", "uninsured",
               "forest", "crop", "pasture", "developed", "cbsa", "cell"]
    fields = [{"key": c, "label": c, "format": "text" if c in {"geoid", "name", "state", "cbsa"} else "int",
               "unit": "", "higher_is": "neutral", "source": "kz_boundaries", "description": "Фаза 1"} for c in columns]
    rows = [[c["geoid"], c["name"], None, *([None] * (len(columns) - 3))] for c in bounds["counties"]]
    write_web("counties.json", {"vintage": "Фаза 1", "fields": fields, "columns": columns, "rows": rows})
    build_phase4()
    save_interim("_kz_scaffold", {"version": 1})
