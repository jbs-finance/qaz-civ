import re
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class UiAcceptanceTests(unittest.TestCase):
    def test_map_heading_is_localized_and_yield_name_is_not_repeated(self):
        html = (ROOT / "web/index.html").read_text()
        strings = (ROOT / "web/js/i18n/ru.js").read_text()
        reports = (ROOT / "web/js/ui/yieldReport.js").read_text()
        titles = (ROOT / "web/js/ui/infoPanel.js").read_text()

        self.assertEqual(re.findall(r'<h1\b[^>]*\bid="([^"]+)"', html), ["map-heading"])
        self.assertIn('set("#map-heading", "textContent", "appTitle")', strings)
        self.assertNotIn('${label} (${t("regionalProductShort")})', reports)
        self.assertNotIn('` (${t("regionalProductShort")})`', titles)

    def test_livestock_art_uses_original_complete_icon_set(self):
        icons = (ROOT / "web/js/render/art/livestock-icons.js").read_text()
        terrain = (ROOT / "web/js/render/art/terrain.js").read_text()
        methodology = (ROOT / "docs/METHODOLOGY.md").read_text()

        for name in ("cattle.svg", "sheep.svg", "horse.svg", "camel.svg"):
            self.assertTrue((ROOT / "web/assets/livestock" / name).is_file())
            self.assertIn(name, icons)
        self.assertNotIn("goat.svg", icons)  # МРС рисуется овцами
        self.assertFalse((ROOT / "web/assets/livestock/LICENSE.md").exists())
        self.assertIn("распространяются по лицензии MIT", methodology)
        self.assertIn("document.baseURI", icons)
        self.assertNotIn("flipX", icons)
        self.assertIn("g.drawImage(image", terrain)

    def test_desktop_topbar_keeps_almanac_visible_and_moves_data_period_to_tooltip(self):
        topbar = (ROOT / "web/js/ui/topbar.js").read_text()
        css = (ROOT / "web/css/style.css").read_text()
        support = (ROOT / "web/js/ext/support/index.js").read_text()
        ru = (ROOT / "web/js/i18n/ru.js").read_text()
        en = (ROOT / "web/js/i18n/en.js").read_text()

        self.assertIn('const COLLAPSE_ORDER = ["btn-share", "btn-advisors", "btn-support"]', topbar)
        self.assertIn('turn.textContent = year', topbar)
        self.assertIn('turn.title = period', topbar)
        self.assertIn('turn.setAttribute("aria-label", period)', topbar)
        self.assertNotIn('nation.vintage', topbar)
        self.assertIn('button.id = "btn-support"', support)
        self.assertIn('<span class="lbl">', support)
        self.assertRegex(css, r"#topbar\s*\{[^}]*overflow-x:\s*hidden")
        self.assertRegex(css, r"@media \(max-width: 1279px\)\s*\{\s*#topbar\s*\{\s*overflow-x:\s*auto")
        self.assertNotRegex(css, r"body\.tb-ext \.turn\s*\{[^}]*display:\s*none")
        self.assertIn("БНС: население на 1 октября {year} года, занятость за III квартал {year} года", ru)
        self.assertIn("BNS: population on 1 October {year}, employment in the third quarter of {year}", en)

    def test_lens_legend_collapses_without_clearing_active_lens(self):
        lenses = (ROOT / "web/js/ui/lenses.js").read_text()
        main = (ROOT / "web/js/main.js").read_text()
        css = (ROOT / "web/css/style.css").read_text()
        ru = (ROOT / "web/js/i18n/ru.js").read_text()
        en = (ROOT / "web/js/i18n/en.js").read_text()

        self.assertIn('const LEGEND_COLLAPSED_KEY = "qazciv.legendCollapsed"', lenses)
        self.assertIn('legend.querySelector(".lg-close").onclick = () => setLegendCollapsed(true)', lenses)
        self.assertNotIn('legend.querySelector(".lg-close").onclick = () => opts.onPick(null)', lenses)
        self.assertIn('if (lens && active?.id === lens.id) lens = null', lenses)
        self.assertIn('if (state.lens) return setLens(null)', main)
        self.assertRegex(css, r"\.legend\.collapsed\s*\{[^}]*max-height:\s*44px")
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        for dictionary, collapse, hint in (
            (ru, "Свернуть легенду", "Наведите указатель или протяните шкалу"),
            (en, "Collapse legend", "Hover or drag the scale"),
        ):
            self.assertIn(collapse, dictionary)
            self.assertIn(hint, dictionary)

    def test_expanded_lens_legend_reframes_only_the_untouched_home_view(self):
        lenses = (ROOT / "web/js/ui/lenses.js").read_text()
        main = (ROOT / "web/js/main.js").read_text()
        camera = (ROOT / "web/js/camera.js").read_text()

        self.assertIn("onLegendLayout", lenses)
        self.assertIn('document.getElementById("lens-dock")', lenses)
        self.assertIn("getBoundingClientRect()", main)
        self.assertIn("const LENS_FRAME_PAD = 16", main)
        self.assertIn("if (userMoved)", main)
        self.assertIn("fitHexesAroundObstacles", main)
        self.assertIn("ordinaryScale: h.fs", main)
        self.assertIn("obstacles: [rect(lr), rect(br)]", main)
        self.assertIn('matchMedia("(prefers-reduced-motion: reduce)").matches', main)
        self.assertIn("if (ms <= 0)", camera)
        script = r"""
          import { Camera, fitHexesAroundObstacles } from './web/js/camera.js';
          const cam = new Camera(1000, 1000);
          cam.resize(800, 600);
          cam.flyTo(250, 300, 2, 0);
          if (cam.moving || cam.x !== 250 || cam.y !== 300 || cam.scale !== 2) {
            throw new Error('reduced-motion flight was not immediate');
          }
          cam.flyTo(1, 50, 10, 0);
          if (cam.view().x0 < -1e-9) throw new Error('camera exposed the left edge of world.json');

          const hexes = [];
          for (let y = 20; y <= 60; y += 10) for (let x = 20; x <= 80; x += 10) {
            if (!(x > 65 && y > 45)) hexes.push([x, y]);
          }
          const fit = fitHexesAroundObstacles({
            hexes, radius: 4, worldW: 120, worldH: 90, viewportW: 600, viewportH: 450,
            frame: {x0: 0, y0: 0, x1: 600, y1: 450},
            obstacles: [{x0: 430, y0: 300, x1: 590, y1: 440}], pad: 16,
            ordinaryScale: 5,
          });
          if (!fit || fit.scale < 4.25) throw new Error('corner obstacle caused stripe-style over-shrinking');
          const tx = 300 - fit.x * fit.scale, ty = 225 - fit.y * fit.scale;
          if (tx > 1e-6 || tx + 120 * fit.scale < 600 - 1e-6 ||
              ty > 1e-6 || ty + 90 * fit.scale < 450 - 1e-6) {
            throw new Error('fitted camera exposed an edge of world.json');
          }
          const obstacle = {x0: 430, y0: 300, x1: 590, y1: 440};
          const hx = Math.sqrt(3) * 2 * fit.scale, hy = 4 * fit.scale;
          for (const [x, y] of hexes) {
            const sx = x * fit.scale + tx, sy = y * fit.scale + ty;
            if (sx + hx >= obstacle.x0 && sx - hx <= obstacle.x1 &&
                sy + hy >= obstacle.y0 && sy - hy <= obstacle.y1) {
              throw new Error('a fitted land hex intersects the corner obstacle');
            }
            if (sx - hx < 16 - 1e-6 || sx + hx > 584 + 1e-6 ||
                sy - hy < 16 - 1e-6 || sy + hy > 434 + 1e-6) {
              throw new Error('a fitted land hex lost the 16 px screen padding');
            }
          }
          const blocked = fitHexesAroundObstacles({
            hexes, radius: 4, worldW: 120, worldH: 90, viewportW: 600, viewportH: 450,
            frame: {x0: 0, y0: 0, x1: 600, y1: 450},
            obstacles: [{x0: 0, y0: 180, x1: 600, y1: 450}], pad: 16,
            ordinaryScale: 5,
          });
          if (blocked) throw new Error('fit below the 85 percent threshold was accepted');
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )

    def test_empty_extension_dock_cannot_cover_map(self):
        css = (ROOT / "web/css/style.css").read_text()
        self.assertRegex(css, r"\.app-dock:empty\s*\{[^}]*display:\s*none\s*!important")
        self.assertRegex(css, r"#city-panel:empty\s*\{[^}]*display:\s*none\s*!important")

    def test_phase4_strings_are_merged_into_single_dictionary(self):
        ru = (ROOT / "web/js/i18n/ru.js").read_text()
        self.assertFalse((ROOT / "web/js/i18n/ru.f4.js").exists())
        for key in ("mapRoads", "mapRail", "mapHubs", "mapWonders", "phase4NoResources"):
            self.assertRegex(ru, rf"\b{key}:\s*\"")

    def test_almanac_lists_file_provenance_and_explicit_absences(self):
        pedia = (ROOT / "web/js/ui/pedia.js").read_text()
        layers = (ROOT / "web/js/ext/layers/index.js").read_text()
        for field in ("f.url", "f.retrieved", "f.sha256", "f.bytes"):
            self.assertIn(field, pedia)
        self.assertRegex(layers, r'id: "trade".*disabled: true')
        for subject in ("military", "resources", "power", "disasters"):
            self.assertRegex(layers, rf'id: "{subject}"(?![^\n]*disabled: true)')

    def test_almanac_restores_reference_pages_and_dialog_accessibility(self):
        pedia = (ROOT / "web/js/ui/pedia.js").read_text()
        for key in (
            "pediaTerrainTab", "pediaLensesTab", "pediaResourcesTab",
            "pediaSourcesTab", "pediaDataFilesTab",
        ):
            self.assertIn(f"S.{key}", pedia)
        for field in ("lens.scale", "lens.higher_is", "lens.domain", "lens.note", "lens.categories"):
            self.assertIn(field, pedia)
        for field in ("tables.cover", "tables.relief", "tables.water", "resources.types", "resources.coverage"):
            self.assertIn(field, pedia)
        for aria in ('aria-selected', 'aria-current', 'role", "tablist', 'role", "tabpanel'):
            self.assertIn(aria, pedia)
        self.assertIn('event.key !== "Tab"', pedia)
        self.assertIn('restoreFocus', pedia)

    def test_help_and_almanac_trap_focus_and_restore_opener(self):
        for relative in ("web/js/ui/pedia.js", "web/js/app/help.js"):
            text = (ROOT / relative).read_text()
            self.assertIn("querySelectorAll", text)
            self.assertIn("event.shiftKey" if relative.endswith("pedia.js") else "e.shiftKey", text)
            self.assertIn("document.activeElement", text)
            self.assertIn("document.contains", text)

    def test_disabled_map_toggles_do_not_enter_url_or_change_state(self):
        api = (ROOT / "web/js/app/api.js").read_text()
        self.assertIn("const enabled = ()", api)
        self.assertIn("if (toggle.disabled) wanted?.delete(toggle.id)", api)
        self.assertIn("if (!t || t.disabled) return false", api)
        self.assertIn('[data-toggle]:not([disabled])', api)

    def test_negative_share_zoom_is_rejected(self):
        script = r"""
          import { parseHash } from './web/js/app/urlstate.js';
          if (parseHash('#at=1,2,-1').at !== null) throw new Error('negative zoom accepted');
          if (parseHash('#at=1,2,0').at?.[2] !== 0) throw new Error('zero zoom rejected');
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )

    def test_russian_dictionary_has_no_dash_characters(self):
        ru = (ROOT / "web/js/i18n/ru.js").read_text()
        self.assertIsNone(re.search("[—–−]", ru))

    def test_russian_and_english_dictionaries_have_identical_nonempty_keys(self):
        script = r"""
          import { RU } from './web/js/i18n/ru.js';
          import { EN } from './web/js/i18n/en.js';
          const rk = Object.keys(RU).sort(), ek = Object.keys(EN).sort();
          if (JSON.stringify(rk) !== JSON.stringify(ek)) throw new Error('dictionary keys differ');
          for (const [lang, table] of [['ru', RU], ['en', EN]]) {
            for (const [key, value] of Object.entries(table)) {
              if (typeof value !== 'string' || !value.trim()) throw new Error(`${lang}.${key} is empty`);
              if (/[—–−]/.test(value)) throw new Error(`${lang}.${key} contains a dash`);
            }
          }
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )

    def test_language_is_shareable_in_hash(self):
        script = r"""
          import { parseHash, formatHash } from './web/js/app/urlstate.js';
          const parsed = parseHash('#lang=en&state=10');
          if (parsed.lang !== 'en' || parsed.state !== '10') throw new Error('language did not parse');
          if (formatHash(parsed) !== '#lang=en&state=10') throw new Error('language did not round trip');
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )

    def test_unicode_search_and_tenge_formatters(self):
        script = r"""
          import { normalizeSearch } from './web/js/app/search.js';
          import { millionKzt, unitPerPerson, yieldValue } from './web/js/format.js';
          const cases = [['Алматы', 'алматы'], ['АҚМӨЛА', 'ақмөла'], ['Семёновка', 'семеновка'], ['Жетісу', 'жетісу']];
          for (const [input, expected] of cases) if (normalizeSearch(input) !== expected) throw new Error(`${input}: ${normalizeSearch(input)}`);
          if (millionKzt(2626326.7).includes('$')) throw new Error('million_kzt rendered as dollars');
          if (!millionKzt(2626326.7).startsWith('₸') || !millionKzt(2626326.7).includes('трлн')) throw new Error('million_kzt scale missing');
          if (!unitPerPerson('million_kzt', 2, 4).includes('₸')) throw new Error('per-person tenge missing');
          if (yieldValue({unit: 'million_kzt'}, 2).includes('$')) throw new Error('yield rendered as dollars');
        """
        subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script], cwd=ROOT, check=True, capture_output=True, text=True)

    def test_field_texture_uses_crop_share_and_banner_callouts_are_short(self):
        script = r"""
          import fs from 'node:fs';
          import { fieldTextureFraction } from './web/js/render/art/terrain.js';
          import { bannerCalloutOffsets, bannerLeaderDistance, cityBannerTier, MAX_CALLOUT_HEX_RADII } from './web/js/render/banners.js';
          const world = JSON.parse(fs.readFileSync('./web/data/world.json', 'utf8'));
          const w = {raw: world, pct: world.pct, cover: world.cover, relief: world.relief, water: world.water,
                     cityByCell: new Map()};
          for (const region of ['Түркістан', 'Жамбыл']) {
            const state = world.states.findIndex(row => row.name === region);
            const expected = world.owner.reduce((n, owner, i) => n + (owner === state && world.pct.crop[i] >= 30), 0);
            const drawn = world.owner.reduce((n, owner, i) => n + (owner === state && fieldTextureFraction(w, i, 10) > 0), 0);
            if (drawn < expected) throw new Error(`${region}: ${drawn} < ${expected}`);
          }
          for (const [x, y] of bannerCalloutOffsets(20)) {
            if (Math.hypot(x, y) > 20 * MAX_CALLOUT_HEX_RADII + 1e-9) throw new Error('long banner callout');
          }
          if (bannerLeaderDistance(20, 15, false) > 20 * MAX_CALLOUT_HEX_RADII) throw new Error('leader exceeds limit');
          const large = {x: 0, y: 0, population: 500000}, junior = {x: 30, y: 0, population: 180000};
          if (cityBannerTier(junior, [large, junior], .8) !== 'hidden') throw new Error('junior visible too early');
          if (cityBannerTier(junior, [large, junior], 1.2) !== 'compact') throw new Error('junior is not compact');
          const unknown = {x: 20, y: 0, population: null};
          if (cityBannerTier(unknown, [large, unknown], .8) !== 'hidden') throw new Error('null population is not a junior city');
          if (cityBannerTier(unknown, [large, unknown], 1.2) !== 'compact') throw new Error('null population is not compact');
        """
        subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script], cwd=ROOT, check=True, capture_output=True, text=True)

    def test_livestock_fills_every_grazing_hex_by_national_median_density(self):
        script = r"""
          import { livestockByCell, livestockGlyphs } from './web/js/world.js';
          import { placeHouseSize, placeLabelsVisible, PLACE_LABEL_MIN_SCALE } from './web/js/ext/geo/index.js';
          import { scaleBarMeasure } from './web/js/ui/scaleBar.js';
          import { localizedDistrictName, setLanguage } from './web/js/i18n/ru.js';
          const world = {
            owner: [0, 0, 1, 1, 1, 1, 2, 2],
            relief: [0, 0, 0, 0, 0, 0, 0, 0],
            cover: [5, 6, 5, 5, 6, 5, 5, 4],
          };
          const livestock = (cattle, sheep_goats, horses = 0, camels = 0) =>
            ({livestock: {cattle, sheep_goats, horses, camels}});
          // Eligible densities are 50, 100 and 1000 heads per hex. Repeated by
          // eligible hex, the national median is 100, which maps to two icons.
          const states = [livestock(100, 0), livestock(0, 400), livestock(500, 0, 300, 200)];
          const first = livestockByCell(world, states), second = livestockByCell(world, states);
          if (JSON.stringify(first) !== JSON.stringify(second)) throw new Error('livestock allocation is not deterministic');
          for (const cell of [0, 1, 2, 3, 4, 5, 6]) {
            if (!first[cell] || first[cell].count < 1 || first[cell].count > 4) throw new Error(`missing grazing cell ${cell}`);
          }
          if (first[0].count !== 1 || first[2].count !== 2 || first[6].count !== 4) {
            throw new Error(`density scale: ${first[0].count},${first[2].count},${first[6].count}`);
          }
          if (first[7] !== null) throw new Error('non-grazing cell received livestock');
          if (!first.flatMap(row => row?.species || []).every(key => ['cattle', 'sheep_goats', 'horses', 'camels'].includes(key))) {
            throw new Error('unknown livestock species');
          }
          if (first.some(row => livestockGlyphs(row).length > 2)) throw new Error('more than two visible livestock glyphs');
          if (placeHouseSize('village') < 5 || placeHouseSize('town') <= placeHouseSize('village')) {
            throw new Error('settlement house is still too small');
          }
          if (placeLabelsVisible(PLACE_LABEL_MIN_SCALE - .01) || !placeLabelsVisible(PLACE_LABEL_MIN_SCALE)) {
            throw new Error('settlement labels do not start on the final three zoom steps');
          }
          const bar = scaleBarMeasure(2, 96);
          if (bar.km !== 20 || bar.px !== 40) throw new Error(`bad scale bar: ${JSON.stringify(bar)}`);
          const district = {name: 'Нұра ауданы', name_kk: 'Нұра ауданы', name_ru: 'Нуринский район', name_en: 'Nura district'};
          setLanguage('ru', false);
          if (localizedDistrictName(district) !== 'район Нұра') throw new Error('Russian district format lost Kazakh name');
          setLanguage('en', false);
          if (localizedDistrictName(district) !== 'Nura District') throw new Error('English district source was not used');
          setLanguage('ru', false);
        """
        subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script], cwd=ROOT, check=True, capture_output=True, text=True)

    def test_city_search_indexes_all_three_languages(self):
        script = r"""
          import fs from 'node:fs';
          import { cityMatchesQuery } from './web/js/app/search.js';
          const cities = JSON.parse(fs.readFileSync('./web/data/cities.json', 'utf8'));
          const wanted = ['Q162548', 'Q484706', 'Q1001104', 'Q488990', 'Q486282',
                          'Q61944', 'Q477232', 'Q487439', 'Q486913', 'Q198989'];
          for (const id of wanted) {
            const city = cities.find(row => row.id === id);
            if (!city) throw new Error(`missing ${id}`);
            for (const field of ['name_ru', 'name_kk', 'name_en']) {
              if (!city[field] || !cityMatchesQuery(city, city[field])) throw new Error(`${id}: ${field}`);
            }
          }
        """
        subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script], cwd=ROOT, check=True, capture_output=True, text=True)

    def test_data_urls_allow_only_http_and_https(self):
        script = r"""
          import { safeHttpUrl } from './web/js/format.js';
          import { renderKazakhstan } from './web/js/ext/cityView/screen.js';
          for (const value of ['javascript:alert(1)', 'data:text/html,x', 'file:///tmp/x', '/relative']) {
            if (safeHttpUrl(value) !== null) throw new Error(`unsafe URL accepted: ${value}`);
          }
          if (!safeHttpUrl('https://example.com/a').startsWith('https://')) throw new Error('https rejected');
          if (!safeHttpUrl('http://example.com/a').startsWith('http://')) throw new Error('http rejected');
          const el = {innerHTML: '', querySelector() { return null; }};
          renderKazakhstan(el, {city: {name: 'X', population: 1, source: {url: 'javascript:alert(1)'}}, states: []});
          if (el.innerHTML.includes('javascript:')) throw new Error('City View emitted a javascript URL');
        """
        subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script], cwd=ROOT, check=True, capture_output=True, text=True)

    def test_known_upstream_shell_strings_are_not_hardcoded(self):
        known = (
            "Search cities & states",
            "Share this view",
            ">Share</span>",
            ">Almanac</span>",
            ">Resources</span>",
            ">Map</span>",
            ">Choose a lens</span>",
            ">Map layers</div>",
            'label: "Roads"',
            'label: "Railroads"',
            'label: "Ports & airports"',
            'label: "Wonders"',
        )
        offenders = []
        for path in (ROOT / "web/js").rglob("*.js"):
            if path.parent == ROOT / "web/js/i18n":
                continue
            text = path.read_text()
            for phrase in known:
                if phrase in text:
                    offenders.append(f"{path.relative_to(ROOT)}: {phrase}")
        self.assertEqual([], offenders)

        html = (ROOT / "web/index.html").read_text()
        for phrase in ("Search cities &amp; states", "Share this view", "Open the Almanac", "Resources on tiles"):
            self.assertNotIn(phrase, html)

    def test_typical_english_ui_phrases_exist_only_in_i18n(self):
        phrases = (
            "Population change", "Largest", "Highest", "Per person",
            "Workers by industry", "Show all", "Show fewer", "Open ",
        )
        offenders = []
        for path in (ROOT / "web/js").rglob("*.js"):
            if path.parent == ROOT / "web/js/i18n":
                continue
            text = path.read_text()
            for phrase in phrases:
                # `Open ` needs a string boundary so identifiers such as
                # `panelOpen = ...` do not look like UI text.
                found = re.search(r'''["'`]\s*Open ''', text) if phrase == "Open " else phrase in text
                if found:
                    offenders.append(f"{path.relative_to(ROOT)}: {phrase}")
        self.assertEqual([], offenders)

    def test_missing_topbar_values_have_russian_tooltip(self):
        topbar = (ROOT / "web/js/ui/topbar.js").read_text()
        info_panel = (ROOT / "web/js/ui/infoPanel.js").read_text()
        self.assertIn('missing ? t("noDataLower")', topbar)
        self.assertIn('v == null ? t("noDataLower")', info_panel)

    def test_kazakhstan_cards_do_not_show_acs_labels(self):
        card_files = [
            ROOT / "web/js/ui/infoPanel.js",
            ROOT / "web/js/ui/cityPanel.js",
            ROOT / "web/js/ui/statePanel.js",
        ]
        text = "\n".join(path.read_text() for path in card_files)
        for phrase in (
            "Median household income", "Median home value", "Median gross rent / mo",
            "Rent ÷ income", ">GDP<",
        ):
            self.assertNotIn(phrase, text)
        for key in ("averageSalary", "housingPriceSqm", "rent", "regionalProductShort"):
            self.assertIn(key, text)

        all_ui = "\n".join(
            path.read_text() for path in (ROOT / "web/js").rglob("*.js")
            if path.parent != ROOT / "web/js/i18n"
        )
        for phrase in (
            "Median household income", "Median home value", "Median gross rent / mo",
            "Rent ÷ income", ">GDP<",
        ):
            self.assertNotIn(phrase, all_ui)

    def test_subject_advisors_and_full_explorer_are_connected(self):
        index = (ROOT / "web/js/ext/advisors/index.js").read_text()
        explorer = (ROOT / "web/js/ext/advisors/views/explorer.js").read_text()
        for advisor in ("economy", "people", "prosperity", "knowledge", "land", "energy", "commerce", "military", "explorer"):
            self.assertIn(f'id: "{advisor}"', index)
        self.assertIn('import("./views/explorer.js")', index)
        for feature in ("createTable", "createScatter", "onBrush", "renderCols", "drawScatter", "rowsHighlight"):
            self.assertIn(feature, explorer)

    def test_advisor_model_has_all_kazakhstan_levels_without_city_metric_leakage(self):
        script = r"""
          import fs from 'node:fs';
          import { buildData, extendData } from './web/js/ext/advisors/core/data.js';
          const read = name => JSON.parse(fs.readFileSync(`./web/data/${name}.json`, 'utf8'));
          const world = read('world');
          const app = {
            data: {cities: read('cities'), states: read('states'), nation: read('nation'), counties: read('counties'),
                   resources: read('resources'), sources: read('sources'), specialization: read('specialization'),
                   military: read('military'), districts: read('districts'), citizens: read('citizens')},
            w: {raw: world, grid: {size: world.owner.length, R: world.grid.radius, cx() { return 0; }, cy() { return 0; }}},
            selectState() {}, selectCity() {}, loadData(name) { return Promise.resolve(this.data[name]); },
          };
          const data = buildData(app);
          for (const [level, expected] of [['states', 20], ['metros', 112], ['counties', 227]]) {
            if (data.levels[level].rows.length !== expected) throw new Error(`${level}: ${data.levels[level].rows.length}`);
          }
          if (!data.levels.states.field('lq_science')) throw new Error('regional specialization missing');
          if (!data.levels.counties.field('density')) throw new Error('district density missing');
          if (data.levels.metros.field('gdp')) throw new Error('regional GDP leaked into city rows');
          await extendData(data, ['military', 'districts', 'citizens']);
          const forbidden = ['Garrison', 'Installations', 'City type', 'Jobs (QCEW)', 'Average pay (QCEW)',
                             'Executives & managers', 'Engineers & scientists'];
          const labels = Object.values(data.levels).flatMap(level => level ? level.fields.map(field => field.label) : []);
          for (const label of forbidden) if (labels.includes(label)) throw new Error(`US Explorer column leaked: ${label}`);
        """
        subprocess.run(
            ["node", "--no-warnings", "--input-type=module", "-e", script],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )

    def test_region_and_city_cards_follow_kazakhstan_contract(self):
        info = (ROOT / "web/js/ui/infoPanel.js").read_text()
        state = (ROOT / "web/js/ui/statePanel.js").read_text()
        city = (ROOT / "web/js/ui/cityPanel.js").read_text()
        css = (ROOT / "web/css/style.css").read_text()
        self.assertIn('grid-template-columns: repeat(5, 1fr)', css)
        self.assertIn('t("countryShort")', info)
        self.assertIn('amenities(st, n)', state)
        self.assertIn('amenities(region, n)', city)
        self.assertIn('industryGroupBF', info)
        self.assertIn('font-variant-caps: all-small-caps', css)

        script = r"""
          import { setLanguage } from './web/js/i18n/ru.js';
          import { millionKzt, tengePerSquareMeter } from './web/js/format.js';
          setLanguage('en');
          if (millionKzt(5322132) !== '₸5.3T') throw new Error(`EN trillion format: ${millionKzt(5322132)}`);
          if (tengePerSquareMeter(475000) !== '₸475K/m²') throw new Error(`EN square metre format: ${tengePerSquareMeter(475000)}`);
        """
        subprocess.run(["node", "--no-warnings", "--input-type=module", "-e", script], cwd=ROOT, check=True, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
