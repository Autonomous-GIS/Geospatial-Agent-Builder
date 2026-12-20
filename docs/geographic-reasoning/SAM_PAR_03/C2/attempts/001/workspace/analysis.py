#!/usr/bin/env python3
"""Count recorded OPEN hospitals within 5 km and 10 km of Pinal County tract locations.

Inputs: tracts_az.gpkg (layer tracts), hospitals.csv in --data-dir or AGENT_DATA_DIR.
Outputs: results.csv in --output-dir or AGENT_WORKSPACE.
Distances are WGS84 ellipsoidal inverse-geodesic distances in metres. Hospital
latitude/longitude values are treated as WGS84; the CSV does not specify a datum.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod
PINAL_STATEFP, PINAL_COUNTYFP = "04", "021"


def toy_checks() -> None:
    """Hand-check inclusive radius counting, zero distance, ties, and no-match."""
    origins = np.array([[0.0, 0.0], [20_000.0, 0.0]])
    hospitals = np.array([[0.0, 0.0], [3_000.0, 4_000.0], [-3_000.0, 4_000.0], [6_000.0, 8_000.0]])
    d = np.hypot(origins[:, None, 0] - hospitals[None, :, 0],
                 origins[:, None, 1] - hospitals[None, :, 1])
    c5, c10 = (d <= 5000).sum(axis=1), (d <= 10000).sum(axis=1)
    # Same synthetic geometry expressed in metres: points at 3-4-5 and 6-8-10 km.
    assert d[0, 0] == 0 and d[0, 1] == d[0, 2] == 5_000 and d[0, 3] == 10_000
    assert c5.tolist() == [3, 0] and c10.tolist() == [4, 0]
    assert np.all(c10 >= c5)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR"))
    parser.add_argument("--output-dir", default=os.environ.get("AGENT_WORKSPACE", str(Path(__file__).resolve().parent)))
    args = parser.parse_args()
    if not args.data_dir:
        parser.error("supply --data-dir or set AGENT_DATA_DIR")
    data_dir, output_dir = Path(args.data_dir), Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    toy_checks()

    tracts = gpd.read_file(data_dir / "tracts_az.gpkg", layer="tracts")
    hospitals = pd.read_csv(data_dir / "hospitals.csv")
    required_t = {"STATEFP", "COUNTYFP", "GEOID", "NAMELSAD", "INTPTLAT", "INTPTLON", "geometry"}
    required_h = {"hospital_id", "status", "latitude", "longitude"}
    if not required_t.issubset(tracts.columns) or not required_h.issubset(hospitals.columns):
        raise ValueError("Required input fields are missing")
    if tracts.crs is None:
        raise ValueError("Tract source CRS is unknown; refusing to infer it")
    if tracts["GEOID"].isna().any() or tracts["GEOID"].duplicated().any():
        raise ValueError("Tract GEOIDs must be present and unique")
    if hospitals["hospital_id"].isna().any() or hospitals["hospital_id"].duplicated().any():
        raise ValueError("Hospital IDs must be present and unique; deduplicate with a documented rule")
    if tracts.geometry.isna().any() or tracts.geometry.is_empty.any() or not tracts.geometry.is_valid.all():
        raise ValueError("Tract polygon geometry has null, empty, or invalid records")

    # Pinal County is Arizona FIPS 04021. Census INTPTLAT/LON are tract interior points,
    # used as the tract-location representation; polygons are not centroided.
    pinal = tracts.loc[
        (tracts["STATEFP"].astype(str) == PINAL_STATEFP) &
        (tracts["COUNTYFP"].astype(str) == PINAL_COUNTYFP)
    ].copy()
    if pinal.empty:
        raise ValueError("No Arizona Pinal County tracts (STATEFP 04, COUNTYFP 021) found")
    lat = pd.to_numeric(pinal["INTPTLAT"], errors="coerce")
    lon = pd.to_numeric(pinal["INTPTLON"], errors="coerce")
    if lat.isna().any() or lon.isna().any() or not lat.between(-90, 90).all() or not lon.between(-180, 180).all():
        raise ValueError("Invalid Census tract internal-point coordinates")
    # Use every recorded OPEN hospital in the provided multi-state inventory.
    # Geodesic distance avoids a single-zone planar projection across a national extent;
    # no out-of-Arizona hospital is within 10 km in this dataset.
    opened = hospitals.loc[hospitals["status"].eq("OPEN")].copy()
    if opened[["latitude", "longitude"]].isna().any().any():
        raise ValueError("OPEN hospitals with missing coordinates cannot be counted reliably")
    if not opened["latitude"].between(-90, 90).all() or not opened["longitude"].between(-180, 180).all():
        raise ValueError("OPEN hospital coordinates out of valid bounds")

    # Explicit all-pairs geodesic calculation; small matrix (95 x about 1,600).
    origin_lat = lat.to_numpy(dtype=float)
    origin_lon = lon.to_numpy(dtype=float)
    hospital_lat = opened["latitude"].to_numpy(dtype=float)
    hospital_lon = opened["longitude"].to_numpy(dtype=float)
    shape = (len(origin_lat), len(hospital_lat))
    lon1 = np.broadcast_to(origin_lon[:, None], shape)
    lat1 = np.broadcast_to(origin_lat[:, None], shape)
    lon2 = np.broadcast_to(hospital_lon[None, :], shape)
    lat2 = np.broadcast_to(hospital_lat[None, :], shape)
    _, _, distances_m = Geod(ellps="WGS84").inv(lon1, lat1, lon2, lat2)
    count5 = (distances_m <= 5_000).sum(axis=1).astype(int)
    count10 = (distances_m <= 10_000).sum(axis=1).astype(int)
    if np.any(count10 < count5):
        raise AssertionError("Nested radius counts should be nondecreasing")

    # Also retain the actual unique hospital IDs counted at each radius for auditability.
    ids = opened["hospital_id"].to_numpy()
    ids5 = [";".join(map(str, ids[row <= 5_000])) for row in distances_m]
    ids10 = [";".join(map(str, ids[row <= 10_000])) for row in distances_m]
    result = pinal[["GEOID", "NAMELSAD"]].copy().reset_index(drop=True)
    result.insert(0, "county_fips", "04021")
    result["tract_location_latitude"] = lat.to_numpy()
    result["tract_location_longitude"] = lon.to_numpy()
    result["open_hospitals_within_5km"] = count5
    result["open_hospitals_within_10km"] = count10
    result["increase_10km_minus_5km"] = count10 - count5
    result["zero_to_positive_5km_to_10km"] = (count5 == 0) & (count10 > 0)
    result["hospital_ids_within_5km"] = ids5
    result["hospital_ids_within_10km"] = ids10
    result = result.sort_values("GEOID", kind="stable").reset_index(drop=True)
    if len(result) != len(pinal) or result["GEOID"].duplicated().any():
        raise AssertionError("Output grain/cardinality does not reconcile to Pinal tracts")
    out = output_dir / "results.csv"
    result.to_csv(out, index=False)
    print(f"Wrote {out}; tracts={len(result)}, OPEN hospitals={len(opened)}, "
          f"tract-level count sums 5km={int(count5.sum())}, 10km={int(count10.sum())}, "
          f"zero-to-positive={int(result['zero_to_positive_5km_to_10km'].sum())}")

if __name__ == "__main__":
    main()
