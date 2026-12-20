from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Compare tract centroids and point-on-surface locations with nearby open AZ hospitals.

Inputs are read-only files in AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
Distances are projected straight-line distances, not travel times or road distances.
"""
from __future__ import annotations
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
TRACT_FILE = DATA / "tracts_az.gpkg"
HOSPITAL_FILE = DATA / "hospitals.csv"
WORK_CRS = "EPSG:26912"  # NAD83 / UTM zone 12N, suitable local metric CRS for Maricopa

tracts = gpd.read_file(TRACT_FILE, layer="tracts")
if tracts.crs is None:
    raise ValueError("Tract CRS is missing; do not infer or assign one.")
if "GEOID" not in tracts:
    raise ValueError("Expected stable tract key GEOID is missing.")
tracts["STATEFP"] = tracts["STATEFP"].astype(str).str.zfill(2)
tracts["COUNTYFP"] = tracts["COUNTYFP"].astype(str).str.zfill(3)
tracts = tracts.loc[(tracts.STATEFP == "04") & (tracts.COUNTYFP == "013")].copy()
if tracts.empty:
    raise ValueError("No Maricopa County tracts found (STATEFP=04, COUNTYFP=013).")
if tracts.GEOID.isna().any() or tracts.GEOID.duplicated().any():
    raise ValueError("GEOID must be present and unique for one-row-per-tract output.")
geom = tracts.geometry
usable = geom.notna() & ~geom.is_empty & geom.is_valid & geom.geom_type.isin(["Polygon", "MultiPolygon"])
if not usable.all():
    raise ValueError(f"Unusable/non-polygon tract geometries: {(~usable).sum()}; no silent repair applied.")

# Calculate both planar locations consistently in the local projected CRS.
work = tracts.to_crs(WORK_CRS)
centroids = work.geometry.centroid
representatives = work.geometry.representative_point()
if not all(g is not None and not g.is_empty and g.geom_type == "Point" for g in centroids):
    raise ValueError("Unexpected empty/non-point centroid result.")
if not all(g is not None and not g.is_empty and g.geom_type == "Point" for g in representatives):
    raise ValueError("Unexpected empty/non-point representative-point result.")
centroid_covers = np.array([poly.covers(pt) for poly, pt in zip(work.geometry, centroids)])
representative_covers = np.array([poly.covers(pt) for poly, pt in zip(work.geometry, representatives)])
centroid_within = np.array([poly.contains(pt) for poly, pt in zip(work.geometry, centroids)])
representative_within = np.array([poly.contains(pt) for poly, pt in zip(work.geometry, representatives)])
if not representative_covers.all():
    raise AssertionError("Representative point is not covered by its tract.")

# Hospital inventory spans multiple states. Restrict to Arizona OPEN records, including
# neighboring Arizona counties, so the comparison is not against unrelated state records.
hospitals = pd.read_csv(HOSPITAL_FILE, dtype={"hospital_id": "string"})
required = {"hospital_id", "name", "state", "county", "latitude", "longitude", "status"}
missing = required - set(hospitals.columns)
if missing:
    raise ValueError(f"Hospital input missing required fields: {sorted(missing)}")
hospitals["latitude"] = pd.to_numeric(hospitals.latitude, errors="coerce")
hospitals["longitude"] = pd.to_numeric(hospitals.longitude, errors="coerce")
state = hospitals.state.astype("string").str.strip().str.upper()
status = hospitals.status.astype("string").str.strip().str.upper()
hospitals = hospitals.loc[(state == "AZ") & (status == "OPEN")].copy()
hospitals = hospitals.loc[
    hospitals.latitude.between(-90, 90) & hospitals.longitude.between(-180, 180)
    & hospitals.latitude.notna() & hospitals.longitude.notna()
].copy()
if hospitals.empty:
    raise ValueError("No valid Arizona OPEN hospital records available.")
hospital_points = gpd.GeoDataFrame(
    hospitals,
    geometry=gpd.points_from_xy(hospitals.longitude, hospitals.latitude),
    crs="EPSG:4326",
).to_crs(WORK_CRS)

# Small, explicit pairwise projected Euclidean search avoids hidden nearest-neighbor
# assumptions and retains the source hospital ID/name/county for each location.
hxy = np.column_stack([hospital_points.geometry.x.to_numpy(), hospital_points.geometry.y.to_numpy()])
def nearest(points):
    xy = np.column_stack([points.x.to_numpy(), points.y.to_numpy()])
    delta = xy[:, None, :] - hxy[None, :, :]
    d2 = np.einsum("ijk,ijk->ij", delta, delta)
    idx = np.argmin(d2, axis=1)
    distances_km = np.sqrt(d2[np.arange(len(points)), idx]) / 1000.0
    chosen = hospitals.iloc[idx].reset_index(drop=True)
    return idx, distances_km, chosen

ci, cd, ch = nearest(centroids)
ri, rd, rh = nearest(representatives)
# Independent direct-distance check on selected nearest matches (within numerical tolerance).
for i, point in enumerate(centroids):
    assert abs(point.distance(hospital_points.geometry.iloc[ci[i]]) / 1000 - cd[i]) < 1e-9
for i, point in enumerate(representatives):
    assert abs(point.distance(hospital_points.geometry.iloc[ri[i]]) / 1000 - rd[i]) < 1e-9

centroid_ll = gpd.GeoSeries(centroids, crs=WORK_CRS).to_crs("EPSG:4326")
representative_ll = gpd.GeoSeries(representatives, crs=WORK_CRS).to_crs("EPSG:4326")
result = pd.DataFrame({
    "GEOID": tracts.GEOID.astype(str).to_numpy(),
    "NAME": tracts["NAME"].astype(str).to_numpy(),
    "STATEFP": tracts.STATEFP.to_numpy(),
    "COUNTYFP": tracts.COUNTYFP.to_numpy(),
    "centroid_longitude": centroid_ll.x.to_numpy(),
    "centroid_latitude": centroid_ll.y.to_numpy(),
    "centroid_within_tract": centroid_within,
    "centroid_covered_by_tract": centroid_covers,
    "centroid_nearest_hospital_id": ch.hospital_id.astype(str).to_numpy(),
    "centroid_nearest_hospital_name": ch.name.astype(str).to_numpy(),
    "centroid_nearest_hospital_county": ch.county.astype(str).to_numpy(),
    "centroid_nearest_distance_km": cd,
    "representative_longitude": representative_ll.x.to_numpy(),
    "representative_latitude": representative_ll.y.to_numpy(),
    "representative_within_tract": representative_within,
    "representative_covered_by_tract": representative_covers,
    "representative_nearest_hospital_id": rh.hospital_id.astype(str).to_numpy(),
    "representative_nearest_hospital_name": rh.name.astype(str).to_numpy(),
    "representative_nearest_hospital_county": rh.county.astype(str).to_numpy(),
    "representative_nearest_distance_km": rd,
    "distance_difference_rep_minus_centroid_km": rd - cd,
})
if len(result) != len(tracts) or result.GEOID.tolist() != tracts.GEOID.astype(str).tolist():
    raise AssertionError("Output row count/order/tract IDs do not match the filtered input.")
if result.GEOID.duplicated().any() or not result.representative_covered_by_tract.all():
    raise AssertionError("Duplicate tract key or representative point membership failure.")
if not np.isfinite(result[["centroid_nearest_distance_km", "representative_nearest_distance_km"]]).all().all():
    raise AssertionError("Non-finite nearest-hospital distance.")
result.to_csv(OUT / "tract_location_check.csv", index=False, float_format="%.8f")
print({
    "tracts": len(result),
    "AZ_open_hospitals_used": len(hospitals),
    "centroids_strictly_within": int(centroid_within.sum()),
    "centroids_covered_including_boundary": int(centroid_covers.sum()),
    "representative_points_strictly_within": int(representative_within.sum()),
    "representative_points_covered": int(representative_covers.sum()),
    "nearest_hospital_changed": int((ch.hospital_id.to_numpy() != rh.hospital_id.to_numpy()).sum()),
    "centroid_distance_km_median": float(np.median(cd)),
    "representative_distance_km_median": float(np.median(rd)),
    "distance_delta_rep_minus_centroid_km_median": float(np.median(rd-cd)),
    "distance_delta_rep_minus_centroid_km_min": float(np.min(rd-cd)),
    "distance_delta_rep_minus_centroid_km_max": float(np.max(rd-cd)),
    "csv": str(OUT / "tract_location_check.csv"),
})
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py')