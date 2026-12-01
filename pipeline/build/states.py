"""States: the same economic profile as a city (ACS 1-year + BEA GDP), ranks, and a label anchor.

Also land-cover shares over the state's hexes and the MW of the power plants mapped in resources.json
(only the sites above each type's threshold, so not the state's total capacity).

Ranks are among the lower 48 + DC (1 = largest). The label anchor is the state's
"pole of inaccessibility" on the hex map (the hex farthest from the border, by hex
steps, or one nearly as deep that fits a bigger name), turned along the state's long axis
when that helps, and sized to fit the run of the state's own hexes through the anchor.
`size` assumes ~0.6 em per character; for very small states (RI, DE) the 14 km minimum
can exceed the state, so the frontend should still clamp or hide those labels.
"""

from __future__ import annotations

import json
import math
from collections import deque

from ..core.hexgrid import HexGrid
from ..core.kz_regions import ADMINISTRATIVE_CENTRES, BY_KATO, short_region_name
from ..core.paths import WEB_DATA
from ..core.store import load_interim, write_web
from .growth import Growth
from .yields import YIELDS, economy, gdp_profile
from .cities import KZ_YIELD_KEYS, kz_economy

REQUIRES = ["_world", "census_boundaries", "acs_1yr", "bea_gdp", "pep_population", "resources.json"]
PRODUCES = ["states.json"]

MIN_LABEL_KM, MAX_LABEL_KM = 14.0, 110.0  # suggested font height range, map km


def label_anchor(grid: HexGrid, owner: list[int], s: int, name: str) -> dict | None:
    """{x, y, angle, size} for state index `s`, or None if it owns no hex (e.g. DC).

    angle: degrees, clockwise on screen (y down), in (-90, 90]. size: suggested font height in map km.
    """
    cells = [i for i, o in enumerate(owner) if o == s]
    if not cells:
        return None
    # Multi-source BFS from the border hexes inward.
    dist = {}
    queue = deque()
    for c in cells:
        nb = grid.neighbours(c)
        if len(nb) < 6 or any(owner[n] != s for n in nb):
            dist[c] = 0
            queue.append(c)
    while queue:
        c = queue.popleft()
        for n in grid.neighbours(c):
            if owner[n] == s and n not in dist:
                dist[n] = dist[c] + 1
                queue.append(n)
    pts = {c: grid.center(*grid.col_row(c)) for c in cells}
    mx = sum(p[0] for p in pts.values()) / len(cells)
    my = sum(p[1] for p in pts.values()) / len(cells)

    # Principal axis of the hex centres. Labels stay horizontal unless tilting them
    # along a clearly elongated state (at most 45°) allows a much bigger name.
    sxx = sum((p[0] - mx) ** 2 for p in pts.values())
    syy = sum((p[1] - my) ** 2 for p in pts.values())
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts.values())
    theta = 0.5 * math.atan2(2 * sxy, sxx - syy)  # (-90°, 90°], clockwise on screen
    angles = [0.0] + ([theta] if 1 <= abs(math.degrees(theta)) <= 45 else [])
    step = grid.radius / 4

    def reach(x: float, y: float, ux: float, uy: float) -> float:
        """Distance (km) from (x, y) along (ux, uy) before leaving the state's hexes."""
        t = 0.0
        while True:
            c = grid.cell_at(x + (t + step) * ux, y + (t + step) * uy)
            if c < 0 or owner[c] != s:
                return t + step / 2
            t += step

    def fit(c: int, t: float) -> float:
        """Font height (km) for a label centred on hex c at angle t: ~0.6 em per character
        over 90% of the local run through c, and no taller than 80% of the local breadth.
        The run is then re-measured along the label's top and bottom edges (twice), so the
        whole box, not just its centre line, stays inside the state."""
        (x, y), ux, uy = pts[c], math.cos(t), math.sin(t)
        across = 2 * min(reach(x, y, -uy, ux), reach(x, y, uy, -ux))
        h, offsets = 0.8 * across, [0.0]
        for _ in range(3):
            along = min(
                2 * min(reach(x - o * uy, y + o * ux, ux, uy), reach(x - o * uy, y + o * ux, -ux, -uy))
                for o in offsets
            )
            h = min(h, 0.9 * along / (0.6 * max(len(name), 4)))
            offsets = [0.0, h / 2, -h / 2]
        return h

    # Candidates: the pole of inaccessibility and hexes nearly as deep; pick the one (and angle)
    # that fits the biggest label, a tilted label only if it is 25% bigger than a flat one.
    far = max(dist.values())
    best = None
    for c in cells:
        if dist[c] < far - 1:
            continue
        for t in angles:
            size = fit(c, t) / (1.25 if t else 1.0)
            score = (round(size), -math.hypot(pts[c][0] - mx, pts[c][1] - my))
            if best is None or score > best[0]:
                best = (score, c, t, size * (1.25 if t else 1.0))
    _, pole, angle, size = best
    px, py = pts[pole]
    return {
        "x": round(px, 1),
        "y": round(py, 1),
        "angle": round(math.degrees(angle), 1),
        "size": round(max(MIN_LABEL_KM, min(MAX_LABEL_KM, size)), 1),
    }


