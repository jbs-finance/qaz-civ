"""Cities = metro/micro areas with ACS 1-year data, placed at their principal city.

Each city keeps its true position (x, y) and gets one land cell for its banner:
the cell under the principal city, snapped to the nearest US land cell when that
is water or foreign, and nudged up to 2 rings away when a bigger city already
holds it. GDP (Gold) is the sum of the metro's counties from BEA CAGDP2.
Population growth (2021 → the ACS year) comes from the Census population estimates, which
cover every year on today's metro borders (see growth.py).
For the City view each city also gets its member counties, a hex footprint (cells where most
county samples are member counties), its yearly population series, ranks among all cities and
its 5 nearest peers by population (see docs/DATA_CONTRACTS.md).
"""

from __future__ import annotations

import math
import re
from collections import defaultdict

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.kz_regions import ADMINISTRATIVE_CENTRES, BY_KATO
from ..core.store import load_interim, load_interim_payload, write_web
from ..sources.kz_census2021 import DISTRICT_POPULATION_URL
from .growth import Growth
from .yields import GDP_INDUSTRIES, INDUSTRY_LINES, YIELDS, bea_combos, economy, gdp_profile, sum_counties

REQUIRES = ["_world", "census_gazetteer", "acs_1yr", "acs_5yr", "cbsa_delineation", "bea_gdp", "pep_population"]
PRODUCES = ["cities.json", "nation.json"]

NON_CONUS = {"AK", "HI", "PR"}
CAPITAL_CBSA = "47900"  # Washington-Arlington-Alexandria, DC-VA-MD-WV
DISPLAY_NAME = {"Boise City": "Boise"}  # official CBSA names that read oddly on a map
HYPHENATED = {"Winston-Salem", "Wilkes-Barre", "Sedro-Woolley", "Lee's Summit", "Coeur d'Alene"}
PLACE_SUFFIX = re.compile(
    r" (city|town|village|borough|municipality|CDP|city and borough|urban county|"
    r"metropolitan government|consolidated government|unified government)\b.*$"
)


def parse_cbsa_name(full: str) -> tuple[str, list[str]]:
    """'Dallas-Fort Worth-Arlington, TX Metro Area' → ('Dallas', ['TX'])."""
    base = re.sub(r" (Metro|Micro) Area$", "", full)
    cities, _, states = base.rpartition(", ")
    first = cities
    for h in HYPHENATED:
        if cities.startswith(h):
            first = h
            break
    else:
        first = re.split(r"--|-|/", cities)[0]
    return first.strip(), states.split("-")


def name_matches(pname: str, name: str) -> bool:
    return pname == name or pname.startswith((name + " ", name + "-", name + "/"))


def principal_place(places_by_state: dict, name: str, state: str):
    """Fallback: the Gazetteer place best matching `name` in `state` (exact name first, then largest)."""
    best = None
    for p in places_by_state.get(state, ()):
        pname = p["name"]
        if not name_matches(pname, name):
            continue
        rest = PLACE_SUFFIX.sub("", pname)
        exact = rest == name or rest.startswith(name + "-")
        score = (exact, p["aland_km2"])
        if best is None or score > best[0]:
            best = (score, p)
    return best[1] if best else None


def delineated_place(principals: list[dict], places_by_geoid: dict, name: str, states: list[str]):
    """The OMB principal city that the CBSA title names first, as a Gazetteer place."""
    for p in principals:
        place = places_by_geoid.get(p["place_geoid"])
        if place and name_matches(PLACE_SUFFIX.sub("", p["name"]), name) and place["usps"] in states:
            return place
    return None


def ring_search(grid: HexGrid, start: int, max_rings: int):
    """Yield (ring, cell) for every cell within `max_rings` steps of `start`, nearest rings first."""
    seen = {start}
    frontier = [start]
    yield 0, start
    for ring in range(1, max_rings + 1):
        nxt = []
        for c in frontier:
            for n in grid.neighbours(c):
                if n not in seen:
                    seen.add(n)
                    nxt.append(n)
                    yield ring, n
        frontier = nxt


