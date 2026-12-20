#!/usr/bin/env python3
"""Extract Pennsylvania road records intersecting Centre County, PA.

Reads the supplied roads GeoPackage and county GeoJSON, retains each whole
source record's identifier/recorded codes, intersects its geometry with the
county, and measures only that in-county linework. Inputs are never modified.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import warnings

import fiona
import geopandas as gpd
import pandas as pd
import shapely
from pyproj import CRS

TARGET_GEOID = "42027"  # Centre County, Pennsylvania
LENGTH_CRS = "EPSG:26918"  # NAD83 / UTM zone 18N; metres, suitable for Centre County
ROAD_LAYER = "roads"
ROAD_FIELDS = ["LINEARID", "state_code", "county_geoid", "FULLNAME", "RTTYP", "MTFCC"]
OUTPUT_FIELDS = ["LINEARID", "state_code", "county_geoid", "FULLNAME", "RTTYP", "MTFCC",
                 "within_county_length_m", "within_county_length_km"]


def extract(roads_path: Path, counties_path: Path, output_csv: Path) -> dict:
    """Extract one row per source road record having any geometric intersection.

    Boundary-only intersections are included by the `intersects` rule; their
    within-county length would be zero. Geometries are cut to the AOI only for
    measuring length; the output CSV has no geometry column.
    """
    county = gpd.read_file(counties_path)
    if county.crs is None:
        raise ValueError("County layer has no CRS; refusing to guess")
    selected = county.loc[county["GEOID"].astype(str).str.zfill(5) == TARGET_GEOID].copy()
    if len(selected) != 1:
        raise ValueError(f"Expected exactly one county with GEOID {TARGET_GEOID}; found {len(selected)}")
    if selected.geometry.isna().any() or selected.geometry.is_empty.any():
        raise ValueError("Target county has null/empty geometry")
    if not selected.geometry.is_valid.all():
        raise ValueError("Target county has invalid geometry; repair must be explicit")

    # Read only the road layer metadata first, then use a transformed AOI bbox as
    # a candidate filter. The exact predicate is evaluated after reading.
    with fiona.open(roads_path, layer=ROAD_LAYER) as src:
        if not src.crs_wkt and not src.crs:
            raise ValueError("Road layer has no CRS; refusing to guess")
        road_crs = CRS.from_user_input(src.crs_wkt or src.crs)
    if selected.crs != road_crs:
        county_in_roads_crs = selected.to_crs(road_crs)
    else:
        county_in_roads_crs = selected
    bbox = tuple(county_in_roads_crs.total_bounds)
    roads = gpd.read_file(roads_path, layer=ROAD_LAYER, bbox=bbox, columns=ROAD_FIELDS)
    if roads.crs is None or CRS.from_user_input(roads.crs) != road_crs:
        raise ValueError("Road CRS missing or inconsistent between metadata and read")
    missing_fields = set(ROAD_FIELDS) - set(roads.columns)
    if missing_fields:
        raise ValueError(f"Required source fields missing: {sorted(missing_fields)}")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any():
        raise ValueError("Candidate roads contain null/empty geometry; inspect source before extraction")
    if not roads.geometry.is_valid.all():
        raise ValueError("Candidate roads contain invalid geometry; repair must be explicit")
    if roads["LINEARID"].isna().any():
        raise ValueError("Candidate road source identifier LINEARID contains nulls")

    # Work in a local metric CRS both for topology and lengths. `intersects`
    # includes any boundary contact; intersection geometry provides in-area
    # linework. The county is a single entity, so no multi-AOI duplication.
    aoi = county_in_roads_crs.geometry.union_all()
    hits = roads.geometry.intersects(aoi)
    matched = roads.loc[hits].copy()
    # Intersect in the source CRS so exact boundary predicates are not changed
    # by projection roundoff; then project the resulting in-county linework
    # solely for metric length measurement.
    clipped_source = shapely.intersection(matched.geometry.array, aoi)
    clipped_metric = gpd.GeoSeries(clipped_source, crs=road_crs).to_crs(LENGTH_CRS)
    lengths_m = pd.Series(clipped_metric.length.to_numpy(), index=matched.index, dtype="float64")

    result = matched[ROAD_FIELDS].copy()
    result["within_county_length_m"] = lengths_m
    result["within_county_length_km"] = lengths_m / 1000.0
    result = result[OUTPUT_FIELDS].reset_index(drop=True)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_csv, index=False)

    # Read-back checks catch serialization/column/count failures.
    saved = pd.read_csv(output_csv, dtype={"LINEARID": "string", "state_code": "string",
                                           "county_geoid": "string"})
    if list(saved.columns) != OUTPUT_FIELDS or len(saved) != len(result):
        raise AssertionError("CSV round-trip schema or row count mismatch")
    if not saved["within_county_length_m"].notna().all() or (saved["within_county_length_m"] < 0).any():
        raise AssertionError("Invalid length values in serialized results")
    if saved["LINEARID"].tolist() != result["LINEARID"].astype(str).tolist():
        raise AssertionError("Source ID values changed during CSV round trip")
    return {
        "candidate_records": int(len(roads)),
        "intersecting_records": int(len(result)),
        "unique_source_ids": int(result["LINEARID"].nunique()),
        "zero_length_intersections": int((result["within_county_length_m"] == 0).sum()),
        "within_county_total_km": float(result["within_county_length_km"].sum()),
        "county_geoid_counts": {str(k): int(v) for k, v in result["county_geoid"].value_counts(dropna=False).items()},
        "output_csv": str(output_csv),
    }


def main() -> None:
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", "input"))
    workspace = Path(os.environ.get("AGENT_WORKSPACE", "."))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roads", type=Path, default=data_dir / "roads_pa.gpkg")
    parser.add_argument("--counties", type=Path, default=data_dir / "counties.geojson")
    parser.add_argument("--output", type=Path, default=workspace / "results.csv")
    args = parser.parse_args()
    summary = extract(args.roads, args.counties, args.output)
    print(pd.Series(summary).to_json(indent=2))


if __name__ == "__main__":
    main()
