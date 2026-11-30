import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class UiAcceptanceTests(unittest.TestCase):
    def test_empty_extension_dock_cannot_cover_map(self):
        css = (ROOT / "web/css/style.css").read_text()
        self.assertRegex(css, r"\.app-dock:empty\s*\{[^}]*display:\s*none\s*!important")
        self.assertRegex(css, r"#city-panel:empty\s*\{[^}]*display:\s*none\s*!important")

    def test_phase4_strings_are_merged_into_single_dictionary(self):
        ru = (ROOT / "web/js/i18n/ru.js").read_text()
        self.assertFalse((ROOT / "web/js/i18n/ru.f4.js").exists())
        for key in ("mapRoads", "mapRail", "mapHubs", "mapWonders", "phase4NoResources"):
            self.assertRegex(ru, rf"\b{key}:\s*\"")

    def test_russian_dictionary_has_no_dash_characters(self):
        ru = (ROOT / "web/js/i18n/ru.js").read_text()
        self.assertIsNone(re.search("[—–−]", ru))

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
            if path == ROOT / "web/js/i18n/ru.js":
                continue
            text = path.read_text()
            for phrase in known:
                if phrase in text:
                    offenders.append(f"{path.relative_to(ROOT)}: {phrase}")
        self.assertEqual([], offenders)

        html = (ROOT / "web/index.html").read_text()
        for phrase in ("Search cities &amp; states", "Share this view", "Open the Almanac", "Resources on tiles"):
            self.assertNotIn(phrase, html)

    def test_missing_topbar_values_have_russian_tooltip(self):
        topbar = (ROOT / "web/js/ui/topbar.js").read_text()
        info_panel = (ROOT / "web/js/ui/infoPanel.js").read_text()
        self.assertIn('missing ? t("noDataLower")', topbar)
        self.assertIn('v == null ? t("noDataLower")', info_panel)


if __name__ == "__main__":
    unittest.main()
