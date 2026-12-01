import json
from pathlib import Path
import shutil
import subprocess
import unittest

from pipeline.core.country import Capability, capabilities_document, get


ROOT = Path(__file__).resolve().parents[1]


class CountryCapabilitiesTests(unittest.TestCase):
    def test_kazakhstan_capabilities_are_explicit_and_serialisable(self):
        document = capabilities_document("kz")
        self.assertEqual(document["version"], 1)
        self.assertEqual(document["country"], "kz")
        json.dumps(document, ensure_ascii=False)

        capabilities = document["capabilities"]
        self.assertEqual(capabilities["roads"]["status"], "available")
        self.assertEqual(capabilities["city_view"]["status"], "partial")
        self.assertEqual(capabilities["trade"]["status"], "unavailable")
        self.assertEqual(capabilities["ports"]["files"], ["infrastructure.json"])
        for key, row in capabilities.items():
            if row["status"] != "available":
                self.assertTrue(row["reason"], key)
                self.assertTrue(row["reason_key"], key)
            for filename in row["files"]:
                self.assertTrue((ROOT / "web/data" / filename).is_file(), (key, filename))

    def test_capability_rejects_ambiguous_unavailable_state(self):
        with self.assertRaises(ValueError):
            Capability("unavailable", ("trade.json",))
        with self.assertRaises(ValueError):
            Capability("available", ("web/data/world.json",))

    def test_country_geometry_contract_is_unchanged(self):
        kz = get("kz")
        self.assertEqual(kz.bbox, (46.0, 40.5, 88.0, 55.5))
        self.assertEqual(kz.projection, {"lat1": 43.0, "lat2": 53.5, "lat0": 48.0, "lon0": 67.0})
        self.assertEqual(kz.hex_radius_km, 12.5)


@unittest.skipUnless(shutil.which("node"), "node is required for browser contract tests")
class BrowserContractsTests(unittest.TestCase):
    def run_node(self, source):
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", source],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_translation_keys_match_and_cover_future_surfaces(self):
        result = self.run_node("""
          const [{RU, I18N_KEY_GROUPS}, {EN}] = await Promise.all([
            import('./web/js/i18n/ru.js'), import('./web/js/i18n/en.js')
          ]);
          const ru = Object.keys(RU).sort(), en = Object.keys(EN).sort();
          const missing = Object.fromEntries(Object.entries(I18N_KEY_GROUPS).map(
            ([group, keys]) => [group, keys.filter((key) => !(key in RU) || !(key in EN))]
          ));
          console.log(JSON.stringify({same: JSON.stringify(ru) === JSON.stringify(en), groups: Object.keys(I18N_KEY_GROUPS), missing}));
        """)
        self.assertTrue(result["same"])
        self.assertEqual(result["groups"], ["panels", "almanac", "advisors", "cityView", "layers", "legend", "help"])
        self.assertTrue(all(not missing for missing in result["missing"].values()), result["missing"])

    def test_unit_formatters_are_localised_and_keep_tenge_first(self):
        result = self.run_node("""
          const i18n = await import('./web/js/i18n/ru.js');
          const fmt = await import('./web/js/format.js');
          const sample = () => ({
            compact: fmt.compact(1250000), tenge: fmt.tenge(1250000), percent: fmt.pct(0.123),
            density: fmt.density(12.5), area: fmt.squareMetres(1234), people: fmt.people(1250000)
          });
          i18n.setLanguage('ru'); const ru = sample();
          i18n.setLanguage('en'); const en = sample();
          console.log(JSON.stringify({ru, en}));
        """)
        self.assertTrue(result["ru"]["tenge"].startswith("₸"))
        self.assertEqual("1,3M", result["ru"]["compact"])
        self.assertIn("%", result["ru"]["percent"])
        self.assertIn("чел./км²", result["ru"]["density"])
        self.assertIn("м²", result["ru"]["area"])
        self.assertIn("человек", result["ru"]["people"])
        self.assertEqual(result["en"]["compact"], "1.3M")
        self.assertTrue(result["en"]["tenge"].startswith("₸"))


if __name__ == "__main__":
    unittest.main()
