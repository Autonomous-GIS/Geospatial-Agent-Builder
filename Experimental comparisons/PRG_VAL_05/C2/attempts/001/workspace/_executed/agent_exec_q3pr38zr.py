from pathlib import Path
import os
out=Path(os.environ['AGENT_WORKSPACE'])
code=r'''#!/usr/bin/env python3
"""Aggregate mapped road lengths by Washington county.

Lengths are WGS84 ellipsoidal kilometres of line portions inside county
polygons. Roads are clipped geometrically; source county_geoid is retained
only as an attribution comparator. Repeated source rows/IDs are not deduplicated.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from pyproj import Geod

GEOD = Geod(ellps="WGS84")
KM_PER_M = 1000.0


def _assert_inputs(roads: gpd.GeoDataFrame, counties: gpd.GeoDataFrame) -> None:
    if roads.crs is None or counties.crs is None:
        raise ValueError("Both roads and counties must have a declared CRS")
    if roads.crs.to_epsg() != 4326 or counties.crs.to_epsg() != 4326:
        raise ValueError("Inputs must be EPSG:4326 for this WGS84 geodesic workflow")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any():
        raise ValueError("Road input contains null/empty geometries")
    if (~roads.geometry.is_valid).any() or counties.geometry.isna().any() or counties.geometry.is_empty.any() or (~counties.geometry.is_valid).any():
        raise ValueError("Invalid/null/empty input geometry; repair explicitly before aggregation")
    if not roads.geom_type.isin(["LineString", "MultiLineString"]).all():
        raise ValueError("Roads must be LineString or MultiLineString")
    if not counties.geom_type.isin(["Polygon", "MultiPolygon"]).all():
        raise ValueError("Counties must be Polygon or MultiPolygon")


def geodesic_km(geom) -> float:
    """WGS84 ellipsoidal length, including multipart members; points are zero."""
    if geom is None or geom.is_empty:
        return 0.0
    return float(GEOD.geometry_length(geom)) / KM_PER_M


def _inside_length(road_geom, polygon, excluded_boundary) -> float:
    """Clip a road then exclude any portion exactly coincident with boundary."""
    clipped = road_geom.intersection(polygon)
    if clipped.is_empty:
        return 0.0
    if excluded_boundary is not None and not clipped.is_empty:
        clipped = clipped.difference(excluded_boundary)
    return geodesic_km(clipped)


def aggregate_counties(roads: gpd.GeoDataFrame, counties: gpd.GeoDataFrame,
                       county_id: str = "GEOID", county_name: str = "NAME",
                       source_county_id: str = "county_geoid") -> tuple[pd.DataFrame, dict]:
    """Return county clipped totals and a separate one-time union reconciliation.

    County boundary-coincident linework is unassigned (zero county length), so
    ordinary point crossings do not inflate totals and exact border roads are
    not double-counted. Features/IDs are otherwise counted as supplied.
    """
    _assert_inputs(roads, counties)
    if county_id not in counties or county_name not in counties:
        raise KeyError("County identifier/name field missing")
    if source_county_id and source_county_id not in roads:
        raise KeyError(f"Source attribution field {source_county_id!r} missing")
    if counties[county_id].duplicated().any():
        raise ValueError("County identifiers must be unique")

    # Attribute totals intentionally use the entire mapped feature length. They
    # are diagnostic, not the within-county inventory.
    if source_county_id:
        source_lengths = np.fromiter((geodesic_km(g) for g in roads.geometry), dtype=float, count=len(roads))
        attribution = pd.DataFrame({"_id": roads[source_county_id].astype(str).to_numpy(), "_km": source_lengths})
        attr_sum = attribution.groupby("_id", sort=False)["_km"].sum().to_dict()
        attr_n = attribution.groupby("_id", sort=False).size().to_dict()
    else:
        attr_sum, attr_n = {}, {}

    # Spatial-index candidates then exact intersection: each original feature
    # is preserved by positional index, even where LINEARID repeats.
    road_sindex = roads.sindex
    records = []
    county_geoms = list(counties.geometry)
    for pos, (_, county) in enumerate(counties.iterrows()):
        polygon = county.geometry
        candidates = np.asarray(road_sindex.query(polygon, predicate="intersects"), dtype=int)
        # Index query returns positions because the GeoDataFrame index is positional
        # in this workflow; explicitly map if caller supplied a custom index.
        # GeoPandas 1.x returns positions, as guaranteed by its sindex API.
        lengths = [_inside_length(roads.geometry.iloc[i], polygon, polygon.boundary) for i in candidates]
        total_km = float(np.sum(lengths, dtype=np.float64))
        src_id = str(county[county_id])
        records.append({
            "county_geoid": src_id,
            "county_name": county[county_name],
            "mapped_road_km": total_km,
            "source_county_geoid_km": float(attr_sum.get(src_id, 0.0)),
            "source_minus_clipped_km": float(attr_sum.get(src_id, 0.0) - total_km),
            "source_feature_count": int(attr_n.get(src_id, 0)),
            "intersecting_road_feature_count": int(sum(x > 0 for x in lengths)),
        })
    result = pd.DataFrame(records).sort_values("county_geoid", kind="stable").reset_index(drop=True)

    # Independent conservation check: clip each input road once to the union
    # rather than summing county intersections. Exclude county boundaries too,
    # matching the declared no-assignment policy for exact boundary roads.
    union = shapely.union_all(county_geoms)
    all_county_boundaries = shapely.union_all([g.boundary for g in county_geoms])
    candidates = np.asarray(road_sindex.query(union, predicate="intersects"), dtype=int)
    union_lengths = [_inside_length(roads.geometry.iloc[i], union, all_county_boundaries) for i in candidates]
    union_total = float(np.sum(union_lengths, dtype=np.float64))
    county_total = float(result["mapped_road_km"].sum())
    reconciliation = {
        "county_partition_total_km": county_total,
        "union_clipped_total_km": union_total,
        "partition_minus_union_km": county_total - union_total,
        "partition_minus_union_m": (county_total - union_total) * KM_PER_M,
        "union_intersecting_feature_count": int(sum(x > 0 for x in union_lengths)),
        "candidate_road_count_for_union": int(len(candidates)),
    }
    return result, reconciliation


def run(roads_path: Path, counties_path: Path, output_path: Path) -> tuple[pd.DataFrame, dict]:
    counties = gpd.read_file(counties_path)
    counties = counties[counties["STATEFP"].astype(str).str.zfill(2) == "53"].copy()
    roads = gpd.read_file(roads_path, layer="roads")
    result, check = aggregate_counties(roads, counties)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False, float_format="%.9f")
    return result, check


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--roads", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")) / "roads_wa.gpkg")
    p.add_argument("--counties", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")) / "counties.geojson")
    p.add_argument("--output", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")) / "results.csv")
    a = p.parse_args()
    df, check = run(a.roads, a.counties, a.output)
    print(f"Wrote {len(df)} counties to {a.output}")
    print("Reconciliation:", check)
    print("County total km:", float(df.mapped_road_km.sum()))
    print("Source-attributed total km:", float(df.source_county_geoid_km.sum()))

if __name__ == "__main__":
    main()
'''
(out/'analysis.py').write_text(code)
tests=r'''import geopandas as gpd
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
'''
(out/'test_analysis.py').write_text(tests)
print('written', (out/'analysis.py').stat().st_size, (out/'test_analysis.py').stat().st_size)