import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Screen Pinal County census tracts for connected high-poverty/low-proximity groups.
Inputs are read-only files in AGENT_DATA_DIR; products go to AGENT_WORKSPACE.
Distances are straight-line from projected tract centroid to nearest AZ OPEN hospital.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
TRACT_FILE = DATA / "tracts_az.gpkg"
ACS_FILE = DATA / "acs_az.csv"
HOSP_FILE = DATA / "hospitals.csv"
OUT_GPKG = OUT / "clusters.gpkg"
OUT_CSV = OUT / "cluster_summary.csv"

COUNTY_FIPS = "021"  # Pinal County, AZ
POVERTY_QUANTILE = 0.75
MAX_HOSPITAL_DISTANCE_KM = 20.0
MIN_TRACTS_PER_CLUSTER = 2
PROJECTED_CRS = "EPSG:32612"  # UTM zone 12N; local metric distance/adjacency

# Join Census TIGER tracts to tract-level ACS estimates by 11-digit GEOID.
tracts = gpd.read_file(TRACT_FILE)
acs = pd.read_csv(ACS_FILE, dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.replace(r"\.0$", "", regex=True).str.zfill(11)
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
tracts = tracts.loc[(tracts["STATEFP"] == "04") & (tracts["COUNTYFP"] == COUNTY_FIPS)].copy()
tracts = tracts.merge(acs, on="GEOID", how="left", validate="one_to_one")
if len(tracts) == 0 or tracts["below_poverty_est"].isna().any():
    raise ValueError("Pinal tract selection or ACS join is incomplete")
tracts["poverty_rate"] = tracts["below_poverty_est"] / tracts["poverty_universe_est"].replace(0, np.nan)
if tracts["poverty_rate"].isna().any():
    raise ValueError("Invalid poverty universe / rate")

# Only recorded OPEN Arizona hospitals are counted; do not infer status from type.
hosp = pd.read_csv(HOSP_FILE)
hosp = hosp.loc[(hosp["state"].astype(str).str.upper() == "AZ") &
                (hosp["status"].astype(str).str.upper() == "OPEN")].copy()
hosp["latitude"] = pd.to_numeric(hosp["latitude"], errors="coerce")
hosp["longitude"] = pd.to_numeric(hosp["longitude"], errors="coerce")
hosp = hosp.dropna(subset=["latitude", "longitude"])
hosp = hosp.loc[hosp["latitude"].between(31, 38) & hosp["longitude"].between(-115, -108)]
if hosp.empty:
    raise ValueError("No usable AZ OPEN hospital points; proximity cannot be assessed")

# Project both datasets. Centroid distance is a tract-level straight-line proxy,
# not route/travel time or distance from every resident.
tracts = tracts.to_crs(PROJECTED_CRS).reset_index(drop=True)
hosp_gdf = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs="EPSG:4326").to_crs(PROJECTED_CRS)
centroids = tracts.geometry.centroid
hospital_xy = np.column_stack((hosp_gdf.geometry.x.to_numpy(), hosp_gdf.geometry.y.to_numpy()))
tract_xy = np.column_stack((centroids.x.to_numpy(), centroids.y.to_numpy()))
# cKDTree offers an efficient nearest Euclidean point lookup.
from scipy.spatial import cKDTree
tracts["nearest_open_hosp_km"] = cKDTree(hospital_xy).query(tract_xy, k=1)[0] / 1000.0
poverty_cutoff = float(tracts["poverty_rate"].quantile(POVERTY_QUANTILE))
tracts["poverty_cutoff"] = poverty_cutoff
tracts["is_candidate"] = ((tracts["poverty_rate"] >= poverty_cutoff) &
                           (tracts["nearest_open_hosp_km"] >= MAX_HOSPITAL_DISTANCE_KM))

# Build a polygon contiguity graph using shared boundary length (>1 m).
# This avoids treating corner-only contact as a geographic connection.
sindex = tracts.sindex
adjacency = {i: set() for i in tracts.index}
for i, geom in tracts.geometry.items():
    for j in sindex.query(geom):
        if j <= i:
            continue
        shared_m = geom.boundary.intersection(tracts.geometry.iloc[j].boundary).length
        if shared_m > 1.0:
            adjacency[i].add(j)
            adjacency[j].add(i)

