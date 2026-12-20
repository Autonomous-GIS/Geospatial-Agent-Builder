import os,pathlib,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
state={"objective":"Create reproducible GIS-ready county inventory for Washington using provided road lines, county polygons, and 2024 population field.","definitions":{"road_length":"Sum of metric length of unique exact normalized source line geometries clipped to county territory; exact county-border-coincident lines assigned by sorted GEOID precedence.","population":"Input population_2024 joined 1:1 by five-digit county GEOID.","road_density":"road_km / input CENSUSAREA converted from square miles to km2; treated as reported land area.","geography":"Washington counties from provided counties.geojson filtered by GEOID prefix 53; source vintage not specified."},"selected_method":"Keep source road records for QA counts; suppress only exact duplicate normalized geometries for length. Project to EPSG:5070, clip line features to a deterministic non-overlapping county partition, aggregate per county. Write polygon county summaries to CSV and GeoPackage.","inputs":[{"path":"counties.geojson","date":"not supplied","units":"CENSUSAREA in source units presumed square miles","provenance":"provided input; GeoJSON EPSG:4326"},{"path":"county_population.csv","date":"population_2024 field","units":"persons","provenance":"provided input; source methodology unspecified"},{"path":"roads_wa.gpkg","date":"not supplied","units":"line geometries EPSG:4326","provenance":"provided input; roads layer"}],"verified_evidence":[],"completed_operations":[],"unresolved_assumptions":["Road inventory date/source coverage and county/polygon vintage are not documented in supplied files.","CENSUSAREA is interpreted as land area in square miles.","Exact duplicate line geometries are treated as redundant representation; near-duplicates and partially coincident lines are not suppressed."],"validation_gates":["One county output per Washington GEOID, unique keys.","Population join complete and 1:1.","Geometry validity and road length QA.","County road length sum compared with independent dissolved-Washington clipping."],"next_action":"Implement, execute and validate analysis.py; update this record with outputs and QA results."}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
code=r'''#!/usr/bin/env python3
"""Build Washington county road/population inventory from provided local inputs.

Requires geopandas, pandas, shapely, pyproj, fiona. Inputs are read-only;
outputs are written to AGENT_WORKSPACE. The reported road length is the sum
of unique exact normalized line geometries clipped to a deterministic county
partition (sorted GEOID precedence for boundary-coincident line segments).
"""
from __future__ import annotations
import os
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from shapely.ops import unary_union

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
AREA_CRS = "EPSG:5070"  # NAD83 / Conus Albers, meters; suitable for WA regional length/area summaries
SQMI_TO_KM2 = 2.589988110336

# Inputs and key integrity
counties = gpd.read_file(DATA / "counties.geojson")
counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
counties = counties[counties["GEOID"].str.startswith("53")].copy()
if counties["GEOID"].duplicated().any() or len(counties) != 39:
    raise ValueError("Expected 39 unique Washington county GEOIDs")
if counties.crs is None:
    raise ValueError("County CRS is missing")
counties = counties.sort_values("GEOID").reset_index(drop=True)
if not counties.geometry.is_valid.all() or counties.geometry.is_empty.any():
    raise ValueError("Invalid/empty county polygon geometry")

pop = pd.read_csv(DATA / "county_population.csv", dtype={"GEOID": str})
pop["GEOID"] = pop["GEOID"].str.zfill(5)
pop = pop[pop["GEOID"].str.startswith("53")][["GEOID", "population_2024"]].copy()
if pop.GEOID.duplicated().any() or set(pop.GEOID) != set(counties.GEOID):
    raise ValueError("Population GEOID key mismatch or duplicates")
if pop.population_2024.isna().any() or (pop.population_2024 < 0).any():
    raise ValueError("Population missing or negative")

roads = gpd.read_file(DATA / "roads_wa.gpkg", layer="roads")
if roads.crs is None or roads.geometry.is_empty.any() or roads.geometry.isna().any():
    raise ValueError("Road geometries missing/empty or CRS missing")
if not roads.geometry.is_valid.all():
    raise ValueError("Invalid road geometry")
roads = roads.reset_index(drop=True)
roads["source_record_id"] = np.arange(len(roads), dtype=np.int64)
# Exact geometry duplicate suppression only. normalize canonicalizes orientation/ring/order;
# all source rows remain available for raw-record QA metrics.
norm = shapely.normalize(roads.geometry.array)
geom_keys = shapely.to_wkb(norm, hex=True)
roads["_geomkey"] = geom_keys
unique_roads = roads.drop_duplicates("_geomkey", keep="first").copy()

# Reproject before intersection and measure in meters.
c_eq = counties.to_crs(AREA_CRS)
r_eq = roads.to_crs(AREA_CRS)
u_eq = unique_roads.to_crs(AREA_CRS)
# Partition adjoining counties. Any positive-length road exactly on a shared
# boundary is attributed once, to the first (lowest) GEOID in sorted order.
county_geoms = list(c_eq.geometry)
territories = []
prior = None
for geom in county_geoms:
    territory = geom if prior is None else geom.difference(prior)
    territories.append(territory)
    prior = geom if prior is None else unary_union([prior, geom])

# Region-wide independent clipping benchmark, based on the same deduplicated lines.
wa_union = unary_union(county_geoms)
region_candidates = u_eq.sindex.query(wa_union, predicate="intersects")
region_intersections = shapely.intersection(u_eq.geometry.array[region_candidates], wa_union)
region_total_m = float(shapely.length(region_intersections).sum())

# County aggregates. Query/intersect in projected CRS. Use line lengths, including
# line components if any, and discard only zero-length boundary touches.
records = []
raw_sindex = r_eq.sindex
uniq_sindex = u_eq.sindex
for i, row in c_eq.iterrows():
    territory = territories[i]
    raw_idx = raw_sindex.query(territory, predicate="intersects")
    raw_inter = shapely.intersection(r_eq.geometry.array[raw_idx], territory)
    raw_len = shapely.length(raw_inter)
    positive_raw = raw_len > 0.001
    uniq_idx = uniq_sindex.query(territory, predicate="intersects")
    uniq_inter = shapely.intersection(u_eq.geometry.array[uniq_idx], territory)
    uniq_len = shapely.length(uniq_inter)
    positive_uniq = uniq_len > 0.001
    records.append({
        "GEOID": row.GEOID,
        "source_feature_count": int(np.count_nonzero(positive_raw)),
        "source_LINEARID_count": int(r_eq.iloc[raw_idx[positive_raw]]["LINEARID"].nunique()),
        "unique_line_geometry_count": int(np.count_nonzero(positive_uniq)),
        "road_length_km": float(uniq_len.sum() / 1000.0),
    })
summary = pd.DataFrame(records)
# Stable, versioned join and preserve all counties.
county_out = counties.merge(summary, on="GEOID", how="left", validate="one_to_one").merge(
    pop, on="GEOID", how="left", validate="one_to_one")
if county_out[["road_length_km", "population_2024"]].isna().any().any():
    raise ValueError("Missing road result or population after joins")
county_out["county_name"] = county_out["NAME"]
county_out["census_land_area_km2"] = county_out["CENSUSAREA"].astype(float) * SQMI_TO_KM2
county_out["road_km_per_land_km2"] = county_out["road_length_km"] / county_out["census_land_area_km2"]
county_out["road_km_per_1000_population"] = np.where(
    county_out["population_2024"] > 0,
    county_out["road_length_km"] * 1000.0 / county_out["population_2024"], np.nan)
county_out["road_source"] = "roads_wa.gpkg:roads"
county_out["population_source"] = "county_population.csv:population_2024"
county_out["length_crs"] = AREA_CRS

# Validation: county aggregation equals independently clipped region-wide road total.
county_total_m = float(county_out.road_length_km.sum() * 1000.0)
length_difference_m = county_total_m - region_total_m
# Geometric partition invariant; tolerates only floating point/overlay precision.
partition_union = unary_union(territories)
partition_area_diff_m2 = float(partition_union.symmetric_difference(wa_union).area)
if abs(length_difference_m) > max(1.0, region_total_m * 1e-8):
    raise ValueError(f"County vs region road-length total mismatch: {length_difference_m:.3f} m")
if partition_area_diff_m2 > max(1.0, wa_union.area * 1e-10):
    raise ValueError(f"County territory partition mismatch: {partition_area_diff_m2:.3f} m2")

# Useful source-quality facts: null classification and exact geometry duplicates.
quality = {
    "counties": int(len(counties)),
    "road_source_records": int(len(roads)),
    "unique_normalized_line_geometries": int(len(unique_roads)),
    "exact_duplicate_geometry_records_removed_from_length": int(len(roads)-len(unique_roads)),
    "road_invalid_geometries": int((~roads.geometry.is_valid).sum()),
    "road_null_RTTYP_records": int(roads.RTTYP.isna().sum()),
    "road_null_MTFCC_records": int(roads.MTFCC.isna().sum()),
    "road_records_with_repeated_LINEARID": int(roads.LINEARID.duplicated(keep=False).sum()),
    "population_rows_matched": int(county_out.population_2024.notna().sum()),
    "road_length_km_sum_counties": float(county_total_m/1000),
    "road_length_km_independent_region_clip": float(region_total_m/1000),
    "county_minus_region_length_m": float(length_difference_m),
    "county_partition_area_difference_m2": partition_area_diff_m2,
    "measurement_crs": AREA_CRS,
}
# CSV schema is explicit and omits geometry; GPKG carries county polygons and same attributes.
columns = ["GEOID", "county_name", "population_2024", "census_land_area_km2",
           "source_feature_count", "source_LINEARID_count", "unique_line_geometry_count",
           "road_length_km", "road_km_per_land_km2", "road_km_per_1000_population",
           "road_source", "population_source", "length_crs"]
csv_path = OUT / "county_roads.csv"
gpkg_path = OUT / "county_roads.gpkg"
county_out[columns].sort_values("GEOID").to_csv(csv_path, index=False, float_format="%.6f")
# Standard output geometry layer: projected county boundaries, suitable for metric GIS work.
gpkg_out = county_out.to_crs(AREA_CRS)[columns + ["geometry"]].sort_values("GEOID")
gpkg_out.to_file(gpkg_path, layer="county_roads", driver="GPKG", index=False)
(OUT / "qa_summary.json").write_text(json.dumps(quality, indent=2))
print(json.dumps(quality, indent=2))
print("highest road_km", county_out.nlargest(3, "road_length_km")[["GEOID","NAME","road_length_km"]].to_dict("records"))
print("lowest road_km", county_out.nsmallest(3, "road_length_km")[["GEOID","NAME","road_length_km"]].to_dict("records"))
'''
(ws/'analysis.py').write_text(code)
print('wrote',ws/'analysis.py',len(code))