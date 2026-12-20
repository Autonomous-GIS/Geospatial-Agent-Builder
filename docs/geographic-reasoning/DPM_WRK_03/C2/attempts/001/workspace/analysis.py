#!/usr/bin/env python3
"""Prepare an auditable Broward County, FL recorded-OPEN hospital point layer.

Inputs: hospitals.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: facilities.gpkg (hospitals layer) and audit.csv in AGENT_WORKSPACE.
No external services are used. See decision_note.md for source and interpretation limits.
"""
from __future__ import annotations
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
HOSPITALS = DATA / "hospitals.csv"
COUNTIES = DATA / "counties.geojson"
TARGET_GEOID = "12011"
TARGET_STATE = "FL"
TARGET_COUNTY = "Broward"

# Preserve IDs/codes as strings (including possible leading zeroes); source fields remain unchanged.
df = pd.read_csv(HOSPITALS, dtype={"hospital_id": "string", "county_fips": "string"})
df.insert(0, "source_record_id", [f"hospitals.csv:row:{i+2}" for i in range(len(df))])
counties = gpd.read_file(COUNTIES)
if counties.crs is None:
    raise ValueError("County boundary has no CRS")
county = counties.loc[counties["GEOID"].astype(str).eq(TARGET_GEOID)]
if len(county) != 1:
    raise ValueError(f"Expected one Broward GEOID {TARGET_GEOID}; found {len(county)}")
county_geom = county.geometry.iloc[0]

# Source CSV has named longitude/latitude columns and Broward-range decimal values, but no CRS metadata.
# EPSG:4326 is a documented working assumption, not a source-certified CRS.
lon = pd.to_numeric(df["longitude"], errors="coerce")
lat = pd.to_numeric(df["latitude"], errors="coerce")
coord_ok = (np.isfinite(lon) & np.isfinite(lat) & lon.between(-180, 180) & lat.between(-90, 90))
raw_geo = gpd.GeoDataFrame(df.copy(), geometry=gpd.points_from_xy(lon, lat, crs="EPSG:4326"), crs="EPSG:4326")
if counties.crs != raw_geo.crs:
    county_geom = county.to_crs(raw_geo.crs).geometry.iloc[0]

# Attribute identity for inclusion is the three-way state/county/FIPS match; boundary is an independent QA check.
county_match = (df["state"].astype(str).str.strip().eq(TARGET_STATE)
                & df["county"].astype(str).str.strip().str.casefold().eq(TARGET_COUNTY.casefold())
                & df["county_fips"].astype(str).str.strip().eq(TARGET_GEOID))
status_open = df["status"].astype(str).str.strip().str.upper().eq("OPEN")
inside = raw_geo.geometry.within(county_geom)
# Nearby points are review flags only; never automatically deduplicated.
geod = Geod(ellps="WGS84")
nearby = np.zeros(len(df), dtype=int)
ids = np.flatnonzero(county_match.to_numpy())
for pos, i in enumerate(ids):
    for j in ids[pos+1:]:
        _, _, dist = geod.inv(float(lon.iloc[i]), float(lat.iloc[i]), float(lon.iloc[j]), float(lat.iloc[j]))
        if dist < 250:
            nearby[i] += 1
            nearby[j] += 1
name_count = df.loc[county_match, "name"].astype("string").nunique(dropna=True)
name_not_distinct = np.zeros(len(df), dtype=bool)
name_not_distinct[county_match.to_numpy()] = name_count <= 1

included = county_match & status_open
# Preserve target OPEN records only when geometry checks pass; stop rather than silently drop a record.
target_open = county_match & status_open
if not bool((coord_ok[target_open]).all()):
    raise ValueError("At least one target OPEN record has missing/invalid longitude/latitude")
if not bool((inside[target_open]).all()):
    bad = df.loc[target_open & ~inside, "source_record_id"].tolist()
    raise ValueError(f"Target OPEN point(s) fail Broward polygon check: {bad}")
if df.loc[included, "hospital_id"].duplicated().any():
    raise ValueError("Duplicate source hospital_id among selected records; review before release")

beds_num = pd.to_numeric(df["beds"], errors="coerce")
beds_missing = beds_num.isna()
beds_nonpositive = beds_num.notna() & beds_num.le(0)
staff_missing = df["staff"].isna() if "staff" in df else pd.Series(True, index=df.index)
trauma_missing = df["trauma"].isna() if "trauma" in df else pd.Series(True, index=df.index)
full = raw_geo.copy()
full["source_record_id"] = df["source_record_id"]
full["county_match_broward"] = county_match.to_numpy()
full["status_is_open"] = status_open.to_numpy()
full["point_within_broward_boundary"] = inside.to_numpy()
full["coordinates_valid_lonlat_range"] = coord_ok.to_numpy()
full["beds_missing"] = beds_missing.to_numpy()
full["beds_nonpositive"] = beds_nonpositive.to_numpy()
full["staff_missing"] = staff_missing.to_numpy()
full["trauma_missing"] = trauma_missing.to_numpy()
full["name_not_distinctive_in_broward"] = name_not_distinct
full["nearby_candidate_count_lt250m"] = nearby
full["included"] = included.to_numpy()
reason = np.where(~county_match, "Excluded: source state/county/FIPS do not identify Broward, FL",
         np.where(~status_open, "Excluded: source status is not OPEN", "Included: recorded OPEN and source geography identifies Broward, FL"))
full["decision_reason"] = reason
# Audit is a full source-row accounting table, not just selected records.
audit = pd.DataFrame(full.drop(columns="geometry"))
audit.to_csv(OUT / "audit.csv", index=False)

# Output keeps raw fields and adds explicit QA flags. Do not collapse or infer facility categories.
result = full.loc[included].copy()
if len(result) != int(included.sum()):
    raise AssertionError("Unexpected row change during selection")
if not (result["status"].astype(str).str.upper() == "OPEN").all():
    raise AssertionError("Non-OPEN record in output")
if not (result["beds"].notna() & pd.to_numeric(result["beds"], errors="coerce").gt(0)).all():
    raise AssertionError("Selected record missing positive listed bed count")
path = OUT / "facilities.gpkg"
if path.exists():
    path.unlink()
result.to_file(path, layer="hospitals", driver="GPKG", index=False)
# Round-trip gates.
check = gpd.read_file(path, layer="hospitals")
assert len(check) == len(result)
assert check["source_record_id"].is_unique
assert check.crs is not None and check.crs.to_epsg() == 4326
assert check.geometry.notna().all() and (~check.geometry.is_empty).all()
assert set(check.geometry.geom_type) == {"Point"}
assert check["hospital_id"].astype(str).tolist() == result["hospital_id"].astype(str).tolist()
print({"input_rows": len(df), "broward_candidate_rows": int(county_match.sum()),
       "broward_open_rows": int(included.sum()), "output_rows_roundtrip": len(check),
       "audit_rows": len(audit), "output_crs": check.crs.to_string(),
       "beds_sum_listed": float(pd.to_numeric(result["beds"]).sum()),
       "target_open_outside_boundary": int((target_open & ~inside).sum())})
