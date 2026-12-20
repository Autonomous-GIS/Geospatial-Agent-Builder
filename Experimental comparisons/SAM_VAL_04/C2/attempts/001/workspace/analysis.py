#!/usr/bin/env python3
"""Compare local projected and WGS84-geodesic nearest recorded OPEN hospitals.

Inputs are read-only. Outputs results.csv in AGENT_WORKSPACE (or this script's
folder when run directly). Distances use tract Census internal points, not
tract boundaries/centroids or routes.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import CRS, Geod, Transformer
from scipy.stats import spearmanr

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
RADIUS_M = 500_000.0
TIE_TOL_M = 0.001
TARGET = CRS.from_epsg(32612)  # WGS 84 / UTM zone 12N; local southern Arizona
GEOD = Geod(ellps="WGS84")

# Input and geometry quality
tracts = gpd.read_file(DATA / "tracts_az.gpkg")
if tracts.crs is None:
    raise ValueError("Tract CRS is missing")
source_crs = CRS.from_user_input(tracts.crs)
if not source_crs.equals(CRS.from_epsg(4326)):
    raise ValueError(f"Expected tract coordinates in EPSG:4326, got {source_crs}")
tracts = tracts.loc[(tracts["STATEFP"].astype(str).str.zfill(2) == "04") &
                    (tracts["COUNTYFP"].astype(str).str.zfill(3) == "019")].copy()
tracts = tracts.sort_values("GEOID").reset_index(drop=True)
if tracts.empty or tracts.GEOID.isna().any() or tracts.GEOID.duplicated().any():
    raise ValueError("Pima tract selection empty or GEOID missing/duplicated")
if tracts.geometry.isna().any() or tracts.geometry.is_empty.any() or (~tracts.geometry.is_valid).any():
    raise ValueError("Selected tract geometries contain missing/empty/invalid records")
lon = pd.to_numeric(tracts["INTPTLON"], errors="coerce").to_numpy(float)
lat = pd.to_numeric(tracts["INTPTLAT"], errors="coerce").to_numpy(float)
if not (np.isfinite(lon).all() and np.isfinite(lat).all() and
        (np.abs(lon) <= 180).all() and (np.abs(lat) <= 90).all()):
    raise ValueError("Invalid tract internal-point coordinates")
# Census tract internal points should be inside their own polygon.
internal_points = gpd.GeoSeries(gpd.points_from_xy(lon, lat), crs=source_crs)
point_covered = np.array([geom.covers(pt) for geom, pt in zip(tracts.geometry, internal_points)])

# Facility inventory: include all and only records marked OPEN in the supplied nationwide file.
hosp_all = pd.read_csv(DATA / "hospitals.csv", dtype={"hospital_id": "string"})
if "status" not in hosp_all or "hospital_id" not in hosp_all:
    raise ValueError("Hospital file lacks status or hospital_id")
open_all = hosp_all.loc[hosp_all["status"].eq("OPEN")].copy()
open_all["longitude"] = pd.to_numeric(open_all["longitude"], errors="coerce")
open_all["latitude"] = pd.to_numeric(open_all["latitude"], errors="coerce")
coord_ok = (np.isfinite(open_all.longitude) & np.isfinite(open_all.latitude) &
            open_all.longitude.between(-180, 180) & open_all.latitude.between(-90, 90))
open_hosp = open_all.loc[coord_ok].copy()
if open_hosp.empty or open_hosp.hospital_id.isna().any() or open_hosp.hospital_id.duplicated().any():
    raise ValueError("No valid OPEN hospitals or hospital IDs missing/duplicated")
open_hosp = open_hosp.sort_values("hospital_id", kind="stable").reset_index(drop=True)
hlon = open_hosp.longitude.to_numpy(float)
hlat = open_hosp.latitude.to_numpy(float)

# Full inventory geodesic nearests. Distances are metres on WGS84 ellipsoid.
geod_mat = np.empty((len(tracts), len(open_hosp)), dtype=float)
for i, (x, y) in enumerate(zip(lon, lat)):
    _, _, geod_mat[i, :] = GEOD.inv(np.full(len(open_hosp), x),
                                    np.full(len(open_hosp), y), hlon, hlat)

# Regional candidate pool: never project the nationwide inventory into one UTM zone.
# A facility is retained if within 500 km geodesic of any tract origin. Since each
# tract's eventual nearest is checked below to be much closer than 500 km, excluded
# distant facilities cannot be a geodesic nearest. This also bounds UTM use locally.
regional_mask = (geod_mat <= RADIUS_M).any(axis=0)
regional = open_hosp.loc[regional_mask].copy().reset_index(drop=True)
if regional.empty:
    raise ValueError("No OPEN hospitals in regional search radius")

# Transform both coordinate sets; target CRS uses metres. Always_xy enforces lon,lat.
transformer = Transformer.from_crs(source_crs, TARGET, always_xy=True)
tx, ty = transformer.transform(lon, lat)
rx, ry = transformer.transform(regional.longitude.to_numpy(float), regional.latitude.to_numpy(float))
proj_mat = np.hypot(np.asarray(tx)[:, None] - np.asarray(rx)[None, :],
                    np.asarray(ty)[:, None] - np.asarray(ry)[None, :])


def nearest_fields(matrix, frame):
    ids = frame.hospital_id.astype(str).to_numpy()
    names = frame.name.fillna("").astype(str).to_numpy() if "name" in frame else np.full(len(frame), "")
    dmin = matrix.min(axis=1)
    ties = matrix <= (dmin[:, None] + TIE_TOL_M)
    out_ids, out_names, counts = [], [], []
    for row in ties:
        idx = np.flatnonzero(row)
        out_ids.append("|".join(ids[idx]))
        out_names.append("|".join(names[idx]))
        counts.append(len(idx))
    return dmin, out_ids, out_names, np.asarray(counts), ties

proj_d, proj_ids, proj_names, proj_n, proj_ties = nearest_fields(proj_mat, regional)
geod_d, geod_ids, geod_names, geod_n, geod_ties = nearest_fields(geod_mat, open_hosp)
# Ensure every geodesic winner is included in the local projected candidate pool.
regional_ids = set(regional.hospital_id.astype(str))
if any(not set(ids.split("|")) <= regional_ids for ids in geod_ids):
    raise AssertionError("A full-inventory geodesic nearest hospital was excluded regionally")
if geod_d.max() >= RADIUS_M:
    raise AssertionError("A tract geodesic nearest distance is not below candidate radius")

# Distortion at each method's corresponding selected facility separates metric
# discrepancy from any change in selected nearest hospital.
proj_winner_geod = np.empty(len(tracts))
geod_winner_proj = np.empty(len(tracts))
for i in range(len(tracts)):
    # Use first ID in stable sorted order when a 1 mm tie occurs.
    pidx = open_hosp.index[open_hosp.hospital_id.astype(str).eq(proj_ids[i].split("|")[0])][0]
    # open_hosp is sorted, so index aligns with geod_mat columns.
    proj_winner_geod[i] = geod_mat[i, pidx]
    ridx = regional.index[regional.hospital_id.astype(str).eq(geod_ids[i].split("|")[0])][0]
    geod_winner_proj[i] = proj_mat[i, ridx]

proj_set = [set(v.split("|")) for v in proj_ids]
geod_set = [set(v.split("|")) for v in geod_ids]
id_agree = np.array([a == b for a, b in zip(proj_set, geod_set)])
delta = proj_d - geod_d
results = pd.DataFrame({
    "GEOID": tracts.GEOID.astype(str),
    "tract_internal_lat": lat,
    "tract_internal_lon": lon,
    "projected_nearest_hospital_ids": proj_ids,
    "projected_nearest_hospital_names": proj_names,
    "projected_tie_count_1mm": proj_n,
    "projected_distance_km": proj_d / 1000,
    "geodesic_nearest_hospital_ids": geod_ids,
    "geodesic_nearest_hospital_names": geod_names,
    "geodesic_tie_count_1mm": geod_n,
    "geodesic_distance_km": geod_d / 1000,
    "nearest_id_set_agrees": id_agree,
    "projected_minus_geodesic_m": delta,
    "absolute_distance_difference_m": np.abs(delta),
    "absolute_difference_pct_of_geodesic": np.abs(delta) / geod_d * 100,
    "projected_winner_geodesic_distance_km": proj_winner_geod / 1000,
    "projection_error_on_projected_winner_m": proj_d - proj_winner_geod,
    "geodesic_winner_projected_distance_km": geod_winner_proj / 1000,
})

# Validation: complete keys, finite/nonnegative outputs, known WGS84 baseline,
# symmetry, tie counts, and plausible regional candidate and CRS bounds.
assert len(results) == len(tracts) and results.GEOID.is_unique
assert np.isfinite(proj_d).all() and np.isfinite(geod_d).all()
assert (proj_d >= 0).all() and (geod_d >= 0).all()
_, _, baseline = GEOD.inv(0, 0, 1, 0)
assert abs(baseline - 111319.490793) < 0.01
_, _, reverse = GEOD.inv(1, 0, 0, 0)
assert abs(baseline - reverse) < 1e-7
assert np.all(proj_n >= 1) and np.all(geod_n >= 1)
assert TARGET.axis_info[0].unit_name.lower() == "metre"
# All chosen nearest hospital IDs are represented in output and distance ordering is valid.
assert set(regional.hospital_id.astype(str)).issuperset(set("|".join(proj_ids).split("|")))
assert np.allclose(np.min(geod_mat, axis=1), geod_d)
assert np.allclose(np.min(proj_mat, axis=1), proj_d)

# Distances are reported to 1 m (0.001 km); model-comparison differences
# retain 0.1 m for auditability, not as a claim of positional accuracy.
for col in ["projected_distance_km", "geodesic_distance_km",
            "projected_winner_geodesic_distance_km", "geodesic_winner_projected_distance_km"]:
    results[col] = results[col].round(3)
for col in ["projected_minus_geodesic_m", "absolute_distance_difference_m",
            "projection_error_on_projected_winner_m"]:
    results[col] = results[col].round(1)
results["absolute_difference_pct_of_geodesic"] = results["absolute_difference_pct_of_geodesic"].round(3)
results.to_csv(OUT / "results.csv", index=False)

# Compact run diagnostics; used to document the decision note.
valid_containment = int(point_covered.sum())
try:
    rho = float(spearmanr(proj_d, geod_d).statistic)
except Exception:
    rho = float("nan")
summary = {
    "tract_count": len(tracts),
    "internal_points_covered_by_tract_geometry": valid_containment,
    "all_open_records": len(open_all),
    "open_records_valid_coords": len(open_hosp),
    "open_records_excluded_invalid_coords": int((~coord_ok).sum()),
    "regional_candidate_count_500km": len(regional),
    "geodesic_winners_in_regional_set": True,
    "max_geodesic_nearest_km": float(geod_d.max()/1000),
    "max_projected_nearest_km": float(proj_d.max()/1000),
    "nearest_id_set_agreements": int(id_agree.sum()),
    "nearest_id_set_agreement_pct": float(100*id_agree.mean()),
    "projected_distance_minus_geodesic_median_km": float(np.median(delta)/1000),
    "absolute_difference_median_km": float(np.median(np.abs(delta))/1000),
    "absolute_difference_p95_km": float(np.quantile(np.abs(delta), .95)/1000),
    "absolute_difference_max_km": float(np.max(np.abs(delta))/1000),
    "absolute_difference_max_pct_geodesic": float(np.max(np.abs(delta)/geod_d*100)),
    "abs_local_projection_error_on_projected_winner_max_km": float(np.max(np.abs(proj_d-proj_winner_geod))/1000),
    "distance_spearman_rho": rho,
    "projected_tie_tracts": int((proj_n > 1).sum()),
    "geodesic_tie_tracts": int((geod_n > 1).sum()),
    "invalid_or_outside_tract_internal_points": int((~point_covered).sum()),
    "source_crs": source_crs.to_string(),
    "projected_crs": TARGET.to_string(),
    "projected_crs_units": TARGET.axis_info[0].unit_name,
    "candidate_radius_km": RADIUS_M/1000,
    "tie_tolerance_m": TIE_TOL_M,
}
print(pd.Series(summary).to_string())
