import unittest
from unittest.mock import patch

from pipeline.build.cities import (
    _deduplicate_cities, _point, apply_kz_housing, bns_city_populations, bns_settlement_populations,
    cities_from_wikidata, kz_economy,
)
from pipeline.build.states import build_kz_states
from pipeline.sources.kz_wikidata_cities import QUERY


class KazakhstanCitiesTest(unittest.TestCase):
    def test_wikidata_query_has_no_population_property(self):
        self.assertNotIn("P1082", QUERY)
        self.assertNotIn("population", QUERY.casefold())

    def test_point_requires_wikidata_wkt(self):
        self.assertEqual(_point("Point(71.43 51.13)"), (71.43, 51.13))
        self.assertIsNone(_point("51.13,71.43"))

    def test_wikidata_population_is_never_used(self):
        world = {"projection": {}, "grid": {"radius": 25, "cols": 3, "rows": 3},
                 "owner": [0] * 9, "states": ["71"]}
        rows = [
            {"id": "Q1", "name": "Старое", "coord": "Point(1 1)", "population": "10000", "date": "2020-01-01T00:00:00Z", "kato": "710110000", "parent": None},
            {"id": "Q1", "name": "Новое", "coord": "Point(1 1)", "population": "11000", "date": "2024-01-01T00:00:00Z", "kato": "710110000", "parent": None, "stated_in": "Qx", "reference_url": "https://example.test"},
            {"id": "Q2", "name": "Без связи", "coord": "Point(1 1)", "population": "20000", "date": "2024-01-01T00:00:00Z", "kato": None, "parent": None},
        ]
        with patch("pipeline.build.cities.MapProjection", return_value=lambda lon, lat: (25, 25)):
            cities = cities_from_wikidata(world, rows)
        self.assertEqual(len(cities), 1)
        self.assertIsNone(cities[0]["population"])
        self.assertIsNone(cities[0]["year"])
        self.assertIsNone(cities[0]["population_year"])
        self.assertEqual(cities[0]["source"]["id"], "kz_bns_settlement_population")
        self.assertEqual(cities[0]["coordinate_source"], {"id": "kz_wikidata_cities", "item": "Q1"})
        self.assertEqual(cities[0]["states"], ["KZ-71"])

    def test_excludes_regions_and_districts(self):
        world = {"projection": {}, "grid": {"radius": 25, "cols": 3, "rows": 3},
                 "owner": [0] * 9, "states": ["23"]}
        rows = [
            {"id": "Qregion", "name": "Талды-Курганская область", "coord": "Point(1 1)", "population": "100000", "date": "2024-01-01", "parent": "Q232"},
            {"id": "Qdistrict", "name": "Безымянный", "coord": "Point(1 1)", "population": "100000", "date": "2024-01-01", "kato": "231000000", "parent": "Q23"},
            {"id": "Qriver", "name": "Река", "coord": "Point(1 1)", "population": "100000", "date": "2024-01-01", "kato": "231010000", "parent": "Q23", "p31": "Q4022"},
            {"id": "Qcity", "name": "Город", "coord": "Point(1 1)", "population": "100000", "date": "2024-01-01", "kato": "231010000", "parent": "Q23", "stated_in": "Q8075"},
        ]
        with patch("pipeline.build.cities.MapProjection", return_value=lambda lon, lat: (25, 25)):
            cities = cities_from_wikidata(world, rows)
        self.assertEqual([city["id"] for city in cities], ["Qcity"])

    def test_uses_official_and_republican_city_names(self):
        world = {"projection": {}, "grid": {"radius": 25, "cols": 3, "rows": 3},
                 "owner": [0] * 9, "states": ["75"]}
        rows = [
            {"id": "Q35493", "name": "Алма-Ата", "coord": "Point(1 1)", "population": "2200000", "date": "2024-01-01", "parent": "Q232", "p31": "Q2456318", "stated_in": "Q8075"},
            {"id": "Qcity", "name": "Старая метка", "official_name": "Официальное имя", "coord": "Point(2 2)", "population": "100000", "date": "2024-01-01", "parent": "Q23", "p31": "Q515", "stated_in": "Q8075"},
        ]
        with patch("pipeline.build.cities.MapProjection", return_value=lambda lon, lat: (25, 25)):
            cities = cities_from_wikidata(world, rows, {
                "as_of": "2026-01-01", "year": 2026, "values": {"алматы": 2348103},
            })
        self.assertEqual({city["id"]: city["name"] for city in cities},
                         {"Q35493": "Алматы", "Qcity": "Официальное имя"})
        self.assertEqual(next(city for city in cities if city["id"] == "Q35493")["population"], 2348103)

    def test_deduplicates_qid_and_nearby_same_name_without_moving_cell(self):
        world = {"projection": {}, "grid": {"radius": 25, "cols": 3, "rows": 3},
                 "owner": [0] * 9, "states": ["62"]}
        rows = [
            {"id": "Qmain", "name": "Жезказган", "coord": "Point(1 1)", "population": "100000",
             "date": "2024-01-01", "kato": "621010000", "stated_in": "Qsrc"},
            {"id": "Qduplicate", "name": "Жезказган", "coord": "Point(2 2)", "population": "13042",
             "date": "2024-01-01", "kato": "621020000", "stated_in": "Qsrc"},
            {"id": "Qmain", "name": "Жезказган", "coord": "Point(1 1)", "population": "90000",
             "date": "2020-01-01", "kato": "621010000", "stated_in": "Qsrc"},
        ]
        def project(lon, lat):
            return (25, 25) if lon == 1 else (46, 25)
        with patch("pipeline.build.cities.MapProjection", return_value=project):
            cities = cities_from_wikidata(world, rows)
        self.assertEqual([(c["id"], c["cell"]) for c in cities], [("Qmain", 3)])

    def test_deduplication_does_not_merge_distant_namesakes(self):
        rows = [{"id": "A", "name": "Новое", "x": 0, "y": 0, "population": 20, "year": 2024},
                {"id": "B", "name": "Новое", "x": 100, "y": 0, "population": 10, "year": 2024}]
        self.assertEqual(len(_deduplicate_cities(rows)), 2)

    def test_deduplication_keeps_administrative_centre_when_bns_values_tie(self):
        rows = [
            {"id": "Q4178634", "name": "Жезказган", "x": 0, "y": 0, "population": 93215, "year": 2026},
            {"id": "Q740832", "name": "Жезказган", "x": 1, "y": 0, "population": 93215, "year": 2026},
        ]
        self.assertEqual([row["id"] for row in _deduplicate_cities(rows)], ["Q740832"])

    def test_null_population_has_null_rank_scope_and_still_has_peers(self):
        world = {"projection": {}, "grid": {"radius": 25, "cols": 3, "rows": 3},
                 "owner": [0] * 9, "states": ["71"]}
        rows = [
            {"id": "Qnew", "name": "Новый", "coord": "Point(1 1)", "population": "10000", "date": "2024-01-01", "kato": "710110000", "stated_in": "Qsrc"},
            {"id": "Qold", "name": "Старый", "coord": "Point(1 1)", "population": "900000", "date": "1939-01-01", "kato": "710120000", "stated_in": "Qsrc"},
        ]
        with patch("pipeline.build.cities.MapProjection", return_value=lambda lon, lat: (25, 25)):
            cities = cities_from_wikidata(world, rows)
        self.assertTrue(all(city["ranks"]["population"] is None for city in cities))
        self.assertTrue(all(city["population_rank_scope"] is None for city in cities))
        self.assertTrue(all(len(city["peers"]) == 1 for city in cities))

    def test_bns_population_always_replaces_wikidata(self):
        world = {"projection": {}, "grid": {"radius": 25, "cols": 3, "rows": 3},
                 "owner": [0] * 9, "states": ["35"]}
        names = [
            ("Q1001104", "Темиртау", 296523, 176738),
            ("Q484706", "Караганда", 515632, 526282),
            ("Q805515", "Балхаш", 73785, 77232),
            ("Q486282", "Павлодар", 367256, 370405),
            ("Q61944", "Семей", 299264, 313603),
            ("Q488990", "Костанай", 258990, 272746),
        ]
        rows = [{"id": qid, "name": name, "name_ru": name, "name_kk": name,
                 "coord": "Point(1 1)", "population": str(wikidata), "date": "2024-01-01",
                 "kato": "351010000", "stated_in": "Qsrc"}
                for qid, name, wikidata, _bns in names]
        district = {"as_of": "2025-01-01", "districts": [
            {"name": f"{name.upper()} Г.А.", "population": bns} for _qid, name, _wikidata, bns in names
        ]}
        with patch("pipeline.build.cities.MapProjection", return_value=lambda lon, lat: (25, 25)):
            cities = cities_from_wikidata(world, rows, bns_city_populations(district))
        by_id = {city["id"]: city for city in cities}
        for qid, _name, _wikidata, bns in names:
            self.assertEqual(by_id[qid]["population"], bns)
            self.assertEqual(by_id[qid]["population_year"], 2025)
            self.assertEqual(by_id[qid]["source"]["id"], "kz_census2021")

    def test_exact_settlement_row_fills_bns_fallback(self):
        world = {"projection": {}, "grid": {"radius": 25, "cols": 3, "rows": 3},
                 "owner": [0] * 9, "states": ["43"]}
        rows = [{"id": "Q1", "name": "Аральск", "name_ru": "Аральск",
                 "coord": "Point(1 1)", "parent": "Qx"}]
        source = bns_settlement_populations({
            "year": 2021, "as_of": "2021", "release_date": "2025-11-28",
            "settlements": [{"kato": "433220100", "name": "г.Аральск", "population": 36004}],
        })
        with patch("pipeline.build.cities.MapProjection", return_value=lambda lon, lat: (25, 25)):
            (city,) = cities_from_wikidata(world, rows, bns_settlements=source)
        self.assertEqual((city["population"], city["population_year"]), (36004, 2021))
        self.assertEqual(city["source"]["id"], "kz_bns_settlement_population")

    def test_republican_cities_fall_back_to_bns_region_totals(self):
        district = {"as_of": "2026-01-01", "regions": {"71": 1, "75": 2, "79": 3}, "districts": []}
        values = bns_city_populations(district)["values"]
        self.assertEqual(values, {"астана": 1, "алматы": 2, "шымкент": 3})

    def test_multilingual_city_names_are_published(self):
        world = {"projection": {}, "grid": {"radius": 25, "cols": 3, "rows": 3},
                 "owner": [0] * 9, "states": ["35"]}
        row = {"id": "Q1001104", "name": "Темиртау", "name_ru": "Темиртау",
               "name_kk": "Теміртау", "name_en": "Temirtau", "coord": "Point(1 1)",
               "population": "180000", "date": "2024-01-01", "kato": "351010000", "stated_in": "Qsrc"}
        with patch("pipeline.build.cities.MapProjection", return_value=lambda lon, lat: (25, 25)):
            (city,) = cities_from_wikidata(world, [row])
        self.assertEqual((city["name"], city["name_ru"], city["name_kk"], city["name_en"]),
                         ("Теміртау", "Темиртау", "Теміртау", "Temirtau"))

    def test_city_economy_shape_keeps_unavailable_city_metrics_null(self):
        economy = kz_economy()
        self.assertEqual(set(economy["yields"]), {"food", "production", "gold", "science", "culture"})
        self.assertTrue(all(value is None for value in economy["yields"].values()))
        self.assertIsNone(economy["employed"])
        self.assertIsNone(economy["gdp"])
        self.assertEqual(economy["jobs"], {})

    def test_housing_attaches_only_to_published_city_and_returns_region_value(self):
        cities = [{"name": "Астана", "name_ru": "Астана", "name_kk": "Астана", "name_en": "Astana",
                   "cell": 1, "home_value": None, "median_rent": None}]
        world = {"owner": [-1, 0]}
        housing = {"as_of": "2026-10", "unit": "тенге за м²", "cities": {
            "Astana": {"new": 600000, "resale": 700000, "rent": 5000},
        }}
        by_state = apply_kz_housing(cities, housing, world)
        self.assertEqual(by_state, {0: 600000})
        self.assertEqual(cities[0]["home_value"], 600000)
        self.assertEqual(cities[0]["source_refs"]["housing"], ["kz_bns_housing", "2026-10"])


