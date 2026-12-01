"""Orchestrate Kazakhstan nation, district, lens and phase outputs.

City and region row construction lives in the upstream-shaped ``cities`` and
``states`` modules.  This compatibility builder keeps the current KZ pipeline
order until the country registry becomes the sole integration entry point.
"""

import json
import itertools
from collections import Counter, defaultdict
from pathlib import Path

from ..core.store import load_interim, load_interim_payload, save_interim, write_web
from ..core.kz_regions import BY_KATO
from .states import KZ_OKED_INDUSTRIES, KZ_OKED_JOBS, KZ_YIELDS, build_kz_states
from .kz_phase4 import build_phase4
from ..core.hexgrid import HexGrid
from ..core.geo import MapProjection
from .cities import build_kz_cities, kz_economy
from .kz_census_culture import attach_profiles, categorical_lenses

REQUIRES = ["_kz_world", "kz_boundaries", "kz_bns_taldau", "kz_support_map", "kz_wikidata_cities", "kz_osm_places", "kz_unesco",
            "kz_employment", "kz_census2021", "kz_bns_migration", "kz_bns_labor", "kz_bns_wages",
            "kz_bns_housing", "kz_bns_higher_education", "kz_bns_age", "kz_census2021_religion",
            "kz_bns_livestock", "kz_bns_settlement_population"]
PRODUCES = ["_kz_scaffold", "cities.json", "states.json", "nation.json", "lenses.json", "counties.json", "resources.json"]



def _normal(value):
    return " ".join((value or "").casefold().replace("ё", "е").split())


