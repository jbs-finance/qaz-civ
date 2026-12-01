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
from pathlib import Path

from ..core.geo import MapProjection
from ..core.hexgrid import HexGrid
from ..core.kz_regions import ADMINISTRATIVE_CENTRES, BY_KATO
from ..core.store import load_interim, load_interim_payload, write_web
from ..sources.kz_census2021 import DISTRICT_POPULATION_URL
from ..sources.kz_bns_settlement_population import SETTLEMENT_POPULATION_URL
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
BNS_SETTLEMENT_ALIASES = {
    "арыс": "арысь",
    "айтеке-би": "айтеке би",
    "астана": "нур-султан",
    "бауыржан момышулы": "им.б.момышулы",
    "байконур": "байконыр",
    "бишкуль": "бесколь",
    "конаев": "капчагай",
    "луговой": "луговое",
    "чарск": "шар",
}
KZ_CITY_ROSTER = frozenset(
    (Path(__file__).parents[1] / "data" / "kz_city_qids.txt").read_text().split()
)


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


def _bns_settlement_key(value):
    value = re.sub(r"^(?:г\.|п\.|с\.)\s*", "", _bns_city_key(value))
    return BNS_SETTLEMENT_ALIASES.get(value, value)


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


def bns_settlement_populations(document):
    """Index exact BNS census settlement rows by KATO and normalized base name."""
    by_kato, by_name = {}, defaultdict(list)
    for row in document.get("settlements", []):
        by_kato[str(row["kato"])] = row
        by_name[_bns_settlement_key(row["name"])].append(row)
    return {
        "year": document["year"], "as_of": document["as_of"],
        "release_date": document["release_date"], "by_kato": by_kato, "by_name": by_name,
    }


def _settlement_population(row, names, index):
    """Match one Wikidata point to one exact BNS settlement row."""
    if not index:
        return None
    kato = str(row.get("kato") or "")
    if kato in index["by_kato"]:
        return index["by_kato"][kato]
    candidates = {}
    for name in names:
        for candidate in index["by_name"].get(_bns_settlement_key(name), []):
            candidates[candidate["kato"]] = candidate
    if not candidates:
        return None

    def kind(candidate):
        name = candidate["name"].casefold()
        return 3 if name.startswith("г.") else 2 if name.startswith("п.") else 1

    # The map's roster is urban first.  When the same base name is used by a
    # city and a village, the explicit city row wins; population breaks only
    # same-kind homonyms.  Ambiguous same-kind rows are not guessed.
    ordered = sorted(candidates.values(), key=lambda candidate: (kind(candidate), candidate["population"]), reverse=True)
    if len(ordered) > 1 and kind(ordered[0]) == kind(ordered[1]) and ordered[0]["population"] == ordered[1]["population"]:
        return None
    return ordered[0]


def _deduplicate_cities(cities, max_km=35.0):
    """Remove same-name records at nearby points after QID deduplication."""
    kept = []
    centre_ids = set(ADMINISTRATIVE_CENTRES.values())
    for city in sorted(cities, key=lambda c: (
            c.get("population") is None, -(c.get("population") or 0),
            -(c.get("year") or 0), c["id"] not in centre_ids)):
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


