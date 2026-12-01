import unittest

from pipeline.core.kz_regions import ALIASES, BY_KATO, kato
from pathlib import Path

from pipeline.sources.kz_census2021 import (
    age_groups_workbook,
    district_population_workbook,
    population_workbook,
    xlsx_sheet_names,
)
from pipeline.sources.kz_employment import (
    KazakhstanEmployment,
    employment_workbook,
)


class KazakhstanRegionDirectoryTest(unittest.TestCase):
    def test_all_twenty_kato_regions_are_unique(self):
        self.assertEqual(len(BY_KATO), 20)
        self.assertEqual(len({row[1] for row in BY_KATO.values()}), 20)

    def test_legacy_public_catalog_aliases_normalize(self):
        expected = {"aqmola": "11", "sko": "59", "vko": "63", "zko": "27",
                    "almaty-obl": "19", "turkestan": "61"}
        self.assertEqual({key: kato(key) for key in expected}, expected)
        self.assertEqual(kato("not-a-region"), None)

    def test_canonical_aliases_are_present(self):
        self.assertEqual({kato(key) for key in ALIASES}, set(BY_KATO))

    def test_bns_xlsx_parser_reads_the_public_workbook(self):
        path = Path("data/raw/kz_census2021/population_2026-10.xlsx")
        if not path.exists(): self.skipTest("BNS workbook is not cached")
        self.assertGreaterEqual(len(xlsx_sheet_names(path)), 1)

    def test_bns_population_has_twenty_regions_and_matches_national_total(self):
        path = Path("data/raw/kz_census2021/population_2026-10.xlsx")
        if not path.exists(): self.skipTest("BNS workbook is not cached")
        data = population_workbook(path)
        self.assertEqual(set(data["states"]), set(BY_KATO))
        self.assertEqual(sum(data["states"].values()), data["national"])

    def test_bns_district_population_has_all_publisher_controls(self):
        path = Path("data/raw/kz_census2021/population_by_district.xlsx")
        if not path.exists(): self.skipTest("BNS district workbook is not cached")
        data = district_population_workbook(path)
        self.assertEqual(set(data["regions"]), set(BY_KATO))
        self.assertEqual(sum(data["regions"].values()), data["national"])
        self.assertEqual(data["as_of"], "2026-01-01")
        self.assertEqual(data["release_date"], "2026-04-30")
        self.assertEqual(len(data["districts"]), 228)

    def test_bns_age_groups_cover_twenty_regions_and_sum_to_totals(self):
        path = Path("data/raw/kz_census2021/population_by_age_groups.xlsx")
        if not path.exists(): self.skipTest("BNS age workbook is not cached")
        data = age_groups_workbook(path)
        self.assertEqual(set(data["regions"]), set(BY_KATO))
        self.assertGreaterEqual(data["year"], 2025)
        for row in [data["national"], *data["regions"].values()]:
            self.assertEqual(sum(row["counts"].values()), row["total"])
            self.assertAlmostEqual(sum(row["shares"].values()), 1, places=4)

    def test_bns_employment_activity_groups_match_national_controls(self):
        path = Path("data/raw/kz_employment/employment_by_activity.xlsx")
        if not path.exists(): self.skipTest("BNS employment workbook is not cached")
        data = employment_workbook(path)
        self.assertEqual(set(data["regions"]), set(BY_KATO))
        for key, national in data["national"].items():
            self.assertEqual(sum(row[key] for row in data["regions"].values()), national)

    def test_bns_grp_covers_all_twenty_regions(self):
        path = Path("data/raw/kz_employment/grp.csv")
        if not path.exists(): self.skipTest("BNS CSV is not cached")
        data = KazakhstanEmployment().process()
        self.assertEqual(set(data["grp"]), set(BY_KATO))
        self.assertTrue(all(100_000 < row["value"] < 100_000_000 for row in data["grp"].values()))


if __name__ == "__main__":
    unittest.main()


class XlsxDtdGuardTest(unittest.TestCase):
    def test_rejects_entity_declaration(self):
        from pipeline.core.xlsx import _parse
        with self.assertRaises(ValueError):
            _parse(b'<?xml version="1.0"?><!DOCTYPE a [<!ENTITY x "y">]><a>&x;</a>')
        self.assertEqual(_parse(b"<a/>").tag, "a")