unseen = set(tracts.index[tracts["is_candidate"]])
components = []
while unseen:
    stack = [unseen.pop()]
    component = []
    while stack:
        i = stack.pop()
        component.append(i)
        neighbors = adjacency[i] & unseen
        unseen.difference_update(neighbors)
        stack.extend(neighbors)
    if len(component) >= MIN_TRACTS_PER_CLUSTER:
        components.append(component)

# Stable IDs: descending total estimated population, then GEOID list.
components.sort(key=lambda c: (-tracts.loc[c, "total_population_est"].sum(),
                              min(tracts.loc[c, "GEOID"])))
selected = []
summary = []
for cluster_id, idx in enumerate(components, start=1):
    part = tracts.loc[idx].copy()
    part["cluster_id"] = cluster_id
    part["poverty_cutoff"] = poverty_cutoff
    part["distance_cutoff_km"] = MAX_HOSPITAL_DISTANCE_KM
    selected.append(part)
    union = part.geometry.union_all()
    union_wgs = gpd.GeoSeries([union], crs=PROJECTED_CRS).to_crs("EPSG:4326").iloc[0]
    bounds = union_wgs.bounds
    pop = float(part["total_population_est"].sum())
    universe = float(part["poverty_universe_est"].sum())
    below = float(part["below_poverty_est"].sum())
    # Projected union centroid gives a compact map location (not a populated-place label).
    center = gpd.GeoSeries([union], crs=PROJECTED_CRS).centroid.to_crs("EPSG:4326").iloc[0]
    summary.append({
        "cluster_id": cluster_id,
        "tract_count": len(part),
        "population_est": int(round(pop)),
        "poverty_universe_est": int(round(universe)),
        "below_poverty_est": int(round(below)),
        "poverty_rate_weighted": below / universe if universe else np.nan,
        "poverty_rate_tract_mean": float(part["poverty_rate"].mean()),
        "nearest_open_hospital_km_mean": float(part["nearest_open_hosp_km"].mean()),
        "nearest_open_hospital_km_min": float(part["nearest_open_hosp_km"].min()),
        "nearest_open_hospital_km_max": float(part["nearest_open_hosp_km"].max()),
        "location_centroid_lon": center.x,
        "location_centroid_lat": center.y,
        "west_lon": bounds[0], "south_lat": bounds[1], "east_lon": bounds[2], "north_lat": bounds[3],
        "tract_geoids": ";".join(sorted(part["GEOID"].astype(str))),
        "tract_names": "; ".join(sorted(part["NAMELSAD"].astype(str))),
        "poverty_rate_cutoff": poverty_cutoff,
        "distance_cutoff_km": MAX_HOSPITAL_DISTANCE_KM,
    })

if selected:
    output = pd.concat(selected, ignore_index=True)
    output = gpd.GeoDataFrame(output, geometry="geometry", crs=PROJECTED_CRS).to_crs("EPSG:4326")
    # Keep useful fields only and ensure portable GeoPackage field names.
    keep = ["cluster_id", "GEOID", "NAMELSAD", "total_population_est", "poverty_universe_est",
            "below_poverty_est", "poverty_rate", "nearest_open_hosp_km", "poverty_cutoff",
            "distance_cutoff_km", "geometry"]
    output[keep].to_file(OUT_GPKG, layer="clusters", driver="GPKG", index=False)
else:
    raise ValueError("No connected groups of at least two qualifying tracts")
pd.DataFrame(summary).to_csv(OUT_CSV, index=False)
print(f"Wrote {OUT_GPKG} ({sum(map(len, components))} tract features) and {OUT_CSV}")
print(f"Pinal tracts={len(tracts)}; AZ OPEN hospital points={len(hosp)}; poverty cutoff={poverty_cutoff:.4f}")
'''
open(ws+'/analysis.py','w').write(script)
print('written',len(script))