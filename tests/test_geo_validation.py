import json
import copy
import subprocess
import unittest
from pathlib import Path

from pipeline.core.geo_validation import (
    RIVER_CONTROLS,
    WATER_REFERENCES,
    validate_geography,
    validate_world_geography_contract,
)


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

    def test_world_water_relief_and_cover_contract(self):
        root = Path(__file__).parents[1]
        world = json.loads((root / "web/data/world.json").read_text())
        self.assertEqual([], validate_world_geography_contract(world))
        broken = copy.deepcopy(world)
        broken["lakes"][0]["rings"][0] = broken["lakes"][0]["rings"][0][:-2]
        self.assertTrue(any("кольцо не замкнуто" in error
                            for error in validate_world_geography_contract(broken)))

    def test_browser_uses_kazakhstan_projection_and_evenodd_lake_vectors(self):
        root = Path(__file__).parents[1]
        script = r"""
          import fs from 'node:fs';
          import { makeGrid } from './web/js/hex.js';
          import { cellLonLat } from './web/js/render/art/terrain.js';
          import { lakeVectorShapes, drawLakeVectors } from './web/js/render/art/water.js';
          const world = JSON.parse(fs.readFileSync('./web/data/world.json', 'utf8'));
          const cities = JSON.parse(fs.readFileSync('./web/data/cities.json', 'utf8'));
          const astana = cities.find(row => row.capital);
          const w = { raw: world, grid: makeGrid(world.grid) };
          const [lon, lat] = cellLonLat(w, astana.cell);
          if (Math.abs(lon - 71.43) > .3 || Math.abs(lat - 51.13) > .3)
            throw new Error(`Kazakhstan Albers inverse is wrong: ${lon}, ${lat}`);

          class P {
            constructor() { this.ops = []; }
            moveTo(...p) { this.ops.push(['M', ...p]); }
            lineTo(...p) { this.ops.push(['L', ...p]); }
            closePath() { this.ops.push(['Z']); }
          }
          globalThis.Path2D = P;
          const rows = [{rings: [[0,0, 10,0, 10,10, 0,10, 0,0], [2,2, 2,4, 4,4, 4,2, 2,2]]}];
          const shapes = lakeVectorShapes(rows, P);
          if (shapes.length !== 1 || shapes[0].rings !== 2 || shapes[0].bbox.join() !== '0,0,10,10')
            throw new Error('lake rings or holes were not compiled');
          let fillRule = null, fills = 0;
          const ctx = {save(){}, restore(){}, set fillStyle(v){}, set strokeStyle(v){}, set lineJoin(v){},
                       set lineCap(v){}, set lineWidth(v){}, fill(_p, rule){ fills++; fillRule = rule; }, stroke(){}};
          drawLakeVectors(ctx, {x0:-1,y0:-1,x1:11,y1:11,s:1}, {raw:{lakes:rows}}, {});
          if (fills !== 1 || fillRule !== 'evenodd') throw new Error('lake holes do not use evenodd fill');
          drawLakeVectors(ctx, {x0:20,y0:20,x1:30,y1:30,s:1}, {raw:{lakes:rows}}, {});
          if (fills !== 1) throw new Error('offscreen lake was not clipped by viewport');
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=root, check=True, capture_output=True, text=True,
        )


if __name__ == "__main__":
    unittest.main()