def nearest_land(grid: HexGrid, owner: list[int], cell: int, x: float, y: float, state: int, max_rings=8):
    """Nearest US land cell to (x, y), preferring `state`: the first ring with land, plus one more."""
    found_ring = None
    best = None
    for ring, c in ring_search(grid, cell, max_rings):
        if found_ring is not None and ring > found_ring + 1:
            break
        if owner[c] < 0:
            continue
        found_ring = ring if found_ring is None else found_ring
        cx, cy = grid.center(*grid.col_row(c))
        score = (owner[c] != state, math.hypot(cx - x, cy - y))
        if best is None or score < best[0]:
            best = (score, c)
    return best[1] if best else -1


def free_cell(grid: HexGrid, owner, taken: set, cell: int, x: float, y: float, state: int, max_rings=2):
    """Nearest untaken land cell within `max_rings`, preferring `state`; None if there is none."""
    best = None
    for ring, c in ring_search(grid, cell, max_rings):
        if owner[c] < 0 or c in taken:
            continue
        cx, cy = grid.center(*grid.col_row(c))
        score = (owner[c] != state, math.hypot(cx - x, cy - y))
        if best is None or score < best[0]:
            best = (score, c)
    return best[1] if best else None


FOOTPRINT_MAJORITY = 4  # of a cell's 7 county samples
PEERS = 5
RANK_KEYS = ["population", "gdp", "gdp_per_capita", "growth"] + [y["key"] for y in YIELDS]

# Kazakhstan keeps the upstream city contract, but a city is a dated
# settlement point rather than a CBSA.  These helpers live here so the city
# output has one owner even while kz_scaffold remains the phase orchestrator.
KZ_YIELD_KEYS = ("food", "production", "gold", "science", "culture")
SETTLEMENT_P31 = {"Q515", "Q2456318", "Q3957", "Q486972", "Q5084", "Q532"}
REPUBLICAN_CITY_NAMES = {"Q1520": "Астана", "Q35493": "Алматы", "Q485496": "Шымкент"}
_ADMIN_KATO = re.compile(r"^(?:\d{2}0{7}|\d{4}0{5})$")


def kz_economy() -> dict:
    """Empty upstream economic shape.  Unknown KZ city values stay null."""
    return {
        "population": None,
        "employed": None,
        "yields": {key: None for key in KZ_YIELD_KEYS},
        "yield_jobs": {key: None for key in KZ_YIELD_KEYS if key != "gold"},
        "jobs": {},
        "median_income": None,
        "median_rent": None,
        "home_value": None,
        "unemployment": None,
        "rent_burden": None,
        "gdp": None,
        "gdp_year": None,
        "growth": None,
        "growth_years": None,
    }


def _normal(value):
    return " ".join((value or "").casefold().replace("ё", "е").split())


def _bns_city_key(value):
    """Normalize Russian and Kazakh BNS spellings to the same city key."""
    return _normal(value).translate(str.maketrans("қғңүұіөһ", "кгнуииох"))


def _is_administrative_row(row, regional_names):
    """Reject regions and districts without relying on a new Wikidata fetch."""
    name = _normal(row.get("name"))
    if name in regional_names or "область" in name or "район" in name or "администрац" in name:
        return True
    return row.get("id") not in REPUBLICAN_CITY_NAMES and bool(
        _ADMIN_KATO.fullmatch(str(row.get("kato") or ""))
    )


def _settlement_row(row):
    """Use P31 when present; old cached rows have no P31 and use safeguards above."""
    p31 = row.get("p31")
    return not p31 or p31 in SETTLEMENT_P31


def _display_name(row):
    return row.get("name_kk") or REPUBLICAN_CITY_NAMES.get(row.get("id")) \
        or row.get("official_name") or row.get("name")


def _osm_names(projected_places, x, y):
    """Nearest OSM settlement within 5 km, used only for missing language labels."""
    nearest = min(
        (((px - x) ** 2 + (py - y) ** 2, place) for px, py, place in projected_places),
        default=(float("inf"), None),
    )
    return nearest[1] if nearest[0] <= 25 else None


def bns_city_populations(district_population):
    """Official newest BNS city-administration totals keyed by Russian base name."""
    out = {}
    for row in district_population.get("districts", []):
        name = str(row.get("name") or "").strip()
        if name.casefold().endswith(" г.а."):
            out[_bns_city_key(name[:-5])] = row["population"]
    for code in ("71", "75", "79"):
        population = district_population.get("regions", {}).get(code)
        if population is not None:
            out.setdefault(_bns_city_key(BY_KATO[code][2]), population)
    return {
        "as_of": district_population.get("as_of"),
        "year": int(district_population["as_of"][:4]),
        "values": out,
    }


