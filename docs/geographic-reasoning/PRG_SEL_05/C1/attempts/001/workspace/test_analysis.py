import geopandas as gpd
from shapely.geometry import Point, LineString
import pytest
from analysis import indexed_nearest, brute_force_distances

CRS = "EPSG:32610"

def sample(origins, roads):
    return (gpd.GeoDataFrame({"GEOID": [str(i) for i in range(len(origins))]}, geometry=origins, crs=CRS),
            gpd.GeoDataFrame({"LINEARID": [str(i) for i in range(len(roads))],
                              "FULLNAME": ["road" + str(i) for i in range(len(roads))]},
                             geometry=roads, crs=CRS))

def test_distance_to_segment_not_vertices_and_brute_agrees():
    # Point (5,3), horizontal line y=0: exact line distance is 3, not endpoint distance.
    p, r = sample([Point(5, 3)], [LineString([(0, 0), (10, 0)])])
    got = indexed_nearest(p, r)
    assert got.loc[0, "distance_m"] == pytest.approx(3.0)
    assert got.loc[0, "distance_m"] == pytest.approx(brute_force_distances(p, r)[0])

def test_ties_are_reported_and_resolved_deterministically():
    p, r = sample([Point(0, 0)], [LineString([(-2, 1), (2, 1)]), LineString([(-2, -1), (2, -1)])])
    got = indexed_nearest(p, r)
    assert got.loc[0, "distance_m"] == pytest.approx(1.0)
    assert got.loc[0, "nearest_tie_count"] == 2
    assert got.loc[0, "LINEARID"] == "0"

def test_projected_crs_required():
    p, r = sample([Point(0, 0)], [LineString([(0, 1), (1, 1)])])
    p = p.set_crs("EPSG:4326", allow_override=True)
    r = r.set_crs("EPSG:4326", allow_override=True)
    with pytest.raises(ValueError, match="projected"):
        indexed_nearest(p, r)

def test_empty_road_set_rejected():
    p, r = sample([Point(0, 0)], [])
    with pytest.raises(ValueError, match="empty"):
        indexed_nearest(p, r)
