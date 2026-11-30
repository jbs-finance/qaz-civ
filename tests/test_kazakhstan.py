import json
import math
import struct
import subprocess
import unittest
import zlib
from pathlib import Path

from pipeline.core.country import get
from pipeline.core.geo import MapProjection, R_EARTH_KM
from pipeline.sources.kz_boundaries import KATO
from pipeline.sources.kz_worldcover import RGB_CLASS, decode_rgb_png
from pipeline.sources.kz_etopo import STRIDE as ETOPO_STRIDE


class KazakhstanProjectionTest(unittest.TestCase):
    KNOWN = [
        ("Астана", 51.1694, 71.4491), ("Алматы", 43.2389, 76.8897),
        ("Караганда", 49.8047, 73.1094), ("Балхаш", 46.8481, 74.9950),
        ("Актау", 43.6411, 51.1986), ("Усть Каменогорск", 49.9481, 82.6278),
        ("Шымкент", 42.3417, 69.5901), ("Атырау", 47.1164, 51.8833),
        ("Костанай", 53.2144, 63.6246), ("Кызылорда", 44.8528, 65.5092),
    ]

    def test_country_contract(self):
        kz = get("kz")
        self.assertEqual(kz.bbox, (46.0, 40.5, 88.0, 55.5))
        self.assertEqual(kz.hex_radius_km, 12.5)
        self.assertEqual(len(KATO), 20)

    def test_projection_round_trip_and_distortion(self):
        p = MapProjection(0, 0, 0, **get("kz").projection)
        worst = 0.0
        for lat in (40.5, 44, 48, 52, 55.5):
            for lon in (46, 57, 67, 78, 88):
                x, y = p(lon, lat)
                lon2, lat2 = p.inverse(x, y)
                self.assertAlmostEqual(lon, lon2, places=8)
                self.assertAlmostEqual(lat, lat2, places=8)
                xp, yp = p(lon + 0.001, lat)
                xm, ym = p(lon, lat + 0.001)
                kp = math.hypot(xp - x, yp - y) / (R_EARTH_KM * math.cos(math.radians(lat)) * math.radians(0.001))
                km = math.hypot(xm - x, ym - y) / (R_EARTH_KM * math.radians(0.001))
                worst = max(worst, abs(kp - 1), abs(km - 1))
        self.assertLess(worst, 0.0046)

    def test_built_world_has_all_regions_and_required_rivers(self):
        world = json.loads((Path(__file__).parents[1] / "web/data/world.json").read_text())
        self.assertEqual(len(world["states"]), 20)
        self.assertTrue(all(s["name"] and not s["name"].startswith("KZ-") for s in world["states"]))
        self.assertTrue(all(any("А" <= ch <= "я" for ch in s["name"]) for s in world["states"]))
        self.assertEqual({r["name"] for r in world["rivers"]}, {"Иртыш", "Сырдарья", "Или", "Урал", "Ишим", "Тобол", "Чу"})
        self.assertEqual(set(range(20)), {o for o in world["owner"] if o >= 0})

    def test_relief_resolution_mountain_coverage_and_neighbours(self):
        self.assertLessEqual(ETOPO_STRIDE, 2)
        world = json.loads((Path(__file__).parents[1] / "web/data/world.json").read_text())
        by_fips = {state["fips"]: i for i, state in enumerate(world["states"])}
        for fips in ("19", "33", "63"):  # Алматы, Жетісу, Шығыс Қазақстан
            cells = [i for i, owner in enumerate(world["owner"]) if owner == by_fips[fips]]
            mountain_share = sum(world["relief"][i] >= 2 for i in cells) / len(cells)
            self.assertGreater(mountain_share, 0.18, (fips, mountain_share))
        atyrau = [i for i, owner in enumerate(world["owner"]) if owner == by_fips["23"]]
        self.assertLess(sum(world["relief"][i] >= 2 for i in atyrau) / len(atyrau), 0.02)
        self.assertEqual({row["id"] for row in world["neighbours"]},
                         {"russia", "china", "kyrgyzstan", "uzbekistan", "turkmenistan", "azerbaijan", "iran"})
        self.assertEqual(len(world["owner"]), len(world["foreign_country"]))

    def test_built_wonders_include_all_six_kazakhstan_placements(self):
        wonders = json.loads((Path(__file__).parents[1] / "web/data/wonders.json").read_text())
        self.assertEqual(len(wonders["wonders"]), 6)

    def test_karaganda_agglomeration_cities_have_distinct_hexes(self):
        root = Path(__file__).parents[1]
        rows = json.loads((root / "web/data/cities.json").read_text())
        cities = {label: city for city in rows for label in {city["name"], city.get("name_ru"), city.get("name_kk")} if label}
        names = ("Караганда", "Темиртау", "Сарань", "Шахтинск", "Абай")
        cells = [cities[name]["cell"] for name in names]
        self.assertEqual(len(cells), len(set(cells)), dict(zip(names, cells)))

    def test_astana_and_almaty_span_multiple_urban_hexes(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        rows = json.loads((root / "web/data/cities.json").read_text())
        cities = {label: city for city in rows for label in {city["name"], city.get("name_ru"), city.get("name_kk")} if label}
        from pipeline.core.hexgrid import HexGrid
        grid = HexGrid(**world["grid"])
        for name in ("Астана", "Алматы"):
            centre = cities[name]["cell"]
            urban = [cell for cell in [centre, *grid.neighbours(centre)] if world["cover"][cell] == 9]
            self.assertGreaterEqual(len(urban), 2, f"{name}: urban cells {urban}")

    def test_balkhash_and_aral_have_contour_water_hexes(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        lakes = {lake["source_name"]: lake["hexes"] for lake in world["tables"]["lakes"]}
        self.assertGreater(lakes["Lake Balkhash"], 10)  # old seven-point majority produced 10
        self.assertGreater(sum(lakes[name] for name in ("North Aral Sea", "West Aral Sea", "East Aral Sea")), 2)

    def test_balkhash_vector_extent_and_shore_cities(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        lake = next(row for row in world["lakes"] if row["source_name"] == "Lake Balkhash")
        self.assertEqual(lake["water_share"], 0.35)
        self.assertGreaterEqual(lake["sample_points"], 19)
        # Horizontal travel of one shoreline, divided between its eastbound and westbound halves. This preserves
        # the roughly 600 km long form even though the rotated Albers x bounding box itself is only about 432 km.
        x_travel = max(sum(abs(ring[i + 2] - ring[i]) for i in range(0, len(ring) - 2, 2)) / 2
                       for ring in lake["rings"])
        self.assertGreaterEqual(x_travel, 550)

        def segment_distance(point, a, b):
            x, y = point; x0, y0 = a; x1, y1 = b
            dx, dy = x1 - x0, y1 - y0
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
            return math.hypot(x - (x0 + t * dx), y - (y0 + t * dy))

        segments = []
        for flat in lake["rings"]:
            points = list(zip(flat[::2], flat[1::2]))
            segments.extend(zip(points, points[1:]))
        cities = {city.get("name_ru") or city["name"]: city for city in json.loads((root / "web/data/cities.json").read_text())}
        for name in ("Балхаш", "Приозёрск"):
            city = cities[name]
            self.assertEqual(world["water"][city["cell"]], 0, name)
            self.assertLess(min(segment_distance((city["x"], city["y"]), a, b) for a, b in segments), 5, name)

    def test_python_browser_projection_cell_and_city_icon_calibration(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        projection = world.get("projection")
        if projection is None:
            projection = json.loads((root / "data/interim/_kz_world.json").read_text())["data"]["projection"]
        grid_spec = world["grid"]
        py_projection = MapProjection(**projection)
        from pipeline.core.hexgrid import HexGrid
        py_grid = HexGrid(**grid_spec)
        py = []
        for name, lat, lon in self.KNOWN:
            x, y = py_projection(lon, lat)
            cell = py_grid.cell_at(x, y)
            self.assertGreaterEqual(cell, 0, name)
            py.append({"name": name, "lon": lon, "lat": lat, "x": x, "y": y, "cell": cell})
        script = r"""
          import fs from 'node:fs';
          import { makeProjection } from './web/js/geo.js';
          import { makeGrid } from './web/js/hex.js';
          import { cityXY } from './web/js/world.js';
          const input = JSON.parse(fs.readFileSync(0, 'utf8'));
          const projection = makeProjection(input.projection), grid = makeGrid(input.grid);
          const rows = input.rows.map((r) => {
            const [x, y] = projection(r.lon, r.lat), cell = grid.cellAt(x, y);
            const icon = cityXY({x, y, cell}, grid);
            return {x, y, cell, icon};
          });
          process.stdout.write(JSON.stringify(rows));
        """
        run = subprocess.run(["node", "--input-type=module", "-e", script], cwd=root,
                             input=json.dumps({"projection": projection, "grid": grid_spec, "rows": py}),
                             text=True, capture_output=True, check=True)
        js = json.loads(run.stdout)
        for expected, actual in zip(py, js):
            self.assertLess(math.hypot(expected["x"] - actual["x"], expected["y"] - actual["y"]), 0.1, expected["name"])
            self.assertEqual(expected["cell"], actual["cell"], expected["name"])
            self.assertAlmostEqual(actual["x"], actual["icon"][0], places=9)
            self.assertAlmostEqual(actual["y"], actual["icon"][1], places=9)


class WorldCoverPngTest(unittest.TestCase):
    @staticmethod
    def png(rgb):
        def chunk(kind, payload):
            crc = struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
            return struct.pack(">I", len(payload)) + kind + payload + crc
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(b"\0" + bytes(rgb))) + chunk(b"IEND", b""))

    def test_dependency_free_rgb_png_decoder(self):
        self.assertEqual(decode_rgb_png(self.png((0, 100, 0))), (1, 1, b"\x00d\x00"))

    def test_official_worldcover_legend_classes(self):
        self.assertEqual(RGB_CLASS[(255, 187, 34)], 20)
        self.assertEqual(RGB_CLASS[(255, 255, 76)], 30)
        self.assertEqual(RGB_CLASS[(180, 180, 180)], 60)


if __name__ == "__main__":
    unittest.main()
