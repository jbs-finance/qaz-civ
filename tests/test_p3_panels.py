import json
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node"), "node is required for panel contract tests")
class PanelContractTests(unittest.TestCase):
    def run_node(self, source):
        proc = subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", source],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_city_rankings_use_city_values_and_keep_observation_year(self):
        result = self.run_node(r"""
          import fs from 'node:fs';
          import { buildReport } from './web/js/ui/yieldReport.js';
          const read = name => JSON.parse(fs.readFileSync(`./web/data/${name}.json`, 'utf8'));
          const data = {nation: read('nation'), states: read('states'), cities: read('cities'), lenses: read('lenses').lenses};
          const population = buildReport('population', data).boards.modes.find(row => row.id === 'abs').metros;
          const gold = buildReport('gold', data).boards.modes.find(row => row.id === 'abs').metros;
          console.log(JSON.stringify({population, gold}));
        """)
        self.assertTrue(result["population"])
        self.assertRegex(result["population"][0]["sub"], r"\b\d{4}\b")
        self.assertEqual(len(result["gold"]), 3)
        self.assertEqual({row["name"] for row in result["gold"]}, {"Астана", "Алматы", "Шымкент"})

    def test_panels_expose_metric_periods_and_rank_scope(self):
        result = self.run_node(r"""
          import fs from 'node:fs';
          import { metricSources, ranksHtml } from './web/js/ui/infoPanel.js';
          const read = name => JSON.parse(fs.readFileSync(`./web/data/${name}.json`, 'utf8'));
          const nation = read('nation'), state = read('states')[0], city = read('cities')[0];
          console.log(JSON.stringify({sources: metricSources(state), ranks: ranksHtml(city, nation, read('cities').length), scope: city.population_rank_scope}));
        """)
        housing = next(row for row in result["sources"] if row["key"] == "housing")
        self.assertEqual(housing["source"], "kz_bns_housing")
        self.assertRegex(housing["period"], r"^\d{4}")
        self.assertIn(f'({result["scope"]["year"]})', result["ranks"])
        self.assertIn(f'/ {result["scope"]["count"]}', result["ranks"])


if __name__ == "__main__":
    unittest.main()
