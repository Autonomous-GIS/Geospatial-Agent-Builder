from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
test='''"""Unit tests for nearest_hospital.assign_nearest_hospitals."""
import unittest

import geopandas as gpd
import pandas as pd
from pyproj import Transformer
from shapely.geometry import box

from nearest_hospital import assign_nearest_hospitals


class NearestHospitalTests(unittest.TestCase):
    def setUp(self):
        # Construct a small known-answer fixture in the same projected CRS used
        # for the calculation, then express hospital coordinates as WGS84.
        self.crs = "EPSG:32610"
        self.tracts = gpd.GeoDataFrame(
            {
                "STATEFP": ["53", "53", "53", "53"],
                "COUNTYFP": ["033", "033", "033", "035"],
                "TRACTCE": ["000001", "000002", "000003", "000004"],
                "GEOID": ["53033000001", "53033000002", "53033000003", "53035000004"],
                "NAME": ["1", "2", "3", "4"],
            },
            geometry=[box(500000, 5200000, 500100, 5200100),
                      box(501000, 5200000, 501100, 5200100),
                      box(503000, 5200000, 503100, 5200100),
                      box(500000, 5200000, 500100, 5200100)],
            crs=self.crs,
        )
        transform = Transformer.from_crs(self.crs, "EPSG:4326", always_xy=True)
        coords = [transform.transform(500050, 5200050), transform.transform(503050, 5200050)]
        self.hospitals = pd.DataFrame({
            "hospital_id": [20, 10, 1, 2],
            "name": ["far", "near", "closed", "other-state"],
            "state": ["WA", "WA", "WA", "OR"],
            "status": ["OPEN", " OPEN ", "CLOSED", "OPEN"],
            "latitude": [coords[1][1], coords[0][1], coords[0][1], coords[0][1]],
            "longitude": [coords[1][0], coords[0][0], coords[0][0], coords[0][0]],
        })

    def test_nearest_open_and_threshold_classifications(self):
        result = assign_nearest_hospitals(self.tracts, self.hospitals, thresholds_km=(1, 3))
        self.assertEqual(len(result), 3)  # excludes adjacent Pierce County tract
        r = result.set_index("GEOID")
        self.assertEqual(r.loc["53033000001", "nearest_hospital_id"], 10)
        self.assertEqual(r.loc["53033000001", "near_far_1km"], "near")
        self.assertEqual(r.loc["53033000001", "near_far_3km"], "near")
        self.assertEqual(r.loc["53033000002", "near_far_1km"], "far")
        self.assertEqual(r.loc["53033000002", "near_far_3km"], "near")
        self.assertTrue(bool(r.loc["53033000002", "classification_changed"]))
        self.assertEqual(r.loc["53033000003", "nearest_hospital_id"], 20)
        self.assertAlmostEqual(r.loc["53033000003", "nearest_hospital_distance_km"], 0.0, places=5)

    def test_inclusive_boundary(self):
        result = assign_nearest_hospitals(self.tracts.iloc[:1], self.hospitals, thresholds_km=(0.001, 2))
        self.assertEqual(result.loc[0, "near_far_0p001km"], "near")

    def test_requires_two_ascending_thresholds(self):
        with self.assertRaises(ValueError):
            assign_nearest_hospitals(self.tracts, self.hospitals, thresholds_km=(5, 5))
        with self.assertRaises(ValueError):
            assign_nearest_hospitals(self.tracts, self.hospitals, thresholds_km=(10,))

    def test_tie_break_is_deterministic(self):
        # Put two open hospitals at the exact same coordinates; lowest ID wins.
        tied = self.hospitals.iloc[[0, 1]].copy()
        tied.loc[tied.index[0], ["latitude", "longitude"]] = tied.loc[tied.index[1], ["latitude", "longitude"]].values
        tied.loc[tied.index[0], "hospital_id"] = 99
        tied.loc[tied.index[1], "hospital_id"] = 11
        result = assign_nearest_hospitals(self.tracts.iloc[:1], tied, thresholds_km=(1, 2))
        self.assertEqual(result.loc[0, "nearest_hospital_id"], 11)


if __name__ == "__main__":
    unittest.main()
'''
(w/'test_nearest.py').write_text(test)
print('written')