PCT_KEYS = ["forest", "crop", "pasture", "grass", "shrub", "wetland", "developed"]
ENERGY_NOTE = ("Only the power plants and wind/solar/battery clusters mapped as resources, each above its type's "
               "size threshold (e.g. gas plants of 1,500 MW or more), are counted: this is not the state's total "
               "generating capacity.")


def land_shares(world: dict, s: int) -> dict | None:
    """Mean world `pct` (0..100) over the state's cells with land-cover samples, as 0..1 fractions."""
    pct, cover, owner = world.get("pct"), world.get("cover"), world["owner"]
    if not pct or not cover:
        return None
    cells = [i for i, o in enumerate(owner) if o == s and cover[i]]
    if not cells:
        return None
    return {k: round(sum(pct[k][i] for i in cells) / len(cells) / 100, 3) for k in PCT_KEYS}


def energy_by_state() -> dict[str, dict] | None:
    """abbr → {unit, total, by_type, sites, note} summed from resources.json items of every MW type
    (states without a mapped site get zeros under "", the default row); None if resources.json is not built."""
    path = WEB_DATA / "resources.json"
    if not path.exists():
        return None
    res = json.loads(path.read_text())
    mw_types = [t["id"] for t in res["types"] if t["unit"] == "MW"]
    mw: dict[str, dict] = {}
    sites: dict[str, dict] = {}
    for it in res["items"]:
        if it["type"] in mw_types and it.get("state"):
            mw.setdefault(it["state"], dict.fromkeys(mw_types, 0))[it["type"]] += it["value"] or 0
            sites.setdefault(it["state"], dict.fromkeys(mw_types, 0))[it["type"]] += 1
    out = {}
    for abbr in ["", *mw]:
        by_type = {k: round(v) for k, v in mw.get(abbr, dict.fromkeys(mw_types, 0)).items()}
        out[abbr] = {"unit": "MW", "total": sum(by_type.values()), "by_type": by_type,
                     "sites": sites.get(abbr, dict.fromkeys(mw_types, 0)), "note": ENERGY_NOTE}
    return out


KZ_YIELDS = [
    {"key": "food", "icon": "y-food", "emoji": "🌾", "label": "Еда", "color": "#7fbf3f",
     "unit": "workers", "description": "Занятые в секции A ОКЭД: сельское, лесное и рыбное хозяйство."},
    {"key": "production", "icon": "y-production", "emoji": "⚙️", "label": "Производство",
     "color": "#c28b50", "unit": "workers",
     "description": "Занятые в секциях B, C, D, E и F ОКЭД: промышленность и строительство."},
    {"key": "gold", "icon": "y-gold", "emoji": "●", "label": "ВРП", "color": "#d8bd4b",
     "unit": "million_kzt", "description": "Валовой региональный продукт в миллионах тенге."},
    {"key": "science", "icon": "y-science", "emoji": "🔬", "label": "Наука", "color": "#58a7d8",
     "unit": "workers",
     "description": "Занятые в секциях M и P ОКЭД: профессиональная, научная и техническая деятельность, образование."},
    {"key": "culture", "icon": "y-culture", "emoji": "🎭", "label": "Культура", "color": "#b276cc",
     "unit": "workers", "description": "Занятые в секции R ОКЭД: искусство, развлечения и отдых."},
]

