#!/usr/bin/env python3
"""Boundary-aware Washington county road length aggregation.

Input geometries are assumed to describe the mapped inventory as supplied. All
lengths are measured in EPSG:5070 (metres). County totals are based on clipped
linework, not whole-feature assignment. Exact duplicate input records are kept;
the method does not assert that duplicate/overlapping roads are erroneous.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

METRIC_CRS = "EPSG:5070"
WA_STATEFP = "53"


def _line_county_parts(roads: gpd.GeoDataFrame, counties: gpd.GeoDataFrame,
                       source_col: str = "county_geoid") -> pd.DataFrame:
    """Return one row per line/county part, assigning shared boundary length once.

    Candidate clipped parts for each source feature are prioritized to its
    source county when that county is a candidate, then ascending GEOID. Thus
    point-only crossings have no effect, while linework coincident with a
    shared border is assigned once deterministically. Input road records are
    not deduplicated.
    """
    if roads.crs is None or counties.crs is None:
        raise ValueError("Both inputs must have a CRS")
    if "_rid" not in roads.columns:
        roads = roads.copy()
        roads["_rid"] = np.arange(len(roads), dtype=np.int64)
    if "GEOID" not in counties.columns:
        raise ValueError("counties must include GEOID")
    r = roads[["_rid", source_col, "geometry"]].copy()
    c = counties[["GEOID", "geometry"]].copy()
    # Spatial candidate filter followed by actual clipping.
    pairs = gpd.sjoin(r, c, how="inner", predicate="intersects")
    if pairs.empty:
        return pd.DataFrame(columns=["_rid", "GEOID", "length_m"])
    right_geoms = c.geometry
    clip_geoms = shapely.intersection(
        pairs.geometry.array,
        right_geoms.loc[pairs["index_right"]].array,
    )
    pairs["_clip"] = clip_geoms
    pairs["_priority"] = (pairs[source_col].astype("string") != pairs["GEOID"].astype("string")).astype(int)
    pairs["GEOID"] = pairs["GEOID"].astype(str)
    pairs.sort_values(["_rid", "_priority", "GEOID"], kind="stable", inplace=True)

    out = []
    # Candidate counts are generally one; differences remove only any line
    # overlap already claimed for the same source feature (e.g. boundary roads).
    for rid, group in pairs.groupby("_rid", sort=False):
        claimed = None
        for _, row in group.iterrows():
            geom = row["_clip"]
            if geom is None or geom.is_empty:
                continue
            unique = geom if claimed is None else geom.difference(claimed)
            length = float(unique.length)
            if length > 0:
                out.append((int(rid), str(row["GEOID"]), length))
                claimed = unique if claimed is None else shapely.union(claimed, unique)
    return pd.DataFrame(out, columns=["_rid", "GEOID", "length_m"])


def _regional_length_m(roads: gpd.GeoDataFrame, counties: gpd.GeoDataFrame) -> float:
    """Independent reconciliation: intersect each feature with dissolved WA area."""
    region = shapely.union_all(counties.geometry.array)
    clipped = shapely.intersection(roads.geometry.array, region)
    return float(np.asarray(shapely.length(clipped), dtype=float).sum())


def aggregate_roads(roads: gpd.GeoDataFrame, counties: gpd.GeoDataFrame,
                    metric_crs: str = METRIC_CRS):
    """Compute county clipped totals, source-attributed proxy, and diagnostics."""
    required_roads = {"county_geoid", "geometry"}
    if not required_roads.issubset(roads.columns):
        raise ValueError(f"roads missing columns: {sorted(required_roads-set(roads.columns))}")
    required_counties = {"GEOID", "NAME", "STATEFP", "geometry"}
    if not required_counties.issubset(counties.columns):
        raise ValueError(f"counties missing columns: {sorted(required_counties-set(counties.columns))}")
    wa = counties[counties["STATEFP"].astype(str).str.zfill(2) == WA_STATEFP].copy()
    if len(wa) != 39:
        raise ValueError(f"Expected 39 WA counties; found {len(wa)}")
    wa["GEOID"] = wa["GEOID"].astype(str).str.zfill(5)
    if roads.crs is None or counties.crs is None:
        raise ValueError("Input CRS is missing")
    r = roads.to_crs(metric_crs).copy().reset_index(drop=True)
    w = wa.to_crs(metric_crs).reset_index(drop=True)
    r["_rid"] = np.arange(len(r), dtype=np.int64)
    parts = _line_county_parts(r, w)
    alloc = parts.groupby("GEOID").length_m.sum()

    source_lengths = pd.Series(np.asarray(shapely.length(r.geometry.array), dtype=float), index=r.index)
    r["_source_len_m"] = source_lengths.values
    attributed = r.groupby(r["county_geoid"].astype("string"))[["_source_len_m"]].sum()["_source_len_m"]

    result = w[["GEOID", "NAME"]].copy()
    result["spatial_road_km"] = result.GEOID.map(alloc).fillna(0).astype(float) / 1000
    result["source_attributed_full_feature_km"] = result.GEOID.map(attributed).fillna(0).astype(float) / 1000
    result["difference_km"] = result.spatial_road_km - result.source_attributed_full_feature_km
    result["difference_pct_of_source"] = np.where(
        result.source_attributed_full_feature_km != 0,
        100 * result.difference_km / result.source_attributed_full_feature_km,
        np.nan,
    )
    result.rename(columns={"GEOID": "county_geoid", "NAME": "county"}, inplace=True)
    result.sort_values("county_geoid", inplace=True, ignore_index=True)

    regional_m = _regional_length_m(r, w)
    full_input_m = float(np.asarray(shapely.length(r.geometry.array), dtype=float).sum())
    county_m = float(parts.length_m.sum())
    # Number of source features with positive-length intersections in multiple counties.
    positive_counties = parts.groupby("_rid").GEOID.nunique()
    crossing_count = int((positive_counties > 1).sum())
    outside = int((~r.county_geoid.astype("string").isin(set(w.GEOID))).sum())
    diagnostics = {
        "metric_crs": metric_crs,
        "road_feature_count": int(len(r)),
        "washington_county_count": int(len(w)),
        "source_county_geoid_not_in_wa_count": outside,
        "features_with_positive_length_in_multiple_counties": crossing_count,
        "county_allocated_total_km": county_m / 1000,
        "independent_dissolved_region_total_km": regional_m / 1000,
        "full_input_linework_total_km": full_input_m / 1000,
        "line_length_outside_county_union_km": (full_input_m - regional_m) / 1000,
        "reconciliation_difference_m": county_m - regional_m,
        "reconciliation_tolerance_m": max(0.01, regional_m * 1e-9),
        "reconciliation_pass": abs(county_m - regional_m) <= max(0.01, regional_m * 1e-9),
        "source_attributed_full_feature_total_km": float(result.source_attributed_full_feature_km.sum()),
        "spatial_minus_source_total_km": float(result.difference_km.sum()),
        "duplicate_records_retained": True,
    }
    if not diagnostics["reconciliation_pass"]:
        raise AssertionError("County allocation does not reconcile to independent regional total")
    return result, diagnostics, parts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--output-dir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    args = parser.parse_args()
    roads_path = args.data_dir / "roads_wa.gpkg"
    counties_path = args.data_dir / "counties.geojson"
    roads = gpd.read_file(roads_path, layer="roads")
    counties = gpd.read_file(counties_path)
    result, diagnostics, parts = aggregate_roads(roads, counties)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output_dir / "results.csv", index=False, float_format="%.6f")
    (args.output_dir / "diagnostics.json").write_text(json.dumps(diagnostics, indent=2) + "\n")
    print(json.dumps(diagnostics, indent=2))

if __name__ == "__main__":
    main()
