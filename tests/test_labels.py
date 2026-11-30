import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class LabelDeclutterTests(unittest.TestCase):
    def test_shared_screen_declutter_and_balkhash_medium_scale(self):
        script = r'''
          import { LabelDeclutter, rect } from './web/js/render/declutter.js';
          import { bannerPopulationFloor } from './web/js/render/banners.js';
          const labels = new LabelDeclutter();
          if (!labels.place(rect(10, 10, 30, 12))) throw new Error('first label was rejected');
          if (labels.place(rect(35, 12, 20, 12))) throw new Error('overlap was accepted');
          if (!labels.place(rect(50, 10, 20, 12))) throw new Error('separate label was rejected');
          if (!(73785 >= bannerPopulationFloor(1.0))) throw new Error('Balkhash is hidden at medium scale');
          if (!(73785 < bannerPopulationFloor(0.9))) throw new Error('Balkhash appears before medium scale');
        '''
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )

    def test_china_has_a_neighbour_label_and_all_label_types_share_the_helper(self):
        world = (ROOT / "web/data/world.json").read_text()
        self.assertIn('"id":"china"', world)
        map_js = (ROOT / "web/js/render/map.js").read_text()
        self.assertIn('china: "countryChina"', map_js)
        self.assertIn('drawStateLabels(ctx, vp, w, Rpx, labels)', map_js)
        self.assertIn('drawNeighbourLabels(ctx, vp, w, Rpx, labels)', map_js)
        for path in (
            "web/js/render/banners.js", "web/js/ext/geo/index.js",
            "web/js/ext/layers/layers.js", "web/js/render/map.js",
        ):
            self.assertIn("LabelDeclutter", (ROOT / path).read_text(), path)

        script = r'''
          import fs from 'node:fs';
          import { makeGrid } from './web/js/hex.js';
          import { neighbourLabelGeometry } from './web/js/render/map.js';
          const raw = JSON.parse(fs.readFileSync('./web/data/world.json', 'utf8'));
          const grid = makeGrid(raw.grid);
          const labels = neighbourLabelGeometry({raw, grid});
          const china = labels.find(label => label.id === 'china');
          if (!china) throw new Error('China label geometry missing');
          if (!(china.cells >= 2 && china.span >= grid.R * 2)) throw new Error('China label is too small to draw');
          if (!(china.x >= 0 && china.x <= grid.W * grid.cols && china.y >= 0 && china.y <= grid.H * grid.rows)) {
            throw new Error('China label anchor is outside the eastern map view');
          }
        '''
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
