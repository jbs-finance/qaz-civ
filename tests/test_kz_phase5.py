"""Kazakhstan phase 5 regional scope, null and City View contracts."""

import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from pipeline.build import kz_citizens, kz_districts, kz_specialization
from pipeline.core.kz_regions import BY_KATO


def age_row(counts=None):
    counts = counts or {"child": 20, "young": 15, "midlife": 55, "elder": 10}
    total = sum(counts.values())
    return {"total": total, "counts": counts,
            "shares": {key: round(value / total, 6) for key, value in counts.items()}}


def citizens_doc():
    return {
        "version": 1, "country": "kz", "vintage": "v", "year": 2026,
        "sources": ["kz_census2021"], "available": True, "scope": "regional",
        "reason": "Только регионы.",
        "groups": {"age": [{"key": key, "label": key, "ranges": [key]}
                             for key in kz_citizens.AGE_KEYS]},
        "national": {"age": age_row(), "specialists": []},
        "states": {code: {"age": age_row(), "context": "regional"} for code in BY_KATO},
        "cities": {"Q1": None},
    }


def specialization_doc():
    national_values = {"total": 1000, "food": 100, "production": 200, "science": 150, "culture": 50}
    national = {
        "employed": 1000,
        "groups": {key: kz_specialization.group_metrics(national_values, national_values, key)
                   for key in kz_specialization.GROUP_KEYS},
    }
    values = {"total": 100, "food": 20, "production": 10, "science": 15, "culture": 5}
    return {
        "version": 1, "country": "kz", "vintage": "v", "period": "202609",
        "sources": ["kz_employment"], "available": True, "scope": "regional",
        "reason": "Только регионы.",
        "catalog": [{"id": key, "name": key} for key in kz_specialization.GROUP_KEYS],
        "rule": "LQ опубликован.", "national": national,
        "states": {code: kz_specialization.regional_row(values, national_values) for code in BY_KATO},
        "cities": {"Q1": None},
    }


def districts_doc(spec=None):
    spec = spec or specialization_doc()
    return {
        "version": 1, "country": "kz", "vintage": "v", "period": spec["period"],
        "sources": spec["sources"], "available": True, "scope": "regional",
        "reason": "Только регионы.", "rule": "Расчёт опубликован в specialization.json.",
        "catalog": spec["catalog"], "national": spec["national"], "states": spec["states"],
        "cities": spec["cities"], "counties": {},
    }


class Phase5ChecksTest(unittest.TestCase):
    def run_check(self, module, filename, doc, *, cities=None, specialization=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            if doc is not None:
                (root / filename).write_text(json.dumps(doc))
            if cities is not None:
                (root / "cities.json").write_text(json.dumps(cities))
            if specialization is not None:
                (root / "specialization.json").write_text(json.dumps(specialization))
            return module.check(root)

    def assert_valid(self, lines):
        self.assertFalse([message for level, message in lines if level == "FAIL"], lines)

    def test_missing_optional_files_are_notes(self):
        for module, filename in ((kz_citizens, "citizens.json"),
                                 (kz_specialization, "specialization.json"),
                                 (kz_districts, "districts.json")):
            with self.subTest(filename=filename):
                self.assertEqual([level for level, _ in self.run_check(module, filename, None)], ["NOTE"])

    def test_citizens_validate_kato_age_arithmetic_and_city_nulls(self):
        doc = citizens_doc()
        self.assert_valid(self.run_check(kz_citizens, "citizens.json", doc, cities=[{"id": "Q1"}]))
        cases = {
            "non-null city": lambda value: value["cities"].update(Q1={"age": age_row()}),
            "missing city": lambda value: value.update(cities={}),
            "wrong KATO": lambda value: value["states"].update({"99": value["states"].pop("10")}),
            "bad total": lambda value: value["states"]["10"]["age"].update(total=101),
            "bad share": lambda value: value["states"]["10"]["age"]["shares"].update(child=.9),
        }
        for name, mutate in cases.items():
            broken = copy.deepcopy(doc)
            mutate(broken)
            with self.subTest(name=name):
                self.assertTrue(any(level == "FAIL" for level, _ in
                                    self.run_check(kz_citizens, "citizens.json", broken,
                                                   cities=[{"id": "Q1"}])))

    def test_specialization_uses_published_shares_and_complete_null_map(self):
        doc = specialization_doc()
        self.assert_valid(self.run_check(kz_specialization, "specialization.json", doc,
                                         cities=[{"id": "Q1"}]))
        self.assertAlmostEqual(doc["states"]["10"]["groups"]["food"]["lq"], 2.0)
        cases = {
            "bad LQ": lambda value: value["states"]["10"]["groups"]["food"].update(lq=9),
            "bad ranking": lambda value: value["states"]["10"]["top"].reverse(),
            "bad specialist": lambda value: value["states"]["10"].update(specialization="culture"),
            "non-null city": lambda value: value["cities"].update(Q1={"groups": {}}),
            "wrong KATO": lambda value: value["states"].update({"99": value["states"].pop("10")}),
        }
        for name, mutate in cases.items():
            broken = copy.deepcopy(doc)
            mutate(broken)
            with self.subTest(name=name):
                self.assertTrue(any(level == "FAIL" for level, _ in
                                    self.run_check(kz_specialization, "specialization.json", broken,
                                                   cities=[{"id": "Q1"}])))

    def test_districts_are_exact_regional_adapter_of_specialization(self):
        spec = specialization_doc()
        doc = districts_doc(spec)
        self.assert_valid(self.run_check(kz_districts, "districts.json", doc,
                                         cities=[{"id": "Q1"}], specialization=spec))
        broken = copy.deepcopy(doc)
        broken["states"]["10"]["groups"]["food"]["lq"] = 9
        lines = self.run_check(kz_districts, "districts.json", broken,
                               cities=[{"id": "Q1"}], specialization=spec)
        self.assertTrue(any(level == "FAIL" and "specialization.json" in message
                            for level, message in lines), lines)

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
                if (selector === '[data-citizens]') return ageHost;
                if (selector === '[data-districts]') return districtHost;
                return null;
              },
              querySelectorAll() { return []; },
            };
            const peers = (city.peers || []).map(id => cities.find(row => row.id === id)).filter(Boolean);
            const regionalContext = {scope: 'regional', id: region.fips, name: region.name, data: region, inheritedByCity: false};
            renderKazakhstan(el, {country: 'kz', city, region, regionalContext, stateRGB: [1, 2, 3], states: [{index: states.indexOf(region), name: region.name}], peers, sites: []}, {
              loadData(name) { return Promise.resolve(name === 'citizens' ? citizens : districts); },
            });
            await Promise.resolve(); await Promise.resolve();
            for (const section of ['citizens', 'districts', 'economy', 'workforce', 'resources', 'peers', 'compare']) {
              if (!el.innerHTML.includes(`data-sec="${section}"`)) throw new Error(`${name}: missing ${section}`);
            }
            if (!ageHost.innerHTML.includes('cv-cz-regional')) throw new Error(`${name}: regional age chart failed`);
            if (!districtHost.innerHTML.includes('cv-dcs-regional')) throw new Error(`${name}: regional district cards failed`);
            if (citizens.cities[city.id] !== null || districts.cities[city.id] !== null) throw new Error(`${name}: regional data leaked into city row`);
            if (/undefined|null/.test(el.innerHTML)) throw new Error(`${name}: raw empty token in City View`);
          }
        """
        subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script],
                       check=True, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
