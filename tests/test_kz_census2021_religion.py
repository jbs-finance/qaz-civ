"""Contracts for the one-off census PDF extraction and map integration."""

import csv
import unittest

from pipeline.build.kz_census_culture import attach_profiles, categorical_lenses
from pipeline.sources.kz_census2021_religion import (
    ETHNICITY_CSV,
    EXPECTED_ETHNICITY,
    EXPECTED_RELIGION,
    RELIGION_CSV,
    KazakhstanCensus2021Religion,
    read_profile,
)


class CensusReligionSourceTest(unittest.TestCase):
    def setUp(self):
        self.religion = read_profile(RELIGION_CSV, EXPECTED_RELIGION)
        self.ethnicity = read_profile(ETHNICITY_CSV, EXPECTED_ETHNICITY)

    def test_extracted_csvs_have_17_reconciled_source_geographies(self):
        self.assertEqual(set(self.religion), set(self.ethnicity))
        self.assertEqual(len(self.religion), 17)
        self.assertEqual(self.religion["11"]["total"], 782_995)
        self.assertEqual(self.religion["11"]["groups"]["islam"]["persons"], 362_070)
        self.assertEqual(self.ethnicity["11"]["groups"]["kazakh"]["persons"], 436_984)
        with ETHNICITY_CSV.open(encoding="utf-8", newline="") as stream:
            pages = {(row["kato"], row["group"]): int(row["pdf_page"])
                     for row in csv.DictReader(stream)}
        self.assertEqual(pages[("11", "kazakh")], 12)
        self.assertEqual(pages[("11", "turk")], 14)
        for table in (self.religion, self.ethnicity):
            for row in table.values():
                self.assertLessEqual(abs(sum(group["share"] for group in row["groups"].values()) - 1), .005)

    def test_source_preserves_pre_reform_aggregates(self):
        data = KazakhstanCensus2021Religion().process()
        self.assertEqual(data["legacy_aggregates"], ["19+33", "35+62", "63+10"])
        self.assertEqual(data["exact_current_regions"], 14)
        self.assertNotIn("19", data["religion"])
        self.assertNotIn("33", data["religion"])

    def test_states_and_lenses_never_split_legacy_values(self):
        source = KazakhstanCensus2021Religion().process()
        states = [{"fips": code, "source_refs": {}} for code in ("11", "19", "33")]
        attach_profiles(states, source)
        self.assertIsNotNone(states[0]["religion"])
        self.assertIsNone(states[1]["religion"])
        self.assertIsNone(states[2]["culture"])
        self.assertIsNotNone(states[1]["census2021_profile_reason"])
        world = {"owner": [0, 1, 2, -1]}
        lenses = categorical_lenses(world, states, source)
        self.assertEqual({row["id"] for row in lenses}, {"faith_tradition", "culture_group"})
        for lens in lenses:
            self.assertIsNotNone(lens["values"][0])
            self.assertEqual(lens["values"][1:], [None, None, None])
            self.assertEqual(lens["format"], "category")


if __name__ == "__main__":
    unittest.main()
