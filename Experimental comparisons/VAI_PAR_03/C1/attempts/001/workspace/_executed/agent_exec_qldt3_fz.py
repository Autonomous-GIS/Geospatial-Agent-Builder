import os, textwrap
work=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Centre County tract proximity sensitivity to PA OPEN hospitals.

Uses Census tract internal-point coordinates and WGS84 ellipsoidal (geodesic)
nearest distance to any recorded Pennsylvania hospital with status OPEN.
Thresholds are inclusive. Population is the ACS total-population estimate.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parents[1] / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
TRACT_FILE = DATA / "tracts_pa.gpkg"
HOSPITAL_FILE = DATA / "hospitals.csv"
ACS_FILE = DATA / "acs_pa.csv"

# County FIPS 027 within Pennsylvania state FIPS 42.
COUNTY_GEOID_PREFIX = "42027"
THRESHOLDS_KM = (10.0, 5.0)


def main():
    tracts = gpd.read_file(TRACT_FILE, layer="tracts")
    acs = pd.read_csv(ACS_FILE, dtype={"GEOID": str})
    hospitals = pd.read_csv(HOSPITAL_FILE)

    tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
    acs["GEOID"] = acs["GEOID"].astype(str).str.zfill(11)
    centre = tracts.loc[tracts["GEOID"].str.startswith(COUNTY_GEOID_PREFIX)].copy()
    if centre.empty:
        raise ValueError("No Centre County tracts found by GEOID prefix 42027")
    if centre["GEOID"].duplicated().any() or acs["GEOID"].duplicated().any():
        raise ValueError("Duplicate tract GEOIDs prevent unambiguous population join")

    pop = acs[["GEOID", "total_population_est"]].copy()
    centre = centre.merge(pop, on="GEOID", how="left", validate="one_to_one")
    if centre["total_population_est"].isna().any():
        raise ValueError("Missing ACS total population for one or more Centre tracts")

    # Census internal points are representative locations inside their tracts.
    lat = pd.to_numeric(centre["INTPTLAT"], errors="coerce").to_numpy(float)
    lon = pd.to_numeric(centre["INTPTLON"], errors="coerce").to_numpy(float)
    if not (np.isfinite(lat).all() and np.isfinite(lon).all()):
        raise ValueError("Invalid tract internal-point coordinates")

    h = hospitals.loc[
        hospitals["state"].astype(str).str.upper().eq("PA")
        & hospitals["status"].astype(str).str.upper().eq("OPEN")
    ].copy()
    h["latitude"] = pd.to_numeric(h["latitude"], errors="coerce")
    h["longitude"] = pd.to_numeric(h["longitude"], errors="coerce")
    h = h.dropna(subset=["latitude", "longitude"])
    if h.empty:
        raise ValueError("No PA OPEN hospitals with usable coordinates")

    # Vectorized ellipsoidal inverse geodesic distances (WGS84), meters.
    geod = Geod(ellps="WGS84")
    hlat = h["latitude"].to_numpy(float)
    hlon = h["longitude"].to_numpy(float)
    # Pair matrix: each row is one Centre tract, each column one hospital.
    _, _, metres = geod.inv(
        np.broadcast_to(lon[:, None], (len(centre), len(h))),
        np.broadcast_to(lat[:, None], (len(centre), len(h))),
        np.broadcast_to(hlon[None, :], (len(centre), len(h))),
        np.broadcast_to(hlat[None, :], (len(centre), len(h))),
    )
    nearest_idx = np.argmin(metres, axis=1)
    nearest_m = metres[np.arange(len(centre)), nearest_idx]
    nearest = h.iloc[nearest_idx].reset_index(drop=True)

    result = pd.DataFrame({
        "GEOID": centre["GEOID"].to_numpy(),
        "tract_name": centre["NAMELSAD"].to_numpy(),
        "population_est": centre["total_population_est"].to_numpy(),
        "nearest_hospital_id": nearest["hospital_id"].to_numpy(),
        "nearest_hospital_name": nearest["name"].to_numpy(),
        "nearest_distance_km": nearest_m / 1000.0,
    })
    d = result["nearest_distance_km"]
    result["within_10km"] = d.le(10.0)
    result["within_5km"] = d.le(5.0)
    # Explicit transition label for decision transparency.
    result["classification_change"] = np.select(
        [result["within_10km"] & ~result["within_5km"],
         ~result["within_10km"] & result["within_5km"]],
        ["near_at_10km_only", "near_at_5km_only"],
        default="unchanged",
    )
    result["population_change_category"] = result["classification_change"]
    result = result.sort_values("GEOID").reset_index(drop=True)
    result.to_csv(OUT / "threshold_check.csv", index=False, float_format="%.6f")

    # Validation and reproducible summary used in the decision note.
    n = len(result)
    pop_total = result["population_est"].sum()
    near10 = result["within_10km"]
    near5 = result["within_5km"]
    changed = near10 & ~near5
    assert (near5 <= near10).all(), "Threshold monotonicity violated"
    summary = {
        "tracts": n,
        "population": pop_total,
        "hospitals": len(h),
        "near10_tracts": int(near10.sum()),
        "near10_population": result.loc[near10, "population_est"].sum(),
        "near5_tracts": int(near5.sum()),
        "near5_population": result.loc[near5, "population_est"].sum(),
        "reclassified": int(changed.sum()),
        "reclassified_population": result.loc[changed, "population_est"].sum(),
        "not_near_10": int((~near10).sum()),
        "not_near_5": int((~near5).sum()),
        "max_distance_km": d.max(),
    }
    print(summary)

if __name__ == "__main__":
    main()
'''
open(os.path.join(work,'analysis.py'),'w').write(script)
print('wrote',os.path.join(work,'analysis.py'))