class ShortRegionNameTest(unittest.TestCase):
    def test_drops_oblast_word(self):
        from pipeline.core.kz_regions import short_region_name
        self.assertEqual(short_region_name("Акмолинская область"), "Ақмола")
        self.assertEqual(short_region_name("Западно-Казахстанская область"), "Батыс Қазақстан")
        self.assertEqual(short_region_name("Область Ұлытау"), "Ұлытау")
        self.assertEqual(short_region_name("Астана"), "Астана")


class KazakhstanStatesTest(unittest.TestCase):
    def test_region_builder_keeps_region_values_and_reference_shape(self):
        world = {
            "grid": {"radius": 25, "cols": 1, "rows": 1}, "owner": [0], "cover": [5],
            "pct": {key: [10] for key in ("forest", "crop", "pasture", "grass", "shrub", "wetland", "developed")},
        }
        bounds = {"states": [{"fips": "71", "abbr": "KZ-71", "name": "Астана"}]}
        economy = {
            "grp": {"71": {"value": 12.5, "period": "2023"}},
            "employment": {"regions": {"71": {"food": 1, "production": 2, "science": 3, "culture": 4}}},
        }
        census = {"population": {"states": {"71": 100}, "as_of": "2026-10-01"}}
        labor = {"as_of": "2026-Q3", "regions": {"71": {
            "employed": 80, "unemployment": .05, "labor_force": 84, "unemployed": 4,
        }}}
        kwargs = {
            "world": world, "bounds": bounds, "macro": [], "economy": economy, "census": census,
            "migration": {"as_of": "2025", "regions": {"71": {"net": 1}}},
            "labor": labor,
            "wages": {"as_of": "2026-Q2", "regions": {"71": {"average_monthly": 500}}},
            "housing": {"as_of": "2026-10"},
            "higher_education": {"as_of": "2025/26", "regions": {"71": {"students": 10}}},
            "age": {"as_of": "2026-01-01", "regions": {"71": {"shares": {"age_65_plus": .1}}}},
            "livestock": {"as_of": "2026-10-01", "unit": "голов", "regions": {"71": {
                "cattle": 20, "sheep_goats": 30, "horses": 10, "camels": None,
            }}},
            "wikidata_rows": [], "housing_by_state": {0: 600},
        }
        written = {}
        with patch("pipeline.build.states.write_web", side_effect=lambda name, value: written.update({name: value})):
            states = build_kz_states(**kwargs)
        self.assertIs(written["states.json"], states)
        self.assertEqual(states[0]["fips"], "71")
        self.assertEqual(states[0]["yields"], {
            "food": 1, "production": 2, "gold": 12.5, "science": 3, "culture": 4,
        })
        self.assertEqual(states[0]["ranks"], {
            "food": 1, "production": 1, "gold": 1, "science": 1, "culture": 1,
        })
        self.assertEqual(states[0]["source_refs"]["housing"], ["kz_bns_housing", "2026-10"])
        self.assertEqual(states[0]["livestock"], {
            "cattle": 20, "sheep_goats": 30, "horses": 10, "camels": None,
            "as_of": "2026-10-01", "unit": "голов",
        })
        self.assertIsNone(states[0]["energy"])
