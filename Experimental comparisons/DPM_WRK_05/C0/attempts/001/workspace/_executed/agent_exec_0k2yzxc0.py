import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build a Washington 2024 county road/population inventory from supplied inputs.
Run with AGENT_DATA_DIR and AGENT_WORKSPACE set; requires geopandas, shapely, pandas.
"""
from pathlib import Path
import os
import geopandas as gpd
import pandas as pd
import shapely

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
STATE = "53"
# Motor-vehicle road classes: primary, secondary, local, vehicular trail,
# ramps, service roads, alleys, and private service roads. Excludes walkways,
# stairs, bike paths, parking-lot/internal-use classes.
ROAD_MTFCC = {"S1100", "S1200", "S1400", "S1500", "S1630", "S1640", "S1730", "S1740"}
METRIC_CRS = "EPSG:5070"  # CONUS Albers, metres; consistent statewide length basis
M_PER_MILE = 1609.344

counties = gpd.read_file(DATA / "counties.geojson")
counties = counties[(counties["STATEFP"].astype(str).str.zfill(2) == STATE)].copy()
counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
counties = counties.to_crs("EPSG:4326").reset_index(drop=True)
counties["county_name"] = counties["NAME"]
if counties["GEOID"].duplicated().any() or len(counties) != 39:
    raise ValueError(f"Expected 39 unique Washington counties; found {len(counties)}")

pop = pd.read_csv(DATA / "county_population.csv", dtype={"GEOID": str})
pop["GEOID"] = pop["GEOID"].str.zfill(5)
pop = pop[pop["GEOID"].str[:2] == STATE][["GEOID", "population_2024"]]
if pop["GEOID"].duplicated().any():
    raise ValueError("Population input has duplicate county GEOIDs")

roads = gpd.read_file(DATA / "roads_wa.gpkg")
roads = roads[roads["MTFCC"].isin(ROAD_MTFCC)].copy().to_crs("EPSG:4326")
roads["_srcid"] = range(len(roads))
# Do not use the source county_geoid to measure/assign roads: intersect the
# actual line geometry with county polygons so border-crossing roads are split.
county_cols = counties[["GEOID", "county_name", "geometry"]]
candidates = gpd.sjoin(roads, county_cols, how="inner", predicate="intersects")
right_geom = counties.set_index("GEOID").geometry
clip_geom = shapely.intersection(
    candidates.geometry.array,
    right_geom.loc[candidates["GEOID"].to_numpy()].array,
)
clipped = gpd.GeoDataFrame(candidates.drop(columns=["geometry", "index_right"], errors="ignore"),
                           geometry=clip_geom, crs="EPSG:4326")
# Expand multi-line results and discard zero-length point intersections.
clipped = clipped.explode(index_parts=False, ignore_index=True)
clipped = clipped[clipped.geometry.geom_type == "LineString"].copy()
clipped = clipped[~clipped.geometry.is_empty & (clipped.geometry.length > 0)].copy()
# A line coincident with a county boundary intersects both polygons. Count its
# identical source-geometry piece once, deterministically in the lowest GEOID.
clipped["_norm_wkb"] = shapely.to_wkb(shapely.normalize(clipped.geometry.array))
clipped = clipped.sort_values(["GEOID", "_srcid"]).drop_duplicates(["_srcid", "_norm_wkb"])
clipped = clipped.drop(columns="_norm_wkb")

# Length is measured after clipping in one equal-area projected CRS. This avoids
# latitude-dependent degree lengths and preserves comparability across WA.
clipped_m = clipped.to_crs(METRIC_CRS)
clipped["segment_miles"] = clipped_m.geometry.length.to_numpy() / M_PER_MILE

# Use input population, but keep every county (including any with no mapped roads).
summary = counties[["GEOID", "county_name", "geometry"]].merge(pop, on="GEOID", how="left", validate="one_to_one")
if summary["population_2024"].isna().any():
    raise ValueError("Missing 2024 population for one or more Washington counties")
agg = clipped.groupby("GEOID").agg(
    road_miles=("segment_miles", "sum"),
    road_segment_count=("segment_miles", "size"),
    source_feature_count=("_srcid", "nunique"),
).reset_index()
summary = summary.merge(agg, on="GEOID", how="left", validate="one_to_one")
summary[["road_miles", "road_segment_count", "source_feature_count"]] = summary[["road_miles", "road_segment_count", "source_feature_count"]].fillna(0)
summary["road_miles_per_1000_population"] = summary["road_miles"] / summary["population_2024"] * 1000
summary["road_miles"] = summary["road_miles"].round(6)
summary["road_miles_per_1000_population"] = summary["road_miles_per_1000_population"].round(6)
summary["road_segment_count"] = summary["road_segment_count"].astype("int64")
summary["source_feature_count"] = summary["source_feature_count"].astype("int64")

csv_cols = ["GEOID", "county_name", "population_2024", "road_miles", "road_miles_per_1000_population", "road_segment_count", "source_feature_count"]
summary[csv_cols].sort_values("GEOID").to_csv(OUT / "county_roads.csv", index=False)

# GIS package has county summary polygons and the boundary-clipped line pieces.
summary_out = summary[["GEOID", "county_name", "population_2024", "road_miles", "road_miles_per_1000_population", "road_segment_count", "source_feature_count", "geometry"]].to_crs("EPSG:4326")
segments_out = clipped[["GEOID", "county_name", "LINEARID", "FULLNAME", "RTTYP", "MTFCC", "county_geoid", "segment_miles", "geometry"]].copy()
segments_out = segments_out.rename(columns={"county_geoid": "source_county_geoid"})
gpkg = OUT / "county_roads.gpkg"
if gpkg.exists(): gpkg.unlink()
summary_out.to_file(gpkg, layer="county_roads", driver="GPKG", index=False)
segments_out.to_file(gpkg, layer="road_segments", driver="GPKG", mode="a", index=False)

# Basic integrity checks against persisted outputs.
check = pd.read_csv(OUT / "county_roads.csv", dtype={"GEOID": str})
if len(check) != 39 or check["GEOID"].nunique() != 39 or check["population_2024"].isna().any():
    raise RuntimeError("CSV validation failed")
print(f"Wrote {len(check)} county records; {len(segments_out)} clipped road pieces; "
      f"{check.road_miles.sum():.3f} total road miles.")
'''
open(ws+'/analysis.py','w').write(script)
print('wrote',len(script))