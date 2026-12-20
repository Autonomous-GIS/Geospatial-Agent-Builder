import os, pathlib
W=os.environ['AGENT_WORKSPACE']
script='''#!/usr/bin/env python3
"""Compare 5 km and 10 km straight-line hospital-proximity classes for Centre County, PA."""
from pathlib import Path
import os
import numpy as np
import pandas as pd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
EARTH_RADIUS_KM = 6371.0088

# Census tract internal points are the representative locations; hospital records
# are limited to records located in PA whose recorded status is exactly OPEN.
tracts = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str, "state": str, "county": str})
tracts = tracts[(tracts["state"].str.zfill(2) == "42") & (tracts["county"].str.zfill(3) == "027")].copy()
tracts["GEOID"] = tracts["GEOID"].str.zfill(11)
geo = pd.read_file(DATA / "tracts_pa.gpkg", columns=["GEOID", "INTPTLAT", "INTPTLON"])
geo["GEOID"] = geo["GEOID"].astype(str).str.zfill(11)
tracts = tracts.merge(geo[["GEOID", "INTPTLAT", "INTPTLON"]], on="GEOID", how="left", validate="one_to_one")
if tracts.empty or tracts[["INTPTLAT", "INTPTLON"]].isna().any().any():
    raise ValueError("Centre County tracts missing representative point coordinates")

hospitals = pd.read_csv(DATA / "hospitals.csv")
hospitals = hospitals[(hospitals["state"] == "PA") & (hospitals["status"] == "OPEN")].copy()
hospitals = hospitals.dropna(subset=["latitude", "longitude"])
if hospitals.empty:
    raise ValueError("No OPEN Pennsylvania hospital records")

# Vectorized great-circle (haversine) distances from each tract internal point
# to every included hospital; no road-network/travel-time adjustment.
lat1 = np.radians(tracts["INTPTLAT"].astype(float).to_numpy())[:, None]
lon1 = np.radians(tracts["INTPTLON"].astype(float).to_numpy())[:, None]
lat2 = np.radians(hospitals["latitude"].to_numpy())[None, :]
lon2 = np.radians(hospitals["longitude"].to_numpy())[None, :]
dlat, dlon = lat2 - lat1, lon2 - lon1
a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
dist = 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
nearest_idx = dist.argmin(axis=1)
tracts["nearest_open_hospital_km"] = dist.min(axis=1)
tracts["nearest_hospital_id"] = hospitals.iloc[nearest_idx]["hospital_id"].to_numpy()
tracts["nearest_hospital_name"] = hospitals.iloc[nearest_idx]["name"].to_numpy()
tracts["population"] = pd.to_numeric(tracts["total_population_est"], errors="coerce")
for threshold in (10, 5):
    tracts[f"class_{threshold}km"] = np.where(tracts["nearest_open_hospital_km"] <= threshold, "within_threshold", "beyond_threshold")
tracts["classification_changed"] = tracts["class_10km"] != tracts["class_5km"]
cols = ["GEOID", "NAME", "population", "nearest_open_hospital_km", "nearest_hospital_id", "nearest_hospital_name", "class_10km", "class_5km", "classification_changed"]
result = tracts[cols].sort_values("GEOID")
result.to_csv(OUT / "threshold_check.csv", index=False, float_format="%.3f")

# Compact summary used to construct the decision note and validate output.
print("tracts", len(result), "open_pa_hospitals", len(hospitals))
for threshold in (10, 5):
    inside = result[f"class_{threshold}km"] == "within_threshold"
    outside = ~inside
    print(f"{threshold}km within: tracts={int(inside.sum())}, population={result.loc[inside, 'population'].sum():.0f}; beyond: tracts={int(outside.sum())}, population={result.loc[outside, 'population'].sum():.0f}")
changed = result[result["classification_changed"]]
print("changed", len(changed), "population", changed["population"].sum(), "distance range", changed["nearest_open_hospital_km"].min(), changed["nearest_open_hospital_km"].max())
'''
open(os.path.join(W,'analysis.py'),'w').write(script)
print('wrote',os.path.join(W,'analysis.py'))