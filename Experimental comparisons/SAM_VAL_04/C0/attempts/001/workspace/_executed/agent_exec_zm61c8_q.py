import os,textwrap
W=os.environ['AGENT_WORKSPACE']
code='''#!/usr/bin/env python3
"""Compare projected and ellipsoidal geodesic nearest-OPEN-hospital distances.

Inputs are read-only files in AGENT_DATA_DIR. Outputs are written beside this
script in AGENT_WORKSPACE (or AGENT_WORKSPACE environment variable).
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod
from scipy.spatial import cKDTree

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
TRACT_FILE = DATA / "tracts_az.gpkg"
HOSPITAL_FILE = DATA / "hospitals.csv"
LOCAL_CRS = "EPSG:26912"  # NAD83 / UTM zone 12N, suitable for Pima County

# Pima County FIPS = 04019. Census internal points provide a reproducible
# point location inside each tract, rather than a potentially external centroid.
tracts = gpd.read_file(TRACT_FILE)
tracts = tracts.loc[(tracts["STATEFP"].astype(str).str.zfill(2) == "04") &
                    (tracts["COUNTYFP"].astype(str).str.zfill(3) == "019")].copy()
tracts = tracts.sort_values("GEOID").reset_index(drop=True)
tracts["point_lat"] = pd.to_numeric(tracts["INTPTLAT"])
tracts["point_lon"] = pd.to_numeric(tracts["INTPTLON"])

hospitals = pd.read_csv(HOSPITAL_FILE)
hospitals = hospitals.loc[hospitals["status"].astype(str).str.upper().eq("OPEN")].copy()
hospitals = hospitals.dropna(subset=["latitude", "longitude"]).reset_index(drop=True)
if not len(tracts) or not len(hospitals):
    raise ValueError("No Pima tracts or usable OPEN hospitals found")

tract_points = gpd.GeoDataFrame(
    tracts, geometry=gpd.points_from_xy(tracts.point_lon, tracts.point_lat), crs="EPSG:4326")
hospital_points = gpd.GeoDataFrame(
    hospitals, geometry=gpd.points_from_xy(hospitals.longitude, hospitals.latitude), crs="EPSG:4326")
tract_xy = tract_points.to_crs(LOCAL_CRS)
hospital_xy = hospital_points.to_crs(LOCAL_CRS)
tract_coords = np.column_stack((tract_xy.geometry.x, tract_xy.geometry.y))
hospital_coords = np.column_stack((hospital_xy.geometry.x, hospital_xy.geometry.y))
projected_m, projected_idx = cKDTree(hospital_coords).query(tract_coords, k=1)

# Calculate every ellipsoidal distance, so the geodesic nearest hospital is
# selected independently and is not assumed to be the projected nearest one.
geod = Geod(ellps="WGS84")
nt, nh = len(tracts), len(hospitals)
lon_t = np.broadcast_to(tracts["point_lon"].to_numpy()[:, None], (nt, nh))
lat_t = np.broadcast_to(tracts["point_lat"].to_numpy()[:, None], (nt, nh))
lon_h = np.broadcast_to(hospitals["longitude"].to_numpy()[None, :], (nt, nh))
lat_h = np.broadcast_to(hospitals["latitude"].to_numpy()[None, :], (nt, nh))
_, _, geodesic_m_matrix = geod.inv(lon_t, lat_t, lon_h, lat_h)
geodesic_idx = np.argmin(geodesic_m_matrix, axis=1)
rows = np.arange(nt)
geodesic_m = geodesic_m_matrix[rows, geodesic_idx]

proj_h = hospitals.iloc[projected_idx].reset_index(drop=True)
geo_h = hospitals.iloc[geodesic_idx].reset_index(drop=True)
proj_km = projected_m / 1000.0
geo_km = geodesic_m / 1000.0
abs_diff_km = np.abs(proj_km - geo_km)

result = pd.DataFrame({
    "GEOID": tracts["GEOID"],
    "point_lat": tracts["point_lat"],
    "point_lon": tracts["point_lon"],
    "projected_crs": LOCAL_CRS,
    "projected_hospital_id": proj_h["hospital_id"],
    "projected_hospital_name": proj_h["name"],
    "projected_hospital_state": proj_h["state"],
    "projected_distance_km": proj_km,
    "geodesic_hospital_id": geo_h["hospital_id"],
    "geodesic_hospital_name": geo_h["name"],
    "geodesic_hospital_state": geo_h["state"],
    "geodesic_distance_km": geo_km,
    "nearest_hospital_same": projected_idx == geodesic_idx,
    "projected_minus_geodesic_km": proj_km - geo_km,
    "absolute_difference_km": abs_diff_km,
    "absolute_difference_pct_of_geodesic": abs_diff_km / geo_km * 100.0,
})
result.to_csv(OUT / "results.csv", index=False, float_format="%.9f")

print(f"Pima tracts: {nt}; recorded OPEN hospitals considered: {nh}")
print(f"Nearest identity agreement: {(projected_idx == geodesic_idx).sum()}/{nt} ({(projected_idx == geodesic_idx).mean()*100:.2f}%)")
print(f"Absolute distance difference km (median, max): {np.median(abs_diff_km):.9f}, {np.max(abs_diff_km):.9f}")
print(f"Absolute relative difference % (median, max): {np.median(abs_diff_km / geo_km * 100):.6f}, {np.max(abs_diff_km / geo_km * 100):.6f}")
'''
open(os.path.join(W,'analysis.py'),'w').write(code)
print(os.path.join(W,'analysis.py'))