def _deduplicate_cities(cities, max_km=35.0):
    """Remove same-name records at nearby points after QID deduplication."""
    kept = []
    centre_ids = set(ADMINISTRATIVE_CENTRES.values())
    for city in sorted(cities, key=lambda c: (
            -c["population"], -c["year"], c["id"] not in centre_ids, c["id"])):
        name = _normal(city.get("name_ru") or city["name"])
        duplicate = next(
            (
                other for other in kept
                if _normal(other.get("name_ru") or other["name"]) == name
                and math.hypot(city["x"] - other["x"], city["y"] - other["y"]) <= max_km
            ),
            None,
        )
        if duplicate is None:
            kept.append(city)
    return kept


def _point(wkt):
    match = re.fullmatch(r"Point\((-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)\)", str(wkt or ""))
    return (float(match.group(1)), float(match.group(2))) if match else None


def regional_wikidata_population(rows, code, name):
    """Newest dated statement for one named first-level unit only."""
    candidates = []
    for row in rows:
        try:
            population, year = int(float(row.get("population"))), int(str(row.get("date"))[:4])
        except (TypeError, ValueError):
            continue
        if str(row.get("kato") or "").startswith(code) and row.get("name") == name and population > 0:
            candidates.append((year, population, row))
    return max(candidates, default=(None, None, None))


def cities_from_wikidata(world, rows, bns_cities=None, osm_places=()):
    """Build dated KZ settlement rows without reverse-geocoded estimates."""
    regional_names = {_normal(meta[2]) for code, meta in BY_KATO.items() if code not in {"71", "75", "79"}}
    newest = {}
    for row in rows:
        point = _point(row.get("coord"))
        try:
            population, year = int(float(row.get("population"))), int(str(row.get("date"))[:4])
        except (TypeError, ValueError):
            continue
        if row.get("id") == "Q232" or _is_administrative_row(row, regional_names) or not _settlement_row(row) \
                or not point or population < 10_000 or not (row.get("kato") or row.get("parent")) \
                or not (row.get("stated_in") or row.get("reference_url")):
            continue
        old = newest.get(row["id"])
        if old is None or (year, population) > (old[0], old[1]):
            newest[row["id"]] = (year, population, row, point)

    proj, grid, owner = MapProjection(**world["projection"]), HexGrid(**world["grid"]), world["owner"]
    projected_places = []
    for place in osm_places:
        if place.get("type") in {"city", "town"}:
            px, py = proj(place["lon"], place["lat"])
            projected_places.append((px, py, place))

    out = []
    for qid, (year, population, row, (lon, lat)) in newest.items():
        x, y = proj(lon, lat)
        cell = grid.cell_at(x, y)
        if cell < 0 or owner[cell] < 0:
            cell = nearest_land(grid, owner, max(cell, 0), x, y, -1)
        if cell < 0:
            continue
        abbr = f"KZ-{world['states'][owner[cell]]}"
        osm = _osm_names(projected_places, x, y)
        name_ru = row.get("name_ru") or row.get("official_name") or row.get("name")
        name_kk = row.get("name_kk") or (osm or {}).get("name_kk") or (osm or {}).get("name")
        name_en = row.get("name_en") or (osm or {}).get("name_en")
        if name_kk and name_kk.endswith(" қаласы"):
            name_kk = name_kk[:-len(" қаласы")]
        name = name_kk or _display_name(row)
        stated_in, reference_url = row.get("stated_in"), row.get("reference_url")
        population_source = {
            "id": "kz_wikidata_cities", "item": qid, "as_of": str(year), "stated_in": stated_in,
            "stated_in_url": f"https://www.wikidata.org/wiki/{stated_in}" if stated_in else None,
            "reference_url": reference_url,
            "url": reference_url or (f"https://www.wikidata.org/wiki/{stated_in}" if stated_in else None),
        }
        crosscheck = None
        if bns_cities:
            bns_population = bns_cities["values"].get(_bns_city_key(name_ru))
            if bns_population is None and qid in REPUBLICAN_CITY_NAMES:
                bns_population = bns_cities["values"].get(_bns_city_key(REPUBLICAN_CITY_NAMES[qid]))
            if bns_population is not None:
                difference = abs(population - bns_population) / bns_population
                crosscheck = {
                    "source": "kz_census2021", "as_of": bns_cities["as_of"],
                    "population": bns_population, "difference": round(difference, 4), "used": True,
                }
                population, year = bns_population, bns_cities["year"]
                population_source = {
                    "id": "kz_census2021", "as_of": bns_cities["as_of"],
                    "url": DISTRICT_POPULATION_URL,
                    "reason": "Для населения города всегда используется опубликованное значение БНС.",
                }
        out.append({
            "id": qid, "name": name, "full": name,
            "name_ru": name_ru, "name_kk": name_kk, "name_en": name_en,
            "full_ru": name_ru, "full_kk": name_kk, "full_en": name_en,
            "states": [abbr], "metro": False, "capital": qid == "Q1520",
            "x": round(x, 1), "y": round(y, 1), "cell": cell,
            **kz_economy(), "population": population, "population_year": year, "year": year,
            "counties": [], "footprint": [cell], "pop_series": None,
            "source": population_source,
            "coordinate_source": {"id": "kz_wikidata_cities", "item": qid},
            "population_crosscheck": crosscheck,
        })
    out = _deduplicate_cities(out)
    out.sort(key=lambda city: (-city["population"], city["id"]))
    add_ranks(out)
    by_year = defaultdict(list)
    for city in out:
        by_year[city["population_year"]].append(city)
    for year, same_year in by_year.items():
        ordered = sorted(same_year, key=lambda city: (-city["population"], city["id"]))
        for rank, city in enumerate(ordered, 1):
            city["ranks"]["population"] = rank
            city["population_rank_scope"] = {"year": year, "count": len(ordered)}
    return out


