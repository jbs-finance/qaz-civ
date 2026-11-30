import unittest
import json
import tempfile
from pathlib import Path

from pipeline.build import infrastructure as common
from pipeline.build import kz_infrastructure as infra
from pipeline.core.hexgrid import HexGrid


class Identity:
    def __call__(self, x, y): return x, y


class KazakhstanInfrastructureTest(unittest.TestCase):
    def test_douglas_peucker_keeps_a_real_bend(self):
        self.assertEqual(infra.simplify([(0, 0), (1, .05), (2, 0)], .1), [(0, 0), (2, 0)])
        self.assertEqual(infra.simplify([(0, 0), (1, 2), (2, 0)], .1), [(0, 0), (1, 2), (2, 0)])

    def test_osm_classes_and_hex_links(self):
        grid = HexGrid(10, 12, 8)
        owner = [0] * grid.size
        y = grid.center(*grid.col_row(grid.index(0, 3)))[1]
        data = {"roads": [
                    {"tags": {"highway": "trunk"}, "points": [(1, y), (180, y)]},
                    {"tags": {"highway": "primary"}, "points": [(1, y + 30), (180, y + 30)]}],
                "rail": [{"tags": {"usage": "main"}, "points": [(1, y + 10), (180, y + 10)]},
                         {"tags": {"usage": "branch"}, "points": [(1, y + 40), (180, y + 40)]}]}
        out = infra.build_network(grid, Identity(), owner, data)
        self.assertEqual({x[2] for x in out["roads"]}, {0, 1})
        self.assertEqual({x[2] for x in out["rail"]}, {0, 1})
        for rows in out.values():
            for a, b, _ in rows:
                self.assertLess(a, b); self.assertIn(b, grid.neighbours(a))

    def test_corridor_components_marks_joined_rail(self):
        grid = HexGrid(10, 12, 8)
        a, b, c = grid.index(2, 3), grid.index(3, 3), grid.index(4, 3)
        previous = infra.CORRIDORS
        try:
            infra.CORRIDORS = [("test", ["a", "c"])]
            result = infra.corridor_components(
                grid, [[a, b, 0], [b, c, 0]],
                {"a": grid.center(*grid.col_row(a)), "c": grid.center(*grid.col_row(c))},
            )
        finally:
            infra.CORRIDORS = previous
        self.assertEqual({x["component"] for x in result["test"]["anchors"]}, {0})
        self.assertEqual(result["test"]["max_gap_km"], 0)
        self.assertTrue(result["test"]["connected"])

    def test_rail_selection_keeps_only_attached_untagged_segments(self):
        records = [
            {"id": 1, "tags": {"usage": "main"}, "nodes": [1, 2], "points": [(0, 0), (2, 0)]},
            {"id": 2, "tags": {}, "nodes": [2, 3], "points": [(2, 0), (4, 0)]},
            {"id": 3, "tags": {}, "nodes": [8, 9], "points": [(40, 0), (42, 0)]},
            {"id": 4, "tags": {"usage": "industrial"}, "nodes": [2, 10], "points": [(2, 0), (3, 1)]},
        ]
        self.assertEqual([r["id"] for r in infra.select_rail(records, Identity())], [1, 2])

    def test_topology_junction_survives_simplification(self):
        main = {"nodes": [1, 2, 3]}
        points = [(0, 0), (5, 0), (10, 0)]
        self.assertEqual(infra._simplify_topology(main, points, {2}), points)

    def test_kz_check_requires_vintage_and_exact_corridors(self):
        anchors = lambda names: [{"name": name, "cell": i, "distance_km": 1, "component": 0}
                                 for i, name in enumerate(names)]
        corridors = {name: {"anchors": anchors(names), "gaps_km": [0] * (len(names) - 1),
                            "max_gap_km": 0, "connected": True}
                     for name, names in infra.CORRIDORS}
        doc = {"version": 1, "country": "kz",
               "vintage": {"roads": "OSM 2026", "rail": "OSM 2026", "ports": "Нет данных", "airports": "Нет данных"},
               "sources": ["kz_osm_places"], "rules": infra.RULES,
               "road_classes": infra.ROAD_CLASSES, "rail_tiers": infra.RAIL_TIERS,
               "hubs": {}, "roads": [], "rail": [], "ports": [], "airports": [],
               "network_validation": {"max_gap_km": 5, "corridors": corridors}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "infrastructure.json"
            path.write_text(json.dumps(doc))
            self.assertNotIn("FAIL", {level for level, _ in infra.check(Path(tmp))})
            doc["vintage"]["roads"] = None
            path.write_text(json.dumps(doc))
            self.assertIn("FAIL", {level for level, _ in infra.check(Path(tmp))})
