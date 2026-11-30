import unittest

from pipeline.core.kz_regions import ALIASES, BY_KATO, kato


class KazakhstanRegionDirectoryTest(unittest.TestCase):
    def test_all_twenty_kato_regions_are_unique(self):
        self.assertEqual(len(BY_KATO), 20)
        self.assertEqual(len({row[1] for row in BY_KATO.values()}), 20)

    def test_legacy_public_catalog_aliases_normalize(self):
        expected = {"aqmola": "11", "sko": "59", "vko": "63", "zko": "27",
                    "almaty-obl": "19", "turkestan": "61"}
        self.assertEqual({key: kato(key) for key in expected}, expected)
        self.assertEqual(kato("not-a-region"), None)

    def test_canonical_aliases_are_present(self):
        self.assertEqual({kato(key) for key in ALIASES}, set(BY_KATO))


if __name__ == "__main__":
    unittest.main()
