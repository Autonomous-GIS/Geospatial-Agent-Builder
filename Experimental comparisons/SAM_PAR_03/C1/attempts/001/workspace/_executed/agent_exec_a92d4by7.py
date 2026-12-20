import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare recorded OPEN-hospital proximity at 5 km and 10 km for Pinal County tracts.

Uses Census tract internal-point coordinates (INTPTLAT/INTPTLON) and planar
straight-line distances after projecting both datasets to UTM zone 12N (EPSG:32612).
All recorded OPEN hospital locations in the supplied CSV are eligible, including
facilities outside Pinal County; counts use unique hospital_id values.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Transformer
from scipy.spatial import cKDTree

DATA_DIR = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT_DIR = Path(os.environ.get("AGENT_WORKSPACE", "."))
TRACT_FILE = DATA_DIR / "tracts_az.gpkg"
HOSPITAL_FILE = DATA_DIR / "hospitals.csv"
OUTPUT_FILE = OUT_DIR / "results.csv"


def main():
    tracts = gpd.read_file(TRACT_FILE, layer="tracts")
    if not {"STATEFP", "COUNTYFP", "GEOID", "INTPTLAT", "INTPTLON"}.issubset(tracts.columns):
        raise ValueError("Tract input is missing required identifier/internal-point fields")
    pinal = tracts.loc[(tracts.STATEFP.astype(str).str.zfill(2) == "04") &
                       (tracts.COUNTYFP.astype(str).str.zfill(3) == "021")].copy()
    if pinal.empty:
        raise ValueError("No Pinal County, Arizona tracts found (FIPS 04021)")
    if pinal.GEOID.isna().any() or pinal.GEOID.duplicated().any():
        raise ValueError("Pinal tract GEOIDs must be present and unique")

    hospitals = pd.read_csv(HOSPITAL_FILE)
    required = {"hospital_id", "status", "latitude", "longitude"}
    if not required.issubset(hospitals.columns):
        raise ValueError("Hospital input is missing required fields")
    hospitals = hospitals.loc[hospitals.status.astype(str).str.upper().eq("OPEN")].copy()
    hospitals["latitude"] = pd.to_numeric(hospitals.latitude, errors="coerce")
    hospitals["longitude"] = pd.to_numeric(hospitals.longitude, errors="coerce")
    hospitals = hospitals.dropna(subset=["hospital_id", "latitude", "longitude"])
    hospitals = hospitals[hospitals.latitude.between(-90, 90) & hospitals.longitude.between(-180, 180)]
    if hospitals.hospital_id.duplicated().any():
        raise ValueError("Duplicate hospital_id among eligible OPEN records; resolve before counting")
    if hospitals.empty:
        raise ValueError("No eligible OPEN hospitals with valid coordinates")

    # Census-provided internal points best represent tract locations for this query.
    lon = pd.to_numeric(pinal.INTPTLON, errors="coerce").to_numpy()
    lat = pd.to_numeric(pinal.INTPTLAT, errors="coerce").to_numpy()
    if not (np.isfinite(lon).all() and np.isfinite(lat).all()):
        raise ValueError("Invalid Census tract internal-point coordinates")
    project = Transformer.from_crs("EPSG:4326", "EPSG:32612", always_xy=True)
    ox, oy = project.transform(lon, lat)
    hx, hy = project.transform(hospitals.longitude.to_numpy(), hospitals.latitude.to_numpy())
    origin_xy = np.column_stack((ox, oy))
    hospital_xy = np.column_stack((hx, hy))
    tree = cKDTree(hospital_xy)
    counts = {}
    for km in (5, 10):
        matches = tree.query_ball_point(origin_xy, r=km * 1000)
        counts[km] = np.asarray([len(m) for m in matches], dtype=np.int64)

    result = pd.DataFrame({
        "GEOID": pinal.GEOID.astype(str).to_numpy(),
        "tract_name": pinal.NAMELSAD.astype(str).to_numpy() if "NAMELSAD" in pinal else pinal.GEOID.astype(str).to_numpy(),
        "open_hospitals_5km": counts[5],
        "open_hospitals_10km": counts[10],
    })
    result["change_5_to_10"] = result.open_hospitals_10km - result.open_hospitals_5km
    result["zero_to_positive"] = (result.open_hospitals_5km.eq(0) & result.open_hospitals_10km.gt(0))
    if (result.open_hospitals_10km < result.open_hospitals_5km).any():
        raise AssertionError("10 km counts cannot be lower than 5 km counts")
    result = result.sort_values("GEOID").reset_index(drop=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT_FILE, index=False)
    print(f"tracts={len(result)}; open_hospital_records={len(hospitals)}")
    print(f"tracts_with_positive_count_5km={int(result.open_hospitals_5km.gt(0).sum())}; "
          f"10km={int(result.open_hospitals_10km.gt(0).sum())}")
    print(f"zero_to_positive={int(result.zero_to_positive.sum())}; "
          f"total_counts_5km={int(result.open_hospitals_5km.sum())}; "
          f"10km={int(result.open_hospitals_10km.sum())}")
    print(f"csv={OUTPUT_FILE}")

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print(os.path.join(w,'analysis.py'))