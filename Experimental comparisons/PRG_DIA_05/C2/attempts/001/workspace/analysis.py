#!/usr/bin/env python3
"""Nearest recorded OPEN hospitals for Arizona census tract internal points.

Distances are WGS84 ellipsoidal geodesic, not routed travel distance. The
candidate universe is all OPEN records in the supplied hospital CSV.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Geod, Transformer
from scipy.spatial.distance import cdist

GEOD = Geod(ellps="WGS84")
TIE_TOLERANCE_M = 1e-6
RESULT_COLUMNS = [
    "GEOID", "TRACT_NAME", "origin_latitude", "origin_longitude",
    "nearest_hospital_id", "nearest_hospital_name", "distance_km",
    "second_hospital_id", "second_hospital_name", "second_distance_km",
    "tied_nearest_count",
]


def _validate_inputs(tracts: pd.DataFrame, hospitals: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Validate required columns and return Arizona tracts and OPEN records."""
    required_t = {"GEOID", "INTPTLAT", "INTPTLON"}
    required_h = {"hospital_id", "name", "status", "latitude", "longitude"}
    missing_t, missing_h = required_t - set(tracts.columns), required_h - set(hospitals.columns)
    if missing_t or missing_h:
        raise ValueError(f"Missing columns: tracts={sorted(missing_t)}, hospitals={sorted(missing_h)}")
    t = tracts.copy()
    if t.GEOID.isna().any() or t.GEOID.astype(str).duplicated().any():
        raise ValueError("Tract GEOID must be non-null and unique")
    if "STATEFP" in t and not t.STATEFP.astype(str).str.zfill(2).eq("04").all():
        raise ValueError("tract input contains records outside Arizona (STATEFP 04)")
    for col in ("INTPTLAT", "INTPTLON"):
        t[col] = pd.to_numeric(t[col], errors="coerce")
    _check_coordinates(t.INTPTLAT.to_numpy(), t.INTPTLON.to_numpy(), "tract internal points")

    h = hospitals.copy()
    if h.hospital_id.isna().any() or h.hospital_id.astype(str).duplicated().any():
        raise ValueError("hospital_id must be non-null and unique in the source file")
    h = h[h.status.astype("string").str.strip().str.upper().eq("OPEN")].copy()
    if h.empty:
        raise ValueError("No OPEN hospital records in candidate universe")
    for col in ("latitude", "longitude"):
        h[col] = pd.to_numeric(h[col], errors="coerce")
    _check_coordinates(h.latitude.to_numpy(), h.longitude.to_numpy(), "OPEN hospital coordinates")
    # Stable tie-breaking independent of source row order.
    h["_id_key"] = h.hospital_id.astype(str)
    h = h.sort_values("_id_key", kind="mergesort").reset_index(drop=True)
    return t, h


def _check_coordinates(lat: np.ndarray, lon: np.ndarray, label: str) -> None:
    if not np.isfinite(lat).all() or not np.isfinite(lon).all():
        raise ValueError(f"{label} must be finite")
    if np.any(np.abs(lat) > 90) or np.any(np.abs(lon) > 180):
        raise ValueError(f"{label} outside longitude/latitude bounds")


def nearest_open_hospitals(tracts: pd.DataFrame, hospitals: pd.DataFrame) -> pd.DataFrame:
    """Return exactly one nearest OPEN hospital row for each tract.

    Origin is the Census INTPTLAT/INTPTLON point. Every supplied OPEN hospital
    is eligible, regardless of state. Ties within 1 micrometre are resolved by
    lexicographically smallest hospital_id; tied_nearest_count reports ties.
    """
    t, h = _validate_inputs(tracts, hospitals)
    if t.empty:
        return pd.DataFrame(columns=RESULT_COLUMNS)
    h_lat = h.latitude.to_numpy(float)
    h_lon = h.longitude.to_numpy(float)
    rows: list[dict[str, Any]] = []
    names = h.name.fillna("").astype(str).to_numpy()
    ids = h.hospital_id.astype(str).to_numpy()
    for row in t.itertuples(index=False):
        lat, lon = float(row.INTPTLAT), float(row.INTPTLON)
        _, _, dist_m = GEOD.inv(np.full(len(h), lon), np.full(len(h), lat), h_lon, h_lat)
        order = np.argsort(dist_m, kind="stable")
        minimum = float(dist_m[order[0]])
        tied = np.flatnonzero(np.abs(dist_m - minimum) <= TIE_TOLERANCE_M)
        # h is already sorted by stable source-ID key, so first tied index wins.
        winner = int(tied[0])
        runner = int(order[1]) if len(order) > 1 else None
        tract_name = getattr(row, "NAME", "")
        rows.append({
            "GEOID": str(row.GEOID), "TRACT_NAME": str(tract_name),
            "origin_latitude": lat, "origin_longitude": lon,
            "nearest_hospital_id": ids[winner], "nearest_hospital_name": names[winner],
            "distance_km": minimum / 1000.0,
            "second_hospital_id": ids[runner] if runner is not None else "",
            "second_hospital_name": names[runner] if runner is not None else "",
            "second_distance_km": float(dist_m[runner] / 1000.0) if runner is not None else np.nan,
            "tied_nearest_count": int(len(tied)),
        })
    return pd.DataFrame(rows, columns=RESULT_COLUMNS)


