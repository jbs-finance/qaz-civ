import json
import copy
import unittest
from pathlib import Path

from pipeline.core.geo_validation import RIVER_CONTROLS, WATER_REFERENCES, validate_geography


class GeographyValidationTest(unittest.TestCase):
    def test_water_extents_centroids_and_river_control_points(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        cities = json.loads((root / "web/data/cities.json").read_text())
        water, rivers = validate_geography(world, cities)
        self.assertEqual(len(water), len(WATER_REFERENCES))
        self.assertEqual(len(rivers), len(RIVER_CONTROLS))
        self.assertEqual([], [row for row in water if not row["pass"]])
        self.assertEqual([], [row for row in rivers if not row["pass"]])

    def test_balkhash_and_aral_actual_osm_extents(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        metrics = {row["source_name"]: row for row in world["geo_validation"]["water"]}
        self.assertLessEqual(metrics["Lake Balkhash"]["extent"][0], 73.4)
        self.assertGreaterEqual(metrics["Lake Balkhash"]["extent"][2], 79.2)
        self.assertLessEqual(metrics["Lake Balkhash"]["water_hex_extent"][0], 74.0)
        self.assertGreaterEqual(metrics["Lake Balkhash"]["water_hex_extent"][2], 78.7)
        self.assertLess(metrics["West Aral Sea"]["centroid"][0], 59.0)
        self.assertGreater(metrics["East Aral Sea"]["centroid"][0], 60.0)
        self.assertGreater(metrics["North Aral Sea"]["area_km2"], 3000)

    def test_regression_gate_rejects_extent_outside_ten_percent(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        cities = json.loads((root / "web/data/cities.json").read_text())
        broken = copy.deepcopy(world)
        balkhash = next(row for row in broken["geo_validation"]["water"]
                        if row["source_name"] == "Lake Balkhash")
        balkhash["extent"][2] -= 1.0
        water, _rivers = validate_geography(broken, cities)
        result = next(row for row in water if row["name"] == "Lake Balkhash")
        self.assertFalse(result["pass"])


if __name__ == "__main__":
    unittest.main()
