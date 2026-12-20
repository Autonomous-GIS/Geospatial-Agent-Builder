import os, textwrap
ws=os.environ['AGENT_WORKSPACE']; os.makedirs(ws,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Diagnose Miami-Dade County polygon vs Florida tract coverage.

Reads counties.geojson and tracts_fl.gpkg from AGENT_DATA_DIR; writes
boundary_diagnosis.csv to AGENT_WORKSPACE (or the script's directory).
Areas use EPSG:5070 (US National Atlas Equal Area), reported in km².
"""
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd
from shapely.ops import unary_union

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
TARGET = "12086"  # Miami-Dade County, Florida
AREA_CRS = "EPSG:5070"

counties = gpd.read_file(DATA / "counties.geojson")
tracts_all = gpd.read_file(DATA / "tracts_fl.gpkg")
county_rows = counties[counties["GEOID"].astype(str) == TARGET]
tract_rows = tracts_all[(tracts_all["STATEFP"].astype(str) == "12") &
                        (tracts_all["COUNTYFP"].astype(str) == "086")].copy()
if len(county_rows) != 1:
    raise ValueError(f"Expected one county feature for {TARGET}; got {len(county_rows)}")
if tract_rows.empty:
    raise ValueError("No Florida tract features found for county 086")

county_rows = county_rows.to_crs(AREA_CRS)
tract_rows = tract_rows.to_crs(AREA_CRS)
county = county_rows.geometry.iloc[0]
if county.is_empty or not county.is_valid:
    raise ValueError("County geometry is empty or invalid; resolve before overlay")
if (~tract_rows.geometry.is_valid).any() or tract_rows.geometry.is_empty.any():
    raise ValueError("One or more tract geometries are empty or invalid")
tract_union = unary_union(list(tract_rows.geometry))
if not tract_union.is_valid:
    raise ValueError("Union of tract geometries is invalid")

intersection = county.intersection(tract_union)
county_only = county.difference(tract_union)
tract_only = tract_union.difference(county)
symdiff = county.symmetric_difference(tract_union)
km2 = lambda geom: geom.area / 1_000_000.0

rows = []
def add(metric, value, unit, interpretation):
    rows.append({"metric": metric, "value": value, "unit": unit,
                 "interpretation": interpretation})

county_area = km2(county)
tract_area = km2(tract_union)
inter_area = km2(intersection)
county_only_area = km2(county_only)
tract_only_area = km2(tract_only)
add("county_polygon_area", county_area, "km2", "Area of supplied Miami-Dade county polygon")
add("tract_union_area", tract_area, "km2", "Area of union of all 707 matching tract polygons")
add("overlap_area", inter_area, "km2", "Area common to county polygon and tract union")
add("county_only_area", county_only_area, "km2", "County polygon area not covered by any tract")
add("tract_only_area", tract_only_area, "km2", "Tract union area outside supplied county polygon")
add("symmetric_difference_area", km2(symdiff), "km2", "Total non-overlapping area on both sides")
add("county_area_covered_by_tracts_pct", 100 * inter_area / county_area, "%", "Overlap divided by supplied county polygon area")
add("tract_union_inside_county_pct", 100 * inter_area / tract_area, "%", "Overlap divided by tract-union area")
add("symmetric_difference_as_pct_county", 100 * km2(symdiff) / county_area, "%", "Symmetric difference divided by supplied county area")
add("tract_feature_count", len(tract_rows), "tracts", "All tracts with STATEFP=12 and COUNTYFP=086")
add("invalid_tract_geometry_count", int((~tract_rows.geometry.is_valid).sum()), "tracts", "Validity check before overlay")
add("county_only_component_count", len(county_only.geoms) if hasattr(county_only, "geoms") else int(not county_only.is_empty), "components", "Connected components in county-only difference")
add("tract_only_component_count", len(tract_only.geoms) if hasattr(tract_only, "geoms") else int(not tract_only.is_empty), "components", "Connected components in tract-only difference")

# Separate the single zero-land-area, water-only tract from other tracts.
water_only = tract_rows[tract_rows["ALAND"].fillna(0).astype(float) == 0]
land_bearing = tract_rows[tract_rows["ALAND"].fillna(0).astype(float) > 0]
water_union = unary_union(list(water_only.geometry)) if len(water_only) else None
land_union = unary_union(list(land_bearing.geometry)) if len(land_bearing) else None
add("water_only_tract_count_ALAND_zero", len(water_only), "tracts", "Census tract feature(s) with zero land area")
if water_union is not None:
    w_out = km2(water_union.difference(county))
    add("water_only_tract_union_area", km2(water_union), "km2", "Footprint of tracts whose ALAND is zero")
    add("water_only_tract_outside_county_area", w_out, "km2", "Water-only tract area outside supplied county polygon")
    add("water_only_share_of_tract_only_area_pct", 100*w_out/tract_only_area if tract_only_area else 0, "%", "Share of all tract-only area contributed by ALAND=0 tracts")
if land_union is not None:
    add("land_bearing_tract_union_area", km2(land_union), "km2", "Union of tracts with ALAND greater than zero; these may also include water")
    add("land_bearing_tract_area_outside_county", km2(land_union.difference(county)), "km2", "Land-bearing tract geometry outside supplied county polygon")

for _, row in water_only.iterrows():
    add(f"water_only_tract_{row['GEOID']}_outside_area", km2(row.geometry.difference(county)), "km2", f"Outside area for water-only tract GEOID {row['GEOID']}; ALAND={row['ALAND']}, AWATER={row['AWATER']}")

pd.DataFrame(rows).to_csv(OUT / "boundary_diagnosis.csv", index=False)
print(f"Wrote {OUT / 'boundary_diagnosis.csv'}")
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('created',os.path.join(ws,'analysis.py'))