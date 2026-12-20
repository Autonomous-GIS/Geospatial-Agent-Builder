import os,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
analysis='''"""Nearest recorded OPEN hospital for each tract representative point.

Distances are WGS84 ellipsoidal geodesics (km), from Census INTPT coordinates
(GEOID, INTPTLAT, INTPTLON) to recorded hospital coordinates. All OPEN rows are
eligible; facilities are not clipped by state/county. This is point-to-point
straight-line proximity, not road travel time/distance.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import numpy as np
import pandas as pd
from pyproj import Geod

GEOD = Geod(ellps="WGS84")


def nearest_open_hospitals(tracts: pd.DataFrame, hospitals: pd.DataFrame,
                           tie_tolerance_km: float = 0.001) -> pd.DataFrame:
    """Return one nearest OPEN facility per tract and inspectable near-tie fields.

    Distances within ``tie_tolerance_km`` of the minimum are counted as
    ambiguous alternatives, but the mathematically shortest point is retained
    as winner. Exact ties are resolved reproducibly by ascending string ID.
    Empty eligible inventory returns null nearest fields rather than failing.
    """
    required_t = {"GEOID", "INTPTLAT", "INTPTLON"}
    required_h = {"hospital_id", "name", "state", "latitude", "longitude", "status"}
    if missing := required_t - set(tracts.columns):
        raise ValueError(f"tracts missing columns: {sorted(missing)}")
    if missing := required_h - set(hospitals.columns):
        raise ValueError(f"hospitals missing columns: {sorted(missing)}")
    if not np.isfinite(tie_tolerance_km) or tie_tolerance_km < 0:
        raise ValueError("tie_tolerance_km must be finite and nonnegative")
    t = tracts.copy().reset_index(drop=True)
    if t.GEOID.isna().any() or t.GEOID.astype(str).duplicated().any():
        raise ValueError("GEOID must be non-null and unique")
    tlat = pd.to_numeric(t.INTPTLAT, errors="coerce").to_numpy(float)
    tlon = pd.to_numeric(t.INTPTLON, errors="coerce").to_numpy(float)
    _validate_coordinates(tlat, tlon, "tract INTPT")

    open_mask = hospitals.status.fillna("").astype(str).str.strip().str.upper().eq("OPEN")
    h = hospitals.loc[open_mask].copy()
    if h.hospital_id.isna().any() or h.hospital_id.astype(str).duplicated().any():
        raise ValueError("OPEN hospital_id values must be non-null and unique")
    h["latitude"] = pd.to_numeric(h.latitude, errors="coerce")
    h["longitude"] = pd.to_numeric(h.longitude, errors="coerce")
    hlat = h.latitude.to_numpy(float)
    hlon = h.longitude.to_numpy(float)
    _validate_coordinates(hlat, hlon, "OPEN hospital")
    # Input row order cannot decide ties: use a stable, explicit ID ordering.
    h["_id_sort"] = h.hospital_id.astype(str)
    h = h.sort_values("_id_sort", kind="mergesort").reset_index(drop=True)
    hlat = h.latitude.to_numpy(float)
    hlon = h.longitude.to_numpy(float)

    records = []
    for i, tract in t.iterrows():
        rec = {"GEOID": str(tract.GEOID)}
        if h.empty:
            rec.update(nearest_hospital_id=pd.NA, nearest_hospital_name=pd.NA,
                       nearest_hospital_state=pd.NA, nearest_distance_km=np.nan,
                       runner_up_hospital_id=pd.NA, runner_up_distance_km=np.nan,
                       nearest_tie_count_1m=0, runner_up_margin_km=np.nan)
        else:
            _, _, meters = GEOD.inv(np.full(len(h), tlon[i]), np.full(len(h), tlat[i]), hlon, hlat)
            distances = np.asarray(meters, dtype=float) / 1000.0
            order = np.argsort(distances, kind="stable")
            best = int(order[0])
            d1 = float(distances[best])
            tied = int(np.count_nonzero(distances <= d1 + tie_tolerance_km + 1e-12))
            second = int(order[1]) if len(order) > 1 else None
            rec.update(
                nearest_hospital_id=h.iloc[best].hospital_id,
                nearest_hospital_name=h.iloc[best]["name"],
                nearest_hospital_state=h.iloc[best].state,
                nearest_distance_km=d1,
                runner_up_hospital_id=h.iloc[second].hospital_id if second is not None else pd.NA,
                runner_up_distance_km=float(distances[second]) if second is not None else np.nan,
                nearest_tie_count_1m=tied,
                runner_up_margin_km=float(distances[second] - d1) if second is not None else np.nan)
        records.append(rec)
    return pd.DataFrame.from_records(records)


def _validate_coordinates(lat: np.ndarray, lon: np.ndarray, label: str) -> None:
    if not (np.isfinite(lat).all() and np.isfinite(lon).all()):
        raise ValueError(f"{label} coordinates must be finite")
    if ((lat < -90) | (lat > 90) | (lon < -180) | (lon > 180)).any():
        raise ValueError(f"{label} coordinates outside longitude/latitude ranges")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR", "Data"))
    parser.add_argument("--output", default=os.environ.get("AGENT_WORKSPACE", "."))
    args = parser.parse_args()
    data_dir, output_dir = Path(args.data_dir), Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    # Read only needed tract attributes (GPKG remains read-only).
    import geopandas as gpd
    tracts = gpd.read_file(data_dir / "tracts_az.gpkg")
    hospitals = pd.read_csv(data_dir / "hospitals.csv")
    result = nearest_open_hospitals(tracts, hospitals)
    result.to_csv(output_dir / "results.csv", index=False)
    print(f"Wrote {len(result):,} tract results; OPEN inventory: "
          f"{hospitals.status.fillna('').astype(str).str.strip().str.upper().eq('OPEN').sum():,}")


if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(analysis)