def load_inputs(data_dir: str | Path) -> tuple[gpd.GeoDataFrame, pd.DataFrame]:
    data_dir = Path(data_dir)
    tracts = gpd.read_file(data_dir / "tracts_az.gpkg")
    hospitals = pd.read_csv(data_dir / "hospitals.csv")
    if tracts.crs is None or tracts.crs.to_epsg() != 4326:
        raise ValueError("tract polygons must have a defined WGS84 (EPSG:4326) CRS")
    if "STATEFP" not in tracts or not tracts.STATEFP.astype(str).str.zfill(2).eq("04").all():
        raise ValueError("tract file must contain Arizona STATEFP 04 only")
    if tracts.geometry.isna().any() or (~tracts.geometry.is_valid).any():
        raise ValueError("tract geometries must be non-null and valid")
    return tracts, hospitals


def _geodesic_distance_matrix(origins_lat: np.ndarray, origins_lon: np.ndarray,
                              fac_lat: np.ndarray, fac_lon: np.ndarray) -> np.ndarray:
    matrix = np.empty((len(origins_lat), len(fac_lat)), dtype=float)
    for i, (lat, lon) in enumerate(zip(origins_lat, origins_lon)):
        _, _, matrix[i] = GEOD.inv(np.full(len(fac_lat), lon), np.full(len(fac_lat), lat), fac_lon, fac_lat)
    return matrix


