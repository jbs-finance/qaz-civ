import json
import tempfile
import unittest
from pathlib import Path

from pipeline.build import kz_phase4
from pipeline.core.hexgrid import HexGrid


class KazakhstanPhase4Test(unittest.TestCase):
    def test_transport_links_are_neighbours_and_stay_on_kazakhstan_land(self):
        grid = HexGrid(10, 5, 4)
        owner = [0] * grid.size
        owner[2] = -2
        points = [grid.center(c, 1) for c in range(5)]
        features = [{"scalerank": 3, "type": "Major Highway", "name": "A2", "expressway": 0,
                     "lines": [points]}]
        links = kz_phase4._road_links(grid, lambda x, y: (x, y), owner, features)
        self.assertTrue(links)
        for a, b, cls, name in links:
            self.assertIn(b, grid.neighbours(a))
            self.assertGreaterEqual(owner[a], 0)
            self.assertGreaterEqual(owner[b], 0)
            self.assertEqual(cls, 0)
            self.assertEqual(name, "A2")

    def test_secondary_rail_classification(self):
        grid = HexGrid(10, 4, 3)
        points = [grid.center(c, 1) for c in range(4)]
        links = kz_phase4._rail_links(
            grid, lambda x, y: (x, y), [0] * grid.size,
            [{"scalerank": 8, "lines": [points]}],
        )
        self.assertTrue(links)
        self.assertEqual({link[2] for link in links}, {1})

    def test_check_accepts_documented_empty_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            world = {"grid": {"radius": 10, "cols": 2, "rows": 2}, "owner": [0, 0, -2, -1]}
            infra = {"road_classes": kz_phase4.ROAD_CLASSES, "rail_tiers": kz_phase4.RAIL_TIERS,
                     "roads": [], "rail": [], "ports": [], "airports": []}
            resources = {"types": [], "items": [], "summary": {"note": "нет данных", "national": {}, "states": {}}}
            wonders = {"wonders": []}
            for name, doc in (("world.json", world), ("infrastructure.json", infra),
                              ("resources.json", resources), ("wonders.json", wonders)):
                (root / name).write_text(json.dumps(doc))
            lines = kz_phase4.check(root)
            self.assertFalse([message for level, message in lines if level == "FAIL"])
            self.assertTrue(any(level == "NOTE" and "ресурсы" in message for level, message in lines))


if __name__ == "__main__":
    unittest.main()
