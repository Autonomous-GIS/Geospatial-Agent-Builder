"""Nearest recorded OPEN Arizona hospitals to Arizona Census tract internal points.

Distances are WGS84 ellipsoidal geodesics (straight-line), not road travel.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import fiona
from pyproj import Geod

_REQUIRED_HOSPITAL = {"hospital_id", "name", "state", "county", "county_fips", "latitude", "longitude", "type", "status"}
_REQUIRED_TRACT = {"GEOID", "INTPTLAT", "INTPTLON"}
_GEOD = Geod(ellps="WGS84")


def load_tracts(gpkg_path: str | Path) -> pd.DataFrame:
    """Read tract attributes from the first GPKG layer; require Census internal points."""
    with fiona.open(gpkg_path) as src:
        frame = pd.DataFrame([dict(feature["properties"]) for feature in src])
    missing = _REQUIRED_TRACT - set(frame.columns)
    if missing:
        raise ValueError(f"tract data missing required fields: {sorted(missing)}")
    return frame


def _validate_coordinates(lat: np.ndarray, lon: np.ndarray, label: str) -> None:
    if not np.isfinite(lat).all() or not np.isfinite(lon).all():
        raise ValueError(f"{label} coordinates must be finite")
    if ((lat < -90) | (lat > 90) | (lon < -180) | (lon > 180)).any():
        raise ValueError(f"{label} coordinates are outside longitude/latitude ranges")


def nearest_open_hospitals(tracts: pd.DataFrame, hospitals: pd.DataFrame) -> pd.DataFrame:
    """Return one row per tract and its nearest OPEN AZ hospital.

    Inputs need the fields used in ``_REQUIRED_*``. GEOID/hospital_id are
    retained as strings. Exact-distance ties resolve by ascending hospital_id.
    """
    missing_t = _REQUIRED_TRACT - set(tracts.columns)
    missing_h = _REQUIRED_HOSPITAL - set(hospitals.columns)
    if missing_t or missing_h:
        raise ValueError(f"missing fields; tracts={sorted(missing_t)}, hospitals={sorted(missing_h)}")
    t = tracts.copy().reset_index(drop=True)
    h = hospitals.copy()
    if t.empty:
        raise ValueError("tract data is empty")
    if t["GEOID"].isna().any() or t["GEOID"].astype(str).duplicated().any():
        raise ValueError("GEOID values must be present and unique")
    # Restrict the nationwide file to the specified geography and status.
    h["state"] = h["state"].astype("string").str.strip().str.upper()
    h["status"] = h["status"].astype("string").str.strip().str.upper()
    h = h.loc[h["state"].eq("AZ") & h["status"].eq("OPEN")].copy()
    if h.empty:
        raise ValueError("no OPEN Arizona hospitals found")
    if h["hospital_id"].isna().any():
        raise ValueError("Arizona hospital_id values must be present and unique")
    h["hospital_id"] = h["hospital_id"].astype(str)
    if h["hospital_id"].duplicated().any():
        raise ValueError("Arizona hospital_id values must be present and unique")
    # Sorting makes tie handling reproducible across source row ordering.
    h = h.sort_values("hospital_id", kind="stable").reset_index(drop=True)
    try:
        tlat = pd.to_numeric(t["INTPTLAT"], errors="raise").to_numpy(dtype=float)
        tlon = pd.to_numeric(t["INTPTLON"], errors="raise").to_numpy(dtype=float)
        hlat = pd.to_numeric(h["latitude"], errors="raise").to_numpy(dtype=float)
        hlon = pd.to_numeric(h["longitude"], errors="raise").to_numpy(dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("coordinates must be numeric") from exc
    _validate_coordinates(tlat, tlon, "tract")
    _validate_coordinates(hlat, hlon, "hospital")

    ids, names, counties, fips, types = [], [], [], [], []
    distances = np.empty(len(t), dtype=float)
    for i, (lat, lon) in enumerate(zip(tlat, tlon)):
        # Geod.inv accepts arrays and returns exact ellipsoidal inverse-geodesic distances.
        _, _, metres = _GEOD.inv(np.full(len(h), lon), np.full(len(h), lat), hlon, hlat)
        nearest = int(np.argmin(metres))
        facility = h.iloc[nearest]
        ids.append(facility["hospital_id"])
        names.append(facility["name"])
        counties.append(facility["county"])
        fips.append(facility["county_fips"])
        types.append(facility["type"])
        distances[i] = metres[nearest] / 1000.0

    return pd.DataFrame({
        "GEOID": t["GEOID"].astype(str),
        "tract_name": t["NAMELSAD"] if "NAMELSAD" in t else "",
        "tract_latitude": tlat,
        "tract_longitude": tlon,
        "nearest_hospital_id": ids,
        "nearest_hospital_name": names,
        "nearest_hospital_county": counties,
        "nearest_hospital_county_fips": fips,
        "nearest_hospital_type": types,
        "distance_km": distances,
    })


def analyze(tract_path: str | Path, hospital_path: str | Path) -> pd.DataFrame:
    """Read both source files and return the nearest OPEN AZ hospital per tract."""
    return nearest_open_hospitals(load_tracts(tract_path), pd.read_csv(hospital_path, dtype={"hospital_id": "string"}))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tracts", help="Arizona tract GeoPackage")
    parser.add_argument("hospitals", help="hospital CSV")
    parser.add_argument("output", help="output results CSV")
    args = parser.parse_args()
    result = analyze(args.tracts, args.hospitals)
    result.to_csv(args.output, index=False, float_format="%.6f")
    print(f"Wrote {len(result):,} tracts to {args.output}")


if __name__ == "__main__":
    main()