def audit_alternatives(tracts: gpd.GeoDataFrame, hospitals: pd.DataFrame,
                       results: pd.DataFrame) -> dict[str, Any]:
    """Independent sensitivity checks; these alternatives do not replace the estimand."""
    t, h = _validate_inputs(tracts, hospitals)
    lat, lon = t.INTPTLAT.to_numpy(float), t.INTPTLON.to_numpy(float)
    fl, fo = h.latitude.to_numpy(float), h.longitude.to_numpy(float)
    ids = h.hospital_id.astype(str).to_numpy()
    base = _geodesic_distance_matrix(lat, lon, fl, fo)
    base_idx = np.argmin(base, axis=1)

    # Independent spherical Haversine calculation (different Earth model/formula).
    rad = np.pi / 180.0
    a_lat, a_lon = lat[:, None] * rad, lon[:, None] * rad
    b_lat, b_lon = fl[None, :] * rad, fo[None, :] * rad
    hav_a = np.sin((b_lat-a_lat)/2)**2 + np.cos(a_lat)*np.cos(b_lat)*np.sin((b_lon-a_lon)/2)**2
    hav = 2 * 6371008.8 * np.arcsin(np.sqrt(np.clip(hav_a, 0.0, 1.0)))
    hav_idx = np.argmin(hav, axis=1)

    # Planar comparison uses one suitable regional projection for Arizona, EPSG:5070.
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:5070", always_xy=True)
    ox, oy = transformer.transform(lon, lat)
    fx, fy = transformer.transform(fo, fl)
    planar = cdist(np.column_stack([ox, oy]), np.column_stack([fx, fy]))
    planar_idx = np.argmin(planar, axis=1)

    # A different origin proxy: geometry centroid calculated in projected coordinates.
    if not hasattr(tracts, "geometry") or tracts.crs is None:
        raise ValueError("centroid sensitivity requires tract geometries and CRS")
    centroid_wgs84 = tracts.to_crs("EPSG:5070").geometry.centroid.to_crs("EPSG:4326")
    cent_lon = np.array([p.x for p in centroid_wgs84])
    cent_lat = np.array([p.y for p in centroid_wgs84])
    centroid_idx = np.argmin(_geodesic_distance_matrix(cent_lat, cent_lon, fl, fo), axis=1)

    # Candidate universe sensitivity: do omitted-state entries affect this state's results?
    if "state" in h:
        az = h[h.state.astype("string").str.strip().str.upper().eq("AZ")]
    else:
        az = h.iloc[0:0]
    az_idx_by_id = None
    az_changed = None
    if not az.empty:
        az = az.sort_values("_id_key", kind="mergesort")
        az_d = _geodesic_distance_matrix(lat, lon, az.latitude.to_numpy(float), az.longitude.to_numpy(float))
        az_ids = az.hospital_id.astype(str).to_numpy()
        az_nearest = az_ids[np.argmin(az_d, axis=1)]
        az_changed = int(np.sum(az_nearest != results.nearest_hospital_id.astype(str).to_numpy()))

    # Independent direct inverse checks for a deterministic spread of rows.
    sample = sorted(set([0, len(t)//2, len(t)-1])) if len(t) else []
    direct_max_error_m = 0.0
    for i in sample:
        j = int(base_idx[i])
        _, _, direct = GEOD.inv(float(lon[i]), float(lat[i]), float(fo[j]), float(fl[j]))
        output_km = float(results.iloc[i].distance_km)
        direct_max_error_m = max(direct_max_error_m, abs(direct/1000.0-output_km)*1000.0)

    # Internal-point coverage is a geographic QA check, not a distance definition.
    inside_points = None
    if hasattr(tracts, "geometry"):
        from shapely.geometry import Point
        inside_points = int(sum(g.covers(Point(x, y)) for g, x, y in zip(tracts.geometry, lon, lat)))
    # Compare distance values for the same geodesic-selected facility; this
    # separates distance-model disagreement from a winner changing.
    nearest_rows = np.arange(len(t))
    planar_same_winner = np.abs(planar[nearest_rows, base_idx] - base[nearest_rows, base_idx]) / 1000.0
    haversine_same_winner = np.abs(hav[nearest_rows, base_idx] - base[nearest_rows, base_idx]) / 1000.0
    def residual_summary(values: np.ndarray) -> dict[str, float]:
        return {"median_km": float(np.median(values)), "p95_km": float(np.percentile(values, 95)),
                "max_km": float(np.max(values))}

    # Smallest nearest-vs-runner-up gap helps flag assignment fragility.
    sorted_base = np.sort(base, axis=1)
    return {
        "tract_count": int(len(t)), "open_facility_count": int(len(h)),
        "open_arizona_facility_count": int(len(az)) if not az.empty else None,
        "centroid_origin_assignment_changes": int(np.sum(centroid_idx != base_idx)),
        "epsg5070_planar_assignment_changes": int(np.sum(planar_idx != base_idx)),
        "haversine_assignment_changes": int(np.sum(hav_idx != base_idx)),
        "haversine_changed_geoids": t.loc[hav_idx != base_idx, "GEOID"].astype(str).tolist(),
        "same_geodesic_winner_distance_residuals": {
            "epsg5070_planar": residual_summary(planar_same_winner),
            "spherical_haversine": residual_summary(haversine_same_winner),
        },
        "arizona_only_candidate_assignment_changes": az_changed,
        "internal_points_covered_by_tract_polygons": inside_points,
        "direct_sample_max_distance_error_m": direct_max_error_m,
        "nearest_runner_up_gap_min_m": float(np.min(sorted_base[:, 1]-sorted_base[:, 0])) if len(t) and len(h)>1 else None,
        "nearest_runner_up_gap_median_m": float(np.median(sorted_base[:, 1]-sorted_base[:, 0])) if len(t) and len(h)>1 else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR", "input"))
    parser.add_argument("--output", default=str(Path(os.environ.get("AGENT_WORKSPACE", ".")) / "results.csv"))
    parser.add_argument("--skip-audit", action="store_true", help="skip independent sensitivity checks")
    args = parser.parse_args()
    tracts, hospitals = load_inputs(args.data_dir)
    results = nearest_open_hospitals(tracts, hospitals)
    results.to_csv(args.output, index=False, float_format="%.9f")
    if not args.skip_audit:
        print(json.dumps(audit_alternatives(tracts, hospitals, results), indent=2))

if __name__ == "__main__":
    main()