def cities_from_wikidata(world, rows, bns_cities=None, bns_settlements=None, osm_places=(), city_roster=None):
    """Build KZ city points while taking every population value only from BNS."""
    regional_names = {_normal(meta[2]) for code, meta in BY_KATO.items() if code not in {"71", "75", "79"}}
    places = {}
    for row in rows:
        if city_roster is not None and row.get("id") not in city_roster:
            continue
        point = _point(row.get("coord"))
        if row.get("id") == "Q232" or _is_administrative_row(row, regional_names) or not _settlement_row(row) \
                or not point or not (row.get("kato") or row.get("parent")):
            continue
        score = sum(bool(row.get(key)) for key in ("p31", "kato", "parent", "name_ru", "name_kk", "name_en"))
        old = places.get(row["id"])
        if old is None or score > old[0]:
            places[row["id"]] = (score, row, point)

    proj, grid, owner = MapProjection(**world["projection"]), HexGrid(**world["grid"]), world["owner"]
    projected_places = []
    for place in osm_places:
        if place.get("type") in {"city", "town"}:
            px, py = proj(place["lon"], place["lat"])
            projected_places.append((px, py, place))

    out = []
    for qid, (_score, row, (lon, lat)) in places.items():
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
        population = year = population_source = None
        if bns_cities:
            bns_population = bns_cities["values"].get(_bns_city_key(name_ru))
            if bns_population is None and qid in REPUBLICAN_CITY_NAMES:
                bns_population = bns_cities["values"].get(_bns_city_key(REPUBLICAN_CITY_NAMES[qid]))
            if bns_population is not None:
                population, year = bns_population, bns_cities["year"]
                population_source = {
                    "id": "kz_census2021", "as_of": bns_cities["as_of"],
                    "url": DISTRICT_POPULATION_URL,
                    "reason": "Для населения города всегда используется опубликованное значение БНС.",
                }
        if population is None:
            settlement = _settlement_population(
                row, (name_ru, name_kk, name_en, name, REPUBLICAN_CITY_NAMES.get(qid)), bns_settlements,
            )
            if settlement is not None:
                population, year = settlement["population"], bns_settlements["year"]
                population_source = {
                    "id": "kz_bns_settlement_population", "as_of": bns_settlements["as_of"],
                    "release_date": bns_settlements["release_date"], "kato": settlement["kato"],
                    "url": SETTLEMENT_POPULATION_URL,
                    "reason": "Точная строка населенного пункта в таблице 3.1 итогов переписи БНС.",
                }
        if population_source is None:
            population_source = {
                "id": "kz_bns_settlement_population", "as_of": None,
                "release_date": bns_settlements.get("release_date") if bns_settlements else None,
                "url": SETTLEMENT_POPULATION_URL,
                "reason": "Сопоставимая строка населенного пункта в таблицах БНС не найдена.",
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
        })
    out = _deduplicate_cities(out)
    out.sort(key=lambda city: (city["population"] is None, -(city["population"] or 0), city["id"]))
    add_ranks(out)
    by_year = defaultdict(list)
    for city in out:
        if city["population_year"] is not None:
            by_year[city["population_year"]].append(city)
        else:
            city["ranks"]["population"] = None
            city["population_rank_scope"] = None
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


def build_kz_cities(world, wikidata_rows, census, settlement_population, osm_places, housing, taldau=None):
    """Write cities.json and return its rows plus the city-level housing projection by region."""
    cities = cities_from_wikidata(
        world, wikidata_rows, bns_city_populations(census["district_population"]),
        bns_settlement_populations(settlement_population), osm_places, KZ_CITY_ROSTER,
    )
    housing_by_state = apply_kz_housing(cities, housing, world)
    if taldau:
        republican = {"Q1520": "71", "Q35493": "75", "Q485496": "79"}
        for city in cities:
            code = republican.get(city["id"])
            if code is None:
                continue
            city.update({
                "gdp": taldau["gdp"]["regions"][code],
                "gdp_year": int(taldau["gdp"]["as_of"].split(".")[-1]),
                "growth": taldau["population_growth"]["regions"][code],
                "growth_years": taldau["population_growth"]["periods"][code],
                "median_income": taldau["income"]["regions"][code],
                "unemployment": taldau["unemployment"]["regions"][code],
                "gdp_per_capita": taldau["gdp_per_capita"]["regions"][code],
                "grp_growth": taldau["grp_volume_growth"]["regions"][code],
                "investment": taldau["investment"]["regions"][code],
                "industry": taldau["industry"]["regions"][code],
                "agriculture": taldau["agriculture"]["regions"][code],
                "prices": taldau["prices"]["regions"][code],
            })
            city["yields"]["gold"] = city["gdp"]
            city.setdefault("source_refs", {}).update({
                key: ["kz_bns_taldau", taldau[source]["as_of"]]
                for key, source in {
                    "gdp": "gdp", "income": "income",
                    "unemployment": "unemployment", "gdp_per_capita": "gdp_per_capita",
                    "grp_growth": "grp_volume_growth", "investment": "investment",
                    "industry": "industry", "agriculture": "agriculture", "prices": "prices",
                }.items()
            })
            city["source_refs"]["growth"] = ["kz_census2021", taldau["population_growth"]["as_of"]]
        for key in ("gdp", "gdp_per_capita", "growth", "gold"):
            def value(row):
                if key == "gold": return row["yields"]["gold"]
                if key == "gdp_per_capita":
                    return row["gdp"] / row["population"] if row.get("gdp") is not None and row.get("population") else None
                return row.get(key)
            ranked = sorted((row for row in cities if value(row) is not None), key=lambda row: -value(row))
            for rank, row in enumerate(ranked, 1):
                row["ranks"][key] = rank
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
        population = c.get("population")
        if population is not None and population > 0:
            lp = math.log(population)
            near = sorted(
                (abs(math.log(o["population"]) - lp) if o.get("population") else float("inf"), j)
                for j, o in enumerate(cities) if j != i
            )
        else:
            near = sorted(
                ((0, 0, o["id"]) if o.get("population") is None else (1, o["population"], o["id"]), j)
                for j, o in enumerate(cities) if j != i
            )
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
