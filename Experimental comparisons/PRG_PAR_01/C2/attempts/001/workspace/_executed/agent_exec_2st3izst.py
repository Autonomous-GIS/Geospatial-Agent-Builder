import os, pathlib, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
w.mkdir(parents=True,exist_ok=True)
source = r'''"""Assign census tract internal points to nearest recorded OPEN hospitals.

Distances are WGS84 ellipsoidal point-to-point geodesics, reported in miles.
This is a straight-line proximity measure, not driving time or network access.
"""
from __future__ import annotations

from pathlib import Path
import os
import re
from typing import Iterable, Union

import numpy as np
import pandas as pd
from pyproj import Geod

DEFAULT_THRESHOLDS_MILES = (10.0, 25.0)
_METERS_PER_MILE = 1609.344
_GEOD = Geod(ellps="WGS84")


def _read_tracts(tracts):
    if isinstance(tracts, (str, os.PathLike, Path)):
        import geopandas as gpd
        return gpd.read_file(tracts, layer="tracts" if str(tracts).lower().endswith(".gpkg") else None)
    return tracts.copy()


def _read_hospitals(hospitals):
    if isinstance(hospitals, (str, os.PathLike, Path)):
        return pd.read_csv(hospitals)
    return hospitals.copy()


def _fips_string(values, width):
    # Source FIPS columns are commonly strings, but numeric inputs are accepted too.
    return values.astype("string").str.replace(r"\\.0$", "", regex=True).str.zfill(width)


def _threshold_label(value: float) -> str:
    text = f"{value:g}".replace(".", "p")
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")


def assign_nearest_hospitals(
    tracts,
    hospitals,
    thresholds_miles: Iterable[float] = DEFAULT_THRESHOLDS_MILES,
    *,
    state_fips: str = "53",
    county_fips: str = "033",
) -> pd.DataFrame:
    """Return King County tract records, nearest OPEN hospital, and threshold classes.

    Parameters
    ----------
    tracts : path or GeoDataFrame/DataFrame
        Census tract input. Requires STATEFP, COUNTYFP, GEOID and Census
        internal-point fields INTPTLAT/INTPTLON. The internal point is the
        distance anchor; tract polygon edges are not used.
    hospitals : path or DataFrame
        Hospital input with hospital_id, name, state, county, status, latitude,
        longitude. Every OPEN record in the supplied inventory is eligible,
        regardless of state, so a closer out-of-state recorded hospital may win.
    thresholds_miles : iterable of exactly two positive finite numbers
        Inclusive near cutoffs. Classification columns are named
        ``classification_<threshold>_mi`` and contain NEAR/FAR.
    state_fips, county_fips : str
        Geographic filter; defaults are Washington (53), King County (033).

    Nearest-hospital ties within 1 micrometre are resolved by the numerically
    lowest hospital_id (then source row order); tie count is retained. Invalid
    coordinates fail loudly rather than being silently omitted.
    """
    threshold_values = tuple(float(t) for t in thresholds_miles)
    if len(threshold_values) != 2 or any(not np.isfinite(t) or t <= 0 for t in threshold_values):
        raise ValueError("thresholds_miles must contain exactly two positive finite values")
    if len({_threshold_label(t) for t in threshold_values}) != 2:
        raise ValueError("thresholds produce duplicate output column names")

    tracts_df = _read_tracts(tracts)
    hospitals_df = _read_hospitals(hospitals)
    required_t = {"STATEFP", "COUNTYFP", "GEOID", "INTPTLAT", "INTPTLON"}
    required_h = {"hospital_id", "name", "state", "county", "status", "latitude", "longitude"}
    missing_t = required_t.difference(tracts_df.columns)
    missing_h = required_h.difference(hospitals_df.columns)
    if missing_t or missing_h:
        raise ValueError(f"Missing columns: tracts={sorted(missing_t)}, hospitals={sorted(missing_h)}")

    state = _fips_string(tracts_df["STATEFP"], 2)
    county = _fips_string(tracts_df["COUNTYFP"], 3)
    selected = tracts_df.loc[(state == str(state_fips).zfill(2)) &
                             (county == str(county_fips).zfill(3))].copy()
    if selected.empty:
        raise ValueError(f"No tracts found for state/county FIPS {state_fips}/{county_fips}")
    if selected["GEOID"].astype(str).duplicated().any():
        raise ValueError("Selected tract GEOIDs must be unique")

    status = hospitals_df["status"].astype("string").str.strip().str.upper()
    eligible = hospitals_df.loc[status == "OPEN"].copy()
    if eligible.empty:
        raise ValueError("No OPEN hospitals in supplied inventory")
    if eligible["hospital_id"].isna().any():
        raise ValueError("OPEN hospital records must have hospital_id")
    eligible["_source_order"] = np.arange(len(eligible))

    tract_lat = pd.to_numeric(selected["INTPTLAT"], errors="coerce").to_numpy(dtype=float)
    tract_lon = pd.to_numeric(selected["INTPTLON"], errors="coerce").to_numpy(dtype=float)
    hosp_lat = pd.to_numeric(eligible["latitude"], errors="coerce").to_numpy(dtype=float)
    hosp_lon = pd.to_numeric(eligible["longitude"], errors="coerce").to_numpy(dtype=float)
    if not (np.isfinite(tract_lat).all() and np.isfinite(tract_lon).all()):
        raise ValueError("Selected tracts contain missing/non-numeric internal-point coordinates")
    if not (np.isfinite(hosp_lat).all() and np.isfinite(hosp_lon).all()):
        raise ValueError("OPEN hospital records contain missing/non-numeric coordinates")
    if ((np.abs(tract_lat) > 90).any() or (np.abs(hosp_lat) > 90).any() or
            (np.abs(tract_lon) > 180).any() or (np.abs(hosp_lon) > 180).any()):
        raise ValueError("Coordinates are outside valid longitude/latitude ranges")

    # Exact ellipsoidal distances for each tract's Census internal point to all OPEN records.
    lon1 = np.repeat(tract_lon, len(eligible))
    lat1 = np.repeat(tract_lat, len(eligible))
    lon2 = np.tile(hosp_lon, len(selected))
    lat2 = np.tile(hosp_lat, len(selected))
    _, _, all_dist = _GEOD.inv(lon1, lat1, lon2, lat2)
    dist_mi = np.asarray(all_dist, dtype=float).reshape(len(selected), len(eligible)) / _METERS_PER_MILE

    # Deterministic tie resolution: sort eligible records by numeric/string ID and source order.
    # IDs are kept in source form in output; string sort provides stable behavior across mixed types.
    sort_order = np.lexsort((eligible["_source_order"].to_numpy(),
                             eligible["hospital_id"].astype(str).to_numpy()))
    min_dist = dist_mi.min(axis=1)
    tied = np.isclose(dist_mi, min_dist[:, None], rtol=0.0, atol=1e-6 / _METERS_PER_MILE)
    sorted_tie = tied[:, sort_order]
    chosen_col = sort_order[np.argmax(sorted_tie, axis=1)]
    tie_counts = tied.sum(axis=1)
    chosen_dist = dist_mi[np.arange(len(selected)), chosen_col]
    chosen = eligible.iloc[chosen_col].reset_index(drop=True)

    # Compact, stable handoff schema; original tract geometry is intentionally omitted.
    out = pd.DataFrame({
        "GEOID": selected["GEOID"].astype(str).to_numpy(),
        "tract_name": selected["NAMELSAD"].astype(str).to_numpy() if "NAMELSAD" in selected else "",
        "tract_internal_latitude": tract_lat,
        "tract_internal_longitude": tract_lon,
        "nearest_hospital_id": chosen["hospital_id"].to_numpy(),
        "nearest_hospital_name": chosen["name"].to_numpy(),
        "nearest_hospital_state": chosen["state"].to_numpy(),
        "nearest_hospital_county": chosen["county"].to_numpy(),
        "nearest_hospital_latitude": hosp_lat[chosen_col],
        "nearest_hospital_longitude": hosp_lon[chosen_col],
        "distance_miles": chosen_dist,
        "nearest_tie_count": tie_counts.astype(int),
    })
    for threshold in threshold_values:
        out[f"classification_{_threshold_label(threshold)}_mi"] = np.where(
            chosen_dist <= threshold, "NEAR", "FAR")
    return out.sort_values("GEOID", kind="stable").reset_index(drop=True)


def main() -> None:
    """Create the supplied King County deliverable using documented defaults."""
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", "input"))
    workspace = Path(os.environ.get("AGENT_WORKSPACE", "."))
    result = assign_nearest_hospitals(data_dir / "tracts_wa.gpkg", data_dir / "hospitals.csv")
    result.to_csv(workspace / "king_nearest_hospital.csv", index=False, float_format="%.8f")
    print(f"Wrote {len(result)} King County tracts to {workspace / 'king_nearest_hospital.csv'}")


if __name__ == "__main__":
    main()
'''
(w/'nearest_hospital.py').write_text(source)
print('wrote',w/'nearest_hospital.py')