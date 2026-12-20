import os
w=os.environ['AGENT_WORKSPACE']
test=r'''import unittest
import geopandas as gpd
from shapely.geometry import box, LineString
from analysis import aggregate


class AggregationTests(unittest.TestCase):
    def setUp(self):
        self.counties = gpd.GeoDataFrame(
            {"GEOID": ["53001", "53003"], "STATEFP": ["53", "53"],
             "NAME": ["A", "B"]},
            geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1)], crs="EPSG:4326")

    def test_crossing_road_is_split_and_inventory_reconciles(self):
        # The first feature crosses the common boundary but is reported wholly
        # under county A. A separate feature sits outside both county polygons.
        roads = gpd.GeoDataFrame(
            {"county_geoid": ["53001", "53003"]},
            geometry=[LineString([(0.25, 0.5), (1.75, 0.5)]),
                      LineString([(0.25, 2.0), (0.75, 2.0)])],
            crs="EPSG:4326")
        out = aggregate(roads, self.counties).set_index("county_geoid")
        self.assertEqual(len(out), 2)
        # Spatial split transfers the crossing half to B; uncovered length
        # remains under its source county (B).
        self.assertGreater(out.loc["53003", "spatial_within_county_km"], 0)
        self.assertGreater(out.loc["53003", "uncovered_allocated_km"], 0)
        self.assertLess(out.loc["53001", "independent_reconciled_km"],
                        out.loc["53001", "reported_length_km"])
        self.assertGreater(out.loc["53003", "independent_reconciled_km"],
                           out.loc["53003", "reported_length_km"])
        self.assertAlmostEqual(out.reported_length_km.sum(),
                               out.independent_reconciled_km.sum(), places=9)
        self.assertAlmostEqual(out.difference_km.sum(), 0.0, places=9)

    def test_rejects_invalid_county_reference(self):
        roads = gpd.GeoDataFrame(
            {"county_geoid": ["53005"]},
            geometry=[LineString([(0.1, 0.1), (0.2, 0.2)])], crs="EPSG:4326")
        with self.assertRaisesRegex(ValueError, "not a Washington county"):
            aggregate(roads, self.counties)


if __name__ == "__main__":
    unittest.main()
'''
open(os.path.join(w,'test_analysis.py'),'w').write(test)
