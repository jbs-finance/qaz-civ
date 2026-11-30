import json
import math
import struct
import unittest
import zlib
from pathlib import Path

from pipeline.core.country import get
from pipeline.core.geo import MapProjection, R_EARTH_KM
from pipeline.sources.kz_boundaries import KATO
from pipeline.sources.kz_worldcover import RGB_CLASS, decode_rgb_png


class KazakhstanProjectionTest(unittest.TestCase):
    def test_country_contract(self):
        kz = get("kz")
        self.assertEqual(kz.bbox, (46.0, 40.5, 88.0, 55.5))
        self.assertEqual(kz.hex_radius_km, 25.0)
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
        self.assertEqual({r["name"] for r in world["rivers"]}, {"Иртыш", "Сырдарья", "Или", "Урал", "Ишим", "Тобол"})
        self.assertEqual(set(range(20)), {o for o in world["owner"] if o >= 0})

    def test_balkhash_and_aral_have_contour_water_hexes(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        lakes = {lake["source_name"]: lake["hexes"] for lake in world["tables"]["lakes"]}
        self.assertGreater(lakes["Lake Balkhash"], 9)
        self.assertGreater(lakes["South Aral Sea"] + lakes["North Aral Sea"], 3)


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