KZ_OKED_JOBS = {"A": "food", "B-F": "production", "M,P": "science", "R": "culture"}
KZ_OKED_INDUSTRIES = {
    "A": "Секция A ОКЭД: сельское, лесное и рыбное хозяйство",
    "B-F": "Секции B, C, D, E и F ОКЭД: промышленность и строительство",
    "M,P": "Секции M и P ОКЭД: профессиональная, научная и техническая деятельность, образование",
    "R": "Секция R ОКЭД: искусство, развлечения и отдых",
}


def _latest_kz(rows, code, words):
    candidates = [
        row for row in rows
        if row["kato"] == code and all(word in (row.get("name") or "").lower() for word in words)
    ]
    return max(candidates, key=lambda row: str(row.get("as_of", "")), default=None)


def _kz_metric(rows, code, *words):
    row = _latest_kz(rows, code, tuple(word.lower() for word in words))
    return (
        row["value"] if row else None,
        row["series_id"] if row else None,
        row.get("as_of") if row else None,
    )


def build_kz_states(*, world, bounds, economy, census, migration, labor, wages,
                    housing, higher_education, age, livestock, wikidata_rows, housing_by_state,
                    taldau=None, macro=None):
    """Write the 20 KZ region rows using region-granularity values only."""
    grid = HexGrid(**world["grid"])
    grp = economy.get("grp", {})
    employment = economy.get("employment", {})
    current_population = census["population"]
    states = []
    for index, meta in enumerate(bounds["states"]):
        code = meta["fips"]
        population = current_population["states"].get(code)
        population_source, population_as_of = "kz_census2021", current_population["as_of"]
        employment_row = employment.get("regions", {}).get(code, {})
        labor_row = labor["regions"][code]
        def tvalue(key, default=None):
            return taldau[key]["regions"][code] if taldau and key in taldau else default
        data = kz_economy()
        data.update({
            "population": round(population) if population is not None else None,
            "employed": round(labor_row["employed"]) if labor_row["employed"] is not None else None,
            "median_income": tvalue("income", wages["regions"][code]["average_monthly"]),
            "salary": wages["regions"][code]["average_monthly"],
            "unemployment": labor_row["unemployment"],
            "support_coverage": None,
            "gdp_per_capita": tvalue("gdp_per_capita"),
            "grp_growth": tvalue("grp_volume_growth"),
            "investment": tvalue("investment"),
            "industry": tvalue("industry"),
            "agriculture": tvalue("agriculture"),
            "income": tvalue("income"),
            "prices": tvalue("prices"),
            "labor_force": labor_row["labor_force"],
            "unemployed": labor_row["unemployed"],
            "migration": {**migration["regions"][code], "as_of": migration["as_of"]},
            "higher_education_students": higher_education["regions"][code]["students"],
            "higher_education_as_of": higher_education["as_of"],
            "age": {**age["regions"][code], "as_of": age["as_of"]},
            "livestock": {**livestock["regions"][code], "as_of": livestock["as_of"], "unit": livestock["unit"]},
            "source_refs": {
                "population": [population_source, population_as_of],
                "employed": ["kz_bns_labor", labor["as_of"]],
                "unemployment": ["kz_bns_labor", labor["as_of"]],
                "salary": ["kz_bns_wages", wages["as_of"]],
                "support": ["kz_support_map", None],
                "migration": ["kz_bns_migration", migration["as_of"]],
                "higher_education_students": ["kz_bns_higher_education", higher_education["as_of"]],
                "age": ["kz_bns_age", age["as_of"]],
                "livestock": ["kz_bns_livestock", livestock["as_of"]],
            },
        })
        data["population_as_of"] = population_as_of
        data["employment_as_of"] = labor["as_of"]
        if taldau:
            data["source_refs"].update({
                "gdp": ["kz_bns_taldau", taldau["gdp"]["as_of"]],
                "gdp_per_capita": ["kz_bns_taldau", taldau["gdp_per_capita"]["as_of"]],
                "growth": ["kz_census2021", taldau["population_growth"]["as_of"]],
                "grp_growth": ["kz_bns_taldau", taldau["grp_volume_growth"]["as_of"]],
                "investment": ["kz_bns_taldau", taldau["investment"]["as_of"]],
                "industry": ["kz_bns_taldau", taldau["industry"]["as_of"]],
                "agriculture": ["kz_bns_taldau", taldau["agriculture"]["as_of"]],
                "income": ["kz_bns_taldau", taldau["income"]["as_of"]],
                "prices": ["kz_bns_taldau", taldau["prices"]["as_of"]],
            })
            data["growth"] = taldau["population_growth"]["regions"][code]
            data["growth_years"] = taldau["population_growth"]["periods"][code]
        for yield_key in ("food", "production", "science", "culture"):
            data["yields"][yield_key] = employment_row.get(yield_key)
            data["yield_jobs"][yield_key] = employment_row.get(yield_key)
        data["jobs"] = {oked: employment_row.get(yield_key) for oked, yield_key in KZ_OKED_JOBS.items()}
        if taldau:
            data["gdp"] = taldau["gdp"]["regions"][code]
            data["gdp_year"] = int(taldau["gdp"]["as_of"].split(".")[-1])
            data["yields"]["gold"] = data["gdp"]
        elif code in grp:
            data["gdp"] = grp[code]["value"]
            data["gdp_year"] = int(grp[code]["period"][:4])
            data["yields"]["gold"] = data["gdp"]
        short = short_region_name(meta["name"])
        canonical = BY_KATO[code]
        centre_id = ADMINISTRATIVE_CENTRES[code]
        states.append({
            "fips": code, "abbr": meta["abbr"], "name": short,
            "name_ru": canonical[2], "name_kk": canonical[3], "name_en": canonical[4],
            **data,
            "ranks": {key: None for key in KZ_YIELD_KEYS},
            "administrative_center": {
                "city_id": centre_id,
                "kind": "republican_city" if code in {"71", "75", "79"} else "regional_capital",
                "property": "P31" if code in {"71", "75", "79"} else "P36",
                "source": "kz_wikidata_cities",
                "url": f"https://www.wikidata.org/wiki/{centre_id}",
            },
            "label": label_anchor(grid, world["owner"], index, short),
            "land": land_shares(world, index), "energy": None,
        })

    for state_index, value in housing_by_state.items():
        state = states[state_index]
        state["home_value"] = value
        state["housing_level"] = "крупный город региона"
        state["housing_as_of"] = housing["as_of"]
        state["source_refs"]["housing"] = ["kz_bns_housing", housing["as_of"]]

    for key in KZ_YIELD_KEYS:
        ordered = sorted((state for state in states if state["yields"][key] is not None),
                         key=lambda state: -state["yields"][key])
        for rank, state in enumerate(ordered, 1):
            state["ranks"][key] = rank
    write_web("states.json", states)
    return states