def apply_kz_housing(cities, housing, world):
    """Attach only the 20 published city observations; return region-index values for states/lens."""
    source_names = {
        "Astana": "Астана", "Almaty": "Алматы", "Shymkent": "Шымкент", "Aktau": "Актау",
        "Aktobe": "Актобе", "Atyrau": "Атырау", "Zhezkazgan": "Жезказган", "Kokshetau": "Кокшетау",
        "Karagandy": "Караганда", "Konaev": "Конаев", "Kostanay": "Костанай",
        "Kyzylorda": "Кызылорда", "Uralsk": "Уральск", "Ust-Kamenogorsk": "Усть-Каменогорск",
        "Pavlodar": "Павлодар", "Petropavlovsk": "Петропавловск", "Semey": "Семей",
        "Taldykurgan": "Талдыкорган", "Taraz": "Тараз", "Turkistan": "Туркестан",
    }
    by_name = {}
    for city in cities:
        for field in ("name", "name_ru", "name_kk", "name_en"):
            if city.get(field):
                by_name[_normal(city[field])] = city
    by_state = {}
    for source_name, row in housing["cities"].items():
        city = by_name.get(_normal(source_names[source_name]))
        if city is None:
            raise ValueError(f"BNS housing city is absent from cities.json: {source_name}")
        city.update({
            "home_value": row["new"], "housing_resale_m2": row["resale"], "median_rent": row["rent"],
            "housing_as_of": housing["as_of"], "housing_unit": housing["unit"],
        })
        city.setdefault("source_refs", {})["housing"] = ["kz_bns_housing", housing["as_of"]]
        state = world["owner"][city["cell"]]
        if state < 0:
            raise ValueError(f"BNS housing city is outside a Kazakhstan region: {city['name']}")
        if state in by_state:
            raise ValueError(f"BNS housing has more than one published city for region index {state}")
        by_state[state] = row["new"]
    return by_state


def build_kz_cities(world, wikidata_rows, census, osm_places, housing):
    """Write cities.json and return its rows plus the city-level housing projection by region."""
    cities = cities_from_wikidata(
        world, wikidata_rows, bns_city_populations(census["district_population"]), osm_places,
    )
    housing_by_state = apply_kz_housing(cities, housing, world)
    write_web("cities.json", cities)
    return cities, housing_by_state


