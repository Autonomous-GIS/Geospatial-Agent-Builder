import os, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
test='''import unittest

import pandas as pd

from nearest_hospital import assign_nearest_hospitals


class NearestHospitalTests(unittest.TestCase):
    def setUp(self):
        # Test fixtures use Census FIPS and representative interior coordinates.
        self.tracts = pd.DataFrame({
            "STATEFP": ["53", "53", "53"],
            "COUNTYFP": ["033", "033", "035"],
            "GEOID": ["53033000100", "53033000200", "53035000100"],
            "NAMELSAD": ["Census Tract 1", "Census Tract 2", "Elsewhere"],
            "INTPTLAT": [0.0, 0.0, 0.0],
            "INTPTLON": [0.0, 4.0, 0.0],
        })
        self.hospitals = pd.DataFrame({
            "hospital_id": [1, 2, 3, 4],
            "name": ["Closed nearby", "Open one", "Open five", "Out of state"],
            "state": ["WA", "WA", "WA", "OR"],
            "county": ["King", "King", "Pierce", "Other"],
            "status": ["CLOSED", "OPEN", "OPEN", "OPEN"],
            "latitude": [0.0, 0.0, 0.0, 0.0],
            "longitude": [0.0, 1.0, 5.0, 0.01],
        })

    def test_nearest_open_wa_hospital_and_fips_filter(self):
        result = assign_nearest_hospitals(self.tracts, self.hospitals, (50, 100))
        self.assertEqual(result["GEOID"].tolist(), ["53033000100", "53033000200"])
        self.assertEqual(result["nearest_hospital_id"].tolist(), [2, 3])
        self.assertEqual(result["nearest_hospital_name"].tolist(), ["Open one", "Open five"])

    def test_threshold_classifications_and_distance(self):
        result = assign_nearest_hospitals(self.tracts, self.hospitals, (50, 100))
        self.assertTrue((result["distance_miles"] > 50).all())
        self.assertTrue((result["distance_miles"] < 100).all())
        self.assertEqual(result["classification_within_50_miles"].tolist(), ["Far", "Far"])
        self.assertEqual(result["classification_within_100_miles"].tolist(), ["Near", "Near"])

    def test_threshold_equality_is_near(self):
        tracts = self.tracts.iloc[[0]].copy()
        hospitals = self.hospitals.iloc[[1]].copy()
        distance = 2 * 3958.7613 * __import__("math").asin(__import__("math").sin(__import__("math").radians(1.0) / 2)
        result = assign_nearest_hospitals(tracts, hospitals, (distance, 2 * distance))
        self.assertEqual(result.loc[0, f"classification_within_{distance:g}_miles"], "Near")

    def test_rejects_invalid_thresholds_and_no_open_hospitals(self):
        with self.assertRaises(ValueError):
            assign_nearest_hospitals(self.tracts, self.hospitals, (5, 5))
        closed = self.hospitals[self.hospitals.status.eq("CLOSED")]
        with self.assertRaises(ValueError):
            assign_nearest_hospitals(self.tracts, closed, (5, 10))


if __name__ == "__main__":
    unittest.main()
'''
(ws/'test_nearest.py').write_text(test)
print('written')