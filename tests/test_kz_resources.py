import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pipeline.build.kz_disasters import check as disaster_check
from pipeline.build.kz_resources import join_lines, parse_power, parse_voltage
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

    def test_disaster_unavailable_variant(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "disasters.json").write_text(json.dumps({"available": False, "reason": "API requires key", "regions": {}}))
            self.assertFalse(any(level == "FAIL" for level, _ in disaster_check(path)))

    def test_territorial_check_rejects_unknown_area(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "military.json").write_text(json.dumps({"installations": [{"id": "x", "area_km2": None, "cells": [1]}]}))
            self.assertEqual(territorial_check(path)[0][0], "FAIL")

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
