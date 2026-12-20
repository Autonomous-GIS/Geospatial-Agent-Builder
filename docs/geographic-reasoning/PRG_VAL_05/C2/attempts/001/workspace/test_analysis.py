import geopandas as gpd
import pytest
from shapely.geometry import LineString, MultiLineString, Polygon
from analysis import aggregate_counties, geodesic_km


def fixtures(lines):
    # Adjacent unit squares, EPSG:4326. IDs are retained as row attributes.
    counties = gpd.GeoDataFrame(
        {"GEOID": ["A", "B"], "NAME": ["Alpha", "Beta"]},
        geometry=[Polygon([(0,0),(1,0),(1,1),(0,1)]), Polygon([(1,0),(2,0),(2,1),(1,1)])],
        crs="EPSG:4326")
    roads = gpd.GeoDataFrame(
        {"LINEARID": [str(i) for i in range(len(lines))], "county_geoid": ["A"]*len(lines)},
        geometry=lines, crs="EPSG:4326")
    return roads, counties


def test_crossing_counties_is_split_and_conserved():
    roads, counties = fixtures([LineString([(-1,.5),(3,.5)])])
    out, check = aggregate_counties(roads, counties)
    assert out.loc[0, "mapped_road_km"] == pytest.approx(geodesic_km(LineString([(0,.5),(1,.5)])), rel=1e-10)
    assert out.loc[1, "mapped_road_km"] == pytest.approx(geodesic_km(LineString([(1,.5),(2,.5)])), rel=1e-10)
    assert check["partition_minus_union_m"] == pytest.approx(0, abs=1e-6)


def test_road_exactly_on_shared_border_is_not_double_counted():
    roads, counties = fixtures([LineString([(1,0),(1,1)])])
    out, check = aggregate_counties(roads, counties)
    assert out.mapped_road_km.sum() == pytest.approx(0, abs=1e-9)
    assert check["union_clipped_total_km"] == pytest.approx(0, abs=1e-9)


def test_multipart_and_duplicate_rows_are_preserved():
    part = MultiLineString([[(.1,.2),(.4,.2)],[(1.2,.2),(1.7,.2)]])
    roads, counties = fixtures([part, part])
    out, check = aggregate_counties(roads, counties)
    expected_a = geodesic_km(LineString([(.1,.2),(.4,.2)]))*2
    expected_b = geodesic_km(LineString([(1.2,.2),(1.7,.2)]))*2
    assert out.loc[0, "mapped_road_km"] == pytest.approx(expected_a, rel=1e-10)
    assert out.loc[1, "mapped_road_km"] == pytest.approx(expected_b, rel=1e-10)
    assert out.intersecting_road_feature_count.sum() == 4
    assert check["partition_minus_union_m"] == pytest.approx(0, abs=1e-6)


def test_empty_county_has_zero_and_null_road_fails():
    roads, counties = fixtures([LineString([(.2,.2),(.8,.2)])])
    # Place the second reporting polygon away from all roads.
    counties.loc[1, "geometry"] = Polygon([(3,0),(4,0),(4,1),(3,1)])
    out, _ = aggregate_counties(roads, counties)
    assert out.loc[1, "mapped_road_km"] == 0
    roads.loc[0, "geometry"] = None
    with pytest.raises(ValueError, match="null/empty"):
        aggregate_counties(roads, counties)


def test_empty_polygon_is_rejected():
    roads, counties = fixtures([LineString([(.2,.2),(.8,.2)])])
    counties.loc[1, "geometry"] = Polygon()
    with pytest.raises(ValueError, match="Invalid/null/empty"):
        aggregate_counties(roads, counties)
