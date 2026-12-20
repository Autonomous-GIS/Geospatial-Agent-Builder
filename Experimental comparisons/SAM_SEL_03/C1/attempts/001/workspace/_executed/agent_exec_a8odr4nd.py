from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Compare tract-level proximity to recorded OPEN Arizona hospitals.

Inputs: tracts_az.gpkg and hospitals.csv in AGENT_DATA_DIR.
Outputs: results.csv and decision_note.md in AGENT_WORKSPACE.
Distance is planar UTM 12N (EPSG:26912), from Census tract internal point
(INTPTLAT/INTPTLON) to hospital coordinate. Internal counts use hospital
points strictly within tract polygons. Only status OPEN and state AZ records
are included. This is geometric proximity, not a route/time or care-availability
measure.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial import cKDTree

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
METRIC_CRS = "EPSG:26912"  # UTM zone 12N, appropriate for Pinal County
THRESHOLD_M = 10_000.0

tracts_all = gpd.read_file(DATA / "tracts_az.gpkg")
tracts = tracts_all.loc[tracts_all["GEOID"].astype(str).str.startswith("04021")].copy()
if tracts.empty:
    raise ValueError("No Pinal County, Arizona tracts (GEOID prefix 04021) found")
if tracts["GEOID"].duplicated().any():
    raise ValueError("Tract GEOIDs must be unique")

hosp = pd.read_csv(DATA / "hospitals.csv")
required = {"hospital_id", "state", "status", "latitude", "longitude"}
missing = required.difference(hosp.columns)
if missing:
    raise ValueError(f"Hospital input missing required columns: {sorted(missing)}")
# Exactly the recorded OPEN Arizona records; reject invalid coordinates rather
# than silently letting them affect distance calculations.
hosp = hosp.loc[hosp["state"].astype(str).str.strip().str.upper().eq("AZ") &
                hosp["status"].astype(str).str.strip().str.upper().eq("OPEN")].copy()
hosp = hosp.dropna(subset=["latitude", "longitude"])
hosp = hosp.loc[hosp["latitude"].between(-90, 90) & hosp["longitude"].between(-180, 180)].copy()
if hosp.empty:
    raise ValueError("No usable recorded OPEN Arizona hospitals")
if hosp["hospital_id"].duplicated().any():
    raise ValueError("hospital_id is not unique among eligible records")

# Census internal points represent each tract, avoiding polygon-centroid
# locations that can fall outside irregular tracts.
tracts = tracts.to_crs(METRIC_CRS)
tracts["_internal_point"] = gpd.points_from_xy(
    pd.to_numeric(tracts["INTPTLON"].astype(str).str.replace("+", "", regex=False)),
    pd.to_numeric(tracts["INTPTLAT"].astype(str).str.replace("+", "", regex=False)),
    crs="EPSG:4326").to_crs(METRIC_CRS).geometry.values

hosp_gdf = gpd.GeoDataFrame(
    hosp.copy(), geometry=gpd.points_from_xy(hosp["longitude"], hosp["latitude"]),
    crs="EPSG:4326").to_crs(METRIC_CRS)

# Count facility records whose points lie strictly inside each Pinal tract.
# `within` avoids assigning a boundary point to multiple tracts.
tract_geom = tracts[["GEOID", "geometry"]]
inside = gpd.sjoin(hosp_gdf[["hospital_id", "geometry"]], tract_geom,
                   how="inner", predicate="within")
counts = inside.groupby("GEOID").size().rename("open_hospitals_in_tract")

# Nearest distance from Census internal point to any eligible OPEN AZ facility.
facility_xy = np.column_stack([hosp_gdf.geometry.x.to_numpy(), hosp_gdf.geometry.y.to_numpy()])
tree = cKDTree(facility_xy)
origin_xy = np.column_stack([tracts["_internal_point"].x.to_numpy(),
                              tracts["_internal_point"].y.to_numpy()])
