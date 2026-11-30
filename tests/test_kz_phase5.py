"""Kazakhstan phase 5 explicit-null output contracts."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from pipeline.build import kz_citizens, kz_districts, kz_specialization


class Phase5ChecksTest(unittest.TestCase):
    def test_citizens_rejects_missing_city_and_non_null_value(self):
        age = {"counts": {key: 1 for key in ("child", "young", "midlife", "elder")}}
        doc = {"country": "kz", "available": True, "scope": "regional", "reason": "x",
               "states": {str(i): {"age": age} for i in range(20)}, "cities": {"Q1": None}}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp); (p / "citizens.json").write_text(json.dumps(doc)); (p / "cities.json").write_text(json.dumps([{"id": "Q1"}]))
            self.assertFalse(any(level == "FAIL" for level, _ in kz_citizens.check(p)))
            doc["cities"]["Q1"] = {"population": 1}; (p / "citizens.json").write_text(json.dumps(doc))
            self.assertTrue(any(level == "FAIL" for level, _ in kz_citizens.check(p)))

    def test_specialization_requires_complete_regional_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            path = p / "specialization.json"
            path.write_text(json.dumps({"country": "kz", "available": False}))
            self.assertTrue(any(level == "FAIL" for level, _ in kz_specialization.check(p)))
            groups = {key: {} for key in ("food", "production", "science", "culture")}
            path.write_text(json.dumps({"country": "kz", "available": True,
                                        "states": {str(i): {"groups": groups} for i in range(20)}}))
            self.assertFalse(any(level == "FAIL" for level, _ in kz_specialization.check(p)))

    def test_city_districts_remain_explicitly_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp); path = p / "districts.json"
            path.write_text(json.dumps({"country": "kz", "available": True, "scope": "regional",
                                        "states": {str(i): {} for i in range(20)}, "cities": {"Q1": None}}))
            self.assertFalse(any(level == "FAIL" for level, _ in kz_districts.check(p)))
            path.write_text(json.dumps({"country": "kz", "available": True, "scope": "regional", "states": {}}))
            self.assertTrue(any(level == "FAIL" for level, _ in kz_districts.check(p)))

    def test_city_view_has_all_kazakhstan_sections_and_regional_warning(self):
        screen = Path("web/js/ext/cityView/screen.js").read_text()
        for section in ("citizens", "districts", "economy", "workforce", "resources", "peers", "compare"):
            self.assertIn(f'data-sec="{section}"', screen)
        self.assertIn('t("cityRegionalContextNote")', screen)
        self.assertIn('t("cityViewAgentEmpty")', screen)

    def test_city_view_renders_large_and_small_real_cities_with_regional_tabs(self):
        script = r"""
          import fs from 'node:fs';
          import { renderKazakhstan } from './web/js/ext/cityView/screen.js';
          const read = name => JSON.parse(fs.readFileSync(`./web/data/${name}.json`, 'utf8'));
          const cities = read('cities'), states = read('states'), citizens = read('citizens'), districts = read('districts');
          for (const name of ['Алматы', 'Караганда', 'Приозёрск', 'Балхаш']) {
            const city = cities.find(row => row.name_ru === name || row.name === name);
            if (!city) throw new Error(`missing city: ${name}`);
            const region = states.find(row => row.abbr === city.states[0]);
            if (!region) throw new Error(`missing region: ${name}`);
            const ageHost = {innerHTML: ''}, districtHost = {innerHTML: ''};
            const el = {
              innerHTML: '', scrollTop: 0, onscroll: null,
              querySelector(selector) {
                if (selector === '[data-kz-age]') return ageHost;
                if (selector === '[data-kz-districts]') return districtHost;
                return null;
              },
              querySelectorAll() { return []; },
            };
            const peers = (city.peers || []).map(id => cities.find(row => row.id === id)).filter(Boolean);
            renderKazakhstan(el, {city, region, states: [{index: states.indexOf(region), name: region.name}], peers, sites: []}, {
              loadData(name) { return Promise.resolve(name === 'citizens' ? citizens : districts); },
            });
            await Promise.resolve(); await Promise.resolve();
            for (const section of ['citizens', 'districts', 'economy', 'workforce', 'resources', 'peers', 'compare']) {
              if (!el.innerHTML.includes(`data-sec="${section}"`)) throw new Error(`${name}: missing ${section}`);
            }
            if (!ageHost.innerHTML.includes('cv-kz-age-row')) throw new Error(`${name}: age tab failed`);
            if (!districtHost.innerHTML.includes('cv-kz-lq')) throw new Error(`${name}: district tab failed`);
            if (/undefined|null/.test(el.innerHTML)) throw new Error(`${name}: raw empty token in City View`);
          }
        """
        subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script],
                       check=True, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
