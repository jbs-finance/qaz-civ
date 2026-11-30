import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AdvisorParityTests(unittest.TestCase):
    def run_node(self, source):
        result = subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", source],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_country_and_capabilities_come_from_explicit_contracts(self):
        self.run_node(r"""
          import fs from 'node:fs';
          import { advisorCountry, buildData } from './web/js/ext/advisors/core/data.js';
          const read = name => JSON.parse(fs.readFileSync(`./web/data/${name}.json`, 'utf8'));
          const world = read('world');
          const app = {
            data: {
              cities: read('cities'), states: read('states'), nation: read('nation'),
              counties: read('counties'), resources: read('resources'), sources: read('sources'),
              specialization: read('specialization'),
              capabilities: {version: 1, country: 'kz', capabilities: {
                advisors: {status: 'partial', available: true, reason: 'partial coverage'}
              }},
            },
            w: {raw: world, grid: {
              size: world.owner.length, R: world.grid.radius,
              cx() { return 0; }, cy() { return 0; },
            }},
            selectState() {}, selectCity() {},
          };
          // A currency change must not change the country adapter.
          for (const row of app.data.nation.yields || []) row.unit = 'usd';
          if (advisorCountry(app) !== 'kz') throw new Error('explicit KZ contract ignored');
          const data = buildData(app);
          if (data.country !== 'kz') throw new Error('wrong advisor country');
          if (data.capability('advisors')?.status !== 'partial') throw new Error('capability registry ignored');
          if (data.levels.states.rows.length !== 20) throw new Error('KZ model was not built');
          if (advisorCountry({data: {}}) !== 'us') throw new Error('legacy upstream contract is not US');
          let conflict = false;
          try { advisorCountry({data: {capabilities: {country: 'us'}, specialization: {country: 'kz'}}}); }
          catch { conflict = true; }
          if (!conflict) throw new Error('conflicting country contracts accepted');
        """)

    def test_index_routes_us_and_kz_to_their_own_views(self):
        index = (ROOT / "web/js/ext/advisors/index.js").read_text()
        self.assertIn('country === "kz"', index)
        self.assertIn('country === "us"', index)
        self.assertIn('import("./views/kazakhstan.js")', index)
        self.assertIn('import(`./views/${a.id}.js`)', index)
        self.assertIn('app.loadData("capabilities")', index)

    def test_explorer_persists_filters_per_country_and_level(self):
        explorer = (ROOT / "web/js/ext/advisors/views/explorer.js").read_text()
        self.assertIn('advisors.explorer.v2', explorer)
        self.assertIn('`${STORE}.${country}`', explorer)
        self.assertIn('filters: st.filtersByLevel', explorer)
        self.assertIn('[st.level]: st.filters', explorer)
        self.assertNotIn('const s = String(v ?? "").toLowerCase(), t =', explorer)


if __name__ == "__main__":
    unittest.main()
