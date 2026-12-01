import json
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AdministrativeCentreBannerTests(unittest.TestCase):
    def test_all_twenty_centres_are_sourced_and_temirtau_is_not_one(self):
        states = json.loads((ROOT / "web/data/states.json").read_text())
        cities = {row["id"]: row for row in json.loads((ROOT / "web/data/cities.json").read_text())}
        centres = [row["administrative_center"] for row in states]
        self.assertEqual(len(centres), 20)
        self.assertEqual(len({row["city_id"] for row in centres}), 20)
        self.assertNotIn("Q1001104", {row["city_id"] for row in centres})
        for row in centres:
            self.assertIn(row["city_id"], cities)
            self.assertEqual(row["source"], "kz_wikidata_cities")
            self.assertIn(row["property"], {"P31", "P36"})
            self.assertEqual(row["url"], f"https://www.wikidata.org/wiki/{row['city_id']}")

    def test_twenty_centres_are_visible_at_1440_by_900_home_zoom_for_every_lens(self):
        script = r'''
          import fs from 'node:fs';
          import { Camera } from './web/js/camera.js';
          import { popShort } from './web/js/ext/cityView/fmt.js';
          import { drawBanners } from './web/js/render/banners.js';
          import { applyLens, prepareWorld } from './web/js/world.js';
          const raw = JSON.parse(fs.readFileSync('./web/data/world.json', 'utf8'));
          const cities = JSON.parse(fs.readFileSync('./web/data/cities.json', 'utf8'));
          const states = JSON.parse(fs.readFileSync('./web/data/states.json', 'utf8'));
          const nation = JSON.parse(fs.readFileSync('./web/data/nation.json', 'utf8'));
          const lenses = JSON.parse(fs.readFileSync('./web/data/lenses.json', 'utf8')).lenses;
          const w = prepareWorld(raw, cities, {states});
          const cam = new Camera(raw.width, raw.height);
          cam.resize(1440, 900);
          let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
          for (let i = 0; i < w.grid.size; i++) if (raw.owner[i] >= 0) {
            const x = w.grid.cx(i), y = w.grid.cy(i);
            x0 = Math.min(x0, x); x1 = Math.max(x1, x);
            y0 = Math.min(y0, y); y1 = Math.max(y1, y);
          }
          x0 -= w.grid.R; x1 += w.grid.R; y0 -= w.grid.R; y1 += w.grid.R;
          cam.scale = Math.min((1440 - 184) / (x1 - x0), (900 - 52) / (y1 - y0));
          cam.x = (x0 + x1) / 2; cam.y = (y0 + y1) / 2;
          const gradient = {addColorStop() {}};
          const noop = () => {};
          const base = {
            measureText(value) { return {width: [...String(value)].length * 6}; },
            getTransform() { return {a: 1, b: 0, c: 0, d: 1, e: 0, f: 0}; },
            createLinearGradient() { return gradient; },
          };
          const ctx = new Proxy(base, {get(target, key) { return key in target ? target[key] : noop; },
            set(target, key, value) { target[key] = value; return true; }});
          const expected = new Set(states.map(row => row.administrative_center.city_id));
          if (expected.size !== 20) throw new Error(`expected 20 centres, got ${expected.size}`);
          for (const lens of [null, ...lenses]) {
            applyLens(w, lens);
            const hits = drawBanners(ctx, cam, w, {cities, lens, hoverCell: -1, selectedCity: null}, nation.yields, nation);
            const visible = new Set(hits.map(hit => hit.city.id));
            const missing = [...expected].filter(id => !visible.has(id));
            if (missing.length) throw new Error(`${lens?.id || 'terrain'}: missing ${missing.join(', ')}`);
            const centreHits = hits.filter(hit => expected.has(hit.city.id));
            for (const hit of centreHits) {
              if (!hit.populationText?.startsWith(popShort(hit.city.population))) {
                throw new Error(`${lens?.id || 'terrain'}: ${hit.city.id} has no population label`);
              }
              if (hit.x < 0 || hit.y < 0 || hit.x + hit.w > 1440 || hit.y + hit.h > 900) {
                throw new Error(`${lens?.id || 'terrain'}: ${hit.city.id} is outside the viewport`);
              }
            }
            for (let i = 0; i < centreHits.length; i++) for (let j = i + 1; j < centreHits.length; j++) {
              const a = centreHits[i], b = centreHits[j];
              if (a.x <= b.x + b.w && b.x <= a.x + a.w && a.y <= b.y + b.h && b.y <= a.y + a.h) {
                throw new Error(`${lens?.id || 'terrain'}: centre banners overlap: ${a.city.id}, ${b.city.id}`);
              }
            }
          }
        '''
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )


if __name__ == "__main__":
    unittest.main()