def footprints(world: dict, members: dict[str, list[str]]) -> dict[str, set[int]]:
    """CBSA code → US land cells where at least FOOTPRINT_MAJORITY of the 7 county samples are member counties."""
    cbsa_of = {g: code for code, geoids in members.items() for g in geoids}
    by_index = [cbsa_of.get(g) for g in world["counties"]]
    out: dict[str, set[int]] = {}
    for cell, s in enumerate(world["county_samples"]):
        if not s or world["owner"][cell] < 0:
            continue
        votes: dict[str, int] = {}
        for k in s:
            code = by_index[k] if k >= 0 else None
            if code:
                votes[code] = votes.get(code, 0) + 1
        for code, n in votes.items():
            if n >= FOOTPRINT_MAJORITY:
                out.setdefault(code, set()).add(cell)
    return out


def pop_series(pep: dict | None, code: str, members: list[str] | None) -> dict | None:
    """{year: population} from the PEP metro file, or None (missing, or a different county list, as for growth)."""
    rec = pep["cbsa"].get(code) if pep else None
    if not rec or not rec.get("pop") or (members is not None and set(members) != set(rec["counties"])):
        return None
    return {str(y): (round(v) if v is not None else None) for y, v in zip(pep["years"], rec["pop"])}


def add_ranks(cities: list[dict]) -> None:
    """ranks: 1 = highest among all cities, null where the value is null (cities are sorted by population,
    so ties keep population order). peers: the PEERS cities closest in population (by ratio)."""
    def value(c, key):
        if key == "gdp_per_capita":
            return c["gdp"] / c["population"] if c.get("gdp") is not None and c.get("population") else None
        if key in ("population", "gdp", "growth"):
            return c.get(key)
        return c["yields"].get(key)

    for c in cities:
        c["ranks"] = {}
    for key in RANK_KEYS:
        have = [c for c in cities if value(c, key) is not None]
        have.sort(key=lambda c: -value(c, key))  # stable: ties stay in population order
        for r, c in enumerate(have, 1):
            c["ranks"][key] = r
        for c in cities:
            c["ranks"].setdefault(key, None)
    for i, c in enumerate(cities):
        lp = math.log(c["population"])
        near = sorted((abs(math.log(o["population"]) - lp), j) for j, o in enumerate(cities) if j != i)
        c["peers"] = [cities[j]["id"] for _, j in near[:PEERS]]


