import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare geodesic nearest recorded OPEN hospitals for Centre County PA tracts.

Inputs (read-only): hospitals.csv, tracts_pa.gpkg in AGENT_DATA_DIR.
Outputs: results.csv and decision_note.md in AGENT_WORKSPACE.
Distances are WGS84 ellipsoidal straight-line km from Census tract internal points,
not road distance or travel time. Every recorded OPEN PA facility type is included.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

hospitals = pd.read_csv(DATA / "hospitals.csv")
tracts = gpd.read_file(DATA / "tracts_pa.gpkg")

# Keep the specified recorded OPEN Pennsylvania rows; no facility-type filtering.
hospitals["status_norm"] = hospitals["status"].astype(str).str.strip().str.upper()
hospitals["state_norm"] = hospitals["state"].astype(str).str.strip().str.upper()
hospitals["county_fips_num"] = pd.to_numeric(hospitals["county_fips"], errors="coerce")
open_pa = hospitals.loc[
    hospitals.state_norm.eq("PA") & hospitals.status_norm.eq("OPEN")
].copy()
open_pa["latitude"] = pd.to_numeric(open_pa["latitude"], errors="coerce")
open_pa["longitude"] = pd.to_numeric(open_pa["longitude"], errors="coerce")
open_pa = open_pa.dropna(subset=["latitude", "longitude", "hospital_id"])
open_pa = open_pa.loc[open_pa.latitude.between(-90, 90) & open_pa.longitude.between(-180, 180)]

# Tract Census internal points are used consistently as tract representatives.
tracts["STATEFP"] = tracts["STATEFP"].astype(str).str.zfill(2)
tracts["COUNTYFP"] = tracts["COUNTYFP"].astype(str).str.zfill(3)
centre = tracts.loc[tracts.STATEFP.eq("42") & tracts.COUNTYFP.eq("027")].copy()
centre = centre.sort_values("GEOID").reset_index(drop=True)
if centre.empty:
    raise ValueError("No Centre County (FIPS 42027) tracts found.")
if open_pa.empty:
    raise ValueError("No recorded OPEN PA hospitals with valid coordinates.")
inside = open_pa.loc[open_pa.county_fips_num.eq(42027)].copy()
if inside.empty:
    raise ValueError("No recorded OPEN PA hospitals with county FIPS 42027.")

lat = pd.to_numeric(centre["INTPTLAT"].astype(str).str.replace("+", "", regex=False), errors="coerce").to_numpy()
lon = pd.to_numeric(centre["INTPTLON"].astype(str).str.replace("+", "", regex=False), errors="coerce").to_numpy()
if not (np.isfinite(lat).all() and np.isfinite(lon).all()):
    raise ValueError("Missing/invalid tract internal-point coordinates.")
geod = Geod(ellps="WGS84")

def nearest(candidates):
    # Hospital-ID order gives deterministic choice in exact ties.
    candidates = candidates.sort_values("hospital_id").reset_index(drop=True)
    x1, y1, x2, y2 = np.broadcast_arrays(
        lon[:, None], lat[:, None],
        candidates.longitude.to_numpy()[None, :],
        candidates.latitude.to_numpy()[None, :],
    )
    _, _, metres = geod.inv(x1, y1, x2, y2)
    metres = np.asarray(metres).reshape(len(centre), len(candidates))
    idx = metres.argmin(axis=1)
    return metres[np.arange(len(centre)), idx] / 1000.0, candidates.iloc[idx].reset_index(drop=True)

d_inside, h_inside = nearest(inside)
d_pa, h_pa = nearest(open_pa)

