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

    def test_power_resources_and_capabilities_are_validated_at_the_model_boundary(self):
        script = r"""
          import fs from 'node:fs';
          import { makeGrid } from './web/js/hex.js';
          import { normalizePowerGrid, normalizeResources, hitPowerGrid } from './web/js/ext/layers/model.js';
          import { TOGGLES, resolveToggleCapability } from './web/js/ext/layers/index.js';

          const world = JSON.parse(fs.readFileSync('./web/data/world.json', 'utf8'));
          const grid = makeGrid(world.grid);
          const power = normalizePowerGrid({lines: [
            {id: 'ok', voltage_kv: 220, pts: [1, 1, 10, 1]},
            {id: 'nan', voltage_kv: 220, pts: [1, 1, NaN, 2]},
            {id: 'zero', voltage_kv: 0, pts: [1, 1, 2, 2]},
            {id: 'flat', voltage_kv: 500, pts: [1, 1, 1, 1]},
          ], substations: [
            {id: 's', voltage_kv: 500, x: 4, y: 4, cell: 0},
            {id: 'bad-cell', voltage_kv: 220, x: 4, y: 4, cell: grid.size},
          ]}, grid);
          if (power.lines.length !== 1 || power.lines[0].id !== 'ok') throw new Error('invalid power geometry survived');
          if (power.substations.length !== 1) throw new Error('invalid substation survived');
          const model = {w: {grid}, powerLines: power.lines, substations: power.substations};
          if (hitPowerGrid(model, 4, 4, 20)?.kind !== 'substation') throw new Error('substation is not hittable');
          if (hitPowerGrid(model, 7, 1, 200)?.kind !== 'power_line') throw new Error('power line is not hittable');

          const resources = normalizeResources({types: [{id: 'plant'}, {id: 'plant'}], items: [
            {type: 'plant', cell: 0, value: 100},
            {type: 'missing', cell: 0, value: 1},
            {type: 'plant', cell: grid.size, value: 1},
          ]}, grid);
          if (resources.types.length !== 1 || resources.items.length !== 1) throw new Error('resources were not normalised');

          const caps = {capabilities: {
            trade: {status: 'available', available: true},
            ports: {status: 'unavailable', available: false, reason: 'none'},
            airports: {status: 'unavailable', available: false, reason: 'none'},
          }};
          const trade = resolveToggleCapability(TOGGLES.find((row) => row.id === 'trade'), caps, false);
          const hubs = resolveToggleCapability(TOGGLES.find((row) => row.id === 'hubs'), caps, true);
          if (trade.disabled || trade.status !== 'available') throw new Error('future trade capability stayed disabled');
          if (!hubs.disabled || hubs.status !== 'unavailable') throw new Error('explicit absence was ignored');
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )

    def test_core_url_updates_preserve_layer_extension_state(self):
        script = r"""
          import { preserveExtensionParams } from './web/js/app/urlstate.js';
          const hash = preserveExtensionParams('#lang=en&state=10', '#state=11&layers=roads,rail&advisor=land');
          if (hash !== '#lang=en&state=10&layers=roads%2Crail&advisor=land') throw new Error(hash);
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )


if __name__ == "__main__":
    unittest.main()
