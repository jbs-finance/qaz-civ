"""Kazakhstan phase 5 explicit-null output contracts."""
import json
import tempfile
import unittest
from pathlib import Path

from pipeline.build import kz_citizens, kz_districts, kz_specialization


class Phase5ChecksTest(unittest.TestCase):
    def test_citizens_rejects_missing_city_and_non_null_value(self):
        age = {"counts": {key: 1 for key in ("child", "young", "midlife", "elder")}}
        doc = {"country": "kz", "available": True, "scope": "regional", "reason": "x",
               "states": {str(i): {"age": age} for i in range(20)}, "cities": {"Q1": None}}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp); (p / "citizens.json").write_text(json.dumps(doc)); (p / "cities.json").write_text(json.dumps([{"id": "Q1"}]))
            self.assertFalse(any(level == "FAIL" for level, _ in kz_citizens.check(p)))
            doc["cities"]["Q1"] = {"population": 1}; (p / "citizens.json").write_text(json.dumps(doc))
            self.assertTrue(any(level == "FAIL" for level, _ in kz_citizens.check(p)))

    def test_specialization_requires_complete_regional_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            path = p / "specialization.json"
            path.write_text(json.dumps({"country": "kz", "available": False}))
            self.assertTrue(any(level == "FAIL" for level, _ in kz_specialization.check(p)))
            groups = {key: {} for key in ("food", "production", "science", "culture")}
            path.write_text(json.dumps({"country": "kz", "available": True,
                                        "states": {str(i): {"groups": groups} for i in range(20)}}))
            self.assertFalse(any(level == "FAIL" for level, _ in kz_specialization.check(p)))

    def test_city_districts_remain_explicitly_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp); path = p / "districts.json"
            path.write_text(json.dumps({"country": "kz", "available": True, "scope": "regional",
                                        "states": {str(i): {} for i in range(20)}, "cities": {"Q1": None}}))
            self.assertFalse(any(level == "FAIL" for level, _ in kz_districts.check(p)))
            path.write_text(json.dumps({"country": "kz", "available": True, "scope": "regional", "states": {}}))
            self.assertTrue(any(level == "FAIL" for level, _ in kz_districts.check(p)))

    def test_city_view_has_all_kazakhstan_sections_and_regional_warning(self):
        screen = Path("web/js/ext/cityView/screen.js").read_text()
        for section in ("citizens", "districts", "economy", "workforce", "resources", "peers", "compare"):
            self.assertIn(f'data-sec="{section}"', screen)
        self.assertIn('t("cityRegionalContextNote")', screen)
        self.assertIn('t("cityViewAgentEmpty")', screen)


if __name__ == "__main__":
    unittest.main()
