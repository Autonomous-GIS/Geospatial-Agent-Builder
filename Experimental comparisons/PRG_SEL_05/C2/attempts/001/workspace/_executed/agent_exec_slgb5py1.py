from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
tests=r'''import unittest
import geopandas as gpd
from shapely.geometry import Point, LineString
from analysis import indexed_nearest

CRS = "EPSG:32610"

def points(coords, ids=None):
    ids = ids or [f"p{i}" for i in range(len(coords))]
    return gpd.GeoDataFrame({"origin_id": ids}, geometry=[Point(x,y) for x,y in coords], crs=CRS)

def roads(lines, ids, counties=None):
    data = {"road_id": ids}
    if counties is not None:
        data["county"] = counties
    return gpd.GeoDataFrame(data, geometry=lines, crs=CRS)

class NearestTests(unittest.TestCase):
    def test_colocated_line_is_zero(self):
        p = points([(0,0)])
        r = roads([LineString([(0,0),(0,10)])], ["A"])
        got = indexed_nearest(p,r,road_id_col="road_id")
        self.assertAlmostEqual(got.iloc[0].distance_m, 0.0)
        self.assertEqual(got.iloc[0].road_id, "A")

    def test_distant_line_measures_geometry(self):
        p = points([(0,0)])
        r = roads([LineString([(100000,0),(100000,10)])], ["far"])
        got = indexed_nearest(p,r,road_id_col="road_id")
        self.assertAlmostEqual(got.iloc[0].distance_m, 100000.0)

    def test_empty_road_layer_retains_unmatched_origin(self):
        p = points([(0,0)])
        r = roads([], [])
        got = indexed_nearest(p,r,road_id_col="road_id")
        self.assertEqual(len(got),1)
        self.assertTrue(got.distance_m.isna().all())

    def test_exact_tie_is_one_deterministic_row_per_origin(self):
        p = points([(0,0)])
        r = roads([LineString([(-1,-1),(-1,1)]),LineString([(1,-1),(1,1)])], ["z-road","a-road"])
        got = indexed_nearest(p,r,road_id_col="road_id")
        self.assertEqual(len(got),1)
        self.assertAlmostEqual(got.iloc[0].distance_m,1.0)
        self.assertEqual(got.iloc[0].road_id,"a-road")

    def test_border_origin_can_select_neighbor_county_road(self):
        # County boundary represented at x=0; no county-only road filter is applied.
        p = points([(0,0)])
        r = roads([LineString([(2,-1),(2,1)]),LineString([(-4,-1),(-4,1)])],
                  ["inside","neighbor"],["target","adjacent"])
        got = indexed_nearest(p,r,road_id_col="road_id")
        self.assertEqual(got.iloc[0].road_id,"inside")
        # Move line distances so the nearest mapped feature is across the boundary.
        r = roads([LineString([(8,-1),(8,1)]),LineString([(-1,-1),(-1,1)])],
                  ["inside","neighbor"],["target","adjacent"])
        got = indexed_nearest(p,r,road_id_col="road_id")
        self.assertEqual(got.iloc[0].road_id,"neighbor")
        self.assertEqual(got.iloc[0].county,"adjacent")

if __name__ == "__main__":
    unittest.main()
'''
(ws/'test_analysis.py').write_text(tests)
print('written')