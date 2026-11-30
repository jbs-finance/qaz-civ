import unittest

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
            infra.CORRIDORS = {"test": [grid.center(*grid.col_row(a)), grid.center(*grid.col_row(c))]}
            result = infra.corridor_components(grid, [[a, b, 0], [b, c, 0]], Identity())
        finally:
            infra.CORRIDORS = previous
        self.assertEqual({x["component"] for x in result["test"]}, {0})