def build() -> None:
    world = load_interim("_world")
    acs_all = load_interim("acs_1yr")
    acs = acs_all["geos"]
    growth = Growth(load_interim("pep_population"), acs_all["year"])  # Census estimates, see growth.py
    bea = load_interim("bea_gdp")
    grid = HexGrid(**world["grid"])
    owner = world["owner"]
    names = {s["fips"]: s for s in load_interim("census_boundaries")["states"]}

    energy = energy_by_state()
    if energy is None:
        print("    resources.json not built yet: energy left null")
    states = []
    for i, fips in enumerate(world["states"]):
        meta = names.get(fips, {"abbr": None, "name": fips})
        rec = acs.get("0400000US" + fips, {})
        econ = economy(rec, gdp_profile(bea["states"].get(fips), bea["year"]))
        states.append(
            {
                "fips": fips,
                "abbr": meta["abbr"],
                "name": meta["name"],
                **econ,
                "growth": growth.state(fips),
                "growth_years": growth.years,
                "ranks": {},
                "label": label_anchor(grid, owner, i, meta["name"]),
                "land": land_shares(world, i),
                "energy": dict(energy.get(meta["abbr"]) or energy[""]) if energy is not None else None,
            }
        )
    for y in YIELDS:
        key = y["key"]
        ranked = sorted((s for s in states if s["yields"][key] is not None), key=lambda s: -s["yields"][key])
        for r, s in enumerate(ranked, 1):
            s["ranks"][key] = r
        for s in states:
            s["ranks"].setdefault(key, None)
    write_web("states.json", states)
    no_label = [s["abbr"] for s in states if not s["label"]]
    print(f"    {len(states)} states" + (f"; no hexes (no label anchor): {', '.join(no_label)}" if no_label else ""))

