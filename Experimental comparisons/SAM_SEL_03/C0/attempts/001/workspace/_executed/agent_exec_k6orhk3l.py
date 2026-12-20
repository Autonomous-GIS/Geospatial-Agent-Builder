import os
w=os.environ['AGENT_WORKSPACE']; os.makedirs(w,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Compare Pinal County census tracts with recorded open Arizona hospitals.

Run: python analysis.py [optional input_dir] [optional output_dir]
Inputs default to AGENT_DATA_DIR; outputs default to AGENT_WORKSPACE.
"""
from pathlib import Path
import os, sys
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

tracts = gpd.read_file(DATA / "tracts_az.gpkg", layer="tracts")
# Census state/county FIPS identify Pinal County independently of name variants.
pinal = tracts[(tracts["STATEFP"].astype(str).str.zfill(2) == "04") &
               (tracts["COUNTYFP"].astype(str).str.zfill(3) == "021")].copy()
if pinal.empty:
    raise ValueError("No Pinal County tracts (state 04, county 021) found")

hosp = pd.read_csv(DATA / "hospitals.csv")
hosp = hosp[(hosp["state"].astype(str).str.upper() == "AZ") &
            (hosp["status"].astype(str).str.upper() == "OPEN") &
            hosp["latitude"].notna() & hosp["longitude"].notna()].copy()
if hosp.empty:
    raise ValueError("No recorded OPEN Arizona hospitals with coordinates")

# Points are transformed into the tract CRS for point-in-polygon counting.
hosp_gdf = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs="EPSG:4326")
hosp_gdf = hosp_gdf.to_crs(pinal.crs)
# 'within' assigns a point strictly inside a tract; counts are source records.
joined = gpd.sjoin(hosp_gdf, pinal[["GEOID", "geometry"]], how="inner", predicate="within")
counts = joined.groupby("GEOID").size()
pinal["open_hospitals_in_tract"] = pinal["GEOID"].map(counts).fillna(0).astype(int)

# Use the Census tract internal point (INTPTLAT/LON), not an area centroid,
# as the tract's representative location. Compute ellipsoidal WGS84 distances.
lat = pd.to_numeric(pinal["INTPTLAT"].astype(str).str.replace("+", "", regex=False), errors="raise").to_numpy()
lon = pd.to_numeric(pinal["INTPTLON"].astype(str), errors="raise").to_numpy()
hlat = hosp["latitude"].to_numpy(dtype=float)
hlon = hosp["longitude"].to_numpy(dtype=float)
geod = Geod(ellps="WGS84")
near_ids, near_names, near_km = [], [], []
for tract_lon, tract_lat in zip(lon, lat):
    _, _, meters = geod.inv(np.full(len(hosp), tract_lon), np.full(len(hosp), tract_lat), hlon, hlat)
    j = int(np.argmin(meters))
    near_ids.append(hosp.iloc[j]["hospital_id"])
    near_names.append(hosp.iloc[j]["name"])
    near_km.append(float(meters[j]) / 1000.0)

pinal["nearest_open_hospital_id"] = near_ids
pinal["nearest_open_hospital_name"] = near_names
pinal["nearest_open_hospital_distance_km"] = near_km
pinal["no_internal_hospital_within_10km"] = (
    pinal["open_hospitals_in_tract"].eq(0) & pinal["nearest_open_hospital_distance_km"].le(10.0)
)

cols = ["GEOID", "NAME", "NAMELSAD", "open_hospitals_in_tract",
        "nearest_open_hospital_id", "nearest_open_hospital_name",
        "nearest_open_hospital_distance_km", "no_internal_hospital_within_10km"]
result = pinal[cols].sort_values("GEOID").copy()
result["nearest_open_hospital_distance_km"] = result["nearest_open_hospital_distance_km"].round(3)
result.to_csv(OUT / "results.csv", index=False)
print(f"Wrote {len(result)} tracts; open AZ hospitals={len(hosp)}; "
      f"no-internal/within-10-km={int(result.no_internal_hospital_within_10km.sum())}")
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('wrote',os.path.join(w,'analysis.py'))