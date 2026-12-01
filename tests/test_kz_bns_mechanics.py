"""Deterministic contracts for the official BNS mechanics sources."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from pipeline.core.kz_regions import BY_KATO
from pipeline.sources import (
    kz_bns_age,
    kz_bns_higher_education,
    kz_bns_housing,
    kz_bns_labor,
    kz_bns_livestock,
    kz_bns_migration,
    kz_bns_wages,
)
from pipeline.sources._kz_bns_common import number


REGION_NAMES = [
    "abay", "akmola", "aktobe", "almaty", "atyrau", "batys kazakhstan",
    "zhambyl", "zhetisu", "karagandy", "kostanay", "kyzylorda", "mangystau",
    "pavlodar", "soltustik kazakhstan", "turkistan", "ulytau",
    "shygys kazakhstan", "astana city", "almaty city", "shymkent city",
]


class BnsParserContractsTest(unittest.TestCase):
    def test_zero_is_data_not_missing(self):
        self.assertEqual(number(0, integer=True), 0)
        self.assertEqual(number("0"), 0.0)

    def test_migration_keeps_observed_flow_identity(self):
        rows = [{0: name, 16: index, 17: 100 + index, 18: 100}
                for index, name in enumerate(REGION_NAMES)]
        with patch.object(kz_bns_migration, "workbook_rows", return_value={"4": rows}):
            doc = kz_bns_migration.migration_workbook(Path("fixture.xlsx"))
        self.assertEqual(set(doc["regions"]), set(BY_KATO))
        for values in doc["regions"].values():
            self.assertEqual(values["arrivals"] - values["departures"], values["net"])

    def test_labor_force_identity_and_period(self):
        rows = [{}] * 5 + [{0: "Republic of Kazakhstan", 1: 20000, 3: 19000, 6: 1000, 7: 5}] + [{0: name, 1: 1000, 3: 950, 6: 50, 7: 5}
                              for name in REGION_NAMES]
        with patch.object(kz_bns_labor, "workbook_rows", return_value={"7.1": rows}):
            doc = kz_bns_labor.labor_workbook(Path("fixture.xlsx"))
        self.assertEqual(doc["period"], "2026-Q3")
        self.assertTrue(all(row["labor_force"] == row["employed"] + row["unemployed"]
                            for row in doc["regions"].values()))
        self.assertEqual(doc["national"], {"labor_force": 20000, "employed": 19000, "unemployed": 1000, "unemployment": .05})

    def test_wages_have_independent_second_quarter_date(self):
        rows = [{}] * 4 + [{0: "Republic of Kazakhstan", 1: 500000}] + [{0: name, 1: 400000} for name in REGION_NAMES]
        with patch.object(kz_bns_wages, "workbook_rows", return_value={"7.": rows}):
            doc = kz_bns_wages.wages_workbook(Path("fixture.xlsx"))
        self.assertEqual((doc["period"], doc["as_of"]), ("2026-Q2", "2026-Q2"))
        self.assertEqual(len(doc["regions"]), 20)
        self.assertEqual(doc["national"]["average_monthly"], 500000)

    def test_housing_is_twenty_city_price_per_square_metre(self):
        rows = [{}] * 3 + [{0: "Republic of Kazakhstan", 1: 600000, 2: 550000, 3: 4000}] + [{0: f"City {index}", 1: 500000, 2: 450000, 3: 3500}
                              for index in range(20)]
        with patch.object(kz_bns_housing, "workbook_rows", return_value={"2": rows}):
            doc = kz_bns_housing.housing_workbook(Path("fixture.xlsx"))
        self.assertEqual(doc["unit"], "тенге за м²")
        self.assertEqual(len(doc["cities"]), 20)
        self.assertEqual(doc["national"], {"new": 600000, "resale": 550000, "rent": 4000})

    def test_higher_education_regions_sum_to_country(self):
        regional = [{0: name, 1: index + 1} for index, name in enumerate(REGION_NAMES)]
        rows = [{}] * 6 + [{1: sum(range(1, 21))}] + regional
        with patch.object(kz_bns_higher_education, "workbook_rows", return_value={"2": rows}):
            doc = kz_bns_higher_education.higher_education_workbook(Path("fixture.xlsx"))
        self.assertEqual(sum(row["students"] for row in doc["regions"].values()), doc["national"])

    def test_age_bands_are_complete_and_sum_to_total(self):
        rows = [{}] * 4
        for code in BY_KATO:
            row = {0: f"{code}0000000", 393: 22}
            row.update({column: 1 for column in range(394, 416)})
            rows.append(row)
        with patch.object(kz_bns_age, "workbook_rows", return_value={"Total": rows}):
            doc = kz_bns_age.age_workbook(Path("fixture.xlsx"))
        self.assertEqual(set(doc["regions"]), set(BY_KATO))
        self.assertTrue(all(sum(row[key] for key in ("age_0_14", "age_15_24", "age_25_64", "age_65_plus"))
                            == row["total"] for row in doc["regions"].values()))

    def test_livestock_regions_sum_to_published_country_totals(self):
        names = list(kz_bns_livestock.REGION_NAMES)
        rows = [{} for _ in range(294)]
        rows[1] = {0: "8.1 Численность скота и птицы по состоянию на 1 октября 2026 года"}
        values = {
            "cattle": 10, "sheep": 20, "goats": 3, "horses": 7, "camels": 2,
        }
        for key, (start, end) in kz_bns_livestock.SECTIONS.items():
            section_names = names[:17] if key == "camels" else names
            rows[start] = {13: values[key] * len(section_names)}
            for offset, name in enumerate(section_names, start + 1):
                rows[offset] = {0: name, 13: values[key]}
        with patch.object(kz_bns_livestock, "workbook_rows", return_value={"8": rows}):
            doc = kz_bns_livestock.livestock_workbook(Path("fixture.xlsx"))
        self.assertEqual(set(doc["regions"]), set(BY_KATO))
        self.assertEqual(doc["national"]["sheep_goats"], 23 * 20)
        self.assertIsNone(doc["regions"]["71"]["camels"])


class BuiltMechanicsContractsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).parents[1] / "web" / "data"
        cls.states = json.loads((root / "states.json").read_text())
        cls.nation = json.loads((root / "nation.json").read_text())["nation"]
        cls.lenses = json.loads((root / "lenses.json").read_text())["lenses"]
        cls.sources = json.loads((root / "sources.json").read_text())

    def test_all_regions_have_mechanics_fields_and_source_dates(self):
        self.assertEqual(len(self.states), 20)
        for state in self.states:
            self.assertEqual(state["migration"]["arrivals"] - state["migration"]["departures"],
                             state["migration"]["net"])
            self.assertEqual(state["labor_force"], state["employed"] + state["unemployed"])
            self.assertIsNotNone(state["higher_education_students"])
            self.assertAlmostEqual(sum(state["age"]["shares"].values()), 1.0, places=5)
            self.assertEqual(state["source_refs"]["salary"][1], "2026-Q2")

    def test_mechanics_lenses_explain_formula_date_and_scope(self):
        by_id = {item["id"]: item for item in self.lenses}
        expected = {"migration_net", "unemployment", "salary", "higher_education_students",
                    "age_65_plus", "housing_new_m2"}
        self.assertTrue(expected <= set(by_id))
        self.assertIn("Сальдо =", by_id["migration_net"]["description"])
        self.assertIn("не причинная", by_id["migration_net"]["description"])
        self.assertIn("Уровень: крупный город региона", by_id["housing_new_m2"]["description"])
        self.assertIn("не цена всей области", by_id["housing_new_m2"]["description"])
        world = json.loads(Path("web/data/world.json").read_text())
        self.assertEqual(sum(value is not None for value in by_id["housing_new_m2"]["values"]),
                         sum(owner >= 0 for owner in world["owner"]))

    def test_national_card_metrics_use_published_bns_national_rows(self):
        self.assertEqual(self.nation["unemployment"], .045)
        self.assertEqual(self.nation["median_income"], 486388)
        self.assertEqual(self.nation["home_value"], 629463)
        self.assertEqual(self.nation["median_rent"], 5451)
        self.assertEqual(self.nation["source_refs"], {
            "employed": ["kz_bns_labor", "2026-Q3"],
            "unemployment": ["kz_bns_labor", "2026-Q3"],
            "salary": ["kz_bns_wages", "2026-Q2"],
            "housing": ["kz_bns_housing", "2026-10"],
        })

    def test_catalog_has_download_provenance_for_each_bns_source(self):
        sources = {item["id"]: item for item in self.sources}
        for source_id in ("kz_bns_migration", "kz_bns_labor", "kz_bns_wages", "kz_bns_housing",
                          "kz_bns_higher_education", "kz_bns_age", "kz_bns_livestock"):
            source = sources[source_id]
            self.assertIn("stat.gov.kz/ru/description/", source["license"])
            self.assertTrue(source["files"])
            for file in source["files"]:
                self.assertEqual(len(file["sha256"]), 64)
                self.assertGreater(file["bytes"], 0)
                self.assertTrue(file["retrieved"])


if __name__ == "__main__":
    unittest.main()
