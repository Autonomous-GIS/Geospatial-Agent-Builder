import os, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
source='''"""Assign King County, WA census tracts to their nearest open hospital.

Distances are great-circle (haversine) distances from the Census tract internal
point (INTPTLAT/INTPTLON) to the hospital coordinates, in miles. The default
near/far cutoffs are 5 and 10 miles; both are configurable.
"""
from __future__ import annotations

from pathlib import Path
from typing import Union

import numpy as np
import pandas as pd

EARTH_RADIUS_MILES = 3958.7613
InputTable = Union[str, Path, pd.DataFrame]


def _read_tracts(tracts: InputTable) -> pd.DataFrame:
    if isinstance(tracts, (str, Path)):
        # Geopandas is required only when a file path is passed.
        import geopandas as gpd
        return gpd.read_file(tracts)
    return tracts.copy()


def _read_hospitals(hospitals: InputTable) -> pd.DataFrame:
    if isinstance(hospitals, (str, Path)):
        return pd.read_csv(hospitals)
    return hospitals.copy()


def _threshold_label(value: float) -> str:
    # Stable, filesystem/column-safe labels: 5, 7_5, etc.
    return f"{value:g}".replace(".", "_")


def assign_nearest_hospitals(
    tracts: InputTable,
    hospitals: InputTable,
    thresholds_miles=(5.0, 10.0),
) -> pd.DataFrame:
    """Return one row per King County tract, with nearest open WA hospital.

    ``tracts`` may be a GeoDataFrame or path to a geospatial file (e.g. GPKG);
    ``hospitals`` may be a DataFrame or CSV path. The inputs are not modified.
    Tracts are selected using Census state/county FIPS 53/033. Hospitals are
    limited to Washington (state ``WA``) and status ``OPEN``. The nearest
    hospital is selected by great-circle distance from each tract's Census
    internal point, rather than from the polygon boundary.

    Exactly two distinct positive cutoffs are required. Each resulting
    ``classification_within_<cutoff>_miles`` column is ``Near`` when distance
    is less than or equal to the cutoff, otherwise ``Far``.
    """
    try:
        thresholds = tuple(float(v) for v in thresholds_miles)
    except (TypeError, ValueError) as exc:
        raise ValueError("thresholds_miles must contain two numeric values") from exc
    if (len(thresholds) != 2 or not all(np.isfinite(thresholds))
            or any(v <= 0 for v in thresholds) or thresholds[0] == thresholds[1]):
        raise ValueError("thresholds_miles must be two distinct, finite positive values")

    tr = _read_tracts(tracts)
    ho = _read_hospitals(hospitals)
    tract_required = {"STATEFP", "COUNTYFP", "GEOID", "INTPTLAT", "INTPTLON"}
    hospital_required = {"state", "status", "latitude", "longitude", "hospital_id", "name"}
    missing_t = tract_required.difference(tr.columns)
    missing_h = hospital_required.difference(ho.columns)
    if missing_t:
        raise ValueError(f"tract input is missing required columns: {sorted(missing_t)}")
    if missing_h:
        raise ValueError(f"hospital input is missing required columns: {sorted(missing_h)}")

    # String conversion handles both zero-padded text and integer-coded input.
    king = tr[tr["STATEFP"].astype(str).str.zfill(2).eq("53")
              & tr["COUNTYFP"].astype(str).str.zfill(3).eq("033")].copy()
    if king.empty:
        raise ValueError("no King County, Washington tracts found (FIPS 53/033)")
    open_wa = ho[ho["state"].astype(str).str.strip().str.upper().eq("WA")
                 & ho["status"].astype(str).str.strip().str.upper().eq("OPEN")].copy()
    if open_wa.empty:
        raise ValueError("no recorded OPEN Washington hospitals found")

    tlat = pd.to_numeric(king["INTPTLAT"], errors="coerce").to_numpy(dtype=float)
    tlon = pd.to_numeric(king["INTPTLON"], errors="coerce").to_numpy(dtype=float)
    hlat = pd.to_numeric(open_wa["latitude"], errors="coerce").to_numpy(dtype=float)
    hlon = pd.to_numeric(open_wa["longitude"], errors="coerce").to_numpy(dtype=float)
    if (not np.isfinite(tlat).all() or not np.isfinite(tlon).all()
            or not np.isfinite(hlat).all() or not np.isfinite(hlon).all()):
        raise ValueError("tract/hospital coordinates must all be finite numeric values")
    if ((np.abs(tlat) > 90).any() or (np.abs(hlat) > 90).any()
            or (np.abs(tlon) > 180).any() or (np.abs(hlon) > 180).any()):
        raise ValueError("latitude/longitude coordinates are out of range")

    # Pairwise vectorized haversine distances (tract rows x open hospital columns).
    lat1, lat2 = np.radians(tlat)[:, None], np.radians(hlat)[None, :]
    dlat = lat2 - lat1
    dlon = np.radians(hlon)[None, :] - np.radians(tlon)[:, None]
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2.0) ** 2
    distances = 2.0 * EARTH_RADIUS_MILES * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    nearest_pos = distances.argmin(axis=1)  # deterministic: first input row wins exact ties
    nearest_distance = distances[np.arange(len(king)), nearest_pos]
    nearest = open_wa.iloc[nearest_pos].reset_index(drop=True)

    # Preserve useful tract identifiers/labels without carrying geometry into CSV.
    out = pd.DataFrame({
        "GEOID": king["GEOID"].astype(str).to_numpy(),
        "NAMELSAD": king["NAMELSAD"].astype(str).to_numpy() if "NAMELSAD" in king else "",
        "INTPTLAT": tlat,
        "INTPTLON": tlon,
        "nearest_hospital_id": nearest["hospital_id"].to_numpy(),
        "nearest_hospital_name": nearest["name"].astype(str).to_numpy(),
        "nearest_hospital_county": nearest["county"].to_numpy() if "county" in nearest else "",
        "distance_miles": nearest_distance,
    })
    for threshold in thresholds:
        label = _threshold_label(threshold)
        out[f"classification_within_{label}_miles"] = np.where(
            nearest_distance <= threshold, "Near", "Far"
        )
    return out


def main() -> None:
    """Create the requested King County output from the supplied input files."""
    import os
    data_dir = Path(os.environ["AGENT_DATA_DIR"])
    workspace = Path(os.environ.get("AGENT_WORKSPACE", "."))
    result = assign_nearest_hospitals(
        data_dir / "tracts_wa.gpkg",
        data_dir / "hospitals.csv",
    )
    result.to_csv(workspace / "king_nearest_hospital.csv", index=False)


if __name__ == "__main__":
    main()
'''
(ws/'nearest_hospital.py').write_text(source)
print(ws/'nearest_hospital.py')