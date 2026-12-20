import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Diagnose Miami-Dade County boundary vs. 2020-era Florida tract coverage.

Reads counties.geojson and tracts_fl.gpkg from --data-dir (or AGENT_DATA_DIR),
never modifies inputs, and writes boundary_diagnosis.csv to --output-dir (or
AGENT_WORKSPACE). Areas are measured after transformation to EPSG:5070
(CONUS Albers equal-area; square kilometres). No geometry repair is applied.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd
import shapely

COUNTY_GEOID = "12086"
TRACT_STATEFP = "12"
TRACT_COUNTYFP = "086"
AREA_CRS = "EPSG:5070"
KM2 = 1_000_000.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR"),
                        help="Directory containing counties.geojson and tracts_fl.gpkg")
    parser.add_argument("--output-dir", default=os.environ.get("AGENT_WORKSPACE", "."))
    args = parser.parse_args()
    if not args.data_dir:
        parser.error("Provide --data-dir or set AGENT_DATA_DIR")
    data_dir, out_dir = Path(args.data_dir), Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    counties = gpd.read_file(data_dir / "counties.geojson")
    tracts_all = gpd.read_file(data_dir / "tracts_fl.gpkg")
    if counties.crs is None or tracts_all.crs is None:
        raise ValueError("Both source CRS values must be defined; refusing to guess.")
    counties = counties.loc[counties["GEOID"].astype(str) == COUNTY_GEOID].copy()
    tracts = tracts_all.loc[
        (tracts_all["STATEFP"].astype(str) == TRACT_STATEFP)
        & (tracts_all["COUNTYFP"].astype(str) == TRACT_COUNTYFP)
    ].copy()
    if len(counties) != 1:
        raise ValueError(f"Expected one county GEOID {COUNTY_GEOID}; found {len(counties)}")
    if tracts.empty:
        raise ValueError("No Miami-Dade tract records found.")

    county = counties.to_crs(AREA_CRS).geometry.iloc[0]
    tracts_p = tracts.to_crs(AREA_CRS)
    tract_union = shapely.union_all(tracts_p.geometry.array)
    shared = county.intersection(tract_union)
    county_only = county.difference(tract_union)
    tract_only = tract_union.difference(county)
    union = county.union(tract_union)
    county_area, tract_area = county.area, tract_union.area
    shared_area, county_only_area, tract_only_area = shared.area, county_only.area, tract_only.area
    symdiff_area = county_only_area + tract_only_area
    iou = shared_area / union.area if union.area else float("nan")

    per_tract_outside = tracts_p.geometry.map(lambda g: g.difference(county).area)
    # GEOID 12086990000 is the named Census water-only tract (ALAND=0).
    water_only = tracts.loc[tracts["GEOID"].astype(str) == "12086990000"]
    water_only_outside = 0.0
    water_only_area = 0.0
    if not water_only.empty:
        water_p = water_only.to_crs(AREA_CRS).geometry
        water_only_area = float(water_p.area.sum())
        water_only_outside = float(water_p.map(lambda g: g.difference(county).area).sum())

    rows = []
    def add(metric, value, unit, definition):
        rows.append({"metric": metric, "value": value, "unit": unit, "definition": definition})

    add("county_geoid", COUNTY_GEOID, "GEOID", "Supplied county boundary feature, Miami-Dade County, Florida.")
    add("county_name", str(counties.iloc[0].get("NAME", "Miami-Dade")), "text", "Name as supplied in counties.geojson.")
    add("tract_count", len(tracts), "tracts", "Unique tract records selected by STATEFP=12 and COUNTYFP=086.")
    add("county_invalid_geometry_count", int((~counties.geometry.is_valid).sum()), "features", "Invalid county geometries in source, checked without repair.")
    add("tract_invalid_geometry_count", int((~tracts.geometry.is_valid).sum()), "features", "Invalid selected tract geometries in source, checked without repair.")
    add("tract_duplicate_geoid_count", int(tracts.GEOID.duplicated().sum()), "features", "Duplicate tract GEOID records.")
    add("county_area", county_area / KM2, "km2", f"Area of county polygon in {AREA_CRS}.")
    add("tract_union_area", tract_area / KM2, "km2", f"Area of dissolved (unioned) selected tract coverage in {AREA_CRS}.")
    add("intersection_area", shared_area / KM2, "km2", "Area shared by county polygon and tract union.")
    add("county_only_area", county_only_area / KM2, "km2", "County polygon area not covered by any selected tract.")
    add("county_only_pct_county", county_only_area / county_area * 100, "percent", "County-only area divided by county polygon area.")
    add("county_covered_by_tracts_pct", shared_area / county_area * 100, "percent", "Share of supplied county polygon overlapped by tract union.")
    add("tract_only_area", tract_only_area / KM2, "km2", "Tract-union area extending outside supplied county polygon.")
    add("tract_only_pct_county", tract_only_area / county_area * 100, "percent", "Tract-only area divided by county polygon area; may exceed the share of tracts' total area.")
    add("tract_union_pct_county", tract_area / county_area * 100, "percent", "Tract-union area as a percentage of county polygon area.")
    add("symmetric_difference_area", symdiff_area / KM2, "km2", "Sum of non-overlapping county-only and tract-only areas.")
    add("symmetric_difference_pct_union", symdiff_area / union.area * 100, "percent", "Symmetric difference divided by combined (union) area.")
    add("intersection_over_union", iou, "ratio", "Intersection area divided by combined (union) area; 1 indicates exact geometric agreement.")
    add("tracts_with_outside_area_over_0_01_km2", int((per_tract_outside > 0.01 * KM2).sum()), "tracts", "Number of individual tract polygons extending >0.01 km2 beyond county polygon; diagnostic count, not an acceptance threshold.")
    add("tract_area_sum_minus_union", (float(tracts_p.geometry.area.sum()) - tract_area) / KM2, "km2", "Sum of individual tract areas minus their union area; near zero indicates little/no area overlap among tract records.")
    add("water_only_tract_geoid", "12086990000" if not water_only.empty else "not present", "GEOID", "Census Tract 9900 record, if present; supplied ALAND is zero and AWATER is nonzero.")
    add("water_only_tract_area", water_only_area / KM2, "km2", "Area of water-only tract 9900 geometry, if present.")
    add("water_only_tract_outside_county", water_only_outside / KM2, "km2", "Part of tract 9900 geometry outside county polygon, if present.")
    add("area_crs", AREA_CRS, "CRS", "Equal-area projected CRS used for all area calculations.")
    add("source_county", "counties.geojson", "file", "Read-only input in AGENT_DATA_DIR.")
    add("source_tracts", "tracts_fl.gpkg", "file", "Read-only input in AGENT_DATA_DIR.")
    add("comparison_method", "county polygon versus union of tracts", "text", "Geometries reprojected to equal-area CRS; no repair, snapping, or clipping performed.")
    out = pd.DataFrame(rows)
    out.to_csv(out_dir / "boundary_diagnosis.csv", index=False)
    print(f"Wrote {out_dir / 'boundary_diagnosis.csv'} ({len(out)} metrics)")

if __name__ == "__main__":
    main()
'''
open(os.path.join(W,'analysis.py'),'w').write(script)
