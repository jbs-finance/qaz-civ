import unittest

from pipeline.build.kz_disasters import build_document, disaster_lens


WORLD = {
    "projection": {"min_x": 0.0, "max_y": 0.0, "margin": 0.0,
                   "lat1": 43.0, "lat2": 53.5, "lat0": 48.0, "lon0": 67.0},
    "states": ["10", "11"],
    "owner": [0, 1, -1],
}
BOUNDARIES = {"states": [
    {"fips": "10", "abbr": "KZ-10", "name": "Регион 10", "name_kk": "Өңір 10", "name_en": "Region 10",
     "rings": [[[59, 44], [61, 44], [61, 46], [59, 46], [59, 44]]]},
    {"fips": "11", "abbr": "KZ-11", "name": "Регион 11", "name_kk": "Өңір 11", "name_en": "Region 11",
     "rings": [[[69, 44], [71, 44], [71, 46], [69, 46], [69, 44]]]},
]}


def event(event_id, code, lon, date):
    return {"id": f"{code}-{event_id}", "event_code": code, "event_id": event_id, "date": date,
            "end_date": date, "title": "Published title", "longitude": lon, "latitude": 45.0,
            "alert_level": "green", "severity": 4.0, "severity_unit": "M", "severity_text": "Published",
            "source_url": f"https://www.gdacs.org/report.aspx?eventid={event_id}"}


class KazakhstanDisastersTest(unittest.TestCase):
    def test_exact_centroid_assignment_counts_regions_and_excludes_outside(self):
        source = {"country": "kz", "since": "2000-01-01", "as_of": "2026-12-01", "vintage": "GDACS fixture",
                  "events": [event(1, "EQ", 60, "2026-11-01"), event(2, "WF", 70, "2025-01-01"),
                             event(3, "FL", 80, "2024-01-01")]}
        doc = build_document(source, WORLD, BOUNDARIES)
        self.assertTrue(doc["available"])
        self.assertEqual(len(doc["events"]), 2)
        self.assertEqual(doc["regions"]["10"]["by_type"]["earthquake"], 1)
        self.assertEqual(doc["regions"]["11"]["by_type"]["wildfire"], 1)
        self.assertEqual(doc["coverage"]["excluded"], {"outside_kazakhstan": 1})
        self.assertEqual(doc["recent"][0]["id"], "EQ-1")
        self.assertTrue(all(row["source_url"].startswith("https://") for row in doc["events"]))

        lens = disaster_lens(doc, WORLD)
        self.assertEqual(lens["values"], [1, 1, None])
        self.assertEqual(lens["source"], "kz_disasters")
        self.assertEqual(lens["name_key"], "disasterLensName")


if __name__ == "__main__":
    unittest.main()
