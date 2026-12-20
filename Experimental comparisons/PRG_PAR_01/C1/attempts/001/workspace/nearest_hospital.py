"""Assign King County, WA census tracts to the nearest recorded open hospital.

Distances are planar geometry-to-point distances in a local projected CRS. Each
tract is represented by its point-on-surface (rather than its centroid), so the
origin is guaranteed to lie inside the tract. Hospitals are point locations from
the supplied longitude/latitude fields. By default, only OPEN Washington state
records are considered. Threshold classes are inclusive (distance <= threshold).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Sequence

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely


def _threshold_label(value: float) -> str:
    """Make stable, readable column suffixes (for example, 2.5 -> '2p5km')."""
    return f"{format(float(value), 'g').replace('.', 'p')}km"


def assign_nearest_hospitals(
    tracts: gpd.GeoDataFrame,
    hospitals: pd.DataFrame,
    *,
    thresholds_km: Sequence[float] = (10.0, 25.0),
    analysis_crs: str = "EPSG:32610",
    state_fips: str = "53",
    county_fips: str = "033",
    hospital_state: str | None = "WA",
) -> pd.DataFrame:
    """Return one row per King County tract and its nearest eligible hospital.

    Parameters
    ----------
    tracts:
        GeoDataFrame with a known CRS and STATEFP, COUNTYFP, GEOID and geometry
        fields (NAME/NAMELSAD are retained when available).
    hospitals:
        Table with hospital_id, name, state, status, latitude, longitude.
    thresholds_km:
        Exactly two positive, distinct distance limits in kilometres, in
        ascending order. A tract is ``near`` when its distance is <= the limit;
        otherwise it is ``far``. Defaults are 10 and 25 km because the task
        inputs do not specify cutoffs.
    analysis_crs:
        Suitable projected CRS for the study area. Distances are converted from
        its coordinate units to metres using CRS metadata.
    hospital_state:
        State abbreviation to limit records (default WA). Set to None to allow
        OPEN records from any state; Washington hospitals are recommended for
        this local analysis and prevent unrelated nationwide locations entering
        the candidate set.

    Returns
    -------
    pandas.DataFrame
        Tract identifiers, nearest hospital identity, distance_km, a near/far
        field per threshold, and classification_changed. Hospital ties are
        resolved deterministically by lexicographically lowest hospital_id.
    """
    if len(thresholds_km) != 2:
        raise ValueError("thresholds_km must contain exactly two values")
    try:
        thresholds = tuple(float(v) for v in thresholds_km)
    except (TypeError, ValueError) as exc:
        raise ValueError("thresholds_km must contain numeric values") from exc
    if any(not np.isfinite(v) or v <= 0 for v in thresholds):
        raise ValueError("thresholds_km values must be finite and positive")
    if thresholds[0] >= thresholds[1]:
        raise ValueError("thresholds_km must be distinct and in ascending order")
    if not isinstance(tracts, gpd.GeoDataFrame) or tracts.crs is None:
        raise ValueError("tracts must be a GeoDataFrame with a defined CRS")
    required_tract = {"STATEFP", "COUNTYFP", "GEOID"}
    missing = required_tract - set(tracts.columns)
    if missing or tracts.geometry.name not in tracts.columns:
        raise ValueError(f"tracts missing required fields: {sorted(missing)}")

    county = tracts.loc[
        tracts["STATEFP"].astype(str).str.zfill(2).eq(str(state_fips).zfill(2))
        & tracts["COUNTYFP"].astype(str).str.zfill(3).eq(str(county_fips).zfill(3))
    ].copy()
    if county.empty:
        raise ValueError("No tracts found for the requested state/county FIPS")
    if county.geometry.isna().any() or county.geometry.is_empty.any():
        raise ValueError("Selected tracts contain null or empty geometries")

    required_hosp = {"hospital_id", "name", "state", "status", "latitude", "longitude"}
    missing = required_hosp - set(hospitals.columns)
    if missing:
        raise ValueError(f"hospitals missing required fields: {sorted(missing)}")
    eligible = hospitals.loc[hospitals["status"].astype("string").str.strip().str.upper().eq("OPEN")].copy()
    if hospital_state is not None:
        eligible = eligible.loc[eligible["state"].astype("string").str.strip().str.upper().eq(hospital_state.upper())]
    eligible["latitude"] = pd.to_numeric(eligible["latitude"], errors="coerce")
    eligible["longitude"] = pd.to_numeric(eligible["longitude"], errors="coerce")
    eligible = eligible.loc[
        eligible["latitude"].between(-90, 90) & eligible["longitude"].between(-180, 180)
    ].copy()
    if eligible.empty:
        raise ValueError("No eligible OPEN hospitals with valid coordinates")

    # Stable ordering supplies a deterministic tie break for equal distances.
    eligible["_id_sort"] = eligible["hospital_id"].astype(str)
    eligible = eligible.sort_values(["_id_sort"], kind="mergesort").reset_index(drop=True)

    projected_crs = gpd.GeoSeries([], crs=analysis_crs).crs
    if not projected_crs.is_projected:
        raise ValueError("analysis_crs must be projected; geographic degree distances are not valid")
    unit_to_m = projected_crs.axis_info[0].unit_conversion_factor
    if not np.isfinite(unit_to_m) or unit_to_m <= 0:
        raise ValueError("Could not determine linear units for analysis_crs")

    # Point-on-surface is constructed in input coordinates, then projected.
    origins = gpd.GeoSeries(county.geometry.representative_point(), crs=county.crs).to_crs(analysis_crs)
    hospital_points = gpd.GeoSeries(
        gpd.points_from_xy(eligible["longitude"], eligible["latitude"]), crs="EPSG:4326"
    ).to_crs(analysis_crs)
    hospital_geoms = np.asarray(hospital_points.array, dtype=object)

    # Vectorized distance to all hospitals for each tract avoids a quadratic
    # Python geometry loop while keeping memory bounded by one tract at a time.
    best_indices = []
    best_m = []
    for origin in origins.array:
        d = np.asarray(shapely.distance(origin, hospital_geoms), dtype=float) * unit_to_m
        if not np.isfinite(d).any():
            raise ValueError("A tract produced no finite hospital distances")
        best = int(np.argmin(d))  # eligible hospitals are stably ID-sorted
        best_indices.append(best)
        best_m.append(float(d[best]))

    selected = eligible.iloc[best_indices].reset_index(drop=True)
    result = county.drop(columns=county.geometry.name).reset_index(drop=True)
    # Keep core census identifiers/labels only; avoid geometry and unrelated
    # source attributes in the delivered CSV.
    keep = [c for c in ("STATEFP", "COUNTYFP", "TRACTCE", "GEOID", "NAME", "NAMELSAD", "INTPTLAT", "INTPTLON") if c in result]
    result = result[keep].copy()
    # Census FIPS components are identifiers, not quantities: retain their
    # canonical zero-padded forms even if the source reader inferred integers.
    if "STATEFP" in result:
        result["STATEFP"] = result["STATEFP"].astype(str).str.zfill(2)
    if "COUNTYFP" in result:
        result["COUNTYFP"] = result["COUNTYFP"].astype(str).str.zfill(3)
    if "TRACTCE" in result:
        result["TRACTCE"] = result["TRACTCE"].astype(str).str.zfill(6)
    if "GEOID" in result:
        result["GEOID"] = result["GEOID"].astype(str).str.zfill(11)
    result["nearest_hospital_id"] = selected["hospital_id"].to_numpy()
    result["nearest_hospital_name"] = selected["name"].to_numpy()
    result["nearest_hospital_distance_km"] = np.asarray(best_m) / 1000.0
    # Useful audit information when comparing threshold outcomes.
    result["nearest_hospital_state"] = selected["state"].to_numpy()
    labels = []
    for threshold in thresholds:
        label = _threshold_label(threshold)
        col = f"near_far_{label}"
        result[col] = np.where(result["nearest_hospital_distance_km"] <= threshold, "near", "far")
        labels.append(col)
    result["classification_changed"] = result[labels[0]].ne(result[labels[1]])
    return result.sort_values("GEOID", kind="mergesort").reset_index(drop=True)


def run_from_files(
    tracts_path: str | os.PathLike[str],
    hospitals_path: str | os.PathLike[str],
    output_path: str | os.PathLike[str],
    *,
    thresholds_km: Sequence[float] = (10.0, 25.0),
) -> pd.DataFrame:
    """Read source files, run analysis, and write a CSV; return the result."""
    # Restrict the GeoPackage read to King County to avoid loading all WA tracts.
    tracts = gpd.read_file(tracts_path, where="STATEFP = '53' AND COUNTYFP = '033'")
    hospitals = pd.read_csv(hospitals_path)
    result = assign_nearest_hospitals(tracts, hospitals, thresholds_km=thresholds_km)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output, index=False)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", "Data"))
    workspace = Path(os.environ.get("AGENT_WORKSPACE", "."))
    parser.add_argument("--tracts", default=str(data_dir / "tracts_wa.gpkg"))
    parser.add_argument("--hospitals", default=str(data_dir / "hospitals.csv"))
    parser.add_argument("--output", default=str(workspace / "king_nearest_hospital.csv"))
    parser.add_argument("--thresholds-km", nargs=2, type=float, default=(10.0, 25.0), metavar=("LOW", "HIGH"))
    args = parser.parse_args()
    result = run_from_files(args.tracts, args.hospitals, args.output, thresholds_km=args.thresholds_km)
    print(f"Wrote {len(result)} tracts to {args.output}")


if __name__ == "__main__":
    main()