def lens(values, lid, name, unit, fmt, scale, higher, description, source="kz_bns_taldau"):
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
    """Match BNS rows to OSM units, resolving duplicate names by regional sums."""
    aliases = {
        "а.алатау": "г.а.алатау",
        "район беимбета майлина": "район беймбета майлина",
        "район им.габита мусрепова": "район габита мусрепова",
        "район туран": "район тұран",
        "сарканский район": "саркандский район",
        "шиелийский район": "чиилийский район",
    }

    def district_name(value):
        name = _normal(value)
        return "г.а." + name[:-5] if name.endswith(" г.а.") else name

    boundary_names = {aliases.get(district_name(county["name"]), district_name(county["name"]))
                      for county in counties}
    unmatched_rows = [row for row in population["districts"]
                      if district_name(row["name"]) not in boundary_names]
    unexpected = [row["name"] for row in unmatched_rows if district_name(row["name"]) != "район сарайшық"]
    if unexpected:
        raise ValueError(f"district population rows have no boundary: {unexpected}")
    excluded_codes = {
        str(row.get("kato") or "")[:2] for row in unmatched_rows
    }
    source = defaultdict(list)
    for row in population["districts"]:
        if str(row.get("kato") or "")[:2] not in excluded_codes:
            source[district_name(row["name"])].append(row["population"])
    boundary_groups = defaultdict(list)
    assigned = {}
    for index, county in enumerate(counties):
        if _region_code(county) in excluded_codes:
            assigned[index] = None
            continue
        name = district_name(county["name"])
        boundary_groups[aliases.get(name, name)].append(index)
    duplicate_groups = []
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
        if value is not None:
            base[_region_code(counties[index])] += value
    solutions = []

    def search(group_index, additions, values_by_index):
        if group_index == len(duplicate_groups):
            if all(code in excluded_codes or base[code] + additions[code] == population["regions"][code]
                   for code in BY_KATO):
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
    taldau = load_interim("kz_bns_taldau")["indicators"]
    bns_economy = load_interim_payload("kz_employment")
    economy = bns_economy.get("data", bns_economy)
    employment = economy.get("employment", {})
    census = load_interim("kz_census2021")
    population_history = census["district_population"].get("region_history", {})
    if "2025" not in population_history or "2026" not in population_history:
        raise ValueError("БНС: для роста населения нужны сопоставимые региональные значения 2025 и 2026 годов")
    taldau["population_growth"] = {
        "code": "611101", "as_of": "2026-01-01", "periods": {code: [2025, 2026] for code in BY_KATO},
        "regions": {code: population_history["2026"][code] / population_history["2025"][code] - 1 for code in BY_KATO},
    }
    settlement_population = load_interim("kz_bns_settlement_population")
    migration = load_interim("kz_bns_migration")
    labor = load_interim("kz_bns_labor")
    wages = load_interim("kz_bns_wages")
    housing = load_interim("kz_bns_housing")
    higher_education = load_interim("kz_bns_higher_education")
    age = load_interim("kz_bns_age")
    livestock = load_interim("kz_bns_livestock")
    census_culture = load_interim("kz_census2021_religion")
    current_population = census["population"]
    wikidata_rows = load_interim("kz_wikidata_cities")["rows"]
    osm_places = load_interim("kz_osm_places")["places"]
    cities, housing_by_state = build_kz_cities(
        world, wikidata_rows, census, settlement_population, osm_places, housing, taldau,
    )
    states = build_kz_states(
        world=world, bounds=bounds, taldau=taldau, economy=economy, census=census,
        migration=migration, labor=labor, wages=wages, housing=housing,
        higher_education=higher_education, age=age, livestock=livestock, wikidata_rows=wikidata_rows,
        housing_by_state=housing_by_state,
    )
    attach_profiles(states, census_culture)
    # build_kz_states writes its base payload before returning it.  Persist the
    # census profiles attached above so later builders and the browser see the
    # enriched final contract as well.
    write_web("states.json", states)
    national = kz_economy(); national["population"] = current_population["national"]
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
    national["jobs"] = {oked: national_employment.get(yield_key) for oked, yield_key in KZ_OKED_JOBS.items()}
    national["gdp"] = sum(s["gdp"] or 0 for s in states) or None
    national["gdp_year"] = max((s["gdp_year"] for s in states if s["gdp_year"]), default=None)
    national["yields"]["gold"] = national["gdp"]
    national_population_history = census["district_population"].get("national_history", {})
    if "2025" in national_population_history and "2026" in national_population_history:
        national["growth"] = national_population_history["2026"] / national_population_history["2025"] - 1
        national["growth_years"] = [2025, 2026]
    write_web("nation.json", {"vintage": "БНС: население на 1 октября 2026 года, занятость за III квартал 2026 года", "year": 2026,
                               "gdp_vintage": "Талдау: ВРП за 2025 год, млн тенге", "nation": national, "yields": KZ_YIELDS,
                               "industries": KZ_OKED_INDUSTRIES,
                               "notes": ["Население регионов: БНС на 1 октября 2026 года. Занятость: БНС, III квартал 2026 года. ВРП регионов: Талдау, 2025 год. Городские значения остаются null, кроме городов республиканского значения."]})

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
                               "land_km2": round(area, 1),
                               "density": round(population / area, 2) if population is not None and area else None,
                               **land, "cell": cells[0] if cells else None,
                               "cell_reason": None if cells else "Ни один центр гекса не попал в границу этой административной единицы."})

    # Regional values are spread over owned land cells. District density uses
    # the exact OSM polygon area in the equal-area map projection.
    def cells_for(idx): return [i for i, o in enumerate(world["owner"]) if o == idx]
    lens_defs = []
    metrics = [("unemployment", "Безработица", "доля рабочей силы", "pct", "linear", "bad", "unemployment",
                "Уровень безработицы = безработные / рабочая сила. III квартал 2026 года. БНС, выборочное обследование занятости."),
               ("salary", "Зарплата", "тенге в месяц", "int", "log", "good", "salary",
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
        ("gdp_per_capita", "ВРП на душу", "тенге на человека", "int", "log", "good", lambda s: s.get("gdp_per_capita"), "kz_bns_taldau", "ВРП на душу населения за последний полный сопоставимый период 2026 года, Талдау, код 111209."),
        ("grp_growth", "Рост ВРП", "изменение к прошлому году", "pct", "linear", "good", lambda s: s.get("grp_growth"), "kz_bns_taldau", "Индекс физического объема ВРП за 2025 год минус 100 процентов, Талдау, код 11120801."),
        ("investment", "Инвестиции", "млн тенге", "int", "log", "good", lambda s: s.get("investment"), "kz_bns_taldau", "Инвестиции в основной капитал за 2025 год, Талдау, код 161101."),
        ("industry", "Промышленность", "млн тенге", "int", "log", "good", lambda s: s.get("industry"), "kz_bns_taldau", "Объем промышленной продукции за последний полный сопоставимый период 2026 года, Талдау, код 15110101."),
        ("agriculture", "Сельское хозяйство", "млн тенге", "int", "log", "good", lambda s: s.get("agriculture"), "kz_bns_taldau", "Валовой выпуск продукции сельского хозяйства за последний полный сопоставимый период 2026 года, Талдау, код 14110101."),
        ("income", "Доходы", "тенге в месяц", "int", "log", "good", lambda s: s.get("income"), "kz_bns_taldau", "Среднедушевые номинальные денежные доходы за последний полный сопоставимый квартал 2026 года, Талдау, код 641101."),
        ("prices", "Потребительские цены", "изменение к прошлому году", "pct", "linear", "bad", lambda s: s.get("prices"), "kz_bns_taldau", "Индекс потребительских цен за последний полный сопоставимый период 2026 года минус 100 процентов, Талдау, код 261601."),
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
                          "Население района на начало 2026 года, делённое на площадь его границы OSM в равновеликой проекции.", "kz_census2021"))
    lens_defs.extend(categorical_lenses(world, states, census_culture))
    write_web("lenses.json", {"vintage": "БНС и Талдау: даты указаны в описании показателя", "groups": [
        {"id": "people", "name": "Люди", "name_ru": "Люди", "name_en": "People"},
        {"id": "prosperity", "name": "Экономика", "name_ru": "Экономика", "name_en": "Economy"},
        {"id": "faith", "name": "Религия", "name_ru": "Религия", "name_en": "Religion"},
        {"id": "culture", "name": "Культура", "name_ru": "Культура", "name_en": "Culture"},
    ], "lenses": lens_defs})
    write_web("resources.json", {"types": [], "items": [], "summary": {"note": "Фаза 4", "national": {}, "states": {}}})
    columns = ["geoid", "name", "name_ru", "name_kk", "name_en", "state", "population", "population_as_of", "land_km2", "density", "income", "home_value", "poverty",
               "median_age", "foreign_born", "bachelors", "broadband", "commute", "homeownership", "uninsured",
               "forest", "crop", "pasture", "developed", "cbsa", "cell", "cell_reason"]
    field_meta = {
        "geoid": ("Идентификатор границы", "text", "", "kz_boundaries", "Идентификатор объекта в официальной выгрузке границ."),
        "name": ("Название", "text", "", "kz_boundaries", "Казахское название name:kk из выгрузки границ; при его отсутствии исходное название."),
        "name_ru": ("Название на русском", "text", "", "kz_boundaries", "Опубликованное русское название административной единицы."),
        "name_kk": ("Қазақша атауы", "text", "", "kz_boundaries", "Опубликованное казахское название name:kk административной единицы."),
        "name_en": ("English name", "text", "", "kz_boundaries", "Опубликованное английское название name:en административной единицы."),
        "state": ("Регион", "text", "", "kz_boundaries", "Код региона KZ плюс двухзначный префикс КАТО."),
        "population": ("Население", "int", "человек", "kz_census2021", "БНС: численность населения района или города областного значения на начало 2026 года."),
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
    county_names = {item["geoid"]: item for item in bounds["counties"]}
    for record in county_records:
        row = {column: None for column in columns}; row.update(record)
        names = county_names[record["geoid"]]
        row.update({"name": names.get("name_kk") or names["name"], "name_ru": names["name"],
                    "name_kk": names.get("name_kk") or None, "name_en": names.get("name_en") or None})
        rows.append([row[column] for column in columns])
    write_web("counties.json", {"vintage": "БНС: население на начало 2026 года; площади OSM", "fields": fields, "columns": columns, "rows": rows})
    # Transport is built separately from the OSM PBF by kz_infrastructure.
    # Keep phase-4's documented empty resources and published wonders here.
    build_phase4(infrastructure=False)
    save_interim("_kz_scaffold", {"version": 2, "regions": len(states), "cities": len(cities), "taldau_indicators": len(taldau)})


def check(web_dir: Path) -> list[tuple[str, str]]:
    states_path = Path(web_dir) / "states.json"
    livestock_result = []
    if states_path.exists():
        states = json.loads(states_path.read_text())
        if states and all(isinstance(row, dict) and str(row.get("abbr", "")).startswith("KZ-") for row in states):
            keys = {"cattle", "sheep_goats", "horses", "camels", "as_of", "unit"}
            bad = [row.get("abbr") for row in states if not isinstance(row.get("livestock"), dict)
                   or set(row["livestock"]) != keys
                   or any(row["livestock"][key] is not None and
                          (not isinstance(row["livestock"][key], int) or row["livestock"][key] < 0)
                          for key in ("cattle", "sheep_goats", "horses", "camels"))]
            if bad:
                return [("FAIL", f"states.json: неверный контракт поголовья у {', '.join(bad[:8])}")]
            livestock_result.append(("PASS", "states.json: поголовье БНС на 01.10.2026 у 20 регионов, пропуски сохранены как null"))
    path = Path(web_dir) / "cities.json"
    if not path.exists():
        return livestock_result + [("NOTE", "cities.json не построен")]
    cities = json.loads(path.read_text())
    if not cities:
        return livestock_result + [("NOTE", "cities.json: Wikidata ещё не получен, города не опубликованы")]
    # The generic check-suite deliberately feeds every builder a tiny US-shaped
    # fixture.  This Kazakhstan-specific validation must not judge that fixture.
    if not all(isinstance(city, dict) and str(city.get("id", "")).startswith("Q") for city in cities):
        return livestock_result + [("NOTE", "cities.json: не казахстанский набор, проверка источников пропущена")]
    problems = []
    city_ids = {city.get("id") for city in cities}
    centres = [state.get("administrative_center") for state in states]
    if len(centres) != 20 or any(not isinstance(row, dict) for row in centres):
        problems.append("states.json: нужны 20 административных центров")
    else:
        centre_ids = [row.get("city_id") for row in centres]
        if len(set(centre_ids)) != 20 or set(centre_ids) - city_ids:
            problems.append("states.json: административные центры не дают 20 уникальных строк cities.json")
        if any(row.get("source") != "kz_wikidata_cities" or row.get("property") not in {"P31", "P36"}
               or not str(row.get("url", "")).startswith("https://www.wikidata.org/wiki/Q") for row in centres):
            problems.append("states.json: у административного центра нет ссылки Wikidata P36 или P31")
        if next((row for row in cities if row.get("id") == "Q1001104"), None) and "Q1001104" in centre_ids:
            problems.append("states.json: Теміртау ошибочно отмечен административным центром")
    if not 10 <= len(cities) <= 500:
        problems.append(f"неразумное число городов: {len(cities)}")
    for city in cities:
        source = city.get("source") if isinstance(city, dict) else None
        has_population = city.get("population") is not None
        if not isinstance(source, dict) or source.get("id") not in {
                "kz_census2021", "kz_bns_settlement_population"}:
            problems.append(f"{city.get('id')}: население имеет недопустимый источник")
        elif has_population and (not isinstance(city.get("year"), int) or city["year"] < 1900 or not source.get("as_of")):
            problems.append(f"{city.get('id')}: у населения БНС нет года или даты")
        elif not has_population and (city.get("year") is not None or city.get("population_year") is not None):
            problems.append(f"{city.get('id')}: отсутствующее население должно иметь год null")
    if problems:
        return [("FAIL", f"cities.json: {problem}") for problem in problems[:12]]
    years = [city["year"] for city in cities if city["year"] is not None]
    return livestock_result + [
        ("PASS", "states.json: 20 административных центров ссылаются на cities.json и Wikidata"),
        ("PASS", f"cities.json: {len(cities)} городов, годы БНС {min(years)}…{max(years)}, пропуски сохранены как null"),
    ]
