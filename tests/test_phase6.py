import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pipeline.build import bizlens, timeline
from pipeline.sources.kz_macroradar import KazakhstanMacroRadar


class PhaseSixDataTest(unittest.TestCase):
    def test_macroradar_process_keeps_numeric_history_since_2020(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "kz_macroradar" / "series"
            raw.mkdir(parents=True)
            (raw.parent / "catalog.json").write_text(json.dumps({"series": [{
                "public": True, "geo_id": "abai", "series_id": "s", "name_ru": "Тест", "unit": "x", "source": {},
            }]}))
            (raw / "s.json").write_text(json.dumps({"obs": [
                {"period": "2019", "value": 1}, {"period": "2020", "value": 2}, {"period": "2021", "value": 3},
                {"period": "2022", "value": None},
            ]}))
            with patch("pipeline.core.source.RAW", Path(tmp)):
                row = KazakhstanMacroRadar().process()["rows"][0]
        self.assertEqual(row["history"], [{"period": "2020", "value": 2}, {"period": "2021", "value": 3}])

    def test_timeline_check_requires_the_three_declared_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "timeline.json"
            path.write_text(json.dumps({"metrics": []}))
            report = timeline.check(Path(tmp))
        self.assertEqual(report[0][0], "FAIL")

    def test_bizlens_check_requires_all_kato_regions_and_disclaimer(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bizlens.json"
            path.write_text(json.dumps({"regions": {}, "disclaimer": ""}))
            report = bizlens.check(Path(tmp))
        self.assertEqual(report[0][0], "FAIL")

    def test_built_phase_six_files_are_explicit_when_values_are_missing(self):
        root = Path(__file__).parents[1] / "web" / "data"
        timeline_doc = json.loads((root / "timeline.json").read_text())
        biz_doc = json.loads((root / "bizlens.json").read_text())
        self.assertEqual({m["id"] for m in timeline_doc["metrics"]}, {"salary", "housing", "unemployment"})
        self.assertEqual(len(biz_doc["regions"]), 20)
        self.assertEqual(biz_doc["disclaimer"], "Это не рекомендация.")
        self.assertTrue(all(r["score"] is None for r in biz_doc["regions"].values()))


if __name__ == "__main__":
    unittest.main()