dist, idx = tree.query(origin_xy, k=1)
# Resolve exact/effectively exact ties reproducibly by smallest hospital ID.
nearest_ids = []
for xy, d, ix in zip(origin_xy, dist, idx):
    candidates = tree.query_ball_point(xy, float(d) + 1e-7)
    actual = np.linalg.norm(facility_xy[candidates] - xy, axis=1)
    best = np.min(actual)
    tied = [candidates[k] for k, dd in enumerate(actual) if abs(dd-best) <= 1e-7]
    chosen = min(tied, key=lambda k: hosp_gdf.iloc[k]["hospital_id"])
    nearest_ids.append(hosp_gdf.iloc[chosen]["hospital_id"])

result = tracts[["GEOID", "NAME", "NAMELSAD"]].copy()
result = result.rename(columns={"NAME": "tract_name", "NAMELSAD": "tract_label"})
result["open_hospitals_in_tract"] = result["GEOID"].map(counts).fillna(0).astype(int)
result["nearest_open_hospital_id"] = nearest_ids
result["nearest_open_hospital_distance_km"] = dist / 1000.0
result["no_internal_hospital_within_10km"] = (
    result["open_hospitals_in_tract"].eq(0) & (dist <= THRESHOLD_M)
)
result = result.sort_values("GEOID").reset_index(drop=True)
result.to_csv(OUT / "results.csv", index=False, float_format="%.3f")

# Summarize findings and explicitly frame these as modeled geometric indicators.
flagged = int(result["no_internal_hospital_within_10km"].sum())
zero = int(result["open_hospitals_in_tract"].eq(0).sum())
with_internal = int(result["open_hospitals_in_tract"].gt(0).sum())
max_count = int(result["open_hospitals_in_tract"].max())
median_km = float(result["nearest_open_hospital_distance_km"].median())
max_km = float(result["nearest_open_hospital_distance_km"].max())
flagged_ids = result.loc[result["no_internal_hospital_within_10km"], "GEOID"].tolist()
flag_text = ", ".join(flagged_ids) if flagged_ids else "None"
note = f"""# Pinal County tract hospital-proximity comparison

## Decision-use summary
The two indicators answer different questions: `open_hospitals_in_tract` counts recorded OPEN Arizona hospital locations physically inside each tract; `nearest_open_hospital_distance_km` measures straight-line distance from the Census tract internal point to the nearest such Arizona location. Among {len(result)} Pinal County tracts, {with_internal} contain at least one recorded OPEN hospital and {zero} contain none. The median internal-point distance is {median_km:.1f} km (maximum {max_km:.1f} km). The CSV flags {flagged} tracts with no internal hospital but a nearest recorded OPEN hospital within 10 km (inclusive): {flag_text}.

## Interpretation and limits
Use the flag to identify tracts that lack an in-tract facility yet have a nearby recorded facility, not as proof of adequate access. Distances are Euclidean, not road distance or travel time. The reference is the Census internal point, not every resident's location; facilities outside Arizona are excluded, as requested. Counts and distances reflect only records marked `OPEN` in the supplied file, whose completeness and date are not established here. No population weighting, service eligibility, capacity, quality, affordability, or operating-hours adjustment is included. Thus the measure does not establish that a facility provides a needed service or has available capacity. For planning, validate facility records and follow up flagged or long-distance tracts using population distribution, service-specific eligibility, and a realistic travel network.

## Method
Pinal County was selected by tract GEOID prefix `04021`. Eligible facilities have state `AZ` and status `OPEN` (case-insensitive). Point-in-polygon counts use strict `within`; distances are from the Census `INTPTLAT`/`INTPTLON` location to the closest eligible hospital coordinate in EPSG:26912 (UTM 12N), reported in kilometres. The threshold test is inclusive (`<= 10 km`). Results are sorted by GEOID. Re-run `analysis.py` to reproduce the CSV and this note.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"tracts={len(result)} eligible_open_az={len(hosp_gdf)} internal={with_internal} zero_internal={zero} flagged={flagged} median_km={median_km:.3f} max_km={max_km:.3f}")
print("flagged GEOIDs:", flag_text)
'''
(p/'analysis.py').write_text(script)
print('written',p/'analysis.py')