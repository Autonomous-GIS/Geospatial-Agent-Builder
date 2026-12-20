import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare nearest recorded OPEN hospitals for Centre County, PA tracts.

Distances are great-circle (Haversine) kilometres from Census tract internal
points to hospital coordinates, not road/travel distances. Inputs are read-only.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
COUNTY_GEOID = "42027"
EARTH_RADIUS_KM = 6371.0088


def haversine_matrix(lat1, lon1, lat2, lon2):
    """Return all pairwise great-circle distances in km (vectorized)."""
    lat1, lon1 = np.radians(np.asarray(lat1, dtype=float))[:, None], np.radians(np.asarray(lon1, dtype=float))[:, None]
    lat2, lon2 = np.radians(np.asarray(lat2, dtype=float))[None, :], np.radians(np.asarray(lon2, dtype=float))[None, :]
    a = np.sin((lat2 - lat1) / 2.0) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def main():
    hospitals = pd.read_csv(DATA / "hospitals.csv")
    tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
    counties = gpd.read_file(DATA / "counties.geojson")
    if hospitals[["latitude", "longitude"]].isna().any().any():
        # Missing-coordinate hospitals cannot be assigned a point distance.
        hospitals = hospitals.dropna(subset=["latitude", "longitude"])

    centre_rows = counties[counties["GEOID"].astype(str).str.zfill(5) == COUNTY_GEOID]
    if len(centre_rows) != 1:
        raise ValueError(f"Expected one Centre County polygon; found {len(centre_rows)}")
    centre = centre_rows.geometry.iloc[0]

    # Tracts are selected by Census state/county FIPS; tract internal points
    # are supplied in the source, avoiding geometry-centroid edge effects.
    ct = tracts[(tracts["STATEFP"].astype(str).str.zfill(2) == "42") &
                (tracts["COUNTYFP"].astype(str).str.zfill(3) == "027")].copy()
    ct = ct.sort_values("GEOID").reset_index(drop=True)
    if ct.empty:
        raise ValueError("No Centre County tracts found")

    pa_open = hospitals[(hospitals["state"] == "PA") &
                        (hospitals["status"] == "OPEN")].copy().reset_index(drop=True)
    if pa_open.empty:
        raise ValueError("No recorded OPEN Pennsylvania hospitals found")
    hospital_points = gpd.GeoSeries(
        gpd.points_from_xy(pa_open["longitude"], pa_open["latitude"]), crs="EPSG:4326"
    )
    # Geometric membership, not just the hospital county text/FIPS, defines
    # the inside-county comparison set. covers() includes boundary points.
    inside_mask = hospital_points.apply(centre.covers).to_numpy()
    inside = pa_open.loc[inside_mask].reset_index(drop=True)
    if inside.empty:
        raise ValueError("No recorded OPEN hospital points inside Centre County")

    def nearest(records):
        distances = haversine_matrix(ct["INTPTLAT"], ct["INTPTLON"],
                                     records["latitude"], records["longitude"])
        indexes = distances.argmin(axis=1)
        return distances[np.arange(len(indexes)), indexes], indexes

    d_inside, ix_inside = nearest(inside)
    d_pa, ix_pa = nearest(pa_open)
    result = pd.DataFrame({
        "tract_geoid": ct["GEOID"].astype(str),
        "tract_name": ct["NAMELSAD"],
        "tract_internal_point_lat": pd.to_numeric(ct["INTPTLAT"]),
        "tract_internal_point_lon": pd.to_numeric(ct["INTPTLON"]),
    })

    def add_nearest(prefix, records, distances, indexes):
        nearest_records = records.iloc[indexes].reset_index(drop=True)
        result[f"{prefix}_hospital_id"] = nearest_records["hospital_id"].to_numpy()
        result[f"{prefix}_hospital_name"] = nearest_records["name"].to_numpy()
        result[f"{prefix}_hospital_county"] = nearest_records["county"].to_numpy()
        result[f"{prefix}_hospital_type"] = nearest_records["type"].to_numpy()
        result[f"{prefix}_hospital_lat"] = nearest_records["latitude"].to_numpy()
        result[f"{prefix}_hospital_lon"] = nearest_records["longitude"].to_numpy()
        result[f"{prefix}_distance_km"] = distances

    add_nearest("centre_open", inside, d_inside, ix_inside)
    add_nearest("pa_open", pa_open, d_pa, ix_pa)
    result["centre_only_minus_pa_km"] = result["centre_open_distance_km"] - result["pa_open_distance_km"]
    result["pa_nearest_is_outside_centre"] = result["pa_open_hospital_county"] != "Centre"

    # Geographic set inclusion guarantees the statewide nearest cannot be farther.
    if (result["centre_only_minus_pa_km"] < -1e-8).any():
        raise AssertionError("Statewide distance exceeds county-only distance")
    result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
    print(f"Wrote {OUT / 'results.csv'}: {len(result)} tracts; "
          f"{len(inside)} inside-county and {len(pa_open)} statewide OPEN records; "
          f"{int(result['pa_nearest_is_outside_centre'].sum())} outside-county nearests.")


if __name__ == "__main__":
    main()
'''
open(w+'/analysis.py','w').write(script)
print(w+'/analysis.py')