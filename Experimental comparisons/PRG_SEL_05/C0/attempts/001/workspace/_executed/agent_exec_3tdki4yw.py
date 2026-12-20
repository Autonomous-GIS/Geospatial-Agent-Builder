from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
test='''"""Unit tests for analysis.compute_proximity (run: python -m unittest -v)."""
import unittest

import geopandas as gpd
from shapely.geometry import LineString, Point

from analysis import compute_proximity


class ProximityTests(unittest.TestCase):
    def setUp(self):
        # Three tract records; only the first two are King County. Coordinates
        # are deliberately close to road lines to give known nearest matches.
        self.tracts = gpd.GeoDataFrame(
            {
                "STATEFP": ["53", "53", "53"],
                "COUNTYFP": ["033", "033", "035"],
                "GEOID": ["53033000100", "53033000200", "53035000100"],
                "NAME": ["1", "2", "1"],
                "INTPTLAT": ["47.0000000", "47.0050000", "47.0000000"],
                "INTPTLON": ["-122.0000000", "-122.0000000", "-122.0000000"],
            }, geometry=[Point(-122, 47)] * 3, crs="EPSG:4326"
        )
        self.roads = gpd.GeoDataFrame(
            {
                "LINEARID": ["across-county", "farther"],
                "FULLNAME": ["Test Way", "Far Road"],
                "RTTYP": ["M", "S"],
                "county_geoid": ["53035", "53033"],
            },
            geometry=[
                LineString([(-122.01, 47.001), (-121.99, 47.001)]),
                LineString([(-122.01, 47.003), (-121.99, 47.003)]),
            ], crs="EPSG:4326"
        )

    def test_filters_king_tracts_and_keeps_adjacent_county_roads(self):
        result, qa = compute_proximity(self.tracts, self.roads, reference_count=2)
        self.assertEqual(len(result), 2)
        self.assertEqual(set(result.GEOID), {"53033000100", "53033000200"})
        first = result.set_index("GEOID").loc["53033000100"]
        self.assertEqual(first.nearest_road_linearid, "across-county")
        self.assertEqual(first.nearest_road_county_geoid, "53035")
        self.assertGreater(first.nearest_road_distance_m, 100)
        self.assertLess(first.nearest_road_distance_m, 120)
        self.assertEqual(qa["checked"], 2)
        self.assertEqual(qa["max_absolute_error_m"], 0.0)

    def test_empty_target_fails_clearly(self):
        with self.assertRaisesRegex(ValueError, "No King County"):
            compute_proximity(self.tracts.iloc[0:0], self.roads, validate=False)


if __name__ == "__main__":
    unittest.main()
'''
(w/'test_analysis.py').write_text(test)
print('test file created')