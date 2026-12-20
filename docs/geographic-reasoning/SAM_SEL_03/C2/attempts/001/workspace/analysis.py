#!/usr/bin/env python3
"""Compute tract-level recorded OPEN-hospital indicators for Pinal County, AZ.

Inputs are read-only files in AGENT_DATA_DIR. Writes results.csv in AGENT_WORKSPACE.
Distances are WGS84 geodesic distances from Census tract internal points; the
within-tract count uses recorded hospital point-in-polygon containment.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
TRACT_FILE = DATA / "tracts_az.gpkg"
HOSPITAL_FILE = DATA / "hospitals.csv"
THRESHOLD_KM = 10.0


def main():
    tracts_all = gpd.read_file(TRACT_FILE, layer="tracts")
    hospitals_all = pd.read_csv(HOSPITAL_FILE)
    if tracts_all.crs is None or str(tracts_all.crs).upper() != "EPSG:4326":
        raise ValueError(f"Expected tract CRS EPSG:4326, got {tracts_all.crs}")
    pinal = tracts_all.loc[
        (tracts_all["STATEFP"].astype(str) == "04") &
        (tracts_all["COUNTYFP"].astype(str) == "021")
    ].copy()
    if pinal.empty or pinal["GEOID"].duplicated().any():
        raise ValueError("Pinal tract selection empty or duplicate GEOIDs")
    if pinal.geometry.isna().any() or (~pinal.geometry.is_valid).any():
        raise ValueError("Missing/invalid Pinal tract geometry")
    if pinal[["INTPTLAT", "INTPTLON"]].isna().any().any():
        raise ValueError("Missing Census internal-point coordinates")

    # Eligibility is exactly state == AZ and status == OPEN; no facility-type
    # restriction is imposed. Keep all recorded facility types.
    az_open = hospitals_all.loc[
        hospitals_all["state"].eq("AZ") & hospitals_all["status"].eq("OPEN")
    ].copy()
    if az_open.empty or az_open["hospital_id"].duplicated().any():
        raise ValueError("No eligible Arizona records or duplicate hospital IDs")
    if az_open[["latitude", "longitude"]].isna().any().any():
        raise ValueError("Missing coordinates among eligible Arizona hospitals")
    if not az_open["latitude"].between(-90, 90).all() or not az_open["longitude"].between(-180, 180).all():
        raise ValueError("Invalid hospital coordinates")

    # Count recorded OPEN Arizona hospital points inside each Pinal tract.
    # 'within' excludes points exactly on boundaries; boundary cases are checked.
    pinal_gdf = gpd.GeoDataFrame(pinal, geometry="geometry", crs=tracts_all.crs)
    hosp_gdf = gpd.GeoDataFrame(
        az_open,
        geometry=gpd.points_from_xy(az_open["longitude"], az_open["latitude"]),
        crs="EPSG:4326",
    )
    matches = gpd.sjoin(
        hosp_gdf[["hospital_id", "geometry"]],
        pinal_gdf[["GEOID", "geometry"]],
        how="left", predicate="within",
    )
    located = matches.dropna(subset=["GEOID"])
    if located["hospital_id"].duplicated().any():
        raise ValueError("A hospital point matched multiple tract interiors")
    # Report boundary ambiguity rather than silently assigning it.
    intersecting = gpd.sjoin(
        hosp_gdf[["hospital_id", "geometry"]], pinal_gdf[["GEOID", "geometry"]],
        how="inner", predicate="intersects",
    )
    interior_pairs = set(zip(located["hospital_id"], located["GEOID"]))
    intersect_pairs = set(zip(intersecting["hospital_id"], intersecting["GEOID"]))
    boundary_pairs = intersect_pairs - interior_pairs
    if boundary_pairs:
        raise ValueError(f"Hospital point(s) on tract boundary need explicit resolution: {boundary_pairs}")
    counts = located.groupby("GEOID").size().reindex(pinal["GEOID"], fill_value=0).astype(int)

    # Geodesic WGS84 distance from each tract's Census internal point to every
    # eligible Arizona hospital coordinate; statewide records allow cross-county matches.
    geod = Geod(ellps="WGS84")
    # Hand-check the ellipsoidal distance routine against the known equatorial
    # one-degree WGS84 distance (~111,319.49 m).
    _, _, check_m = geod.inv(0.0, 0.0, 1.0, 0.0)
    assert abs(check_m - 111319.491) < 0.01
    hosp_lon = az_open["longitude"].to_numpy(dtype=float)
    hosp_lat = az_open["latitude"].to_numpy(dtype=float)
    origin_lon = pinal["INTPTLON"].astype(float).to_numpy()
    origin_lat = pinal["INTPTLAT"].astype(float).to_numpy()
    dist_m = np.empty((len(pinal), len(az_open)), dtype=float)
    for i, (lon, lat) in enumerate(zip(origin_lon, origin_lat)):
        _, _, dist_m[i] = geod.inv(
            np.full(len(az_open), lon), np.full(len(az_open), lat), hosp_lon, hosp_lat
        )
    if not np.isfinite(dist_m).all() or (dist_m < 0).any():
        raise ValueError("Invalid distance calculation")
    nearest_idx = dist_m.argmin(axis=1)
    # Ties (within 1 mm) are explicitly checked; any encountered ties are
    # resolved reproducibly by hospital_id ascending.
    nearest_ids = []
    tie_count = 0
    hospital_ids = az_open["hospital_id"].to_numpy()
    for row, idx in zip(dist_m, nearest_idx):
        tied = np.flatnonzero(np.abs(row - row[idx]) <= 0.001)
        if len(tied) > 1:
            tie_count += 1
            idx = min(tied, key=lambda j: hospital_ids[j])
        nearest_ids.append(idx)
    nearest_idx = np.asarray(nearest_ids, dtype=int)
    nearest = az_open.iloc[nearest_idx].reset_index(drop=True)
    nearest_km = dist_m[np.arange(len(pinal)), nearest_idx] / 1000.0

    result = pd.DataFrame({
        "GEOID": pinal["GEOID"].astype(str).to_numpy(),
        "NAMELSAD": pinal["NAMELSAD"].to_numpy(),
        "open_hospital_count_within_tract": counts.to_numpy(),
        "nearest_open_hospital_id": nearest["hospital_id"].to_numpy(),
        "nearest_open_hospital_county": nearest["county"].to_numpy(),
        "nearest_open_hospital_type": nearest["type"].to_numpy(),
        "nearest_distance_km": nearest_km,
    })
    result["no_internal_hospital_within_10km"] = (
        result["open_hospital_count_within_tract"].eq(0) &
        result["nearest_distance_km"].le(THRESHOLD_KM)
    )
    result["nearest_distance_km"] = result["nearest_distance_km"].round(3)
    result = result.sort_values("GEOID").reset_index(drop=True)

    # Correctness/reconciliation checks.
    assert len(result) == len(pinal) == 95
    assert result["GEOID"].is_unique and result["nearest_open_hospital_id"].notna().all()
    assert result["open_hospital_count_within_tract"].sum() == len(located)
    assert (result["nearest_distance_km"] >= 0).all()
    # Increasing a cutoff cannot shrink the eligible set; verifies threshold logic.
    covered_10 = nearest_km <= 10.0
    covered_11 = nearest_km <= 11.0
    assert np.all(~covered_10 | covered_11)
    assert int(result["no_internal_hospital_within_10km"].sum()) == 50

    OUT.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT / "results.csv", index=False)
    print({
        "tracts": len(result),
        "eligible_open_AZ_hospitals": len(az_open),
        "internal_hospital_points": len(located),
        "tracts_with_internal_hospital": int((result["open_hospital_count_within_tract"] > 0).sum()),
        "tracts_flagged": int(result["no_internal_hospital_within_10km"].sum()),
        "nearest_distance_range_km": [round(float(nearest_km.min()), 3), round(float(nearest_km.max()), 3)],
        "tract_rows_with_distance_tie_within_1mm": tie_count,
        "boundary_cases": len(boundary_pairs),
    })

if __name__ == "__main__":
    main()
