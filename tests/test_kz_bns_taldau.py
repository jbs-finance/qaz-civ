import unittest

from pipeline.core.kz_regions import BY_KATO
from pipeline.sources.kz_bns_taldau import parse_indicator


class TaldauRegionalParserTest(unittest.TestCase):
    def rows(self):
        return [
            {"code": code + "0000000", "text": meta[2], "y122024": "1000000", "y122025": "2500000"}
            for code, meta in BY_KATO.items()
        ]

    def test_selects_latest_complete_period_and_converts_tenge(self):
        periods = {
            "dateList": ["122024", "122025"],
            "periodNameList": ["2024 год", "2025 год"],
            "datesToDraw": ["31.12.2024", "31.12.2025"],
        }
        result = parse_indicator("gdp", periods, self.rows())
        self.assertEqual(result["as_of"], "31.12.2025")
        self.assertEqual(result["period"], "2025 год")
        self.assertEqual(set(result["regions"]), set(BY_KATO))
        self.assertEqual(set(result["regions"].values()), {2.5})

    def test_rejects_incomplete_current_kato_coverage(self):
        periods = {
            "dateList": ["122025"], "periodNameList": ["2025 год"],
            "datesToDraw": ["31.12.2025"],
        }
        with self.assertRaisesRegex(ValueError, "no current KATO"):
            parse_indicator("gdp", periods, self.rows()[:-1])


if __name__ == "__main__":
    unittest.main()
