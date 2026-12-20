from pathlib import Path
import os, json
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Nearest mapped-road geometry distance for King County, WA census tracts.

Input GeoPackages are expected to contain tracts (GEOID, INTPTLAT, INTPTLON)
and statewide road lines (LINEARID, FULLNAME). Output is one record per King
County tract. Distances are planar meters in UTM zone 10N.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

TARGET_CRS = "EPSG:32610"  # WGS 84 / UTM zone 10N; suitable for King County
KING_PREFIX = "53033"


def indexed_nearest(points: gpd.GeoDataFrame, roads: gpd.GeoDataFrame,
                    road_id_col: str = "LINEARID") -> gpd.GeoDataFrame:
    """Indexed point-to-line nearest join, one output row per origin.

    Exact equidistant ties are resolved deterministically by road ID then
    source-row/index order. This is a geometric distance, not route distance.
    """
    if roads.empty:
        out = points.copy()
        out["index_right"] = np.nan
        out["distance_m"] = np.nan
        for col in roads.columns:
            if col != roads.geometry.name and col not in out.columns:
                out[col] = np.nan
        return out
    joined = gpd.sjoin_nearest(points, roads, how="left", distance_col="distance_m")
    if road_id_col in joined.columns:
        joined["_tie_id"] = joined[road_id_col].fillna("").astype(str)
    else:
        joined["_tie_id"] = ""
    # Index is a final stable discriminator if multiple source features share an ID.
    joined["_right_order"] = joined["index_right"].astype("string").fillna("")
    order = [c for c in ("distance_m", "_tie_id", "_right_order") if c in joined.columns]
    if "origin_id" in joined.columns:
        order = ["origin_id"] + order
    joined = joined.sort_values(order, kind="mergesort", na_position="last")
    if "origin_id" in points.columns:
        joined = joined.drop_duplicates("origin_id", keep="first")
    else:
        # Use original left index (including duplicate index values safely via a temporary row key).
        joined = joined.reset_index(names="_left_index")
        joined = joined.drop_duplicates("_left_index", keep="first").set_index("_left_index")
        joined.index.name = points.index.name
    return joined.drop(columns=["_tie_id", "_right_order"], errors="ignore")


def load_inputs(tract_path: Path, roads_path: Path):
    tracts = gpd.read_file(tract_path, layer="tracts")
    roads = gpd.read_file(roads_path, layer="roads")
    required_t = {"GEOID", "NAME", "INTPTLAT", "INTPTLON"}
    required_r = {"LINEARID", "FULLNAME"}
    if not required_t.issubset(tracts.columns):
        raise ValueError(f"Tract layer missing fields: {sorted(required_t-set(tracts.columns))}")
    if not required_r.issubset(roads.columns):
        raise ValueError(f"Road layer missing fields: {sorted(required_r-set(roads.columns))}")
    tracts = tracts.loc[tracts.GEOID.astype(str).str.startswith(KING_PREFIX)].copy()
    if tracts.empty:
        raise ValueError("No King County tracts found (GEOID prefix 53033)")
    if tracts.GEOID.duplicated().any():
        raise ValueError("Tract GEOID is not unique")
    # Census-supplied internal point coordinates are the tract-location proxy.
    lon = pd.to_numeric(tracts.INTPTLON, errors="coerce")
    lat = pd.to_numeric(tracts.INTPTLAT, errors="coerce")
    if lon.isna().any() or lat.isna().any():
        raise ValueError("Invalid INTPTLAT/INTPTLON")
    points = gpd.GeoDataFrame(
        tracts[["GEOID", "NAME", "NAMELSAD", "INTPTLAT", "INTPTLON"]].copy(),
        geometry=gpd.points_from_xy(lon, lat), crs="EPSG:4326")
    points = points.to_crs(TARGET_CRS).reset_index(drop=True)
    roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy()
    roads = roads.loc[roads.geom_type.isin(["LineString", "MultiLineString"])].copy()
    if roads.empty:
        raise ValueError("No usable road line geometries")
    roads = roads.to_crs(TARGET_CRS).reset_index(drop=True)
    roads["_source_order"] = np.arange(len(roads), dtype=np.int64)
    return points, roads


def validate_reference(points: gpd.GeoDataFrame, roads: gpd.GeoDataFrame,
                       sample_size: int = 25, tolerance_m: float = 1e-6) -> dict:
    """Compare indexed distances with exhaustive Shapely distances on seeded origins."""
    n = min(max(0, int(sample_size)), len(points))
    if n == 0:
        return {"sample_count": 0, "max_abs_error_m": None, "within_tolerance": True}
    sample = points.sample(n=n, random_state=20250308).sort_values("GEOID")
    indexed = indexed_nearest(sample, roads).set_index("GEOID")
    road_geoms = roads.geometry.array
    errors=[]
    for _, row in sample.iterrows():
        # Exhaustive reference against every supplied road geometry, no spatial index.
        d = shapely.distance(row.geometry, road_geoms)
        ref = float(np.min(d))
        got = float(indexed.loc[row.GEOID, "distance_m"])
        errors.append(abs(got-ref))
    max_error = max(errors, default=0.0)
    return {"sample_count": n, "max_abs_error_m": max_error,
            "tolerance_m": tolerance_m, "within_tolerance": max_error <= tolerance_m}


def run(tract_path: Path, roads_path: Path, output_path: Path,
        validation_sample: int = 25):
    points, roads = load_inputs(tract_path, roads_path)
    check = validate_reference(points, roads, validation_sample)
    if not check["within_tolerance"]:
        raise RuntimeError(f"Indexed search failed exhaustive check: {check}")
    nearest = indexed_nearest(points, roads)
    # Preserve requested one-row-per-tract grain; unmatched lines remain null.
    if nearest.GEOID.duplicated().any() or len(nearest) != len(points):
        raise RuntimeError("Output grain is not exactly one row per tract")
    out = nearest[["GEOID", "NAME", "NAMELSAD", "INTPTLAT", "INTPTLON",
                   "LINEARID", "FULLNAME", "distance_m"]].copy()
    out = out.rename(columns={"LINEARID": "nearest_road_id",
                              "FULLNAME": "nearest_road_name",
                              "distance_m": "distance_m"})
    out["distance_m"] = out.distance_m.round(3)
    out = out.sort_values("GEOID").reset_index(drop=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output_path, index=False)
    return {"tract_count": len(out), "road_count": len(roads),
            "unmatched_count": int(out.distance_m.isna().sum()),
            "validation": check, "output": str(output_path)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tracts", type=Path, required=True, help="tract GeoPackage")
    parser.add_argument("--roads", type=Path, required=True, help="roads GeoPackage")
    parser.add_argument("--output", type=Path, required=True, help="results CSV path")
    parser.add_argument("--validation-sample", type=int, default=25)
    args = parser.parse_args()
    print(pd.Series(run(args.tracts, args.roads, args.output, args.validation_sample)).to_json())

if __name__ == "__main__":
    main()
'''
(ws/'analysis.py').write_text(script)
print('written',ws/'analysis.py')