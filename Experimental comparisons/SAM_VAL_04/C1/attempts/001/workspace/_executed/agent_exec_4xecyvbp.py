import os, pathlib, textwrap
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Compare projected and ellipsoidal nearest-open-hospital distances for Pima tracts.
Inputs are read-only files in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
Distance origin: Census tract internal point (INTPTLAT/INTPTLON).
Candidates: recorded OPEN hospitals in Arizona (not limited to Pima County).
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Transformer, Geod

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
TRACTS = DATA / "tracts_az.gpkg"
HOSPITALS = DATA / "hospitals.csv"
LOCAL_CRS = "EPSG:32612"  # WGS 84 / UTM zone 12N, suitable for Pima County

def main():
    tracts = gpd.read_file(TRACTS)
    if tracts.crs is None:
        raise ValueError("Tract layer has no CRS")
    if tracts.crs.to_epsg() != 4326:
        tracts = tracts.to_crs("EPSG:4326")
    tracts = tracts[(tracts["STATEFP"] == "04") & (tracts["COUNTYFP"] == "019")].copy()
    if tracts.empty:
        raise ValueError("No Pima County tracts found (Arizona FIPS 04019)")
    tracts["tract_lat"] = pd.to_numeric(tracts["INTPTLAT"], errors="coerce")
    tracts["tract_lon"] = pd.to_numeric(tracts["INTPTLON"], errors="coerce")
    tracts = tracts.dropna(subset=["tract_lat", "tract_lon"])

    hospitals = pd.read_csv(HOSPITALS)
    hospitals = hospitals[(hospitals["state"].astype(str).str.upper() == "AZ") &
                          (hospitals["status"].astype(str).str.upper() == "OPEN")].copy()
    hospitals["latitude"] = pd.to_numeric(hospitals["latitude"], errors="coerce")
    hospitals["longitude"] = pd.to_numeric(hospitals["longitude"], errors="coerce")
    hospitals = hospitals.dropna(subset=["latitude", "longitude"])
    hospitals = hospitals[hospitals["latitude"].between(-90,90) & hospitals["longitude"].between(-180,180)]
    if hospitals.empty:
        raise ValueError("No valid recorded OPEN Arizona hospitals")

    lon = tracts["tract_lon"].to_numpy(float)
    lat = tracts["tract_lat"].to_numpy(float)
    hlon = hospitals["longitude"].to_numpy(float)
    hlat = hospitals["latitude"].to_numpy(float)

    # Planar Euclidean distances in projected metres; transform coordinates, do not relabel.
    transformer = Transformer.from_crs("EPSG:4326", LOCAL_CRS, always_xy=True)
    tx, ty = transformer.transform(lon, lat)
    hx, hy = transformer.transform(hlon, hlat)
    planar_m = np.hypot(np.asarray(tx)[:, None] - np.asarray(hx)[None, :],
                        np.asarray(ty)[:, None] - np.asarray(hy)[None, :])
    planar_idx = planar_m.argmin(axis=1)
    planar_nearest_m = planar_m[np.arange(len(tracts)), planar_idx]

    # WGS84 ellipsoidal inverse geodesic, vectorized over all tract-hospital pairs.
    geod = Geod(ellps="WGS84")
    _, _, geodesic_m = geod.inv(lon[:, None], lat[:, None], hlon[None, :], hlat[None, :])
    geodesic_m = np.asarray(geodesic_m)
    geodesic_idx = geodesic_m.argmin(axis=1)
    geodesic_nearest_m = geodesic_m[np.arange(len(tracts)), geodesic_idx]

    # Distances to each method's selected hospital; positive delta means geodesic longer.
    same = planar_idx == geodesic_idx
    rows = []
    hrecords = hospitals.reset_index(drop=True)
    for i, (_, tract) in enumerate(tracts.iterrows()):
        pi, gi = int(planar_idx[i]), int(geodesic_idx[i])
        p, g = hrecords.iloc[pi], hrecords.iloc[gi]
        rows.append({
            "GEOID": tract["GEOID"], "tract_name": tract["NAMELSAD"],
            "tract_lat": lat[i], "tract_lon": lon[i],
            "projected_crs": LOCAL_CRS,
            "projected_nearest_hospital_id": p["hospital_id"],
            "projected_nearest_hospital_name": p["name"],
            "projected_nearest_hospital_county": p["county"],
            "projected_distance_km": planar_nearest_m[i] / 1000,
            "geodesic_nearest_hospital_id": g["hospital_id"],
            "geodesic_nearest_hospital_name": g["name"],
            "geodesic_nearest_hospital_county": g["county"],
            "geodesic_distance_km": geodesic_nearest_m[i] / 1000,
            "same_nearest_hospital": bool(same[i]),
            "distance_difference_geodesic_minus_projected_km": (geodesic_nearest_m[i] - planar_nearest_m[i]) / 1000,
            "distance_difference_pct_of_projected": ((geodesic_nearest_m[i] / planar_nearest_m[i] - 1) * 100) if planar_nearest_m[i] else 0.0,
        })
    result = pd.DataFrame(rows).sort_values("GEOID")
    OUT.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

    delta = result["distance_difference_geodesic_minus_projected_km"].abs()
    pct = result["distance_difference_pct_of_projected"].abs()
    summary = {
        "tract_count": len(result), "open_az_hospital_count": len(hospitals),
        "same_nearest_count": int(result["same_nearest_hospital"].sum()),
        "different_nearest_count": int((~result["same_nearest_hospital"]).sum()),
        "same_nearest_pct": 100 * float(result["same_nearest_hospital"].mean()),
        "median_abs_distance_difference_km": float(delta.median()),
        "p95_abs_distance_difference_km": float(delta.quantile(.95)),
        "max_abs_distance_difference_km": float(delta.max()),
        "median_abs_distance_difference_pct": float(pct.median()),
        "max_abs_distance_difference_pct": float(pct.max()),
        "max_projected_distance_km": float(result["projected_distance_km"].max()),
        "max_geodesic_distance_km": float(result["geodesic_distance_km"].max()),
    }
    # Save machine-readable summary only for authoring/validating the decision note.
    pd.Series(summary).to_json(OUT / "_summary.json", indent=2)
    print(pd.Series(summary).to_string())

if __name__ == "__main__":
    main()
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py')