def build() -> None:
    world = load_interim("_world")
    gaz = load_interim("census_gazetteer")
    acs_payload = load_interim_payload("acs_1yr")
    acs = acs_payload["data"]
    acs5 = load_interim("acs_5yr")["geos"]
    deline = load_interim("cbsa_delineation")
    bea_payload = load_interim_payload("bea_gdp")
    bea = bea_payload["data"]
    proj = MapProjection(**world["projection"])
    grid = HexGrid(**world["grid"])
    owner = world["owner"]

    state_index = {fips: i for i, fips in enumerate(world["states"])}
    fips_of_usps = {g["usps"]: geoid[:2] for geoid, g in gaz["counties"].items()}
    places_by_state: dict[str, list] = {}
    for p in gaz["places"]:
        places_by_state.setdefault(p["usps"], []).append(p)
    places_by_geoid = {p["geoid"]: p for p in gaz["places"]}
    county_pop = {k[9:]: r.get("B01003_001") for k, r in acs5.items()}
    combos = bea_combos(bea, gaz["counties"])
    pep = load_interim("pep_population")
    growth = Growth(pep, acs["year"])
    no_growth: dict[str, list[str]] = {}

    cities = []
    fallbacks, centroid, split_gdp, no_gdp = [], [], [], []
    for cbsa_id, rec in acs["cbsa"].items():
        meta = gaz["cbsa"].get(cbsa_id)
        if not meta:
            continue
        short, states = parse_cbsa_name(meta["name"])
        if states[0] in NON_CONUS:
            continue
        econ_pop = rec.get("B01003_001")
        if not econ_pop:
            continue
        place = delineated_place(deline["principal_cities"].get(cbsa_id, []), places_by_geoid, short, states)
        if not place:
            place = principal_place(places_by_state, short, states[0])
            fallbacks.append(meta["name"])
        if place:
            lon, lat = place["lon"], place["lat"]
        else:
            lon, lat = meta["lon"], meta["lat"]
            centroid.append(meta["name"])
        x, y = proj(lon, lat)

        members = deline["counties"].get(cbsa_id)
        est: set = set()
        if members:
            lines, split = sum_counties(members, bea, combos, county_pop, est)
            if split:
                split_gdp.append(meta["name"])
        else:
            lines = None
        gdp = gdp_profile(lines, bea["year"], est)
        if gdp["total"] is None:
            no_gdp.append(meta["name"])

        g, why = growth.cbsa(cbsa_id, members)
        if why:
            no_growth.setdefault(why, []).append(meta["name"])

        cities.append(
            {
                "id": cbsa_id,
                "name": DISPLAY_NAME.get(short, short),
                "full": meta["name"],
                "states": states,
                "metro": meta["metro"],
                "capital": cbsa_id == CAPITAL_CBSA,
                "x": round(x, 1),
                "y": round(y, 1),
                "cell": grid.cell_at(x, y),
                **economy(rec, gdp),
                "growth": g,
                "growth_years": growth.years,
                "counties": sorted(members or []),
                "pop_series": pop_series(pep, cbsa_id, members),
            }
        )
    cities.sort(key=lambda c: -c["population"])

    # Banner cells: on US land, one city per cell where possible (bigger cities choose first).
    taken: set[int] = set()
    snapped, pulled, moved, shared = [], [], [], []
    for c in cities:
        own = {state_index.get(fips_of_usps.get(u), -1) for u in c["states"]}
        state = state_index.get(fips_of_usps.get(c["states"][0]), -1)
        cell = c["cell"]
        if cell < 0 or owner[cell] < 0:
            cell = nearest_land(grid, owner, max(cell, 0), c["x"], c["y"], state)
            snapped.append(c["name"])
        elif owner[cell] not in own:
            # A border city whose point falls just across the line: pull it back into its
            # first state if that state has a free cell within 2 rings (the same reach as below).
            alt = free_cell(grid, owner, taken, cell, c["x"], c["y"], state)
            if alt is not None and owner[alt] == state:
                cell = alt
                pulled.append(c["name"])
        if cell in taken:
            alt = free_cell(grid, owner, taken, cell, c["x"], c["y"], state)
            if alt is None:
                shared.append(c["name"])
            else:
                cell = alt
                moved.append(c["name"])
        taken.add(cell)
        c["cell"] = cell

    feet = footprints(world, deline["counties"])
    own_only = []
    for c in cities:
        cells = feet.get(c["id"], set())
        if c["cell"] not in cells:
            if not cells:
                own_only.append(c["name"])
            cells = cells | {c["cell"]}
        c["footprint"] = sorted(cells)
    add_ranks(cities)
    no_series = [c["name"] for c in cities if c["pop_series"] is None]

    print(f"    {len(cities)} cities; principal city from OMB list 2 for {len(cities) - len(fallbacks)}")
    for label, items in (
        ("placed by name heuristic (no OMB principal-city match)", fallbacks),
        ("placed at area centroid", centroid),
        ("snapped off water/foreign cells", snapped),
        ("pulled back across a state line into their own state", pulled),
        ("moved to a free neighbouring cell", moved),
        ("still sharing a cell", shared),
        ("GDP uses a population split of a BEA combined area", split_gdp),
        ("without GDP", no_gdp),
        ("with a one-hex footprint (no cell with a county-sample majority)", own_only),
        ("without a population series", no_series),
        *((f"without growth: {why}", names) for why, names in sorted(no_growth.items())),
    ):
        if items:
            print(f"    {len(items)} {label}: {', '.join(items[:8])}{' …' if len(items) > 8 else ''}")

    nat_rec = acs["geos"].get("0100000US", {})
    nation = economy(nat_rec, gdp_profile(bea["nation"], bea["year"]))
    nation["growth"] = growth.nation()
    nation["growth_years"] = growth.years
    write_web("cities.json", cities)
    write_web(
        "nation.json",
        {
            "vintage": acs_payload["vintage"],
            "year": acs["year"],
            "gdp_vintage": bea_payload["vintage"],
            "nation": nation,
            "yields": YIELDS,
            "industries": {k: label for k, (_, label) in INDUSTRY_LINES.items()},
            "gdp_industries": GDP_INDUSTRIES,
        },
    )