result = pd.DataFrame({
    "GEOID": centre.GEOID.astype(str),
    "tract_internal_lat": lat,
    "tract_internal_lon": lon,
    "open_pa_records_in_centre_county": len(inside),
    "open_pa_records_statewide": len(open_pa),
    "nearest_inside_county_distance_km": d_inside,
    "nearest_inside_county_hospital_id": h_inside.hospital_id,
    "nearest_inside_county_hospital_name": h_inside.name,
    "nearest_inside_county_hospital_type": h_inside.type,
    "nearest_inside_county_hospital_county": h_inside.county,
    "nearest_statewide_distance_km": d_pa,
    "nearest_statewide_hospital_id": h_pa.hospital_id,
    "nearest_statewide_hospital_name": h_pa.name,
    "nearest_statewide_hospital_type": h_pa.type,
    "nearest_statewide_hospital_county": h_pa.county,
    "distance_reduction_km": d_inside - d_pa,
})
# Rounded values are for presentation only; calculations used full precision.
for col in ("tract_internal_lat", "tract_internal_lon", "nearest_inside_county_distance_km",
            "nearest_statewide_distance_km", "distance_reduction_km"):
    result[col] = result[col].astype(float).round(3)
result.to_csv(OUT / "results.csv", index=False)

changed = result.loc[result.distance_reduction_km > 0.001]
unchanged = len(result) - len(changed)
max_inside_i = result.nearest_inside_county_distance_km.idxmax()
max_state_i = result.nearest_statewide_distance_km.idxmax()
inside_max = result.loc[max_inside_i]
state_max = result.loc[max_state_i]
outside_counties = changed.nearest_statewide_hospital_county.value_counts().to_dict()
county_types = inside.type.fillna("UNKNOWN").value_counts().to_dict()
county_type_text = ", ".join(f"{k}: {v}" for k, v in sorted(county_types.items()))
outside_text = ", ".join(f"{k}: {v}" for k, v in sorted(outside_counties.items())) or "none"

note = f"""# Decision note: Centre County nearest-hospital distances

**Finding.** The longest distances are mostly a facility-coverage/definition effect, not a calculation error. The source records contain {len(inside)} OPEN hospital entries in Centre County versus {len(open_pa)} OPEN entries statewide in Pennsylvania. Centre County's three entries span types ({county_type_text}); the calculation includes all recorded OPEN types, without treating them as clinically interchangeable.

**Comparison.** Distances are WGS84 ellipsoidal straight-line kilometres from each tract's Census internal point. Comparing only Centre County facilities with all recorded OPEN PA facilities leaves the nearest record unchanged in {unchanged} of {len(result)} tracts. In {len(changed)} tracts an out-of-county facility is closer (nearest records in {outside_text}). The median is {result.nearest_inside_county_distance_km.median():.2f} km under both candidate sets; the mean falls from {result.nearest_inside_county_distance_km.mean():.2f} to {result.nearest_statewide_distance_km.mean():.2f} km.

**Why a long value remains.** Tract {inside_max.GEOID} is {inside_max.nearest_inside_county_distance_km:.2f} km from its nearest Centre County record, but a Clinton County OPEN general acute care record reduces it to {inside_max.nearest_statewide_distance_km:.2f} km. The largest statewide nearest distance is still {state_max.nearest_statewide_distance_km:.2f} km (tract {state_max.GEOID}); its nearest recorded facility is in Centre County and is classified {state_max.nearest_statewide_hospital_type}. Sparse in-county records and facility type thus explain why some distances remain large, even after the statewide comparison.

**Interpretation/limits.** These are proximity distances, not driving distances, travel times, or measures of service availability. Tract internal points do not represent every resident. The hospital file's OPEN status and coordinates are taken as recorded; the comparison cannot establish completeness, clinical suitability, capacity, or actual access. Validate facility inclusion and use a routed network/service-specific filter before interpreting these as access.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")

# Basic reproducibility and logical checks.
assert result.GEOID.is_unique and len(result) == len(centre)
assert (result.nearest_statewide_distance_km <= result.nearest_inside_county_distance_km + 0.002).all()
print(f"Wrote {len(result)} tract rows; {len(inside)} Centre County and {len(open_pa)} statewide OPEN PA records.")
print(f"Outside-county nearest: {len(changed)} tracts; output directory: {OUT}")
'''
open(ws+'/analysis.py','w').write(script)
print(ws)