"""Kazakhstan phase 5 explicit-null output contracts."""
import json
import tempfile
import unittest
from pathlib import Path

from pipeline.build import kz_citizens, kz_districts, kz_specialization


class Phase5ChecksTest(unittest.TestCase):
    def test_citizens_rejects_missing_city_and_non_null_value(self):
        doc = {"country": "kz", "available": False, "reason": "x", "cities": {"Q1": None}}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp); (p / "citizens.json").write_text(json.dumps(doc)); (p / "cities.json").write_text(json.dumps([{"id": "Q1"}]))
            self.assertFalse(any(level == "FAIL" for level, _ in kz_citizens.check(p)))
            doc["cities"]["Q1"] = {"population": 1}; (p / "citizens.json").write_text(json.dumps(doc))
            self.assertTrue(any(level == "FAIL" for level, _ in kz_citizens.check(p)))

    def test_specialization_and_districts_require_explicit_unavailable_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            for name, checker in (("specialization", kz_specialization.check), ("districts", kz_districts.check)):
                (p / f"{name}.json").write_text(json.dumps({"country": "kz", "available": False}))
                self.assertFalse(any(level == "FAIL" for level, _ in checker(p)))
                (p / f"{name}.json").write_text(json.dumps({"country": "kz", "available": True}))
                self.assertTrue(any(level == "FAIL" for level, _ in checker(p)))


if __name__ == "__main__":
    unittest.main()
