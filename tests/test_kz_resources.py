import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pipeline.build.kz_disasters import check as disaster_check
from pipeline.build.kz_resources import check as resource_check, join_lines, parse_power, parse_voltage, polygon_metrics
from pipeline.build.kz_territorial import check as territorial_check
from pipeline.core import fetch


class KazakhstanResourceHelpersTest(unittest.TestCase):
    def test_power_units_are_explicit(self):
        self.assertEqual(parse_power("1.2 GW"), 1200)
        self.assertEqual(parse_power("100 MW;250 MW"), 350)
        self.assertEqual(parse_power("220000000 W"), 220)
        self.assertIsNone(parse_power("yes"))

    def test_voltage_uses_largest_published_circuit(self):
        self.assertEqual(parse_voltage("220000;500000"), 500)
        self.assertEqual(parse_voltage("220 kV"), 220)
        self.assertIsNone(parse_voltage(None))

    def test_relation_lines_join_into_ring(self):
        a, b, c, d = (0, 0), (1, 0), (1, 1), (0, 1)
        rings = join_lines([[a, b], [c, d], [b, c], [d, a]])
        self.assertEqual(len(rings), 1)
        self.assertEqual(rings[0][0], rings[0][-1])

    def test_polygon_metrics_do_not_cancel_opposite_winding(self):
        clockwise = [(0, 0), (0, 1), (1, 1), (1, 0)]
        counterclockwise = [(2, 0), (3, 0), (3, 1), (2, 1)]
        area, centroid = polygon_metrics([clockwise, counterclockwise])
        self.assertAlmostEqual(area, 2)
        self.assertEqual(tuple(round(value, 3) for value in centroid), (1.5, 0.5))

    def test_short_osm_way_retains_a_factual_centroid(self):
        area, centroid = polygon_metrics([[(2, 3), (4, 5)]])
        self.assertEqual(area, 0)
        self.assertEqual(centroid, (3, 4))

    def test_disaster_check_rejects_old_unavailable_variant(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "disasters.json").write_text(json.dumps({"country": "kz", "available": False, "reason": "API requires key", "regions": {}}))
            self.assertTrue(any(level == "FAIL" for level, _ in disaster_check(path)))

    def test_territorial_check_rejects_unknown_area(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "military.json").write_text(json.dumps({"installations": [{"id": "x", "area_km2": None, "cells": [1]}]}))
            self.assertEqual(territorial_check(path)[0][0], "FAIL")

    def test_resource_check_rejects_threshold_and_duplicate_grid_ids(self):
        resources = {
            "version": 1, "vintage": {"power": "OSM", "landuse": "OSM"},
            "sources": ["kz_osm_power", "kz_osm_landuse"],
            "types": [{"id": "solar", "unit": "МВт"}],
            "items": [{"type": "solar", "value": 50, "detail": "OSM way 1"}],
            "summary": {"note": "mapped only", "national": {"solar": {"count": 1, "value": 50, "unit": "МВт"}}, "states": {}},
            "coverage": {"power_plants": 1, "extraction": 0},
        }
        grid = {"version": 1, "vintage": "OSM", "sources": ["kz_osm_power"], "rule": "220 кВ",
                "lines": [{"id": "x", "voltage_kv": 220, "pts": [0, 0, 1, 1]},
                          {"id": "x", "voltage_kv": 220, "pts": [1, 1, 2, 2]}], "substations": []}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "resources.json").write_text(json.dumps(resources))
            (path / "power_grid.json").write_text(json.dumps(grid))
            self.assertIn("FAIL", {level for level, _ in resource_check(path)})

    def test_shared_pbf_cache_keeps_independent_provenance(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(fetch, "RAW", Path(tmp)):
            source = Path(tmp) / "places"
            source.mkdir()
            (source / "map.pbf").write_bytes(b"exact publisher bytes")
            entry = {"url": "https://example.test/map.pbf", "sha256": "abc", "bytes": 21,
                     "retrieved": "2026-11-30T00:00:00+00:00"}
            (source / "manifest.json").write_text(json.dumps({"map.pbf": entry}))
            dest = fetch.reuse_cached("power", "map.pbf", "places")
            self.assertEqual(dest.read_bytes(), b"exact publisher bytes")
            manifest = json.loads((Path(tmp) / "power" / "manifest.json").read_text())
            self.assertEqual(manifest["map.pbf"]["sha256"], "abc")
            self.assertEqual(manifest["map.pbf"]["reused_from"], "places/map.pbf")


if __name__ == "__main__":
    unittest.main()
