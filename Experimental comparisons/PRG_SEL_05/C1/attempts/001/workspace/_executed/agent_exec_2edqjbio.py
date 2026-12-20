import os, pathlib, textwrap
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
code=r'''#!/usr/bin/env python3
"""Nearest mapped road centerline to King County, WA tract internal points.

Distances are planar point-to-LineString distances in EPSG:32610 (metres),
not road-network travel distances. Inputs are the supplied Washington GeoPackages.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

TARGET_CRS = "EPSG:32610"  # WGS 84 / UTM zone 10N, metre units
KING_FIPS = "53033"


def king_county_inputs(tracts_path: str | Path, roads_path: str | Path):
    tracts = gpd.read_file(tracts_path, layer="tracts")
    roads = gpd.read_file(roads_path, layer="roads")
    king_tracts = tracts.loc[(tracts["STATEFP"].astype(str) == "53") &
                             (tracts["COUNTYFP"].astype(str).str.zfill(3) == "033")].copy()
    king_roads = roads.loc[roads["county_geoid"].astype(str) == KING_FIPS].copy()
    if king_tracts.empty or king_roads.empty:
        raise ValueError("No King County tracts or roads after county filtering")
    # Census tract INTPTLAT/INTPTLON are representative internal points, not centroids.
    lat = pd.to_numeric(king_tracts["INTPTLAT"], errors="coerce")
    lon = pd.to_numeric(king_tracts["INTPTLON"], errors="coerce")
    if lat.isna().any() or lon.isna().any():
        raise ValueError("Missing or invalid Census internal-point coordinates")
    origins = gpd.GeoDataFrame(
        king_tracts[["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER"]].copy(),
        geometry=gpd.points_from_xy(lon, lat), crs="EPSG:4326")
    origins = origins.to_crs(TARGET_CRS)
    roads = roads.to_crs(TARGET_CRS)
    roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy()
    return origins, roads


def indexed_nearest(origins: gpd.GeoDataFrame, roads: gpd.GeoDataFrame) -> pd.DataFrame:
    """Indexed exact planar nearest; return one deterministic row per origin.

    Equidistant ties are reduced to lexical LINEARID (then FULLNAME); tie count
    is retained so that the selected label is not mistaken for a unique nearest.
    """
    if origins.crs is None or roads.crs is None or origins.crs != roads.crs:
        raise ValueError("Origins and roads must have the same defined CRS")
    if not origins.crs.is_projected:
        raise ValueError("Distances require a projected CRS")
    if roads.empty:
        raise ValueError("Road layer is empty")
    if origins.geometry.isna().any() or origins.geometry.is_empty.any():
        raise ValueError("Origins contain missing/empty geometry")
    if "LINEARID" not in roads:
        raise ValueError("Roads must contain LINEARID")

    left = origins.reset_index(drop=True).copy()
    left["_origin_row"] = np.arange(len(left))
    right = roads[[c for c in ["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "geometry"] if c in roads]].copy()
    # GeoPandas uses the road spatial index; distances are exact geometry distances.
    joined = gpd.sjoin_nearest(left, right, how="left", distance_col="distance_m")
    if joined["distance_m"].isna().any():
        raise ValueError("At least one origin had no nearest road")
    joined["_id_sort"] = joined["LINEARID"].fillna("").astype(str)
    joined["_name_sort"] = joined.get("FULLNAME", pd.Series("", index=joined.index)).fillna("").astype(str)
    joined = joined.sort_values(["_origin_row", "_id_sort", "_name_sort"], kind="stable")
    ties = joined.groupby("_origin_row", sort=False)["_origin_row"].transform("size")
    chosen = joined.drop_duplicates("_origin_row", keep="first").copy()
    chosen["nearest_tie_count"] = ties.loc[chosen.index].astype(int)
    chosen["distance_km"] = chosen["distance_m"] / 1000.0
    # Do not include geometry in flat CSV.
    cols = ["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER", "LINEARID"]
    for c in ["FULLNAME", "RTTYP", "MTFCC"]:
        if c in chosen:
            cols.append(c)
    cols += ["nearest_tie_count", "distance_m", "distance_km"]
    result = chosen[cols].sort_values("GEOID").reset_index(drop=True)
    return result


def brute_force_distances(origins: gpd.GeoDataFrame, roads: gpd.GeoDataFrame) -> np.ndarray:
    """Index-free exact distances for validation/reference subsets only."""
    road_geoms = roads.geometry.to_numpy()
    return np.array([float(np.min(shapely.distance(point, road_geoms)))
                     for point in origins.geometry], dtype=float)


def run(tracts_path: str | Path, roads_path: str | Path, out_path: str | Path,
        reference_size: int = 25):
    origins, roads = king_county_inputs(tracts_path, roads_path)
    result = indexed_nearest(origins, roads)
    # Deterministic geographically distributed reference subset, independent brute force.
    n = min(reference_size, len(origins))
    positions = np.unique(np.linspace(0, len(origins) - 1, n, dtype=int))
    ref_origins = origins.sort_values("GEOID").iloc[positions]
    exact = brute_force_distances(ref_origins, roads)
    ref_indexed = indexed_nearest(ref_origins, roads)["distance_m"].to_numpy()
    max_error = float(np.max(np.abs(exact - ref_indexed))) if len(exact) else 0.0
    if not np.allclose(exact, ref_indexed, rtol=0, atol=1e-6):
        raise AssertionError(f"Spatial-index reference validation failed: {max_error} m")
    if len(result) != len(origins) or result["GEOID"].nunique() != len(origins):
        raise AssertionError("Output does not contain exactly one row per tract")
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(out_path, index=False)
    return {"tract_count": len(origins), "road_count": len(roads),
            "reference_count": len(ref_origins), "reference_max_abs_error_m": max_error,
            "result_path": str(out_path), "distance_min_m": float(result.distance_m.min()),
            "distance_median_m": float(result.distance_m.median()),
            "distance_max_m": float(result.distance_m.max()),
            "ties": int((result.nearest_tie_count > 1).sum())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tracts", default=str(Path(os.environ.get("AGENT_DATA_DIR", "input")) / "tracts_wa.gpkg"))
    parser.add_argument("--roads", default=str(Path(os.environ.get("AGENT_DATA_DIR", "input")) / "roads_wa.gpkg"))
    parser.add_argument("--output", default=str(Path(os.environ.get("AGENT_WORKSPACE", ".")) / "results.csv"))
    parser.add_argument("--reference-size", type=int, default=25)
    args = parser.parse_args()
    print(run(args.tracts, args.roads, args.output, args.reference_size))

if __name__ == "__main__":
    main()
'''
(W/'analysis.py').write_text(code)
tests=r'''import geopandas as gpd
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
'''
(W/'test_analysis.py').write_text(tests)
print(W/'analysis.py', W/'test_analysis.py')