"""Acceptance coverage for infrastructure.json -> map layer network geometry."""
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class LayerInfrastructureTest(unittest.TestCase):
    def test_real_infrastructure_builds_road_and_rail_segments(self):
        script = r"""
          import fs from 'node:fs';
          import { makeGrid } from './web/js/hex.js';
          import { createModel } from './web/js/ext/layers/model.js';

          // Node has no canvas Path2D.  This records whether the model emitted
          // actual path segments without substituting a fake data fixture.
          globalThis.Path2D = class {
            constructor() { this.segments = 0; }
            moveTo() {}
            lineTo() { this.segments++; }
            quadraticCurveTo() { this.segments++; }
          };

          const world = JSON.parse(fs.readFileSync('./web/data/world.json', 'utf8'));
          const infrastructure = JSON.parse(fs.readFileSync('./web/data/infrastructure.json', 'utf8'));
          const grid = makeGrid(world.grid);
          const w = {grid, cityByCell: new Map(), resources: {byCell: new Map()}, water: []};
          const model = createModel(w);
          model.setData('infrastructure', infrastructure);

          const segments = (tiles) => tiles.reduce(
            (n, tile) => n + Object.values(tile.paths).reduce((m, path) => m + path.segments, 0), 0);
          const roads = segments(model.net.roads), rail = segments(model.net.rail);
          if (!(roads > 0)) throw new Error(`no road segments (${roads})`);
          if (!(rail > 0)) throw new Error(`no rail segments (${rail})`);
          if (model.net.counts.roads !== infrastructure.roads.length) throw new Error('roads were dropped');
          if (model.net.counts.rail !== infrastructure.rail.length) throw new Error('rail was dropped');
          if (model.net.lod.road !== 5) throw new Error(`12.5 km LOD is ${model.net.lod.road}, expected 5`);
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )


if __name__ == "__main__":
    unittest.main()
